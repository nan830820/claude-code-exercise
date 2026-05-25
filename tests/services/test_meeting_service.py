from datetime import datetime

import pytest
from sqlalchemy.orm import Session

from models.meeting import MeetingStatus
from schemas.meeting import MeetingCreate, MeetingUpdate
from services.meeting_service import MeetingService


def _create(session: Session, title: str = "測試會議", offset_days: int = 1) -> int:
    data = MeetingCreate(
        title=title,
        scheduled_at=datetime(2026, 6, 1 + offset_days, 10, 0),
        location="台北辦公室",
        duration_minutes=60,
    )
    return MeetingService(session).create(data).id


class TestCreate:
    def test_creates_with_defaults(self, session: Session) -> None:
        data = MeetingCreate(title="Q2 規劃", scheduled_at=datetime(2026, 6, 1, 10, 0))
        result = MeetingService(session).create(data)

        assert result.id is not None
        assert result.title == "Q2 規劃"
        assert result.status == MeetingStatus.SCHEDULED
        assert result.location is None

    def test_creates_with_all_fields(self, session: Session) -> None:
        data = MeetingCreate(
            title="全欄位會議",
            scheduled_at=datetime(2026, 6, 1, 14, 0),
            location="台北3F",
            duration_minutes=90,
            description="季度回顧",
        )
        result = MeetingService(session).create(data)

        assert result.location == "台北3F"
        assert result.duration_minutes == 90
        assert result.description == "季度回顧"


class TestGet:
    def test_get_existing(self, session: Session) -> None:
        mid = _create(session, "取得測試")
        result = MeetingService(session).get(mid)
        assert result.title == "取得測試"

    def test_get_nonexistent_raises(self, session: Session) -> None:
        with pytest.raises(ValueError, match="找不到會議"):
            MeetingService(session).get(999)


class TestListAll:
    def test_returns_all(self, session: Session) -> None:
        _create(session, "A", 0)
        _create(session, "B", 1)
        results = MeetingService(session).list_all()
        assert len(results) == 2

    def test_filter_by_status(self, session: Session) -> None:
        mid = _create(session)
        MeetingService(session).start(mid)
        session.flush()

        scheduled = MeetingService(session).list_all(status=MeetingStatus.SCHEDULED)
        in_progress = MeetingService(session).list_all(status=MeetingStatus.IN_PROGRESS)

        assert len(scheduled) == 0
        assert len(in_progress) == 1

    def test_empty_returns_empty_list(self, session: Session) -> None:
        assert MeetingService(session).list_all() == []


class TestUpdate:
    def test_updates_title(self, session: Session) -> None:
        mid = _create(session)
        result = MeetingService(session).update(mid, MeetingUpdate(title="新標題"))
        assert result.title == "新標題"

    def test_patch_semantics_preserves_unset(self, session: Session) -> None:
        mid = _create(session, "原始標題")
        result = MeetingService(session).update(mid, MeetingUpdate(location="高雄"))
        assert result.title == "原始標題"
        assert result.location == "高雄"

    def test_update_nonexistent_raises(self, session: Session) -> None:
        with pytest.raises(ValueError, match="找不到會議"):
            MeetingService(session).update(999, MeetingUpdate(title="x"))


class TestDelete:
    def test_deletes_existing(self, session: Session) -> None:
        mid = _create(session)
        MeetingService(session).delete(mid)
        session.flush()
        with pytest.raises(ValueError):
            MeetingService(session).get(mid)

    def test_delete_nonexistent_raises(self, session: Session) -> None:
        with pytest.raises(ValueError, match="找不到會議"):
            MeetingService(session).delete(999)


class TestStatusTransitions:
    def test_start_from_scheduled(self, session: Session) -> None:
        mid = _create(session)
        result = MeetingService(session).start(mid)
        assert result.status == MeetingStatus.IN_PROGRESS

    def test_end_from_in_progress(self, session: Session) -> None:
        mid = _create(session)
        MeetingService(session).start(mid)
        result = MeetingService(session).end(mid)
        assert result.status == MeetingStatus.COMPLETED

    def test_cancel_from_scheduled(self, session: Session) -> None:
        mid = _create(session)
        result = MeetingService(session).cancel(mid)
        assert result.status == MeetingStatus.CANCELLED

    def test_cancel_from_in_progress(self, session: Session) -> None:
        mid = _create(session)
        MeetingService(session).start(mid)
        result = MeetingService(session).cancel(mid)
        assert result.status == MeetingStatus.CANCELLED

    def test_cannot_start_in_progress_meeting(self, session: Session) -> None:
        mid = _create(session)
        MeetingService(session).start(mid)
        with pytest.raises(ValueError, match="只有「待辦」"):
            MeetingService(session).start(mid)

    def test_cannot_end_scheduled_meeting(self, session: Session) -> None:
        mid = _create(session)
        with pytest.raises(ValueError, match="只有「進行中」"):
            MeetingService(session).end(mid)

    def test_cannot_cancel_completed_meeting(self, session: Session) -> None:
        mid = _create(session)
        MeetingService(session).start(mid)
        MeetingService(session).end(mid)
        with pytest.raises(ValueError, match="已完成"):
            MeetingService(session).cancel(mid)
