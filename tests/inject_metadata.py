"""
Metadata Injection Script for Real Image Testing.

Takes existing raw JPEG images and injects specific EXIF metadata (Timestamp and GPS)
to simulate a real user trip to Da Lat, Vietnam.

Usage:
    uv run python tests/inject_metadata.py

Input:  ./data/raw/
Output: ./data/injected/
"""

import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent.parent))

from tests.exif_utils import create_exif_bytes

SOURCE_DIR = Path("data/raw")
OUTPUT_DIR = Path("data/injected")

TRIP_DATA = {
    "stop1_001.jpg": {
        "time": "2025:12:20 06:15:00",
        "lat": 11.924843,
        "lng": 108.543486,
    },
    "stop1_002.jpg": {
        "time": "2025:12:20 06:45:30",
        "lat": 11.925100,
        "lng": 108.544000,
    },
    "stop2_001.jpg": {
        "time": "2025:12:20 11:30:00",
        "lat": 11.940409,
        "lng": 108.457896,
    },
    "stop3_001.jpg": {
        "time": "2025:12:20 19:15:00",
        "lat": 11.942485,
        "lng": 108.436329,
    },
    "stop3_002.jpg": {
        "time": "2025:12:20 19:30:20",
        "lat": 11.942500,
        "lng": 108.436400,
    },
    "stop3_003.jpg": {
        "time": "2025:12:20 19:45:20",
        "lat": 11.942500,
        "lng": 108.436400,
    },
}


def inject_metadata(source_path: Path, output_path: Path, metadata: dict) -> None:
    """Inject EXIF metadata into an image and save to output path."""
    img = Image.open(source_path)

    if img.mode != "RGB":
        img = img.convert("RGB")

    exif_bytes = create_exif_bytes(
        timestamp_str=metadata["time"],
        latitude=metadata["lat"],
        longitude=metadata["lng"],
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, format="JPEG", exif=exif_bytes, quality=95)


def main() -> None:
    print(f"Source: {SOURCE_DIR.absolute()}")
    print(f"Output: {OUTPUT_DIR.absolute()}\n")

    if not SOURCE_DIR.exists():
        print(f"ERROR: Source directory does not exist: {SOURCE_DIR}")
        print("Please create the directory and add your raw JPEG images.")
        return

    processed = 0
    skipped = 0

    for filename, metadata in TRIP_DATA.items():
        source_path = SOURCE_DIR / filename
        output_path = OUTPUT_DIR / filename

        if not source_path.exists():
            print(f"  SKIP: {filename} (not found in source)")
            skipped += 1
            continue

        inject_metadata(source_path, output_path, metadata)
        print(
            f"  OK: {filename} -> {metadata['time']}, ({metadata['lat']}, {metadata['lng']})"
        )
        processed += 1

    print(f"\nProcessed: {processed}, Skipped: {skipped}")

    if processed > 0:
        print("\nExpected clustering result:")
        print("  Group 1: 2 images (Morning - Da Lat)")
        print("  Group 2: 1 image  (Noon - Different location)")
        print("  Group 3: 3 images (Evening - Another location)")


if __name__ == "__main__":
    main()
