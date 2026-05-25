from pydantic import BaseModel, ConfigDict, EmailStr, Field

from models.participant import ParticipantRole


class ParticipantCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr | None = None
    role: ParticipantRole = ParticipantRole.ATTENDEE


class ParticipantUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = None
    role: ParticipantRole | None = None


class ParticipantRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    meeting_id: int
    name: str
    email: str | None
    role: ParticipantRole
