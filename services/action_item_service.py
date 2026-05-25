from sqlalchemy.orm import Session

from models.action_item import ActionItem, ActionItemStatus
from models.meeting import Meeting
from schemas.action_item import ActionItemCreate, ActionItemRead, ActionItemUpdate


class ActionItemService:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, meeting_id: int, data: ActionItemCreate) -> ActionItemRead:
        self._assert_meeting_exists(meeting_id)
        item = ActionItem(meeting_id=meeting_id, **data.model_dump())
        self._session.add(item)
        self._session.flush()
        return ActionItemRead.model_validate(item)

    def list_by_meeting(self, meeting_id: int) -> list[ActionItemRead]:
        self._assert_meeting_exists(meeting_id)
        rows = (
            self._session.query(ActionItem)
            .filter(ActionItem.meeting_id == meeting_id)
            .order_by(ActionItem.created_at)
            .all()
        )
        return [ActionItemRead.model_validate(i) for i in rows]

    def list_all(self, status: ActionItemStatus | None = None) -> list[ActionItemRead]:
        query = self._session.query(ActionItem)
        if status:
            query = query.filter(ActionItem.status == status)
        return [ActionItemRead.model_validate(i) for i in query.order_by(ActionItem.due_date).all()]

    def update(self, item_id: int, data: ActionItemUpdate) -> ActionItemRead:
        item = self._get_or_raise(item_id)
        for field, value in data.model_dump(exclude_none=True).items():
            setattr(item, field, value)
        self._session.flush()
        return ActionItemRead.model_validate(item)

    def close(self, item_id: int) -> ActionItemRead:
        item = self._get_or_raise(item_id)
        item.status = ActionItemStatus.DONE
        self._session.flush()
        return ActionItemRead.model_validate(item)

    def delete(self, item_id: int) -> None:
        item = self._get_or_raise(item_id)
        self._session.delete(item)

    def _get_or_raise(self, item_id: int) -> ActionItem:
        item = self._session.get(ActionItem, item_id)
        if not item:
            raise ValueError(f"找不到待辦事項 ID：{item_id}")
        return item

    def _assert_meeting_exists(self, meeting_id: int) -> None:
        if not self._session.get(Meeting, meeting_id):
            raise ValueError(f"找不到會議 ID：{meeting_id}")
