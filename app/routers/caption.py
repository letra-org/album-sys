from fastapi import APIRouter, File, UploadFile

from app.schemas import CaptionResponse
from app.services import ai_engine, image_processor

router = APIRouter()


@router.post("/caption", response_model=CaptionResponse)
async def generate_caption(file: UploadFile = File(...)) -> CaptionResponse:
    """Generate a viral social media caption for a single image."""
    raw_bytes = await file.read()
    standardized = image_processor.standardize_image(raw_bytes)
    resized = image_processor.resize_for_vision(standardized)
    return await ai_engine.generate_caption(resized, "image/jpeg")
