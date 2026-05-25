from pydantic import BaseModel, ConfigDict, Field


class AgendaItemCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    owner: str | None = Field(default=None, max_length=100)
    duration_minutes: int | None = Field(default=None, gt=0)


class AgendaItemUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    owner: str | None = Field(default=None, max_length=100)
    duration_minutes: int | None = Field(default=None, gt=0)
    is_done: bool | None = None
    order: int | None = Field(default=None, gt=0)


class AgendaItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    meeting_id: int
    order: int
    title: str
    description: str | None
    owner: str | None
    duration_minutes: int | None
    is_done: bool
