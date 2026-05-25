from pathlib import Path

from fpdf import FPDF

from schemas.action_item import ActionItemRead
from schemas.agenda_item import AgendaItemRead
from schemas.meeting import MeetingRead
from schemas.meeting_note import MeetingNoteRead
from schemas.participant import ParticipantRead
from schemas.transcript import TranscriptRead

_BUNDLE_FONT = Path(__file__).parent.parent / "assets" / "fonts" / "NotoSansTC-Regular.ttf"
_BUNDLE_FONT_BOLD = Path(__file__).parent.parent / "assets" / "fonts" / "NotoSansTC-Bold.ttf"
_SYSTEM_FONTS_TTF = [
    Path("C:/Windows/Fonts/kaiu.ttf"),     # 標楷體（繁中，TTF 直接支援）
]


def _resolve_font() -> Path:
    if _BUNDLE_FONT.exists():
        return _BUNDLE_FONT
    for p in _SYSTEM_FONTS_TTF:
        if p.exists():
            return p
    raise FileNotFoundError(
        "找不到中文字型。請下載 NotoSansTC-Regular.ttf 放到 assets/fonts/ 目錄，"
        "或確認 Windows 已安裝標楷體（kaiu.ttf）。"
    )


def _resolve_font_bold() -> Path:
    if _BUNDLE_FONT_BOLD.exists():
        return _BUNDLE_FONT_BOLD
    return _resolve_font()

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
ACTION_STATUS_LABEL = {
    "open": "待處理",
    "in_progress": "進行中",
    "done": "已完成",
}


class MeetingPdfBuilder:
    def __init__(self) -> None:
        self._pdf = FPDF()
        self._pdf.set_auto_page_break(auto=True, margin=15)
        self._pdf.add_page()
        self._register_fonts()

    def _register_fonts(self) -> None:
        self._pdf.add_font("NotoSansTC", style="", fname=str(_resolve_font()))
        self._pdf.add_font("NotoSansTC", style="B", fname=str(_resolve_font_bold()))

    def _set_font(self, size: int = 11, bold: bool = False) -> None:
        style = "B" if bold else ""
        self._pdf.set_font("NotoSansTC", style=style, size=size)

    def _section_title(self, title: str) -> None:
        self._pdf.ln(4)
        self._set_font(size=13, bold=True)
        self._pdf.set_fill_color(230, 230, 230)
        self._pdf.cell(0, 8, title, new_x="LMARGIN", new_y="NEXT", fill=True)
        self._pdf.ln(2)

    def _row(self, label: str, value: str) -> None:
        label_w = 45
        y = self._pdf.get_y()
        self._set_font(size=10, bold=True)
        self._pdf.set_xy(self._pdf.l_margin, y)
        self._pdf.cell(label_w, 7, label)
        self._set_font(size=10)
        self._pdf.set_xy(self._pdf.l_margin + label_w, y)
        self._pdf.multi_cell(0, 7, value)

    def build(
        self,
        meeting: MeetingRead,
        participants: list[ParticipantRead],
        agenda_items: list[AgendaItemRead],
        notes: list[MeetingNoteRead],
        action_items: list[ActionItemRead],
        transcript: TranscriptRead | None,
    ) -> None:
        self._build_header(meeting)
        self._build_participants(participants)
        self._build_agenda(agenda_items)
        self._build_notes(notes)
        self._build_action_items(action_items)
        if transcript:
            self._build_transcript(transcript)

    def _build_header(self, meeting: MeetingRead) -> None:
        self._set_font(size=16, bold=True)
        self._pdf.cell(0, 12, meeting.title, new_x="LMARGIN", new_y="NEXT", align="C")
        self._pdf.ln(2)

        self._section_title("會議資訊")
        scheduled = meeting.scheduled_at.strftime("%Y年%m月%d日  %H:%M")
        self._row("日期時間：", scheduled)
        self._row("地點：", meeting.location or "（未設定）")
        self._row("狀態：", STATUS_LABEL.get(meeting.status.value, meeting.status.value))
        if meeting.duration_minutes:
            self._row("預計時長：", f"{meeting.duration_minutes} 分鐘")
        if meeting.description:
            self._row("說明：", meeting.description)

    def _build_participants(self, participants: list[ParticipantRead]) -> None:
        self._section_title("出席人員")
        if not participants:
            self._set_font(size=10)
            self._pdf.cell(0, 7, "（無參與者）", new_x="LMARGIN", new_y="NEXT")
            return

        self._set_font(size=10, bold=True)
        self._pdf.set_fill_color(210, 210, 210)
        self._pdf.cell(50, 7, "姓名", border=1, fill=True)
        self._pdf.cell(80, 7, "Email", border=1, fill=True)
        self._pdf.cell(0, 7, "角色", border=1, fill=True, new_x="LMARGIN", new_y="NEXT")

        self._set_font(size=10)
        for p in participants:
            self._pdf.cell(50, 7, p.name, border=1)
            self._pdf.cell(80, 7, p.email or "", border=1)
            self._pdf.cell(0, 7, ROLE_LABEL.get(p.role.value, p.role.value), border=1, new_x="LMARGIN", new_y="NEXT")

    def _build_agenda(self, items: list[AgendaItemRead]) -> None:
        self._section_title("會議議程")
        if not items:
            self._set_font(size=10)
            self._pdf.cell(0, 7, "（無議程）", new_x="LMARGIN", new_y="NEXT")
            return

        for item in items:
            done_mark = "✓ " if item.is_done else "  "
            duration = f"（{item.duration_minutes} 分鐘）" if item.duration_minutes else ""
            owner = f"  負責：{item.owner}" if item.owner else ""
            self._set_font(size=10, bold=True)
            self._pdf.cell(0, 7, f"{done_mark}{item.order}. {item.title}{duration}{owner}", new_x="LMARGIN", new_y="NEXT")
            if item.description:
                self._set_font(size=10)
                self._pdf.set_x(self._pdf.get_x() + 8)
                self._pdf.multi_cell(0, 6, item.description)

    def _build_notes(self, notes: list[MeetingNoteRead]) -> None:
        self._section_title("會議記錄")
        if not notes:
            self._set_font(size=10)
            self._pdf.cell(0, 7, "（無記錄）", new_x="LMARGIN", new_y="NEXT")
            return

        for note in notes:
            ts = note.created_at.strftime("%H:%M")
            self._set_font(size=9, bold=True)
            self._pdf.cell(0, 6, f"[{ts}]", new_x="LMARGIN", new_y="NEXT")
            self._set_font(size=10)
            self._pdf.multi_cell(0, 6, note.content)
            self._pdf.ln(1)

    def _build_action_items(self, items: list[ActionItemRead]) -> None:
        self._section_title("待辦事項")
        if not items:
            self._set_font(size=10)
            self._pdf.cell(0, 7, "（無待辦事項）", new_x="LMARGIN", new_y="NEXT")
            return

        self._set_font(size=10, bold=True)
        self._pdf.set_fill_color(210, 210, 210)
        self._pdf.cell(80, 7, "描述", border=1, fill=True)
        self._pdf.cell(35, 7, "負責人", border=1, fill=True)
        self._pdf.cell(30, 7, "截止日期", border=1, fill=True)
        self._pdf.cell(0, 7, "狀態", border=1, fill=True, new_x="LMARGIN", new_y="NEXT")

        self._set_font(size=10)
        for item in items:
            due = item.due_date.strftime("%Y-%m-%d") if item.due_date else ""
            status_label = ACTION_STATUS_LABEL.get(item.status.value, item.status.value)
            self._pdf.cell(80, 7, item.description[:38], border=1)
            self._pdf.cell(35, 7, item.owner or "", border=1)
            self._pdf.cell(30, 7, due, border=1)
            self._pdf.cell(0, 7, status_label, border=1, new_x="LMARGIN", new_y="NEXT")

    def _build_transcript(self, transcript: TranscriptRead) -> None:
        self._section_title("會議逐字稿")
        self._set_font(size=9, bold=True)
        self._pdf.cell(0, 6, f"來源檔案：{transcript.source_filename or '未知'}  匯入時間：{transcript.imported_at.strftime('%Y-%m-%d %H:%M')}", new_x="LMARGIN", new_y="NEXT")
        self._pdf.ln(2)

        for seg in transcript.segments:
            ts_part = f"[{seg.timestamp}] " if seg.timestamp else ""
            self._set_font(size=9, bold=True)
            self._pdf.cell(0, 6, f"{ts_part}{seg.speaker}", new_x="LMARGIN", new_y="NEXT")
            self._set_font(size=9)
            self._pdf.multi_cell(0, 6, seg.content)
            self._pdf.ln(1)

    def save(self, output_path: str) -> None:
        self._pdf.output(output_path)
