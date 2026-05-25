from typing import Annotated, Optional

import typer

from models.participant import ParticipantRole
from schemas.participant import ParticipantCreate, ParticipantUpdate
from services.participant_service import ParticipantService
from utils.db import get_session
from utils import display

app = typer.Typer(help="參與者管理")


@app.command("add")
def add_participant(
    meeting_id: int,
    name: Annotated[str, typer.Option("--name", "-n", prompt="姓名")],
    email: Annotated[Optional[str], typer.Option("--email", "-e")] = None,
    role: Annotated[ParticipantRole, typer.Option("--role", "-r")] = ParticipantRole.ATTENDEE,
) -> None:
    data = ParticipantCreate(name=name, email=email, role=role)
    try:
        with get_session() as session:
            p = ParticipantService(session).add(meeting_id, data)
        display.success(f"已新增參與者「{p.name}」（ID: {p.id}）")
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)


@app.command("list")
def list_participants(meeting_id: int) -> None:
    try:
        with get_session() as session:
            participants = ParticipantService(session).list_by_meeting(meeting_id)
        if not participants:
            display.console.print("（無參與者）")
            return
        from rich.table import Table
        t = Table(title=f"會議 {meeting_id} 參與者", show_lines=True)
        t.add_column("ID", width=5)
        t.add_column("姓名")
        t.add_column("Email")
        t.add_column("角色")
        for p in participants:
            t.add_row(str(p.id), p.name, p.email or "", display.ROLE_LABEL.get(p.role.value, p.role.value))
        display.console.print(t)
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)


@app.command("update")
def update_participant(
    participant_id: int,
    name: Annotated[Optional[str], typer.Option("--name", "-n")] = None,
    email: Annotated[Optional[str], typer.Option("--email", "-e")] = None,
    role: Annotated[Optional[ParticipantRole], typer.Option("--role", "-r")] = None,
) -> None:
    data = ParticipantUpdate(name=name, email=email, role=role)
    try:
        with get_session() as session:
            p = ParticipantService(session).update(participant_id, data)
        display.success(f"已更新參與者「{p.name}」")
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)


@app.command("remove")
def remove_participant(
    participant_id: int,
    yes: Annotated[bool, typer.Option("--yes", "-y")] = False,
) -> None:
    if not yes:
        typer.confirm(f"確定要移除參與者 {participant_id}？", abort=True)
    try:
        with get_session() as session:
            ParticipantService(session).remove(participant_id)
        display.success(f"已移除參與者 {participant_id}")
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)
