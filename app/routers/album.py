from fastapi import APIRouter, File, UploadFile

from app.schemas import AlbumResponse
from app.services import ai_engine, image_processor

router = APIRouter()


@router.post("/album", response_model=AlbumResponse)
async def generate_album_story(files: list[UploadFile] = File(...)) -> AlbumResponse:
    """Generate a storytelling travel diary from a photo album."""
    images_with_metadata: list[tuple[bytes, image_processor.ImageMetadata]] = []

    for file in files:
        raw_bytes = await file.read()
        metadata = image_processor.extract_metadata(
            raw_bytes, file.filename or "unknown"
        )
        standardized = image_processor.standardize_image(raw_bytes)
        images_with_metadata.append((standardized, metadata))

    clusters = image_processor.cluster_images(images_with_metadata)
    moment_groups = image_processor.build_moment_groups(clusters)

    sampled_images: list[tuple[bytes, str]] = []
    for cluster in clusters:
        sampled = image_processor.sample_group(cluster)
        for img_bytes, _ in sampled:
            resized = image_processor.resize_for_vision(img_bytes)
            sampled_images.append((resized, "image/jpeg"))

    return await ai_engine.generate_album_story(sampled_images, moment_groups)
