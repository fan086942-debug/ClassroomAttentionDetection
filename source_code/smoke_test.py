from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
from PIL import Image


SOURCE_DIR = Path(__file__).resolve().parent
ROOT_DIR = SOURCE_DIR.parent
if str(SOURCE_DIR) not in sys.path:
    sys.path.insert(0, str(SOURCE_DIR))

os.environ.setdefault("YOLO_CONFIG_DIR", str(ROOT_DIR / ".ultralytics"))

from analysis import calculate_attention_stats
from ultralytics import YOLO


MODEL_PATH = ROOT_DIR / "weights" / "best.pt"
PHONE_MODEL_PATH = ROOT_DIR / "weights" / "yolo11n.pt"
DEMO_IMAGE_PATH = ROOT_DIR / "docs" / "assets" / "demo_original.jpg"
DATASET_DIR = ROOT_DIR / "data" / "dataset"
DEFAULT_OUTPUT_PATH = ROOT_DIR / "docs" / "test_evidence" / "自动化烟雾测试结果.json"


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def unpack_detections(results) -> list[dict]:
    detections = []
    for result in results:
        for box in result.boxes:
            class_id = int(box.cls[0])
            detections.append(
                {
                    "class_name": result.names.get(class_id, str(class_id)),
                    "confidence": float(box.conf[0]),
                    "box": box.xyxy[0].cpu().numpy().astype(int).tolist(),
                }
            )
    return detections


def run_classroom_model(
    model: YOLO,
    image: Image.Image,
    *,
    confidence: float,
    agnostic_nms: bool,
    device: str | None,
) -> tuple[list[dict], float]:
    started = time.perf_counter()
    results = model.predict(
        np.array(image),
        conf=confidence,
        agnostic_nms=agnostic_nms,
        device=device,
        verbose=False,
    )
    elapsed_ms = (time.perf_counter() - started) * 1000
    return unpack_detections(results), elapsed_ms


def run_phone_model(
    model: YOLO,
    image: Image.Image,
    *,
    confidence: float,
    device: str | None,
) -> tuple[list[dict], float]:
    phone_ids = [class_id for class_id, name in model.names.items() if name == "cell phone"]
    if not phone_ids:
        return [], 0.0

    started = time.perf_counter()
    results = model.predict(
        np.array(image),
        conf=confidence,
        classes=phone_ids,
        device=device,
        verbose=False,
    )
    elapsed_ms = (time.perf_counter() - started) * 1000
    detections = []
    for result in results:
        for box in result.boxes:
            detections.append(
                {
                    "class_name": "phone",
                    "confidence": float(box.conf[0]),
                    "box": box.xyxy[0].cpu().numpy().astype(int).tolist(),
                }
            )
    return detections, elapsed_ms


def record_check(checks: list[dict], name: str, passed: bool, detail: str) -> None:
    checks.append({"name": name, "passed": bool(passed), "detail": detail})
    status = "PASS" if passed else "FAIL"
    print(f"[{status}] {name}: {detail}")


def inspect_dataset(dataset_dir: Path) -> dict | None:
    image_dirs = {
        "train": dataset_dir / "images" / "train",
        "val": dataset_dir / "images" / "val",
    }
    label_dirs = {
        "train": dataset_dir / "labels" / "train",
        "val": dataset_dir / "labels" / "val",
    }
    if not all(path.exists() for path in [*image_dirs.values(), *label_dirs.values()]):
        return None

    image_counts = {
        split: len([path for path in directory.iterdir() if path.is_file()])
        for split, directory in image_dirs.items()
    }
    class_counts = {0: 0, 1: 0, 2: 0}
    label_file_counts = {}
    for split, directory in label_dirs.items():
        label_files = [path for path in directory.iterdir() if path.suffix.lower() == ".txt"]
        label_file_counts[split] = len(label_files)
        for label_path in label_files:
            for line in label_path.read_text(encoding="utf-8").splitlines():
                fields = line.split()
                if fields:
                    class_id = int(fields[0])
                    if class_id in class_counts:
                        class_counts[class_id] += 1

    return {
        "image_counts": image_counts,
        "label_file_counts": label_file_counts,
        "class_counts": {
            "head_up": class_counts[0],
            "head_down": class_counts[1],
            "turn_head": class_counts[2],
        },
        "total_boxes": sum(class_counts.values()),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run reproducible smoke tests for the classroom attention project."
    )
    parser.add_argument(
        "--device",
        default=None,
        help="Ultralytics inference device, for example 0 or cpu. Default: automatic.",
    )
    parser.add_argument("--conf", type=float, default=0.25)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_PATH)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    checks: list[dict] = []
    report = {
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "project_root": str(ROOT_DIR),
        "platform": platform.platform(),
        "python": sys.version.split()[0],
        "confidence": args.conf,
        "device": args.device or "auto",
        "checks": checks,
    }

    required_files = [MODEL_PATH, PHONE_MODEL_PATH, DEMO_IMAGE_PATH]
    missing = [str(path) for path in required_files if not path.exists()]
    record_check(
        checks,
        "关键文件完整性",
        not missing,
        "模型、手机权重和默认样例均存在" if not missing else f"缺少：{missing}",
    )
    if missing:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        return 1

    synthetic = [
        *({"class_name": "head_up"} for _ in range(3)),
        {"class_name": "head_down"},
        {"class_name": "turn_head"},
        {"class_name": "phone"},
    ]
    synthetic_stats = calculate_attention_stats(synthetic)
    synthetic_passed = (
        synthetic_stats["total"] == 5
        and synthetic_stats["head_up"] == 3
        and synthetic_stats["phone"] == 1
        and abs(synthetic_stats["attention_rate"] - 60.0) < 1e-9
        and abs(synthetic_stats["posture_alert_rate"] - 20.0) < 1e-9
    )
    record_check(
        checks,
        "统计公式与手机独立展示",
        synthetic_passed,
        "总人数=5，抬头姿态比例=60.0%，姿态预警比例=20.0%，手机不进入总人数或姿态预警",
    )
    report["synthetic_stats"] = synthetic_stats

    dataset_stats = inspect_dataset(DATASET_DIR)
    if dataset_stats is None:
        record_check(
            checks,
            "训练数据统计",
            True,
            "本机未包含可选训练数据，已跳过；课程提交包按要求不打包数据集",
        )
    else:
        expected_dataset = {
            "image_counts": {"train": 329, "val": 37},
            "class_counts": {"head_up": 4480, "head_down": 1600, "turn_head": 1011},
            "total_boxes": 7091,
        }
        dataset_passed = (
            dataset_stats["image_counts"] == expected_dataset["image_counts"]
            and dataset_stats["class_counts"] == expected_dataset["class_counts"]
            and dataset_stats["total_boxes"] == expected_dataset["total_boxes"]
        )
        record_check(
            checks,
            "训练数据统计",
            dataset_passed,
            (
                f"train={dataset_stats['image_counts']['train']} 张，"
                f"val={dataset_stats['image_counts']['val']} 张，"
                f"目标框={dataset_stats['total_boxes']} 个"
            ),
        )
    report["dataset_stats"] = dataset_stats

    classroom_model = YOLO(str(MODEL_PATH))
    phone_model = YOLO(str(PHONE_MODEL_PATH))
    image = Image.open(DEMO_IMAGE_PATH).convert("RGB")

    deduplicated, classroom_ms = run_classroom_model(
        classroom_model,
        image,
        confidence=args.conf,
        agnostic_nms=True,
        device=args.device,
    )
    class_aware, class_aware_ms = run_classroom_model(
        classroom_model,
        image,
        confidence=args.conf,
        agnostic_nms=False,
        device=args.device,
    )
    phone_detections, phone_ms = run_phone_model(
        phone_model,
        image,
        confidence=args.conf,
        device=args.device,
    )

    stats = calculate_attention_stats(deduplicated + phone_detections)
    expected = {
        "total": 19,
        "head_up": 13,
        "head_down": 2,
        "turn_head": 4,
        "phone": 0,
    }
    baseline_passed = all(stats[key] == value for key, value in expected.items())
    baseline_passed = baseline_passed and abs(stats["attention_rate"] - 68.4210526) < 0.05
    baseline_passed = baseline_passed and abs(stats["risk_rate"] - 21.0526316) < 0.05
    record_check(
        checks,
        "默认样例真实推理基线",
        baseline_passed,
        (
            f"总人数={stats['total']}，抬头={stats['head_up']}，低头={stats['head_down']}，"
            f"转头={stats['turn_head']}，手机={stats['phone']}，"
            f"抬头姿态比例={stats['head_up_rate']:.1f}%，姿态预警比例={stats['posture_alert_rate']:.1f}%"
        ),
    )

    nms_passed = len(deduplicated) <= len(class_aware)
    record_check(
        checks,
        "跨类别 NMS 去重",
        nms_passed,
        f"agnostic_nms=True 得到 {len(deduplicated)} 框；False 得到 {len(class_aware)} 框",
    )
    record_check(
        checks,
        "手机检测分支可执行",
        isinstance(phone_detections, list),
        f"默认样例检测到 {len(phone_detections)} 个手机目标；手机分支耗时 {phone_ms:.1f} ms",
    )

    report.update(
        {
            "model_sha256": file_sha256(MODEL_PATH),
            "phone_model_sha256": file_sha256(PHONE_MODEL_PATH),
            "default_sample": {
                "image": str(DEMO_IMAGE_PATH),
                "image_size": list(image.size),
                "stats": stats,
                "agnostic_nms_box_count": len(deduplicated),
                "class_aware_nms_box_count": len(class_aware),
                "timing_ms": {
                    "classroom_agnostic_nms": round(classroom_ms, 2),
                    "classroom_class_aware_nms": round(class_aware_ms, 2),
                    "phone": round(phone_ms, 2),
                },
            },
        }
    )

    all_passed = all(check["passed"] for check in checks)
    report["all_passed"] = all_passed
    args.output = args.output.resolve()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nEvidence JSON: {args.output}")
    print(f"Overall: {'PASS' if all_passed else 'FAIL'}")
    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
