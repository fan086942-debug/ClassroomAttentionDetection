import argparse
import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
os.environ.setdefault("YOLO_CONFIG_DIR", str(ROOT_DIR / ".ultralytics"))

from ultralytics import YOLO


def main():
    parser = argparse.ArgumentParser(description="Evaluate the trained classroom model.")
    parser.add_argument("--model", type=Path, default=ROOT_DIR / "weights" / "best.pt")
    parser.add_argument("--data", type=Path, default=ROOT_DIR / "data" / "classroom.yaml")
    parser.add_argument("--device", default="0")
    args = parser.parse_args()

    model = YOLO(str(args.model.resolve()))
    metrics = model.val(
        data=str(args.data.resolve()),
        device=args.device,
        workers=0,
        plots=True,
        project=str(ROOT_DIR / "runs"),
        name="evaluation",
        exist_ok=True,
    )
    print(f"mAP50: {metrics.box.map50:.4f}")
    print(f"mAP50-95: {metrics.box.map:.4f}")


if __name__ == "__main__":
    main()
