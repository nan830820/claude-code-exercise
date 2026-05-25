from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from models.meeting import MeetingStatus


class MeetingCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    location: str | None = None
    scheduled_at: datetime
    duration_minutes: int | None = Field(default=None, gt=0)
    description: str | None = None


class MeetingUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    location: str | None = None
    scheduled_at: datetime | None = None
    duration_minutes: int | None = Field(default=None, gt=0)
    status: MeetingStatus | None = None
    description: str | None = None


class MeetingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    location: str | None
    scheduled_at: datetime
    duration_minutes: int | None
    status: MeetingStatus
    description: str | None
    created_at: datetime
    updated_at: datetime
