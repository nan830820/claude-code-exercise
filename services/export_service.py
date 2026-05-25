from pathlib import Path

from sqlalchemy.orm import Session

from models.meeting import Meeting
from schemas.action_item import ActionItemRead
from schemas.agenda_item import AgendaItemRead
from schemas.meeting import MeetingRead
from schemas.meeting_note import MeetingNoteRead
from schemas.participant import ParticipantRead
from schemas.transcript import TranscriptRead
from utils.pdf_builder import MeetingPdfBuilder


class ExportService:
    def __init__(self, session: Session) -> None:
        self._session = session

    def export_pdf(
        self,
        meeting_id: int,
        output_path: str,
        include_transcript: bool = True,
    ) -> str:
        meeting_orm = self._session.get(Meeting, meeting_id)
        if not meeting_orm:
            raise ValueError(f"找不到會議 ID：{meeting_id}")

        meeting = MeetingRead.model_validate(meeting_orm)
        participants = [ParticipantRead.model_validate(p) for p in meeting_orm.participants]
        agenda_items = [AgendaItemRead.model_validate(a) for a in meeting_orm.agenda_items]
        notes = [MeetingNoteRead.model_validate(n) for n in meeting_orm.notes]
        action_items = [ActionItemRead.model_validate(a) for a in meeting_orm.action_items]
        transcript: TranscriptRead | None = None
        if include_transcript and meeting_orm.transcript:
            from services.transcript_service import TranscriptService
            transcript = TranscriptService(self._session).get_by_meeting(meeting_id)

        builder = MeetingPdfBuilder()
        builder.build(
            meeting=meeting,
            participants=participants,
            agenda_items=agenda_items,
            notes=notes,
            action_items=action_items,
            transcript=transcript,
        )

        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        builder.save(str(out))
        return str(out)
