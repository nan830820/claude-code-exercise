from sqlalchemy.orm import Session

from models.meeting import Meeting
from models.meeting_note import MeetingNote
from schemas.meeting_note import MeetingNoteCreate, MeetingNoteRead


class NoteService:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, meeting_id: int, data: MeetingNoteCreate) -> MeetingNoteRead:
        self._assert_meeting_exists(meeting_id)
        note = MeetingNote(meeting_id=meeting_id, content=data.content)
        self._session.add(note)
        self._session.flush()
        return MeetingNoteRead.model_validate(note)

    def list_by_meeting(self, meeting_id: int) -> list[MeetingNoteRead]:
        self._assert_meeting_exists(meeting_id)
        rows = (
            self._session.query(MeetingNote)
            .filter(MeetingNote.meeting_id == meeting_id)
            .order_by(MeetingNote.created_at)
            .all()
        )
        return [MeetingNoteRead.model_validate(n) for n in rows]

    def _assert_meeting_exists(self, meeting_id: int) -> None:
        if not self._session.get(Meeting, meeting_id):
            raise ValueError(f"找不到會議 ID：{meeting_id}")
