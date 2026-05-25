from sqlalchemy.orm import Session

from models.meeting import Meeting
from models.participant import Participant
from schemas.participant import ParticipantCreate, ParticipantRead, ParticipantUpdate


class ParticipantService:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, meeting_id: int, data: ParticipantCreate) -> ParticipantRead:
        self._assert_meeting_exists(meeting_id)
        participant = Participant(meeting_id=meeting_id, **data.model_dump())
        self._session.add(participant)
        self._session.flush()
        return ParticipantRead.model_validate(participant)

    def list_by_meeting(self, meeting_id: int) -> list[ParticipantRead]:
        self._assert_meeting_exists(meeting_id)
        rows = (
            self._session.query(Participant)
            .filter(Participant.meeting_id == meeting_id)
            .order_by(Participant.id)
            .all()
        )
        return [ParticipantRead.model_validate(p) for p in rows]

    def update(self, participant_id: int, data: ParticipantUpdate) -> ParticipantRead:
        participant = self._get_or_raise(participant_id)
        for field, value in data.model_dump(exclude_none=True).items():
            setattr(participant, field, value)
        self._session.flush()
        return ParticipantRead.model_validate(participant)

    def remove(self, participant_id: int) -> None:
        participant = self._get_or_raise(participant_id)
        self._session.delete(participant)

    def _get_or_raise(self, participant_id: int) -> Participant:
        participant = self._session.get(Participant, participant_id)
        if not participant:
            raise ValueError(f"找不到參與者 ID：{participant_id}")
        return participant

    def _assert_meeting_exists(self, meeting_id: int) -> None:
        if not self._session.get(Meeting, meeting_id):
            raise ValueError(f"找不到會議 ID：{meeting_id}")
