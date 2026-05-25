from sqlalchemy.orm import Session

from models.agenda_item import AgendaItem
from models.meeting import Meeting
from schemas.agenda_item import AgendaItemCreate, AgendaItemRead, AgendaItemUpdate


class AgendaService:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, meeting_id: int, data: AgendaItemCreate) -> AgendaItemRead:
        self._assert_meeting_exists(meeting_id)
        next_order = self._next_order(meeting_id)
        item = AgendaItem(meeting_id=meeting_id, order=next_order, **data.model_dump())
        self._session.add(item)
        self._session.flush()
        return AgendaItemRead.model_validate(item)

    def list_by_meeting(self, meeting_id: int) -> list[AgendaItemRead]:
        self._assert_meeting_exists(meeting_id)
        rows = (
            self._session.query(AgendaItem)
            .filter(AgendaItem.meeting_id == meeting_id)
            .order_by(AgendaItem.order)
            .all()
        )
        return [AgendaItemRead.model_validate(i) for i in rows]

    def update(self, item_id: int, data: AgendaItemUpdate) -> AgendaItemRead:
        item = self._get_or_raise(item_id)
        for field, value in data.model_dump(exclude_none=True).items():
            setattr(item, field, value)
        self._session.flush()
        return AgendaItemRead.model_validate(item)

    def mark_done(self, item_id: int) -> AgendaItemRead:
        item = self._get_or_raise(item_id)
        item.is_done = True
        self._session.flush()
        return AgendaItemRead.model_validate(item)

    def reorder(self, meeting_id: int, ordered_ids: list[int]) -> list[AgendaItemRead]:
        items = (
            self._session.query(AgendaItem)
            .filter(AgendaItem.meeting_id == meeting_id)
            .all()
        )
        item_map = {item.id: item for item in items}
        if set(ordered_ids) != set(item_map.keys()):
            raise ValueError("reorder 的 ID 清單與現有議程項目不符")
        for new_order, item_id in enumerate(ordered_ids, start=1):
            item_map[item_id].order = new_order
        self._session.flush()
        return self.list_by_meeting(meeting_id)

    def delete(self, item_id: int) -> None:
        item = self._get_or_raise(item_id)
        self._session.delete(item)

    def _next_order(self, meeting_id: int) -> int:
        rows = (
            self._session.query(AgendaItem)
            .filter(AgendaItem.meeting_id == meeting_id)
            .all()
        )
        return max((r.order for r in rows), default=0) + 1

    def _get_or_raise(self, item_id: int) -> AgendaItem:
        item = self._session.get(AgendaItem, item_id)
        if not item:
            raise ValueError(f"找不到議程項目 ID：{item_id}")
        return item

    def _assert_meeting_exists(self, meeting_id: int) -> None:
        if not self._session.get(Meeting, meeting_id):
            raise ValueError(f"找不到會議 ID：{meeting_id}")
