import io
import math
from datetime import datetime, timedelta

import exifread
import pillow_heif
from PIL import Image

from app.config import EARTH_RADIUS_KM, EXIF_DATETIME_FORMAT, ImageConfig
from app.schemas import ImageMetadata, MomentGroup

pillow_heif.register_heif_opener()


def standardize_image(file_bytes: bytes) -> bytes:
    """Convert any image format to JPEG for consistent processing."""
    stream = io.BytesIO(file_bytes)

    try:
        img = Image.open(stream)
    except Exception:
        raise ValueError("Unable to decode image")

    if img.mode in ("RGBA", "P", "LA"):
        img = img.convert("RGB")
    elif img.mode != "RGB":
        img = img.convert("RGB")

    output = io.BytesIO()
    img.save(output, format="JPEG", quality=ImageConfig.JPEG_QUALITY_STANDARD)
    return output.getvalue()


def extract_metadata(file_bytes: bytes, filename: str) -> ImageMetadata:
    stream = io.BytesIO(file_bytes)
    tags = exifread.process_file(stream, details=False)

    timestamp = _parse_datetime(tags.get("EXIF DateTimeOriginal"))
    lat, lon = _parse_gps(tags)

    return ImageMetadata(
        filename=filename,
        timestamp=timestamp,
        latitude=lat,
        longitude=lon,
    )


def _parse_datetime(tag) -> datetime | None:
    if not tag:
        return None
    try:
        return datetime.strptime(str(tag), EXIF_DATETIME_FORMAT)
    except ValueError:
        return None


def _parse_gps(tags: dict) -> tuple[float | None, float | None]:
    lat_tag = tags.get("GPS GPSLatitude")
    lat_ref = tags.get("GPS GPSLatitudeRef")
    lon_tag = tags.get("GPS GPSLongitude")
    lon_ref = tags.get("GPS GPSLongitudeRef")

    if lat_tag is None or lat_ref is None or lon_tag is None or lon_ref is None:
        return None, None

    if not hasattr(lat_tag, "values") or not hasattr(lon_tag, "values"):
        return None, None

    lat = _convert_to_degrees(lat_tag.values)
    lon = _convert_to_degrees(lon_tag.values)

    if str(lat_ref) == "S":
        lat = -lat
    if str(lon_ref) == "W":
        lon = -lon

    return lat, lon


def _convert_to_degrees(values: list) -> float:
    d, m, s = [float(v.num) / float(v.den) for v in values]
    return d + (m / 60.0) + (s / 3600.0)


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two GPS coordinates in kilometers."""
    lat1_rad, lon1_rad = math.radians(lat1), math.radians(lon1)
    lat2_rad, lon2_rad = math.radians(lat2), math.radians(lon2)

    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.asin(math.sqrt(a))

    return EARTH_RADIUS_KM * c


def cluster_images(
    images: list[tuple[bytes, ImageMetadata]],
) -> list[list[tuple[bytes, ImageMetadata]]]:
    """Group images by time and location gaps."""
    if not images:
        return []

    sorted_images = sorted(
        images,
        key=lambda x: x[1].timestamp or datetime.min,
    )

    clusters: list[list[tuple[bytes, ImageMetadata]]] = [[sorted_images[0]]]
    time_threshold = timedelta(hours=ImageConfig.TIME_GAP_HOURS)

    for img_data, metadata in sorted_images[1:]:
        prev_metadata = clusters[-1][-1][1]

        should_split = _should_start_new_cluster(
            prev_metadata, metadata, time_threshold
        )

        if should_split:
            clusters.append([(img_data, metadata)])
        else:
            clusters[-1].append((img_data, metadata))

    return clusters


def _should_start_new_cluster(
    prev: ImageMetadata,
    curr: ImageMetadata,
    time_threshold: timedelta,
) -> bool:
    if prev.timestamp and curr.timestamp:
        if curr.timestamp - prev.timestamp > time_threshold:
            return True

    prev_lat, prev_lon = prev.latitude, prev.longitude
    curr_lat, curr_lon = curr.latitude, curr.longitude

    if (
        prev_lat is not None
        and prev_lon is not None
        and curr_lat is not None
        and curr_lon is not None
    ):
        distance = haversine_distance(prev_lat, prev_lon, curr_lat, curr_lon)
        if distance > ImageConfig.DISTANCE_GAP_KM:
            return True

    return False


def sample_group(
    group: list[tuple[bytes, ImageMetadata]],
) -> list[tuple[bytes, ImageMetadata]]:
    """Select first, middle, and last images for large groups."""
    if len(group) < ImageConfig.LARGE_GROUP_THRESHOLD:
        return group

    mid_idx = len(group) // 2
    return [group[0], group[mid_idx], group[-1]]


def resize_for_vision(image_bytes: bytes) -> bytes:
    """Resize image to max width for Vision API optimization."""
    img = Image.open(io.BytesIO(image_bytes))

    if img.width <= ImageConfig.MAX_WIDTH_PX:
        return image_bytes

    ratio = ImageConfig.MAX_WIDTH_PX / img.width
    new_height = int(img.height * ratio)
    img = img.resize((ImageConfig.MAX_WIDTH_PX, new_height), Image.Resampling.LANCZOS)

    output = io.BytesIO()
    img_format = img.format or "JPEG"
    img.save(output, format=img_format, quality=ImageConfig.JPEG_QUALITY_VISION)
    return output.getvalue()


def build_moment_groups(
    clusters: list[list[tuple[bytes, ImageMetadata]]],
) -> list[MomentGroup]:
    """Build metadata summaries for AI context."""
    groups = []
    for idx, cluster in enumerate(clusters):
        timestamps = [m.timestamp for _, m in cluster if m.timestamp]
        start = min(timestamps) if timestamps else None
        end = max(timestamps) if timestamps else None

        time_str = start.strftime("%I:%M %p") if start else "Unknown time"
        summary = f"Group {idx + 1}: {len(cluster)} photos, {time_str}"

        groups.append(
            MomentGroup(
                group_id=idx + 1,
                image_count=len(cluster),
                start_time=start,
                end_time=end,
                summary=summary,
            )
        )
    return groups
