from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TranscriptSegmentRead(BaseModel):
    speaker: str
    timestamp: str | None
    content: str


class TranscriptRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    meeting_id: int
    raw_text: str
    segments: list[TranscriptSegmentRead]
    source_filename: str | None
    imported_at: datetime
