from datetime import datetime
from enum import Enum as PyEnum

from sqlalchemy import DateTime, Integer, String, Enum, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base


class MeetingStatus(str, PyEnum):
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Meeting(Base):
    __tablename__ = "meetings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    location: Mapped[str | None] = mapped_column(String(200))
    scheduled_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    duration_minutes: Mapped[int | None] = mapped_column(Integer)
    status: Mapped[MeetingStatus] = mapped_column(
        Enum(MeetingStatus), default=MeetingStatus.SCHEDULED, nullable=False
    )
    description: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)

    participants: Mapped[list["Participant"]] = relationship(  # noqa: F821
        back_populates="meeting", cascade="all, delete-orphan"
    )
    agenda_items: Mapped[list["AgendaItem"]] = relationship(  # noqa: F821
        back_populates="meeting", cascade="all, delete-orphan", order_by="AgendaItem.order"
    )
    notes: Mapped[list["MeetingNote"]] = relationship(  # noqa: F821
        back_populates="meeting", cascade="all, delete-orphan", order_by="MeetingNote.created_at"
    )
    action_items: Mapped[list["ActionItem"]] = relationship(  # noqa: F821
        back_populates="meeting", cascade="all, delete-orphan"
    )
    transcript: Mapped["Transcript | None"] = relationship(  # noqa: F821
        back_populates="meeting", cascade="all, delete-orphan", uselist=False
    )
