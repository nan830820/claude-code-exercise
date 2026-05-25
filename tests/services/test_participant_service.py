from datetime import datetime

import pytest
from sqlalchemy.orm import Session

from models.participant import ParticipantRole
from schemas.meeting import MeetingCreate
from schemas.participant import ParticipantCreate, ParticipantUpdate
from services.meeting_service import MeetingService
from services.participant_service import ParticipantService


def _meeting_id(session: Session) -> int:
    data = MeetingCreate(title="測試會議", scheduled_at=datetime(2026, 6, 1, 10, 0))
    return MeetingService(session).create(data).id


class TestAdd:
    def test_add_with_defaults(self, session: Session) -> None:
        mid = _meeting_id(session)
        data = ParticipantCreate(name="張三")
        result = ParticipantService(session).add(mid, data)

        assert result.id is not None
        assert result.name == "張三"
        assert result.role == ParticipantRole.ATTENDEE
        assert result.email is None

    def test_add_host_with_email(self, session: Session) -> None:
        mid = _meeting_id(session)
        data = ParticipantCreate(name="主持人", email="host@example.com", role=ParticipantRole.HOST)
        result = ParticipantService(session).add(mid, data)

        assert result.role == ParticipantRole.HOST
        assert result.email == "host@example.com"

    def test_add_to_nonexistent_meeting_raises(self, session: Session) -> None:
        with pytest.raises(ValueError, match="找不到會議"):
            ParticipantService(session).add(999, ParticipantCreate(name="X"))


class TestListByMeeting:
    def test_returns_participants_for_meeting(self, session: Session) -> None:
        mid = _meeting_id(session)
        ParticipantService(session).add(mid, ParticipantCreate(name="A"))
        ParticipantService(session).add(mid, ParticipantCreate(name="B"))
        results = ParticipantService(session).list_by_meeting(mid)
        assert len(results) == 2

    def test_isolation_between_meetings(self, session: Session) -> None:
        mid1 = _meeting_id(session)
        mid2 = _meeting_id(session)
        ParticipantService(session).add(mid1, ParticipantCreate(name="A"))
        results = ParticipantService(session).list_by_meeting(mid2)
        assert len(results) == 0

    def test_nonexistent_meeting_raises(self, session: Session) -> None:
        with pytest.raises(ValueError, match="找不到會議"):
            ParticipantService(session).list_by_meeting(999)


class TestUpdate:
    def test_update_role(self, session: Session) -> None:
        mid = _meeting_id(session)
        p = ParticipantService(session).add(mid, ParticipantCreate(name="張三"))
        result = ParticipantService(session).update(p.id, ParticipantUpdate(role=ParticipantRole.HOST))
        assert result.role == ParticipantRole.HOST

    def test_update_nonexistent_raises(self, session: Session) -> None:
        with pytest.raises(ValueError, match="找不到參與者"):
            ParticipantService(session).update(999, ParticipantUpdate(name="X"))


class TestRemove:
    def test_remove_existing(self, session: Session) -> None:
        mid = _meeting_id(session)
        p = ParticipantService(session).add(mid, ParticipantCreate(name="刪除測試"))
        ParticipantService(session).remove(p.id)
        session.flush()
        assert len(ParticipantService(session).list_by_meeting(mid)) == 0

    def test_remove_nonexistent_raises(self, session: Session) -> None:
        with pytest.raises(ValueError, match="找不到參與者"):
            ParticipantService(session).remove(999)
