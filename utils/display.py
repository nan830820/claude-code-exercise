from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from schemas.action_item import ActionItemRead
from schemas.agenda_item import AgendaItemRead
from schemas.meeting import MeetingRead
from schemas.meeting_note import MeetingNoteRead
from schemas.participant import ParticipantRead
from schemas.transcript import TranscriptRead

console = Console()

STATUS_STYLE = {
    "scheduled": "cyan",
    "in_progress": "yellow",
    "completed": "green",
    "cancelled": "red",
}
STATUS_LABEL = {
    "scheduled": "待辦",
    "in_progress": "進行中",
    "completed": "已完成",
    "cancelled": "已取消",
}
ROLE_LABEL = {
    "host": "主持人",
    "attendee": "出席者",
    "optional": "選擇性出席",
}
ACTION_STATUS_STYLE = {
    "open": "yellow",
    "in_progress": "cyan",
    "done": "green",
}
ACTION_STATUS_LABEL = {
    "open": "待處理",
    "in_progress": "進行中",
    "done": "已完成",
}


def print_meeting_table(meetings: list[MeetingRead]) -> None:
    table = Table(title="會議列表", show_lines=True)
    table.add_column("ID", style="bold", width=5)
    table.add_column("標題")
    table.add_column("日期時間", width=18)
    table.add_column("地點")
    table.add_column("狀態", width=8)

    for m in meetings:
        style = STATUS_STYLE.get(m.status.value, "")
        table.add_row(
            str(m.id),
            m.title,
            m.scheduled_at.strftime("%Y-%m-%d %H:%M"),
            m.location or "",
            Text(STATUS_LABEL.get(m.status.value, m.status.value), style=style),
        )
    console.print(table)


def print_meeting_detail(
    meeting: MeetingRead,
    participants: list[ParticipantRead],
    agenda_items: list[AgendaItemRead],
    notes: list[MeetingNoteRead],
    action_items: list[ActionItemRead],
) -> None:
    status_label = STATUS_LABEL.get(meeting.status.value, meeting.status.value)
    style = STATUS_STYLE.get(meeting.status.value, "")
    header = (
        f"[bold]{meeting.title}[/bold]  "
        f"[{style}]{status_label}[/{style}]\n"
        f"[dim]{meeting.scheduled_at.strftime('%Y-%m-%d %H:%M')}  {meeting.location or ''}[/dim]"
    )
    console.print(Panel(header, title=f"會議 #{meeting.id}", expand=False))

    if participants:
        t = Table(title="出席人員", show_lines=True)
        t.add_column("姓名")
        t.add_column("Email")
        t.add_column("角色")
        for p in participants:
            t.add_row(p.name, p.email or "", ROLE_LABEL.get(p.role.value, p.role.value))
        console.print(t)

    if agenda_items:
        t = Table(title="會議議程", show_lines=True)
        t.add_column("#", width=4)
        t.add_column("標題")
        t.add_column("負責人")
        t.add_column("時長(分)")
        t.add_column("完成")
        for a in agenda_items:
            t.add_row(
                str(a.order),
                a.title,
                a.owner or "",
                str(a.duration_minutes) if a.duration_minutes else "",
                "[green]✓[/green]" if a.is_done else "",
            )
        console.print(t)

    if notes:
        t = Table(title="會議記錄", show_lines=True)
        t.add_column("時間", width=8)
        t.add_column("內容")
        for n in notes:
            t.add_row(n.created_at.strftime("%H:%M"), n.content)
        console.print(t)

    if action_items:
        t = Table(title="待辦事項", show_lines=True)
        t.add_column("ID", width=5)
        t.add_column("描述")
        t.add_column("負責人")
        t.add_column("截止日期")
        t.add_column("狀態")
        for a in action_items:
            s = ACTION_STATUS_STYLE.get(a.status.value, "")
            t.add_row(
                str(a.id),
                a.description,
                a.owner or "",
                str(a.due_date) if a.due_date else "",
                Text(ACTION_STATUS_LABEL.get(a.status.value, a.status.value), style=s),
            )
        console.print(t)


def print_transcript(transcript: TranscriptRead) -> None:
    console.print(Panel(
        f"來源：{transcript.source_filename or '未知'}  匯入：{transcript.imported_at.strftime('%Y-%m-%d %H:%M')}",
        title="逐字稿資訊",
    ))
    for seg in transcript.segments:
        ts = f"[dim][{seg.timestamp}][/dim] " if seg.timestamp else ""
        console.print(f"{ts}[bold cyan]{seg.speaker}[/bold cyan]")
        console.print(f"  {seg.content}\n")


def print_action_item_table(items: list[ActionItemRead]) -> None:
    t = Table(title="待辦事項", show_lines=True)
    t.add_column("ID", width=5)
    t.add_column("會議 ID", width=8)
    t.add_column("描述")
    t.add_column("負責人")
    t.add_column("截止日期")
    t.add_column("狀態")
    for a in items:
        s = ACTION_STATUS_STYLE.get(a.status.value, "")
        t.add_row(
            str(a.id),
            str(a.meeting_id),
            a.description,
            a.owner or "",
            str(a.due_date) if a.due_date else "",
            Text(ACTION_STATUS_LABEL.get(a.status.value, a.status.value), style=s),
        )
    console.print(t)


def error(msg: str) -> None:
    console.print(f"[bold red]錯誤：[/bold red]{msg}")


def success(msg: str) -> None:
    console.print(f"[bold green]✓[/bold green] {msg}")
