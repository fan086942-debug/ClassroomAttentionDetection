import argparse
import shutil
from pathlib import Path

import yaml


ROOT_DIR = Path(__file__).resolve().parents[1]
TARGET_CLASSES = {
    "raise_head": "head_up",
    "bow_head": "head_down",
    "Using_phone": "phone",
}
IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".webp")


def normalize_names(raw_names):
    if isinstance(raw_names, list):
        return {index: name for index, name in enumerate(raw_names)}
    return {int(index): name for index, name in raw_names.items()}


def find_image(images_dir: Path, stem: str):
    for extension in IMAGE_EXTENSIONS:
        candidate = images_dir / f"{stem}{extension}"
        if candidate.exists():
            return candidate
    return None


def remap_split(source_root: Path, output_root: Path, source_split: str, target_split: str, class_map):
    source_images = source_root / source_split / "images"
    source_labels = source_root / source_split / "labels"
    if not source_images.exists() or not source_labels.exists():
        return 0, 0

    target_images = output_root / "images" / target_split
    target_labels = output_root / "labels" / target_split
    target_images.mkdir(parents=True, exist_ok=True)
    target_labels.mkdir(parents=True, exist_ok=True)

    image_count = 0
    box_count = 0
    for label_path in source_labels.glob("*.txt"):
        remapped_lines = []
        for line in label_path.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if len(parts) < 5:
                continue
            source_class = int(parts[0])
            if source_class not in class_map:
                continue
            remapped_lines.append(" ".join([str(class_map[source_class]), *parts[1:]]))

        if not remapped_lines:
            continue

        image_path = find_image(source_images, label_path.stem)
        if image_path is None:
            continue

        shutil.copy2(image_path, target_images / image_path.name)
        (target_labels / label_path.name).write_text(
            "\n".join(remapped_lines) + "\n", encoding="utf-8"
        )
        image_count += 1
        box_count += len(remapped_lines)

    return image_count, box_count


def main():
    parser = argparse.ArgumentParser(description="Filter a Roboflow YOLO dataset to three classroom states.")
    parser.add_argument(
        "--source",
        type=Path,
        default=ROOT_DIR / "data" / "dataset",
        help="Roboflow dataset directory containing data.yaml.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT_DIR / "data" / "dataset_filtered",
    )
    args = parser.parse_args()

    source_root = args.source.resolve()
    output_root = args.output.resolve()
    yaml_path = source_root / "data.yaml"
    if not yaml_path.exists():
        raise FileNotFoundError(f"Roboflow data.yaml not found: {yaml_path}")

    config = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
    source_names = normalize_names(config["names"])
    name_to_id = {name: class_id for class_id, name in source_names.items()}
    missing = [name for name in TARGET_CLASSES if name not in name_to_id]
    if missing:
        raise ValueError(f"Required source classes are missing: {missing}. Found: {list(name_to_id)}")

    target_names = list(TARGET_CLASSES.values())
    class_map = {
        name_to_id[source_name]: target_names.index(target_name)
        for source_name, target_name in TARGET_CLASSES.items()
    }

    totals = []
    for source_split, target_split in (("train", "train"), ("valid", "val"), ("test", "test")):
        images, boxes = remap_split(source_root, output_root, source_split, target_split, class_map)
        if images:
            totals.append((target_split, images, boxes))

    classroom_yaml = {
        "path": str(output_root),
        "train": "images/train",
        "val": "images/val",
        "test": "images/test",
        "names": {index: name for index, name in enumerate(target_names)},
    }
    output_yaml = ROOT_DIR / "data" / "classroom.yaml"
    output_yaml.write_text(yaml.safe_dump(classroom_yaml, allow_unicode=True, sort_keys=False), encoding="utf-8")

    for split, images, boxes in totals:
        print(f"{split}: {images} images, {boxes} boxes")
    print(f"Dataset config written to: {output_yaml}")


if __name__ == "__main__":
    main()
