import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.config import ALBUM_SYSTEM_PROMPT, CAPTION_SYSTEM_PROMPT, GeminiConfig
from app.schemas import AlbumResponse, CaptionResponse, MomentGroup

load_dotenv()


def _get_client() -> genai.Client:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is not set")
    return genai.Client(api_key=api_key)


def _image_to_part(image_bytes: bytes, mime_type: str = "image/jpeg") -> types.Part:
    return types.Part.from_bytes(data=image_bytes, mime_type=mime_type)


def _parse_json_response(text: str | None) -> dict:
    if not text:
        raise ValueError("Empty response from Gemini API")
    cleaned = text.strip()
    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]
    if cleaned.startswith("```"):
        cleaned = cleaned[3:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]
    return json.loads(cleaned.strip())


async def generate_caption(
    image_bytes: bytes, mime_type: str = "image/jpeg"
) -> CaptionResponse:
    client = _get_client()

    response = await client.aio.models.generate_content(
        model=GeminiConfig.MODEL,
        contents=[_image_to_part(image_bytes, mime_type)],
        config=types.GenerateContentConfig(
            system_instruction=CAPTION_SYSTEM_PROMPT,
            temperature=GeminiConfig.TEMPERATURE,
        ),
    )

    data = _parse_json_response(response.text)
    return CaptionResponse(
        caption=data["caption"],
        alt_text=data["alt_text"],
        hashtags=data["hashtags"],
        vibe_score=data["vibe_score"],
    )


async def generate_album_story(
    sampled_images: list[tuple[bytes, str]],
    moment_groups: list[MomentGroup],
) -> AlbumResponse:
    client = _get_client()

    context_text = "Photo album context:\n" + "\n".join(
        g.summary for g in moment_groups
    )

    contents: list[str | types.Part] = [context_text]
    for img_bytes, mime_type in sampled_images:
        contents.append(_image_to_part(img_bytes, mime_type))

    response = await client.aio.models.generate_content(
        model=GeminiConfig.MODEL,
        contents=contents,  # type: ignore[arg-type]
        config=types.GenerateContentConfig(
            system_instruction=ALBUM_SYSTEM_PROMPT,
            temperature=GeminiConfig.TEMPERATURE,
        ),
    )

    data = _parse_json_response(response.text)
    return AlbumResponse(
        trip_title=data["trip_title"],
        overall_summary=data["overall_summary"],
        timeline=data["timeline"],
    )
