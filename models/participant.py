from enum import Enum as PyEnum

from sqlalchemy import ForeignKey, Integer, String, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base


class ParticipantRole(str, PyEnum):
    HOST = "host"
    ATTENDEE = "attendee"
    OPTIONAL = "optional"


class Participant(Base):
    __tablename__ = "participants"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    meeting_id: Mapped[int] = mapped_column(ForeignKey("meetings.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str | None] = mapped_column(String(200))
    role: Mapped[ParticipantRole] = mapped_column(
        Enum(ParticipantRole), default=ParticipantRole.ATTENDEE, nullable=False
    )

    meeting: Mapped["Meeting"] = relationship(back_populates="participants")  # noqa: F821
