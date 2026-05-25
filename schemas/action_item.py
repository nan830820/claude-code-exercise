from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

from models.action_item import ActionItemStatus


class ActionItemCreate(BaseModel):
    description: str = Field(min_length=1)
    owner: str | None = Field(default=None, max_length=100)
    due_date: date | None = None


class ActionItemUpdate(BaseModel):
    description: str | None = Field(default=None, min_length=1)
    owner: str | None = Field(default=None, max_length=100)
    due_date: date | None = None
    status: ActionItemStatus | None = None


class ActionItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    meeting_id: int
    description: str
    owner: str | None
    due_date: date | None
    status: ActionItemStatus
    created_at: datetime
    updated_at: datetime
