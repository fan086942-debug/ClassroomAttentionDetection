import argparse
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from io import BytesIO
from pathlib import Path
from urllib.parse import quote

import requests
from PIL import Image


ROOT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_REPO_ROOT = (
    ROOT_DIR
    / "data"
    / "raw"
    / "SCBehaviorRepo"
    / "SCBehavior-master"
)
MEDIA_ROOT = "https://media.githubusercontent.com/media/CCNUZFW/SCBehavior/master"


def is_lfs_pointer(path: Path):
    if path.stat().st_size > 1024:
        return False
    try:
        return path.read_text(encoding="utf-8").startswith(
            "version https://git-lfs.github.com/spec/v1"
        )
    except UnicodeDecodeError:
        return False


def validate_payload(path: Path, data: bytes):
    if path.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}:
        with Image.open(BytesIO(data)) as image:
            image.verify()
    elif path.suffix.lower() in {".txt", ".yaml", ".yml"}:
        data.decode("utf-8")


def download_image(repo_root: Path, image_path: Path):
    relative = image_path.relative_to(repo_root).as_posix()
    url = f"{MEDIA_ROOT}/{quote(relative, safe='/')}"
    temp_path = image_path.with_suffix(image_path.suffix + ".download")

    last_error = None
    for _ in range(5):
        try:
            response = requests.get(url, timeout=(20, 120))
            response.raise_for_status()
            validate_payload(image_path, response.content)
            temp_path.write_bytes(response.content)
            os.replace(temp_path, image_path)
            return relative, len(response.content), None
        except Exception as error:
            last_error = error

    if temp_path.exists():
        temp_path.unlink()
    return relative, 0, str(last_error)


def main():
    parser = argparse.ArgumentParser(description="Restore SCBehavior YOLO files stored with Git LFS.")
    parser.add_argument("--repo-root", type=Path, default=DEFAULT_REPO_ROOT)
    parser.add_argument("--subdir", default="SCBehavior_YOLO")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    source_root = repo_root / args.subdir
    files = [
        path
        for path in source_root.rglob("*")
        if path.is_file() and is_lfs_pointer(path)
    ]
    if not files:
        print("No Git LFS pointers remain in the selected directory.")
        return

    print(f"Restoring {len(files)} files with {args.workers} workers...")
    completed = 0
    failures = []
    total_bytes = 0
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = [executor.submit(download_image, repo_root, path) for path in files]
        for future in as_completed(futures):
            relative, size, error = future.result()
            completed += 1
            total_bytes += size
            if error:
                failures.append((relative, error))
            if completed % 20 == 0 or completed == len(files):
                print(
                    f"Progress: {completed}/{len(files)}, "
                    f"downloaded {total_bytes / 1024**2:.1f} MB, "
                    f"failures {len(failures)}"
                )

    if failures:
        print("Failed files:")
        for relative, error in failures[:20]:
            print(f"- {relative}: {error}")
        raise SystemExit(1)

    print("All selected SCBehavior files were restored and validated.")


if __name__ == "__main__":
    main()
