from sqlalchemy.orm import Session

from models.meeting import Meeting, MeetingStatus
from schemas.meeting import MeetingCreate, MeetingRead, MeetingUpdate


class MeetingService:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, data: MeetingCreate) -> MeetingRead:
        meeting = Meeting(**data.model_dump())
        self._session.add(meeting)
        self._session.flush()
        return MeetingRead.model_validate(meeting)

    def get(self, meeting_id: int) -> MeetingRead:
        meeting = self._get_or_raise(meeting_id)
        return MeetingRead.model_validate(meeting)

    def list_all(self, status: MeetingStatus | None = None) -> list[MeetingRead]:
        query = self._session.query(Meeting)
        if status:
            query = query.filter(Meeting.status == status)
        return [MeetingRead.model_validate(m) for m in query.order_by(Meeting.scheduled_at).all()]

    def update(self, meeting_id: int, data: MeetingUpdate) -> MeetingRead:
        meeting = self._get_or_raise(meeting_id)
        for field, value in data.model_dump(exclude_none=True).items():
            setattr(meeting, field, value)
        self._session.flush()
        return MeetingRead.model_validate(meeting)

    def delete(self, meeting_id: int) -> None:
        meeting = self._get_or_raise(meeting_id)
        self._session.delete(meeting)

    def start(self, meeting_id: int) -> MeetingRead:
        meeting = self._get_or_raise(meeting_id)
        if meeting.status != MeetingStatus.SCHEDULED:
            raise ValueError(f"只有「待辦」狀態的會議可以開始，目前狀態：{meeting.status.value}")
        meeting.status = MeetingStatus.IN_PROGRESS
        self._session.flush()
        return MeetingRead.model_validate(meeting)

    def end(self, meeting_id: int) -> MeetingRead:
        meeting = self._get_or_raise(meeting_id)
        if meeting.status != MeetingStatus.IN_PROGRESS:
            raise ValueError(f"只有「進行中」狀態的會議可以結束，目前狀態：{meeting.status.value}")
        meeting.status = MeetingStatus.COMPLETED
        self._session.flush()
        return MeetingRead.model_validate(meeting)

    def cancel(self, meeting_id: int) -> MeetingRead:
        meeting = self._get_or_raise(meeting_id)
        if meeting.status == MeetingStatus.COMPLETED:
            raise ValueError("已完成的會議無法取消")
        meeting.status = MeetingStatus.CANCELLED
        self._session.flush()
        return MeetingRead.model_validate(meeting)

    def _get_or_raise(self, meeting_id: int) -> Meeting:
        meeting = self._session.get(Meeting, meeting_id)
        if not meeting:
            raise ValueError(f"找不到會議 ID：{meeting_id}")
        return meeting
