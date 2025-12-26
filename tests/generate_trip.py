"""
Synthetic Trip Generator for Testing Album Clustering Logic.

Generates test images with injected EXIF metadata (datetime + GPS) to validate
the clustering algorithm without needing real photos.

Usage:
    uv run python tests/generate_trip.py

Output:
    ./data/synthetic/
        ├── stop1_001.jpg  (Morning @ Notre Dame Cathedral)
        ├── stop1_002.jpg
        ├── stop1_003.jpg
        ├── stop2_001.jpg  (Lunch @ Ben Thanh Market)
        ├── stop2_002.jpg
        ├── stop3_001.jpg  (Evening @ Nguyen Hue Walking Street)
        ├── stop3_002.jpg
        ├── stop3_003.jpg
        └── stop3_004.jpg
"""

import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import EXIF_DATETIME_FORMAT, ImageConfig
from tests.exif_utils import create_exif_bytes

OUTPUT_DIR = Path("data/synthetic")


@dataclass
class TripStop:
    name: str
    time: datetime
    latitude: float
    longitude: float
    image_count: int
    color: tuple[int, int, int]


SAIGON_TRIP: list[TripStop] = [
    TripStop(
        name="stop1",
        time=datetime(2024, 12, 26, 8, 0, 0),
        latitude=10.7797,
        longitude=106.6990,
        image_count=3,
        color=(255, 200, 150),
    ),
    TripStop(
        name="stop2",
        time=datetime(2024, 12, 26, 12, 0, 0),
        latitude=10.7725,
        longitude=106.6980,
        image_count=2,
        color=(150, 200, 255),
    ),
    TripStop(
        name="stop3",
        time=datetime(2024, 12, 26, 19, 0, 0),
        latitude=10.7740,
        longitude=106.7030,
        image_count=4,
        color=(50, 50, 100),
    ),
]


def generate_stop_images(stop: TripStop, output_dir: Path) -> list[Path]:
    """Generate synthetic images for a single trip stop."""
    output_dir.mkdir(parents=True, exist_ok=True)
    generated_files: list[Path] = []

    timestamp_str = stop.time.strftime(EXIF_DATETIME_FORMAT)

    for i in range(stop.image_count):
        img = Image.new("RGB", ImageConfig.SYNTHETIC_IMAGE_SIZE, stop.color)
        exif_bytes = create_exif_bytes(timestamp_str, stop.latitude, stop.longitude)

        filename = f"{stop.name}_{i + 1:03d}.jpg"
        filepath = output_dir / filename

        img.save(filepath, format="JPEG", exif=exif_bytes)
        generated_files.append(filepath)

    return generated_files


def main() -> None:
    print(f"Generating synthetic trip images to: {OUTPUT_DIR.absolute()}")

    all_files: list[Path] = []
    for stop in SAIGON_TRIP:
        files = generate_stop_images(stop, OUTPUT_DIR)
        all_files.extend(files)
        print(f"  {stop.name}: {len(files)} images @ {stop.time.strftime('%H:%M')}")

    print(f"\nTotal: {len(all_files)} images generated")
    print("\nExpected clustering result:")
    print("  Group 1: 3 images (Morning - Notre Dame Cathedral)")
    print("  Group 2: 2 images (Lunch - Ben Thanh Market)")
    print("  Group 3: 4 images (Evening - Nguyen Hue Walking Street)")


if __name__ == "__main__":
    main()
