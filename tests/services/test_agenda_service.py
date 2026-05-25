from datetime import datetime

import pytest
from sqlalchemy.orm import Session

from schemas.meeting import MeetingCreate
from schemas.agenda_item import AgendaItemCreate
from services.meeting_service import MeetingService
from services.agenda_service import AgendaService


def _meeting_id(session: Session) -> int:
    data = MeetingCreate(title="測試會議", scheduled_at=datetime(2026, 6, 1, 10, 0))
    return MeetingService(session).create(data).id


def _add(session: Session, mid: int, title: str = "議程項目") -> int:
    return AgendaService(session).add(mid, AgendaItemCreate(title=title)).id


class TestAdd:
    def test_auto_assigns_order(self, session: Session) -> None:
        mid = _meeting_id(session)
        a1 = AgendaService(session).add(mid, AgendaItemCreate(title="A"))
        a2 = AgendaService(session).add(mid, AgendaItemCreate(title="B"))
        assert a1.order == 1
        assert a2.order == 2

    def test_is_done_defaults_false(self, session: Session) -> None:
        mid = _meeting_id(session)
        result = AgendaService(session).add(mid, AgendaItemCreate(title="X"))
        assert result.is_done is False

    def test_add_to_nonexistent_meeting_raises(self, session: Session) -> None:
        with pytest.raises(ValueError, match="找不到會議"):
            AgendaService(session).add(999, AgendaItemCreate(title="X"))


class TestListByMeeting:
    def test_returns_in_order(self, session: Session) -> None:
        mid = _meeting_id(session)
        _add(session, mid, "A")
        _add(session, mid, "B")
        _add(session, mid, "C")
        results = AgendaService(session).list_by_meeting(mid)
        assert [r.title for r in results] == ["A", "B", "C"]

    def test_empty_meeting_returns_empty(self, session: Session) -> None:
        mid = _meeting_id(session)
        assert AgendaService(session).list_by_meeting(mid) == []


class TestMarkDone:
    def test_marks_item_done(self, session: Session) -> None:
        mid = _meeting_id(session)
        item_id = _add(session, mid)
        result = AgendaService(session).mark_done(item_id)
        assert result.is_done is True

    def test_mark_done_nonexistent_raises(self, session: Session) -> None:
        with pytest.raises(ValueError, match="找不到議程"):
            AgendaService(session).mark_done(999)


class TestReorder:
    def test_reorder_changes_order(self, session: Session) -> None:
        mid = _meeting_id(session)
        id1 = _add(session, mid, "A")
        id2 = _add(session, mid, "B")
        id3 = _add(session, mid, "C")

        results = AgendaService(session).reorder(mid, [id3, id1, id2])
        titles = [r.title for r in results]
        assert titles == ["C", "A", "B"]

    def test_reorder_wrong_ids_raises(self, session: Session) -> None:
        mid = _meeting_id(session)
        _add(session, mid, "A")
        with pytest.raises(ValueError, match="不符"):
            AgendaService(session).reorder(mid, [999])


class TestDelete:
    def test_delete_item(self, session: Session) -> None:
        mid = _meeting_id(session)
        item_id = _add(session, mid)
        AgendaService(session).delete(item_id)
        session.flush()
        assert AgendaService(session).list_by_meeting(mid) == []

    def test_delete_nonexistent_raises(self, session: Session) -> None:
        with pytest.raises(ValueError, match="找不到議程"):
            AgendaService(session).delete(999)
