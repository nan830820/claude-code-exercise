from typing import Annotated

import typer

from schemas.meeting_note import MeetingNoteCreate
from services.note_service import NoteService
from utils.db import get_session
from utils import display

app = typer.Typer(help="會議記錄管理")


@app.command("add")
def add_note(
    meeting_id: int,
    content: Annotated[str, typer.Option("--content", "-c", prompt="記錄內容")],
) -> None:
    data = MeetingNoteCreate(content=content)
    try:
        with get_session() as session:
            note = NoteService(session).add(meeting_id, data)
        display.success(f"已新增記錄（ID: {note.id}）")
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)


@app.command("list")
def list_notes(meeting_id: int) -> None:
    try:
        with get_session() as session:
            notes = NoteService(session).list_by_meeting(meeting_id)
        if not notes:
            display.console.print("（無會議記錄）")
            return
        from rich.table import Table
        t = Table(title=f"會議 {meeting_id} 記錄", show_lines=True)
        t.add_column("ID", width=5)
        t.add_column("時間", width=20)
        t.add_column("內容")
        for n in notes:
            t.add_row(str(n.id), n.created_at.strftime("%Y-%m-%d %H:%M"), n.content)
        display.console.print(t)
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)
