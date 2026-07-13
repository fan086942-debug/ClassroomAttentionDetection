"""Audit YOLO labels and near-duplicate leakage across train/val splits."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image


ROOT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_DATASET = ROOT_DIR / "data" / "dataset"


def difference_hash(path: Path, size: int = 16) -> np.ndarray:
    with Image.open(path) as image:
        pixels = np.asarray(
            image.convert("L").resize((size + 1, size), Image.Resampling.LANCZOS)
        )
    return np.packbits((pixels[:, 1:] > pixels[:, :-1]).reshape(-1))


def hamming_distance(left: np.ndarray, right: np.ndarray) -> int:
    return int(np.unpackbits(np.bitwise_xor(left, right)).sum())


def inspect_labels(label_dir: Path) -> dict:
    class_counts = Counter()
    invalid_rows = []
    for label_path in sorted(label_dir.glob("*.txt")):
        for line_number, line in enumerate(label_path.read_text(encoding="utf-8").splitlines(), 1):
            fields = line.split()
            try:
                class_id = int(fields[0])
                values = [float(value) for value in fields[1:5]]
                valid = (
                    len(fields) == 5
                    and class_id in (0, 1, 2)
                    and all(0 <= value <= 1 for value in values)
                    and values[2] > 0
                    and values[3] > 0
                )
            except (ValueError, IndexError):
                valid = False
            if valid:
                class_counts[class_id] += 1
            else:
                invalid_rows.append(f"{label_path.name}:{line_number}")
    return {
        "files": len(list(label_dir.glob("*.txt"))),
        "class_counts": {str(key): class_counts[key] for key in range(3)},
        "invalid_rows": invalid_rows,
    }


def audit(dataset: Path, threshold: int, top_n: int) -> dict:
    train_dir = dataset / "images" / "train"
    val_dir = dataset / "images" / "val"
    if not train_dir.exists() or not val_dir.exists():
        raise FileNotFoundError(f"Dataset split not found under: {dataset}")

    train_hashes = [(path.name, difference_hash(path)) for path in sorted(train_dir.glob("*")) if path.is_file()]
    val_hashes = [(path.name, difference_hash(path)) for path in sorted(val_dir.glob("*")) if path.is_file()]
    pairs = sorted(
        (hamming_distance(train_hash, val_hash), train_name, val_name)
        for train_name, train_hash in train_hashes
        for val_name, val_hash in val_hashes
    )
    suspicious = [
        {"distance": distance, "train": train_name, "val": val_name}
        for distance, train_name, val_name in pairs
        if distance <= threshold
    ]
    return {
        "dataset": str(dataset.resolve()),
        "hash": {"algorithm": "dHash", "bits": 256, "warning_threshold": threshold},
        "images": {"train": len(train_hashes), "val": len(val_hashes)},
        "labels": {
            "train": inspect_labels(dataset / "labels" / "train"),
            "val": inspect_labels(dataset / "labels" / "val"),
        },
        "near_duplicate_pair_count": len(suspicious),
        "nearest_pairs": [
            {"distance": distance, "train": train_name, "val": val_name}
            for distance, train_name, val_name in pairs[:top_n]
        ],
        "recommendation": (
            "Near-duplicate cross-split scenes detected. Group images by classroom/camera/sequence "
            "before retraining and keep an independent scene-level test set."
            if suspicious
            else "No pairs were found at the selected threshold; still prefer scene-level grouping."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--threshold", type=int, default=5)
    parser.add_argument("--top", type=int, default=20)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = audit(args.dataset, args.threshold, args.top)
    payload = json.dumps(report, ensure_ascii=False, indent=2)
    print(payload)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding="utf-8")
        print(f"Audit report written to: {args.output.resolve()}")
    return 1 if report["near_duplicate_pair_count"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
