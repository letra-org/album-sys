"""
Download test images and inject metadata.

Usage:
    uv run python data/download_and_inject.py
"""

import subprocess
import urllib.request
from pathlib import Path

RAW_DIR = Path(__file__).parent / "raw"
INJECT_SCRIPT = Path(__file__).parent.parent / "tests" / "inject_metadata.py"

IMAGES = {
    "stop1_001.jpg": "https://static.vinwonders.com/production/2025/06/Cau-Dat-Tea-Hill-cloud-hunting.jpg",
    "stop1_002.jpg": "https://vietnamtimes.thoidai.com.vn/stores/news_dataimages/dieuhuongvnt/082020/07/14/2013_1.png?rt=20200807142025",
    "stop2_001.jpg": "https://statics.vinwonders.com/dalat-train-station-02_1686059774.jpg",
    "stop3_001.jpg": "https://cms.junglebosstours.com/assets/e412d9ed-bee8-4614-9584-d245af05f0ce?width=883&height=663",
    "stop3_002.jpg": "https://static.vinwonders.com/production/Shaken-Strawberries.jpg",
    "stop3_003.jpg": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS4LBO6HEF5_gxGwz6e3mC3QY-hTmV1jEmvGw&s",
}


def download_images() -> int:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    downloaded = 0

    for filename, url in IMAGES.items():
        filepath = RAW_DIR / filename
        if filepath.exists():
            print(f"  SKIP: {filename} (exists)")
            continue

        try:
            print(f"  GET:  {filename}")
            urllib.request.urlretrieve(url, filepath)
            downloaded += 1
        except Exception as e:
            print(f"  FAIL: {filename} - {e}")

    return downloaded


def run_inject_script() -> None:
    print(f"\nRunning: {INJECT_SCRIPT.name}")
    subprocess.run(["uv", "run", "python", str(INJECT_SCRIPT)], check=True)


def main() -> None:
    print(f"Downloading to: {RAW_DIR.absolute()}\n")
    count = download_images()
    print(f"\nDownloaded: {count} images")

    run_inject_script()


if __name__ == "__main__":
    main()
