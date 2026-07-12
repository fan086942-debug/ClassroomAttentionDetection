import json
from pathlib import Path

import cv2


ROOT_DIR = Path(__file__).resolve().parents[1]
FRAMES_DIR = ROOT_DIR / ".tmp" / "demo_frames"
META_PATH = ROOT_DIR / ".tmp" / "demo_frames.json"
OUTPUT_DIR = ROOT_DIR / "docs" / "video"
OUTPUT_PATH = OUTPUT_DIR / "课堂抬头率检测系统_功能演示.mp4"


def main():
    metadata = json.loads(META_PATH.read_text(encoding="utf-8"))
    frame_paths = sorted(FRAMES_DIR.glob("frame-*.jpg"))
    if not frame_paths:
        raise FileNotFoundError(f"No frames found in {FRAMES_DIR}")

    first_frame = cv2.imread(str(frame_paths[0]))
    if first_frame is None:
        raise ValueError(f"Cannot read {frame_paths[0]}")
    height, width = first_frame.shape[:2]
    expected_size = (int(metadata["width"]), int(metadata["height"]))
    if (width, height) != expected_size:
        raise ValueError(f"Unexpected frame size {(width, height)}; expected {expected_size}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    writer = cv2.VideoWriter(
        str(OUTPUT_PATH),
        cv2.VideoWriter_fourcc(*"mp4v"),
        float(metadata["fps"]),
        (width, height),
    )
    if not writer.isOpened():
        raise RuntimeError("OpenCV could not open the MP4 video writer")

    try:
        for frame_path in frame_paths:
            frame = cv2.imread(str(frame_path))
            if frame is None:
                raise ValueError(f"Cannot read {frame_path}")
            if frame.shape[1] != width or frame.shape[0] != height:
                frame = cv2.resize(frame, (width, height), interpolation=cv2.INTER_AREA)
            writer.write(frame)
    finally:
        writer.release()

    duration = len(frame_paths) / float(metadata["fps"])
    print(f"Video: {OUTPUT_PATH}")
    print(f"Frames: {len(frame_paths)}")
    print(f"Duration: {duration:.1f}s")


if __name__ == "__main__":
    main()
