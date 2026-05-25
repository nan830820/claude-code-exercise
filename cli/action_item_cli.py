from datetime import date
from typing import Annotated, Optional

import typer

from models.action_item import ActionItemStatus
from schemas.action_item import ActionItemCreate, ActionItemUpdate
from services.action_item_service import ActionItemService
from utils.db import get_session
from utils import display

app = typer.Typer(help="待辦事項管理")


@app.command("add")
def add_action_item(
    meeting_id: int,
    description: Annotated[str, typer.Option("--desc", "-d", prompt="描述")],
    owner: Annotated[Optional[str], typer.Option("--owner", "-o")] = None,
    due_date: Annotated[Optional[str], typer.Option("--due", help="截止日期 YYYY-MM-DD")] = None,
) -> None:
    due: date | None = None
    if due_date:
        try:
            due = date.fromisoformat(due_date)
        except ValueError:
            display.error("截止日期格式錯誤，請使用 YYYY-MM-DD")
            raise typer.Exit(1)

    data = ActionItemCreate(description=description, owner=owner, due_date=due)
    try:
        with get_session() as session:
            item = ActionItemService(session).add(meeting_id, data)
        display.success(f"已新增待辦事項（ID: {item.id}）")
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)


@app.command("list")
def list_action_items(
    meeting_id: Annotated[Optional[int], typer.Argument(help="會議 ID（不指定則列出全部）")] = None,
    status: Annotated[Optional[ActionItemStatus], typer.Option("--status", "-s")] = None,
) -> None:
    try:
        with get_session() as session:
            if meeting_id:
                items = ActionItemService(session).list_by_meeting(meeting_id)
            else:
                items = ActionItemService(session).list_all(status=status)
        if not items:
            display.console.print("（無待辦事項）")
            return
        display.print_action_item_table(items)
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)


@app.command("update")
def update_action_item(
    item_id: int,
    description: Annotated[Optional[str], typer.Option("--desc", "-d")] = None,
    owner: Annotated[Optional[str], typer.Option("--owner", "-o")] = None,
    due_date: Annotated[Optional[str], typer.Option("--due")] = None,
    status: Annotated[Optional[ActionItemStatus], typer.Option("--status", "-s")] = None,
) -> None:
    due: date | None = None
    if due_date:
        try:
            due = date.fromisoformat(due_date)
        except ValueError:
            display.error("截止日期格式錯誤，請使用 YYYY-MM-DD")
            raise typer.Exit(1)

    data = ActionItemUpdate(description=description, owner=owner, due_date=due, status=status)
    try:
        with get_session() as session:
            item = ActionItemService(session).update(item_id, data)
        display.success(f"已更新待辦事項 {item.id}")
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)


@app.command("close")
def close_action_item(item_id: int) -> None:
    try:
        with get_session() as session:
            item = ActionItemService(session).close(item_id)
        display.success(f"待辦事項 {item.id} 已完成")
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)


@app.command("delete")
def delete_action_item(
    item_id: int,
    yes: Annotated[bool, typer.Option("--yes", "-y")] = False,
) -> None:
    if not yes:
        typer.confirm(f"確定要刪除待辦事項 {item_id}？", abort=True)
    try:
        with get_session() as session:
            ActionItemService(session).delete(item_id)
        display.success(f"已刪除待辦事項 {item_id}")
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)
