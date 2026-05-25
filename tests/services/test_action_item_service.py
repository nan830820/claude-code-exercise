from datetime import date, datetime

import pytest
from sqlalchemy.orm import Session

from models.action_item import ActionItemStatus
from schemas.action_item import ActionItemCreate, ActionItemUpdate
from schemas.meeting import MeetingCreate
from services.action_item_service import ActionItemService
from services.meeting_service import MeetingService


def _meeting_id(session: Session) -> int:
    data = MeetingCreate(title="測試會議", scheduled_at=datetime(2026, 6, 1, 10, 0))
    return MeetingService(session).create(data).id


def _add(session: Session, mid: int, desc: str = "待辦項目") -> int:
    return ActionItemService(session).add(mid, ActionItemCreate(description=desc)).id


class TestAdd:
    def test_add_with_defaults(self, session: Session) -> None:
        mid = _meeting_id(session)
        result = ActionItemService(session).add(mid, ActionItemCreate(description="整理文件"))

        assert result.id is not None
        assert result.description == "整理文件"
        assert result.status == ActionItemStatus.OPEN
        assert result.due_date is None

    def test_add_with_owner_and_due_date(self, session: Session) -> None:
        mid = _meeting_id(session)
        result = ActionItemService(session).add(
            mid,
            ActionItemCreate(description="寫報告", owner="李四", due_date=date(2026, 6, 7)),
        )
        assert result.owner == "李四"
        assert result.due_date == date(2026, 6, 7)

    def test_add_to_nonexistent_meeting_raises(self, session: Session) -> None:
        with pytest.raises(ValueError, match="找不到會議"):
            ActionItemService(session).add(999, ActionItemCreate(description="X"))


class TestListByMeeting:
    def test_returns_items_for_meeting(self, session: Session) -> None:
        mid = _meeting_id(session)
        _add(session, mid, "A")
        _add(session, mid, "B")
        results = ActionItemService(session).list_by_meeting(mid)
        assert len(results) == 2

    def test_isolation_between_meetings(self, session: Session) -> None:
        mid1 = _meeting_id(session)
        mid2 = _meeting_id(session)
        _add(session, mid1)
        assert ActionItemService(session).list_by_meeting(mid2) == []


class TestListAll:
    def test_returns_all_items(self, session: Session) -> None:
        mid1 = _meeting_id(session)
        mid2 = _meeting_id(session)
        _add(session, mid1)
        _add(session, mid2)
        results = ActionItemService(session).list_all()
        assert len(results) == 2

    def test_filter_by_status(self, session: Session) -> None:
        mid = _meeting_id(session)
        item_id = _add(session, mid)
        ActionItemService(session).close(item_id)

        open_items = ActionItemService(session).list_all(status=ActionItemStatus.OPEN)
        done_items = ActionItemService(session).list_all(status=ActionItemStatus.DONE)
        assert len(open_items) == 0
        assert len(done_items) == 1


class TestUpdate:
    def test_update_status(self, session: Session) -> None:
        mid = _meeting_id(session)
        item_id = _add(session, mid)
        result = ActionItemService(session).update(
            item_id, ActionItemUpdate(status=ActionItemStatus.IN_PROGRESS)
        )
        assert result.status == ActionItemStatus.IN_PROGRESS

    def test_patch_preserves_unset(self, session: Session) -> None:
        mid = _meeting_id(session)
        item_id = _add(session, mid, "原始描述")
        result = ActionItemService(session).update(item_id, ActionItemUpdate(owner="王五"))
        assert result.description == "原始描述"
        assert result.owner == "王五"

    def test_update_nonexistent_raises(self, session: Session) -> None:
        with pytest.raises(ValueError, match="找不到待辦"):
            ActionItemService(session).update(999, ActionItemUpdate(owner="X"))


class TestClose:
    def test_close_sets_done(self, session: Session) -> None:
        mid = _meeting_id(session)
        item_id = _add(session, mid)
        result = ActionItemService(session).close(item_id)
        assert result.status == ActionItemStatus.DONE

    def test_close_nonexistent_raises(self, session: Session) -> None:
        with pytest.raises(ValueError, match="找不到待辦"):
            ActionItemService(session).close(999)


class TestDelete:
    def test_delete_item(self, session: Session) -> None:
        mid = _meeting_id(session)
        item_id = _add(session, mid)
        ActionItemService(session).delete(item_id)
        session.flush()
        assert ActionItemService(session).list_by_meeting(mid) == []

    def test_delete_nonexistent_raises(self, session: Session) -> None:
        with pytest.raises(ValueError, match="找不到待辦"):
            ActionItemService(session).delete(999)
