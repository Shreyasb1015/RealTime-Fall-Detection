import argparse
import os
import sys
import time
import re
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
from urllib.request import urlopen, Request

# This script scrapes the UR Fall Detection dataset page and downloads video files
# into data/videos/(fall|no_fall). Defaults to camera 0 files to keep size moderate.
# Source page: https://fenix.ur.edu.pl/mkepski/ds/uf.html

PAGE_URL = "https://fenix.ur.edu.pl/mkepski/ds/uf.html"
VIDEO_EXTS = (".avi", ".mp4", ".mpg", ".mkv")
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0 Safari/537.36"
)


class LinkCollector(HTMLParser):
    def __init__(self, base_url: str):
        super().__init__()
        self.base = base_url
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() != "a":
            return
        href = None
        for k, v in attrs:
            if k.lower() == "href":
                href = v
                break
        if not href:
            return
        full = urljoin(self.base, href)
        self.links.append(full)


def fetch_links(page_url: str):
    req = Request(page_url, headers={"User-Agent": UA})
    with urlopen(req, timeout=30) as resp:
        html = resp.read().decode("utf-8", errors="ignore")
    parser = LinkCollector(page_url)
    parser.feed(html)
    return parser.links


def classify_label(url: str) -> str | None:
    s = url.lower()
    if "fall" in s:
        return "fall"
    if "adl" in s or "daily" in s or "nofall" in s or "no_fall" in s:
        return "no_fall"
    return None


def filter_cam(urls, cam: str):
    cam = cam.lower()
    if cam == "both":
        return [u for u in urls]
    if cam in ("0", "1"):
        key = f"cam{cam}"
        return [u for u in urls if key in u.lower()]
    # default cam0 if unrecognized
    return [u for u in urls if "cam0" in u.lower()]


def is_video_url(u: str) -> bool:
    p = urlparse(u).path.lower()
    return any(p.endswith(ext) for ext in VIDEO_EXTS)


def download_file(url: str, out_path: str):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    req = Request(url, headers={"User-Agent": UA})
    with urlopen(req, timeout=120) as resp, open(out_path, "wb") as f:
        total = resp.length or 0
        chunk = 1024 * 256
        downloaded = 0
        last_print = time.time()
        while True:
            data = resp.read(chunk)
            if not data:
                break
            f.write(data)
            downloaded += len(data)
            now = time.time()
            if now - last_print > 1.5:
                if total:
                    pct = downloaded * 100.0 / total
                    print(f"  {os.path.basename(out_path)}: {pct:.1f}% ({downloaded/1e6:.1f}MB/{total/1e6:.1f}MB)")
                else:
                    print(f"  {os.path.basename(out_path)}: {downloaded/1e6:.1f}MB")
                last_print = now


def main():
    ap = argparse.ArgumentParser(description="Download URFD videos from fenix.ur.edu.pl")
    ap.add_argument("--out", default=os.path.join("data", "videos"), help="Output dataset root")
    ap.add_argument("--cam", default="0", choices=["0", "1", "both"], help="Which camera to download")
    ap.add_argument("--limit", type=int, default=None, help="Max number of videos to download")
    args = ap.parse_args()

    print(f"Fetching index: {PAGE_URL}")
    links = fetch_links(PAGE_URL)
    video_links = [u for u in links if is_video_url(u)]
    video_links = filter_cam(video_links, args.cam)

    # Classify
    items = []
    for u in video_links:
        label = classify_label(u)
        if label is None:
            continue
        items.append((u, label))

    # Optional limit
    if args.limit:
        items = items[: args.limit]

    print(f"Found {len(items)} videos after filtering (cam={args.cam}).")

    downloaded = 0
    skipped = 0
    for url, label in items:
        name = os.path.basename(urlparse(url).path)
        out_dir = os.path.join(args.out, label)
        out_path = os.path.join(out_dir, name)
        if os.path.exists(out_path):
            print(f"Skip (exists): {out_path}")
            skipped += 1
            continue
        try:
            print(f"Downloading -> {out_path}")
            download_file(url, out_path)
            downloaded += 1
        except Exception as e:
            print(f"Failed: {url} ({e})")

    print(f"Done. downloaded={downloaded}, skipped={skipped}, out={args.out}")


if __name__ == "__main__":
    main()
