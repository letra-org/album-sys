"""
Synthetic Trip Generator for Testing Album Clustering Logic.

Generates test images with injected EXIF metadata (datetime + GPS) to validate
the clustering algorithm without needing real photos.

Usage:
    uv run python tests/generate_trip.py

Output:
    ./data/test/trip0/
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

from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction
from pathlib import Path

import piexif
from PIL import Image

OUTPUT_DIR = Path("data/test/trip0")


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


def decimal_to_dms(
    decimal_degrees: float,
) -> tuple[tuple[int, int], tuple[int, int], tuple[int, int]]:
    """Convert decimal degrees to EXIF-compatible (degrees, minutes, seconds) rational format."""
    is_negative = decimal_degrees < 0
    decimal_degrees = abs(decimal_degrees)

    degrees = int(decimal_degrees)
    minutes_float = (decimal_degrees - degrees) * 60
    minutes = int(minutes_float)
    seconds_float = (minutes_float - minutes) * 60

    seconds_fraction = Fraction(seconds_float).limit_denominator(10000)

    return (
        (degrees, 1),
        (minutes, 1),
        (seconds_fraction.numerator, seconds_fraction.denominator),
    )


def create_gps_ifd(latitude: float, longitude: float) -> dict:
    """Create GPS IFD dictionary for EXIF injection."""
    lat_dms = decimal_to_dms(latitude)
    lon_dms = decimal_to_dms(longitude)

    return {
        piexif.GPSIFD.GPSLatitudeRef: "N" if latitude >= 0 else "S",
        piexif.GPSIFD.GPSLatitude: lat_dms,
        piexif.GPSIFD.GPSLongitudeRef: "E" if longitude >= 0 else "W",
        piexif.GPSIFD.GPSLongitude: lon_dms,
    }


def create_exif_bytes(timestamp: datetime, latitude: float, longitude: float) -> bytes:
    """Create complete EXIF data with datetime and GPS info."""
    exif_dict: dict = {
        "0th": {},
        "Exif": {
            piexif.ExifIFD.DateTimeOriginal: timestamp.strftime("%Y:%m:%d %H:%M:%S"),
        },
        "GPS": create_gps_ifd(latitude, longitude),
        "1st": {},
        "thumbnail": None,
    }
    return piexif.dump(exif_dict)


def generate_stop_images(stop: TripStop, output_dir: Path) -> list[Path]:
    """Generate synthetic images for a single trip stop."""
    output_dir.mkdir(parents=True, exist_ok=True)
    generated_files: list[Path] = []

    for i in range(stop.image_count):
        img = Image.new("RGB", (640, 480), stop.color)
        exif_bytes = create_exif_bytes(stop.time, stop.latitude, stop.longitude)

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
