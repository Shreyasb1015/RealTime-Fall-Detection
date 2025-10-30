import argparse
import os
import zipfile
import urllib.request
from pathlib import Path

# Note: Official dataset mirrors can change. This script tries a primary URL and then falls back.
# If all fail, manually download and place videos under data/videos/(fall|no_fall)/.

PRIMARY_URFD = "https://vislab.isr.ist.utl.pt/wp-content/uploads/2015/06/URFD_annotated.zip"
FALLBACKS_URFD = [
    # Add additional mirrors here as needed in the future
]


def download_first_available(urls, out_path: str):
    last_err = None
    for url in urls:
        try:
            print(f"Downloading {url} -> {out_path}")
            urllib.request.urlretrieve(url, out_path)
            return out_path
        except Exception as e:
            last_err = e
            print(f"Download failed: {e}")
    raise RuntimeError(last_err or "No URL succeeded")


def extract(zip_path: str, out_dir: str):
    print(f"Extracting {zip_path} -> {out_dir}")
    with zipfile.ZipFile(zip_path, 'r') as zf:
        zf.extractall(out_dir)


def prepare_after_extract(out_dir: str):
    # Try to find the extracted folder and organize into fall/no_fall using heuristics
    from scripts.prepare_dataset import prepare
    # Heuristic: the archive may create a nested directory; prepare() will scan recursively
    n_fall, n_nofall, n_skipped = prepare(out_dir, out_dir)
    print(f"Prepared dataset. fall={n_fall}, no_fall={n_nofall}, skipped={n_skipped}")
    # If nothing found, instruct the user
    if (n_fall + n_nofall) == 0:
        print("No videos were organized. Please manually place videos under data/videos/(fall|no_fall)/.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", choices=["urfd"], default="urfd")
    ap.add_argument("--out", default=os.path.join("data", "videos"))
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)

    urls = [PRIMARY_URFD] + FALLBACKS_URFD
    tmp_zip = os.path.join(args.out, "dataset.zip")
    try:
        download_first_available(urls, tmp_zip)
        extract(tmp_zip, args.out)
        prepare_after_extract(args.out)
        print("URFD download + prepare finished.")
    except Exception as e:
        print(f"Auto-download failed: {e}")
        print("Please manually download the UR Fall Detection dataset and place videos under data/videos/(fall|no_fall)/.")


if __name__ == "__main__":
    main()
