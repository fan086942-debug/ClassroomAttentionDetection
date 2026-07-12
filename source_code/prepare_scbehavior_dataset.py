import os
import shutil
from collections import Counter
from pathlib import Path

import yaml


ROOT_DIR = Path(__file__).resolve().parents[1]
SOURCE_ROOT = (
    ROOT_DIR
    / "data"
    / "raw"
    / "SCBehaviorRepo"
    / "SCBehavior-master"
    / "SCBehavior_YOLO"
)
OUTPUT_ROOT = ROOT_DIR / "data" / "dataset"

# SCBehavior: write=0, read=1, lookup=2, turn_head=3.
CLASS_MAP = {
    0: 1,  # write -> head_down
    1: 1,  # read -> head_down
    2: 0,  # lookup -> head_up
    3: 2,  # turn_head -> turn_head
}
TARGET_NAMES = {0: "head_up", 1: "head_down", 2: "turn_head"}


def link_or_copy(source: Path, target: Path):
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        return
    try:
        os.link(source, target)
    except OSError:
        shutil.copy2(source, target)


def prepare_split(split: str):
    source_images = SOURCE_ROOT / "images" / split
    source_labels = SOURCE_ROOT / "labels" / split
    target_images = OUTPUT_ROOT / "images" / split
    target_labels = OUTPUT_ROOT / "labels" / split
    target_images.mkdir(parents=True, exist_ok=True)
    target_labels.mkdir(parents=True, exist_ok=True)

    image_count = 0
    class_counts = Counter()
    for label_path in sorted(source_labels.glob("*.txt")):
        if not label_path.stem.isdigit():
            continue

        remapped = []
        for line in label_path.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if len(parts) < 5:
                continue
            source_class = int(parts[0])
            if source_class not in CLASS_MAP:
                continue
            target_class = CLASS_MAP[source_class]
            remapped.append(" ".join([str(target_class), *parts[1:]]))
            class_counts[target_class] += 1

        if not remapped:
            continue

        image_path = source_images / f"{label_path.stem}.jpg"
        if not image_path.exists():
            raise FileNotFoundError(f"Image missing for {label_path}")

        link_or_copy(image_path, target_images / image_path.name)
        (target_labels / label_path.name).write_text(
            "\n".join(remapped) + "\n", encoding="utf-8"
        )
        image_count += 1

    return image_count, class_counts


def main():
    if not SOURCE_ROOT.exists():
        raise FileNotFoundError(f"SCBehavior YOLO directory not found: {SOURCE_ROOT}")

    totals = Counter()
    for split in ("train", "val"):
        images, counts = prepare_split(split)
        totals.update(counts)
        print(f"{split}: {images} images, {sum(counts.values())} boxes")

    config = {
        "path": str(OUTPUT_ROOT.resolve()),
        "train": "images/train",
        "val": "images/val",
        "names": TARGET_NAMES,
    }
    yaml_path = ROOT_DIR / "data" / "classroom.yaml"
    yaml_path.write_text(
        yaml.safe_dump(config, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )

    for class_id, class_name in TARGET_NAMES.items():
        print(f"{class_name}: {totals[class_id]} boxes")
    print(f"Dataset config written to: {yaml_path}")


if __name__ == "__main__":
    main()
