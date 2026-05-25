from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class MeetingNoteCreate(BaseModel):
    content: str = Field(min_length=1)


class MeetingNoteRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    meeting_id: int
    content: str
    created_at: datetime
