from datetime import date, datetime

import pytest
from pydantic import ValidationError

from schemas.action_item import ActionItemCreate, ActionItemUpdate
from schemas.agenda_item import AgendaItemCreate
from schemas.meeting import MeetingCreate, MeetingUpdate
from schemas.meeting_note import MeetingNoteCreate
from schemas.participant import ParticipantCreate


class TestMeetingCreate:
    def test_valid(self) -> None:
        data = MeetingCreate(title="Q2 規劃", scheduled_at=datetime(2026, 6, 1, 10, 0))
        assert data.title == "Q2 規劃"

    def test_empty_title_raises(self) -> None:
        with pytest.raises(ValidationError):
            MeetingCreate(title="", scheduled_at=datetime(2026, 6, 1, 10, 0))

    def test_title_too_long_raises(self) -> None:
        with pytest.raises(ValidationError):
            MeetingCreate(title="x" * 201, scheduled_at=datetime(2026, 6, 1, 10, 0))

    def test_zero_duration_raises(self) -> None:
        with pytest.raises(ValidationError):
            MeetingCreate(title="X", scheduled_at=datetime(2026, 6, 1), duration_minutes=0)

    def test_negative_duration_raises(self) -> None:
        with pytest.raises(ValidationError):
            MeetingCreate(title="X", scheduled_at=datetime(2026, 6, 1), duration_minutes=-10)

    def test_optional_fields_default_none(self) -> None:
        data = MeetingCreate(title="X", scheduled_at=datetime(2026, 6, 1))
        assert data.location is None
        assert data.duration_minutes is None
        assert data.description is None


class TestMeetingUpdate:
    def test_all_fields_optional(self) -> None:
        data = MeetingUpdate()
        assert data.title is None
        assert data.status is None

    def test_partial_update(self) -> None:
        data = MeetingUpdate(title="新標題")
        assert data.title == "新標題"
        assert data.location is None


class TestParticipantCreate:
    def test_valid_with_email(self) -> None:
        data = ParticipantCreate(name="張三", email="zhang@example.com")
        assert data.email == "zhang@example.com"

    def test_invalid_email_raises(self) -> None:
        with pytest.raises(ValidationError):
            ParticipantCreate(name="張三", email="not-an-email")

    def test_empty_name_raises(self) -> None:
        with pytest.raises(ValidationError):
            ParticipantCreate(name="")

    def test_name_too_long_raises(self) -> None:
        with pytest.raises(ValidationError):
            ParticipantCreate(name="x" * 101)


class TestAgendaItemCreate:
    def test_valid_minimal(self) -> None:
        data = AgendaItemCreate(title="開場")
        assert data.title == "開場"
        assert data.owner is None

    def test_empty_title_raises(self) -> None:
        with pytest.raises(ValidationError):
            AgendaItemCreate(title="")

    def test_zero_duration_raises(self) -> None:
        with pytest.raises(ValidationError):
            AgendaItemCreate(title="X", duration_minutes=0)


class TestMeetingNoteCreate:
    def test_valid(self) -> None:
        data = MeetingNoteCreate(content="決議事項")
        assert data.content == "決議事項"

    def test_empty_content_raises(self) -> None:
        with pytest.raises(ValidationError):
            MeetingNoteCreate(content="")


class TestActionItemCreate:
    def test_valid_with_due_date(self) -> None:
        data = ActionItemCreate(description="整理文件", due_date=date(2026, 6, 7))
        assert data.due_date == date(2026, 6, 7)

    def test_empty_description_raises(self) -> None:
        with pytest.raises(ValidationError):
            ActionItemCreate(description="")

    def test_optional_fields_default_none(self) -> None:
        data = ActionItemCreate(description="X")
        assert data.owner is None
        assert data.due_date is None


class TestActionItemUpdate:
    def test_all_optional(self) -> None:
        data = ActionItemUpdate()
        assert data.status is None
        assert data.owner is None
