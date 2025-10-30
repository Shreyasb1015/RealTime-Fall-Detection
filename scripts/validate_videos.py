import os
import shutil
import cv2
from pathlib import Path

VIDEO_EXTS = {".mp4", ".avi", ".mov", ".mkv"}


def is_video_ok(p: Path) -> bool:
    cap = cv2.VideoCapture(str(p))
    if not cap.isOpened():
        return False
    ok1, _ = cap.read()
    ok2, _ = cap.read()
    cap.release()
    return bool(ok1 and ok2)


def main():
    root = Path("data/videos")
    corrupt_dir = root / "_corrupt"
    corrupt_dir.mkdir(parents=True, exist_ok=True)
    moved = 0
    total = 0

    for sub in [root / "fall", root / "no_fall", root]:
        if not sub.exists():
            continue
        for p in sub.rglob("*"):
            if p.suffix.lower() in VIDEO_EXTS and p.is_file():
                total += 1
                if not is_video_ok(p):
                    dest = corrupt_dir / p.name
                    i = 1
                    while dest.exists():
                        dest = corrupt_dir / f"{p.stem}_{i}{p.suffix}"
                        i += 1
                    print(f"Move corrupt: {p} -> {dest}")
                    shutil.move(str(p), str(dest))
                    moved += 1
    print(f"Checked {total} videos, moved corrupt: {moved}")


if __name__ == "__main__":
    main()
