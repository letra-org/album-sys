from datetime import datetime

from pydantic import BaseModel


class ImageMetadata(BaseModel):
    filename: str
    timestamp: datetime | None = None
    latitude: float | None = None
    longitude: float | None = None


class CaptionResponse(BaseModel):
    caption: str
    alt_text: str
    hashtags: list[str]
    vibe_score: int


class MomentGroup(BaseModel):
    group_id: int
    image_count: int
    start_time: datetime | None = None
    end_time: datetime | None = None
    summary: str


class TimelineEntry(BaseModel):
    group_id: int
    time_of_day: str
    location_guess: str
    story_caption: str


class AlbumResponse(BaseModel):
    trip_title: str
    overall_summary: str
    timeline: list[TimelineEntry]
