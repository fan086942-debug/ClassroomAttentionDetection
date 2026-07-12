import json
import os
from pathlib import Path

from PIL import Image


ROOT_DIR = Path(__file__).resolve().parents[1]
os.environ.setdefault("YOLO_CONFIG_DIR", str(ROOT_DIR / ".ultralytics"))

from ultralytics import YOLO

from analysis import calculate_attention_stats
from app import draw_detections, run_phone_detection, run_yolo_detection


def main():
    behavior_model = YOLO(str(ROOT_DIR / "weights" / "best.pt"))
    phone_model = YOLO(str(ROOT_DIR / "weights" / "yolo11n.pt"))
    validation_dir = ROOT_DIR / "data" / "dataset" / "images" / "val"

    candidates = []
    for image_path in sorted(validation_dir.glob("*.jpg")):
        image = Image.open(image_path).convert("RGB")
        detections = run_yolo_detection(behavior_model, image)
        confidence_sum = sum(item["confidence"] for item in detections)
        detected_classes = {item["class_name"] for item in detections}
        missing_classes = len(
            {"head_up", "head_down", "turn_head"} - detected_classes
        )
        candidates.append(
            (
                missing_classes,
                abs(len(detections) - 20),
                -confidence_sum,
                image_path,
                detections,
            )
        )

    if not candidates:
        raise FileNotFoundError(f"No validation images found in {validation_dir}")

    _, _, _, image_path, detections = min(candidates)
    image = Image.open(image_path).convert("RGB")
    detections.extend(run_phone_detection(phone_model, image))
    stats = calculate_attention_stats(detections)
    rendered = draw_detections(image, detections)

    output_dir = ROOT_DIR / "docs" / "assets"
    output_dir.mkdir(parents=True, exist_ok=True)
    image.save(output_dir / "demo_original.jpg", quality=92)
    Image.fromarray(rendered).save(output_dir / "demo_detection.jpg", quality=92)
    (output_dir / "demo_stats.json").write_text(
        json.dumps(
            {
                "source_image": image_path.name,
                "detections": detections,
                "stats": stats,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Selected: {image_path.name}")
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    print(f"Saved to: {output_dir / 'demo_detection.jpg'}")


if __name__ == "__main__":
    main()
