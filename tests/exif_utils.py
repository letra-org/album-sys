"""
Shared EXIF utilities for test scripts.

Provides GPS coordinate conversion and EXIF dictionary creation functions
used by both generate_trip.py and inject_metadata.py.
"""

from fractions import Fraction

import piexif


def convert_decimal_to_exif_dms(
    decimal_degrees: float,
) -> tuple[tuple[int, int], tuple[int, int], tuple[int, int]]:
    """
    Convert decimal degrees to EXIF-compatible rational DMS format.

    Args:
        decimal_degrees: Decimal degrees (e.g., 11.924843)

    Returns:
        Tuple of ((degrees, 1), (minutes, 1), (seconds_rational))
    """
    value = abs(decimal_degrees)

    degrees = int(value)
    minutes_float = (value - degrees) * 60
    minutes = int(minutes_float)
    seconds_float = (minutes_float - minutes) * 60

    seconds_fraction = Fraction(seconds_float).limit_denominator(10000)

    return (
        (degrees, 1),
        (minutes, 1),
        (seconds_fraction.numerator, seconds_fraction.denominator),
    )


def create_gps_exif_ifd(latitude: float, longitude: float) -> dict:
    """Create GPS IFD dictionary for EXIF injection."""
    lat_dms = convert_decimal_to_exif_dms(latitude)
    lon_dms = convert_decimal_to_exif_dms(longitude)

    return {
        piexif.GPSIFD.GPSLatitudeRef: ("N" if latitude >= 0 else "S").encode("ascii"),
        piexif.GPSIFD.GPSLatitude: lat_dms,
        piexif.GPSIFD.GPSLongitudeRef: ("E" if longitude >= 0 else "W").encode("ascii"),
        piexif.GPSIFD.GPSLongitude: lon_dms,
    }


def create_exif_bytes(
    timestamp_str: str,
    latitude: float,
    longitude: float,
) -> bytes:
    """
    Create complete EXIF data bytes with datetime and GPS info.

    Args:
        timestamp_str: Timestamp in EXIF format "YYYY:MM:DD HH:MM:SS"
        latitude: Decimal latitude
        longitude: Decimal longitude

    Returns:
        EXIF bytes ready for image injection
    """
    exif_dict = {
        "0th": {
            piexif.ImageIFD.DateTime: timestamp_str.encode("ascii"),
        },
        "Exif": {
            piexif.ExifIFD.DateTimeOriginal: timestamp_str.encode("ascii"),
            piexif.ExifIFD.DateTimeDigitized: timestamp_str.encode("ascii"),
        },
        "GPS": create_gps_exif_ifd(latitude, longitude),
        "1st": {},
        "thumbnail": None,
    }
    return piexif.dump(exif_dict)
