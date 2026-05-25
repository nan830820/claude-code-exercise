from datetime import datetime

import pytest
from sqlalchemy.orm import Session

from schemas.meeting import MeetingCreate
from schemas.meeting_note import MeetingNoteCreate
from services.meeting_service import MeetingService
from services.note_service import NoteService


def _meeting_id(session: Session) -> int:
    data = MeetingCreate(title="測試會議", scheduled_at=datetime(2026, 6, 1, 10, 0))
    return MeetingService(session).create(data).id


class TestAdd:
    def test_add_note(self, session: Session) -> None:
        mid = _meeting_id(session)
        result = NoteService(session).add(mid, MeetingNoteCreate(content="決議：採用方案 A"))

        assert result.id is not None
        assert result.content == "決議：採用方案 A"
        assert result.meeting_id == mid
        assert result.created_at is not None

    def test_add_to_nonexistent_meeting_raises(self, session: Session) -> None:
        with pytest.raises(ValueError, match="找不到會議"):
            NoteService(session).add(999, MeetingNoteCreate(content="X"))


class TestListByMeeting:
    def test_returns_notes_in_chronological_order(self, session: Session) -> None:
        mid = _meeting_id(session)
        NoteService(session).add(mid, MeetingNoteCreate(content="第一條"))
        NoteService(session).add(mid, MeetingNoteCreate(content="第二條"))
        NoteService(session).add(mid, MeetingNoteCreate(content="第三條"))

        results = NoteService(session).list_by_meeting(mid)
        assert len(results) == 3
        assert results[0].content == "第一條"
        assert results[2].content == "第三條"

    def test_isolation_between_meetings(self, session: Session) -> None:
        mid1 = _meeting_id(session)
        mid2 = _meeting_id(session)
        NoteService(session).add(mid1, MeetingNoteCreate(content="屬於 mid1"))
        assert NoteService(session).list_by_meeting(mid2) == []

    def test_nonexistent_meeting_raises(self, session: Session) -> None:
        with pytest.raises(ValueError, match="找不到會議"):
            NoteService(session).list_by_meeting(999)
