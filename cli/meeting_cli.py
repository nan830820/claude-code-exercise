from datetime import datetime
from typing import Annotated, Optional

import typer

from models.meeting import MeetingStatus
from schemas.meeting import MeetingCreate, MeetingUpdate
from schemas.participant import ParticipantRead
from schemas.agenda_item import AgendaItemRead
from schemas.meeting_note import MeetingNoteRead
from schemas.action_item import ActionItemRead
from services.meeting_service import MeetingService
from services.participant_service import ParticipantService
from services.agenda_service import AgendaService
from services.note_service import NoteService
from services.action_item_service import ActionItemService
from services.export_service import ExportService
from utils.db import get_session
from utils import display

app = typer.Typer(help="會議管理")


@app.command("list")
def list_meetings(
    status: Annotated[Optional[MeetingStatus], typer.Option("--status", "-s", help="篩選狀態")] = None,
) -> None:
    with get_session() as session:
        meetings = MeetingService(session).list_all(status=status)
    display.print_meeting_table(meetings)


@app.command("create")
def create_meeting(
    title: Annotated[str, typer.Option("--title", "-t", prompt="會議標題")],
    scheduled_at: Annotated[str, typer.Option("--at", prompt="日期時間 (YYYY-MM-DD HH:MM)")],
    location: Annotated[Optional[str], typer.Option("--location", "-l")] = None,
    duration: Annotated[Optional[int], typer.Option("--duration", "-d", help="時長（分鐘）")] = None,
    description: Annotated[Optional[str], typer.Option("--desc")] = None,
) -> None:
    try:
        dt = datetime.strptime(scheduled_at, "%Y-%m-%d %H:%M")
    except ValueError:
        display.error("日期格式錯誤，請使用 YYYY-MM-DD HH:MM")
        raise typer.Exit(1)

    data = MeetingCreate(
        title=title,
        scheduled_at=dt,
        location=location,
        duration_minutes=duration,
        description=description,
    )
    with get_session() as session:
        meeting = MeetingService(session).create(data)
    display.success(f"已建立會議「{meeting.title}」（ID: {meeting.id}）")


@app.command("show")
def show_meeting(meeting_id: int) -> None:
    with get_session() as session:
        svc = MeetingService(session)
        meeting = svc.get(meeting_id)
        participants = ParticipantService(session).list_by_meeting(meeting_id)
        agenda_items = AgendaService(session).list_by_meeting(meeting_id)
        notes = NoteService(session).list_by_meeting(meeting_id)
        action_items = ActionItemService(session).list_by_meeting(meeting_id)
    display.print_meeting_detail(meeting, participants, agenda_items, notes, action_items)


@app.command("edit")
def edit_meeting(
    meeting_id: int,
    title: Annotated[Optional[str], typer.Option("--title", "-t")] = None,
    location: Annotated[Optional[str], typer.Option("--location", "-l")] = None,
    scheduled_at: Annotated[Optional[str], typer.Option("--at")] = None,
    duration: Annotated[Optional[int], typer.Option("--duration", "-d")] = None,
    description: Annotated[Optional[str], typer.Option("--desc")] = None,
) -> None:
    dt = None
    if scheduled_at:
        try:
            dt = datetime.strptime(scheduled_at, "%Y-%m-%d %H:%M")
        except ValueError:
            display.error("日期格式錯誤，請使用 YYYY-MM-DD HH:MM")
            raise typer.Exit(1)

    data = MeetingUpdate(
        title=title,
        location=location,
        scheduled_at=dt,
        duration_minutes=duration,
        description=description,
    )
    try:
        with get_session() as session:
            meeting = MeetingService(session).update(meeting_id, data)
        display.success(f"已更新會議「{meeting.title}」")
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)


@app.command("delete")
def delete_meeting(
    meeting_id: int,
    yes: Annotated[bool, typer.Option("--yes", "-y", help="跳過確認")] = False,
) -> None:
    if not yes:
        typer.confirm(f"確定要刪除會議 {meeting_id}？此操作無法復原", abort=True)
    try:
        with get_session() as session:
            MeetingService(session).delete(meeting_id)
        display.success(f"已刪除會議 {meeting_id}")
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)


@app.command("start")
def start_meeting(meeting_id: int) -> None:
    try:
        with get_session() as session:
            meeting = MeetingService(session).start(meeting_id)
        display.success(f"會議「{meeting.title}」已開始")
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)


@app.command("end")
def end_meeting(meeting_id: int) -> None:
    try:
        with get_session() as session:
            meeting = MeetingService(session).end(meeting_id)
        display.success(f"會議「{meeting.title}」已結束")
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)


@app.command("cancel")
def cancel_meeting(meeting_id: int) -> None:
    try:
        with get_session() as session:
            meeting = MeetingService(session).cancel(meeting_id)
        display.success(f"會議「{meeting.title}」已取消")
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)


@app.command("export")
def export_meeting(
    meeting_id: int,
    output: Annotated[Optional[str], typer.Option("--output", "-o", help="輸出路徑")] = None,
    no_transcript: Annotated[bool, typer.Option("--no-transcript", help="不含逐字稿")] = False,
) -> None:
    if not output:
        output = f"meeting_{meeting_id}.pdf"
    try:
        with get_session() as session:
            path = ExportService(session).export_pdf(
                meeting_id=meeting_id,
                output_path=output,
                include_transcript=not no_transcript,
            )
        display.success(f"已匯出 PDF：{path}")
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)
