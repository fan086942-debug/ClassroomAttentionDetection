import argparse
import os
import shutil
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
os.environ.setdefault("YOLO_CONFIG_DIR", str(ROOT_DIR / ".ultralytics"))

from ultralytics import YOLO


def parse_args():
    parser = argparse.ArgumentParser(description="Train a classroom behavior YOLO model.")
    parser.add_argument(
        "--data",
        type=Path,
        default=ROOT_DIR / "data" / "classroom.yaml",
        help="Path to the Ultralytics dataset YAML file.",
    )
    parser.add_argument("--model", default="yolo11n.pt", help="Base model or checkpoint.")
    parser.add_argument("--epochs", type=int, default=80)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument("--device", default="0", help="CUDA device such as 0, or cpu.")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--name", default="classroom_yolo11n")
    return parser.parse_args()


def main():
    args = parse_args()
    data_path = args.data.resolve()
    if not data_path.exists():
        raise FileNotFoundError(f"Dataset config not found: {data_path}")

    model = YOLO(args.model)
    model.train(
        data=str(data_path),
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        workers=args.workers,
        project=str(ROOT_DIR / "runs"),
        name=args.name,
        pretrained=True,
        patience=20,
        cache=False,
        plots=True,
        amp=False,
    )

    best_path = Path(model.trainer.save_dir) / "weights" / "best.pt"
    if best_path.exists():
        target = ROOT_DIR / "weights" / "best.pt"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(best_path, target)
        print(f"Best model copied to: {target}")


if __name__ == "__main__":
    main()
