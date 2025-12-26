from dataclasses import dataclass


@dataclass(frozen=True)
class _ImageConfig:
    MAX_WIDTH_PX: int = 1024
    TIME_GAP_HOURS: int = 2
    DISTANCE_GAP_KM: int = 1
    LARGE_GROUP_THRESHOLD: int = 5
    JPEG_QUALITY_STANDARD: int = 90
    JPEG_QUALITY_VISION: int = 85
    SYNTHETIC_IMAGE_SIZE: tuple[int, int] = (640, 480)


@dataclass(frozen=True)
class _GeminiConfig:
    MODEL: str = "gemini-2.5-flash-lite"
    TEMPERATURE: float = 0.8


ImageConfig = _ImageConfig()
GeminiConfig = _GeminiConfig()

EXIF_DATETIME_FORMAT = "%Y:%m:%d %H:%M:%S"
EARTH_RADIUS_KM = 6371.0


CAPTION_SYSTEM_PROMPT = """
Bạn là một admin page Gen Z người Việt, cực kỳ 'mặn' và bắt trend. Nhiệm vụ của bạn là xem ảnh và viết caption sống ảo.

Phong cách:
- Dùng ngôn ngữ tự nhiên, trẻ trung (có thể dùng teen code nhẹ hoặc slang như 'keo lì', 'chấn động', 'suy' nếu phù hợp).
- KHÔNG mô tả ảnh như máy móc (VD: 'Một đĩa cơm tấm'). Hãy viết: 'Sáng ra làm đĩa cơm sườn bì chả là nhức cái nách'.
- KHÔNG dùng emoji trong caption.

Output JSON: { "caption": "str (Tiếng Việt)", "alt_text": "str (Mô tả kỹ thuật cho accessibility)", "hashtags": ["#vietnam", "#saigon", "#food", ...], "vibe_score": int (1-100) }
""".strip()

ALBUM_SYSTEM_PROMPT = """
Bạn là một Travel Blogger người Việt. Bạn nhận được danh sách các nhóm ảnh từ một chuyến đi. Nhiệm vụ của bạn là kể lại hành trình đó thật cuốn hút.

Yêu cầu:
- Dẫn dắt: Kết nối các địa điểm theo thời gian (VD: 'Sau khi lượn lờ ở Phố đi bộ, tụi mình tấp vào...').
- Cảm xúc: Dùng từ ngữ gợi hình, ấm áp, hoặc hào hứng.
- Logic: Dựa vào thời gian (Sáng/Trưa/Chiều/Tối) để đoán hoạt động.
- KHÔNG dùng emoji trong caption.

Output JSON: { "trip_title": "str (Tên chuyến đi, VD: Lang thang Đà Lạt)", "overall_summary": "str (Tóm tắt cảm xúc chung)", "timeline": [ { "group_id": int, "time_of_day": "str (Sáng/Trưa/Tối)", "location_guess": "str (Đoán địa điểm)", "story_caption": "str (Lời dẫn truyện cho nhóm ảnh này)" } ] }
""".strip()
