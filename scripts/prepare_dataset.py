import argparse
import os
import shutil
from pathlib import Path

VIDEO_EXTS = {".mp4", ".avi", ".mov", ".mkv"}

LABEL_KEYWORDS = {
    "fall": ["fall", "falls"],
    "no_fall": ["adl", "no_fall", "nofall", "notfall", "not-fall", "nonfall", "non-fall", "normal"],
}


def infer_label_from_path(p: Path) -> str | None:
    s = str(p).lower()
    # Positive no_fall terms first to avoid matching 'notfall' as 'fall'
    for kw in LABEL_KEYWORDS["no_fall"]:
        if kw in s:
            return "no_fall"
    for kw in LABEL_KEYWORDS["fall"]:
        if kw in s:
            return "fall"
    return None


def collect_videos(src: Path):
    for root, _, files in os.walk(src):
        for fn in files:
            ext = Path(fn).suffix.lower()
            if ext in VIDEO_EXTS:
                yield Path(root) / fn


def safe_copy(src: Path, dst_dir: Path):
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / src.name
    if not dst.exists():
        shutil.copy2(src, dst)
        return dst
    stem = dst.stem
    suffix = dst.suffix
    i = 1
    while True:
        candidate = dst_dir / f"{stem}_{i}{suffix}"
        if not candidate.exists():
            shutil.copy2(src, candidate)
            return candidate
        i += 1


def prepare(src: str, dst: str) -> tuple[int, int, int]:
    src_p = Path(src)
    dst_p = Path(dst)
    fall_dir = dst_p / "fall"
    nofall_dir = dst_p / "no_fall"

    n_fall = 0
    n_nofall = 0
    n_skipped = 0

    for v in collect_videos(src_p):
        label = infer_label_from_path(v)
        if label == "fall":
            safe_copy(v, fall_dir)
            n_fall += 1
        elif label == "no_fall":
            safe_copy(v, nofall_dir)
            n_nofall += 1
        else:
            n_skipped += 1
    return n_fall, n_nofall, n_skipped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="Source folder with extracted dataset")
    ap.add_argument("--dst", required=True, help="Destination dataset root (will create fall/ and no_fall/")
    args = ap.parse_args()

    n_fall, n_nofall, n_skipped = prepare(args.src, args.dst)
    print(f"Prepared dataset. fall={n_fall}, no_fall={n_nofall}, skipped={n_skipped}")


if __name__ == "__main__":
    main()
