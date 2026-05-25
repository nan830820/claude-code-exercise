from typing import Annotated, Optional

import typer

from schemas.agenda_item import AgendaItemCreate, AgendaItemUpdate
from services.agenda_service import AgendaService
from utils.db import get_session
from utils import display

app = typer.Typer(help="議程管理")


@app.command("add")
def add_agenda(
    meeting_id: int,
    title: Annotated[str, typer.Option("--title", "-t", prompt="議程標題")],
    owner: Annotated[Optional[str], typer.Option("--owner", "-o")] = None,
    duration: Annotated[Optional[int], typer.Option("--duration", "-d", help="時長（分鐘）")] = None,
    description: Annotated[Optional[str], typer.Option("--desc")] = None,
) -> None:
    data = AgendaItemCreate(title=title, owner=owner, duration_minutes=duration, description=description)
    try:
        with get_session() as session:
            item = AgendaService(session).add(meeting_id, data)
        display.success(f"已新增議程「{item.title}」（順序 {item.order}）")
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)


@app.command("list")
def list_agenda(meeting_id: int) -> None:
    try:
        with get_session() as session:
            items = AgendaService(session).list_by_meeting(meeting_id)
        if not items:
            display.console.print("（無議程）")
            return
        from rich.table import Table
        t = Table(title=f"會議 {meeting_id} 議程", show_lines=True)
        t.add_column("#", width=4)
        t.add_column("ID", width=5)
        t.add_column("標題")
        t.add_column("負責人")
        t.add_column("時長")
        t.add_column("完成")
        for i in items:
            t.add_row(
                str(i.order),
                str(i.id),
                i.title,
                i.owner or "",
                f"{i.duration_minutes}m" if i.duration_minutes else "",
                "[green]✓[/green]" if i.is_done else "",
            )
        display.console.print(t)
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)


@app.command("done")
def mark_done(item_id: int) -> None:
    try:
        with get_session() as session:
            item = AgendaService(session).mark_done(item_id)
        display.success(f"議程「{item.title}」已完成")
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)


@app.command("reorder")
def reorder_agenda(
    meeting_id: int,
    ids: Annotated[str, typer.Argument(help="以逗號分隔的 ID 順序，例如：3,1,2")],
) -> None:
    try:
        ordered_ids = [int(x.strip()) for x in ids.split(",")]
    except ValueError:
        display.error("ID 格式錯誤，請使用逗號分隔的數字，例如：3,1,2")
        raise typer.Exit(1)
    try:
        with get_session() as session:
            AgendaService(session).reorder(meeting_id, ordered_ids)
        display.success("議程順序已更新")
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)


@app.command("delete")
def delete_agenda(
    item_id: int,
    yes: Annotated[bool, typer.Option("--yes", "-y")] = False,
) -> None:
    if not yes:
        typer.confirm(f"確定要刪除議程 {item_id}？", abort=True)
    try:
        with get_session() as session:
            AgendaService(session).delete(item_id)
        display.success(f"已刪除議程 {item_id}")
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)
