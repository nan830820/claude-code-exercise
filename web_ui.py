"""Flask Web UI for meet-record_system — run: python web_ui.py"""

import io
import os
import sys
import tempfile
from datetime import datetime

from dotenv import load_dotenv
load_dotenv()

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    session as flask_session,
    url_for,
)

# 讓 Flask 能找到專案的 modules
sys.path.insert(0, os.path.dirname(__file__))

from models.meeting import MeetingStatus
from models.participant import ParticipantRole
from models.action_item import ActionItemStatus
from schemas.meeting import MeetingCreate, MeetingUpdate
from schemas.participant import ParticipantCreate
from schemas.agenda_item import AgendaItemCreate
from schemas.meeting_note import MeetingNoteCreate
from schemas.action_item import ActionItemCreate, ActionItemUpdate
from services.meeting_service import MeetingService
from services.participant_service import ParticipantService
from services.agenda_service import AgendaService
from services.note_service import NoteService
from services.action_item_service import ActionItemService
from services.transcript_service import TranscriptService
from services.export_service import ExportService
from utils.db import get_session
from models.base import init_db

app = Flask(__name__, template_folder="web/templates", static_folder="web/static")
app.secret_key = "meet-record-secret-2026"

init_db()

# ── 狀態中文對照 ─────────────────────────────────────
STATUS_LABEL = {
    "scheduled":   "排程中",
    "in_progress": "進行中",
    "completed":   "已完成",
    "cancelled":   "已取消",
}
STATUS_CLASS = {
    "scheduled":   "badge-yellow",
    "in_progress": "badge-cyan",
    "completed":   "badge-green",
    "cancelled":   "badge-gray",
}
ROLE_LABEL = {
    "host":     "主持人",
    "attendee": "出席者",
    "optional": "選填出席",
}
ACTION_STATUS_LABEL = {
    "open":        "待處理",
    "in_progress": "進行中",
    "done":        "已完成",
}


# ── Jinja 過濾器 ─────────────────────────────────────
@app.template_filter("dt")
def format_dt(value):
    if value is None:
        return "—"
    if isinstance(value, str):
        return value
    return value.strftime("%Y-%m-%d %H:%M")


@app.template_filter("date_only")
def format_date(value):
    if value is None:
        return "—"
    return value.strftime("%Y-%m-%d") if hasattr(value, "strftime") else str(value)


app.jinja_env.globals.update(
    STATUS_LABEL=STATUS_LABEL,
    STATUS_CLASS=STATUS_CLASS,
    ROLE_LABEL=ROLE_LABEL,
    ACTION_STATUS_LABEL=ACTION_STATUS_LABEL,
    MeetingStatus=MeetingStatus,
    ParticipantRole=ParticipantRole,
    ActionItemStatus=ActionItemStatus,
)


# ════════════════════════════════════════════════════════
# 會議列表 & 建立
# ════════════════════════════════════════════════════════
@app.route("/")
def index():
    return redirect(url_for("meetings"))


@app.route("/meetings")
def meetings():
    status_filter = request.args.get("status")
    status_enum = None
    if status_filter and status_filter != "all":
        try:
            status_enum = MeetingStatus(status_filter)
        except ValueError:
            pass
    with get_session() as session:
        items = MeetingService(session).list_all(status=status_enum)
    return render_template(
        "meetings.html",
        meetings=items,
        current_status=status_filter or "all",
    )


@app.route("/meetings/new", methods=["POST"])
def meeting_create():
    try:
        raw_at = request.form["scheduled_at"]
        scheduled_at = datetime.fromisoformat(raw_at)
        duration = request.form.get("duration_minutes") or None
        data = MeetingCreate(
            title=request.form["title"],
            location=request.form.get("location") or None,
            scheduled_at=scheduled_at,
            duration_minutes=int(duration) if duration else None,
            description=request.form.get("description") or None,
        )
        with get_session() as session:
            meeting = MeetingService(session).create(data)
        flash(f"會議「{meeting.title}」已建立", "success")
        return redirect(url_for("meeting_detail", meeting_id=meeting.id))
    except Exception as e:
        flash(str(e), "error")
        return redirect(url_for("meetings"))


# ════════════════════════════════════════════════════════
# 會議詳情
# ════════════════════════════════════════════════════════
@app.route("/meetings/<int:meeting_id>")
def meeting_detail(meeting_id: int):
    summary = flask_session.pop(f"summary_{meeting_id}", None)
    try:
        with get_session() as session:
            svc = MeetingService(session)
            meeting = svc.get(meeting_id)
            participants = ParticipantService(session).list_by_meeting(meeting_id)
            agenda = AgendaService(session).list_by_meeting(meeting_id)
            notes = NoteService(session).list_by_meeting(meeting_id)
            actions = ActionItemService(session).list_by_meeting(meeting_id)
            try:
                transcript = TranscriptService(session).get_by_meeting(meeting_id)
            except ValueError:
                transcript = None
        return render_template(
            "meeting_detail.html",
            meeting=meeting,
            participants=participants,
            agenda=agenda,
            notes=notes,
            actions=actions,
            transcript=transcript,
            summary=summary,
            tab=request.args.get("tab", "overview"),
        )
    except ValueError as e:
        flash(str(e), "error")
        return redirect(url_for("meetings"))


# ── 編輯會議 ─────────────────────────────────────────
@app.route("/meetings/<int:meeting_id>/edit", methods=["POST"])
def meeting_edit(meeting_id: int):
    try:
        raw_at = request.form.get("scheduled_at")
        scheduled_at = datetime.fromisoformat(raw_at) if raw_at else None
        duration = request.form.get("duration_minutes") or None
        data = MeetingUpdate(
            title=request.form.get("title") or None,
            location=request.form.get("location") or None,
            scheduled_at=scheduled_at,
            duration_minutes=int(duration) if duration else None,
            description=request.form.get("description") or None,
        )
        with get_session() as session:
            MeetingService(session).update(meeting_id, data)
        flash("會議資訊已更新", "success")
    except Exception as e:
        flash(str(e), "error")
    return redirect(url_for("meeting_detail", meeting_id=meeting_id, tab="overview"))


# ── 狀態流轉 ─────────────────────────────────────────
@app.route("/meetings/<int:meeting_id>/start", methods=["POST"])
def meeting_start(meeting_id: int):
    try:
        with get_session() as session:
            MeetingService(session).start(meeting_id)
        flash("會議已開始", "success")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("meeting_detail", meeting_id=meeting_id))


@app.route("/meetings/<int:meeting_id>/end", methods=["POST"])
def meeting_end(meeting_id: int):
    try:
        with get_session() as session:
            MeetingService(session).end(meeting_id)
        flash("會議已結束", "success")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("meeting_detail", meeting_id=meeting_id))


@app.route("/meetings/<int:meeting_id>/cancel", methods=["POST"])
def meeting_cancel(meeting_id: int):
    try:
        with get_session() as session:
            MeetingService(session).cancel(meeting_id)
        flash("會議已取消", "success")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("meeting_detail", meeting_id=meeting_id))


@app.route("/meetings/<int:meeting_id>/delete", methods=["POST"])
def meeting_delete(meeting_id: int):
    try:
        with get_session() as session:
            MeetingService(session).delete(meeting_id)
        flash("會議已刪除", "success")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("meetings"))


# ── PDF 匯出 ─────────────────────────────────────────
@app.route("/meetings/<int:meeting_id>/export")
def meeting_export(meeting_id: int):
    include_transcript = request.args.get("transcript", "1") != "0"
    try:
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp_path = tmp.name
        with get_session() as session:
            ExportService(session).export_pdf(
                meeting_id=meeting_id,
                output_path=tmp_path,
                include_transcript=include_transcript,
            )
        with open(tmp_path, "rb") as f:
            pdf_bytes = f.read()
        os.unlink(tmp_path)
        return send_file(
            io.BytesIO(pdf_bytes),
            mimetype="application/pdf",
            as_attachment=True,
            download_name=f"meeting_{meeting_id}.pdf",
        )
    except Exception as e:
        flash(str(e), "error")
        return redirect(url_for("meeting_detail", meeting_id=meeting_id))


# ════════════════════════════════════════════════════════
# 參與者
# ════════════════════════════════════════════════════════
@app.route("/meetings/<int:meeting_id>/participants/add", methods=["POST"])
def participant_add(meeting_id: int):
    try:
        data = ParticipantCreate(
            name=request.form["name"],
            email=request.form.get("email") or None,
            role=ParticipantRole(request.form.get("role", "attendee")),
        )
        with get_session() as session:
            ParticipantService(session).add(meeting_id, data)
        flash("參與者已新增", "success")
    except Exception as e:
        flash(str(e), "error")
    return redirect(url_for("meeting_detail", meeting_id=meeting_id, tab="participants"))


@app.route("/participants/<int:participant_id>/delete", methods=["POST"])
def participant_delete(participant_id: int):
    meeting_id = int(request.form.get("meeting_id", 0))
    try:
        with get_session() as session:
            ParticipantService(session).remove(participant_id)
        flash("參與者已移除", "success")
    except Exception as e:
        flash(str(e), "error")
    return redirect(url_for("meeting_detail", meeting_id=meeting_id, tab="participants"))


# ════════════════════════════════════════════════════════
# 議程
# ════════════════════════════════════════════════════════
@app.route("/meetings/<int:meeting_id>/agenda/add", methods=["POST"])
def agenda_add(meeting_id: int):
    try:
        duration = request.form.get("duration_minutes") or None
        data = AgendaItemCreate(
            title=request.form["title"],
            description=request.form.get("description") or None,
            owner=request.form.get("owner") or None,
            duration_minutes=int(duration) if duration else None,
        )
        with get_session() as session:
            AgendaService(session).add(meeting_id, data)
        flash("議程項目已新增", "success")
    except Exception as e:
        flash(str(e), "error")
    return redirect(url_for("meeting_detail", meeting_id=meeting_id, tab="agenda"))


@app.route("/agenda/<int:item_id>/done", methods=["POST"])
def agenda_done(item_id: int):
    meeting_id = int(request.form.get("meeting_id", 0))
    try:
        with get_session() as session:
            AgendaService(session).mark_done(item_id)
        flash("議程項目已標記完成", "success")
    except Exception as e:
        flash(str(e), "error")
    return redirect(url_for("meeting_detail", meeting_id=meeting_id, tab="agenda"))


@app.route("/agenda/<int:item_id>/delete", methods=["POST"])
def agenda_delete(item_id: int):
    meeting_id = int(request.form.get("meeting_id", 0))
    try:
        with get_session() as session:
            AgendaService(session).delete(item_id)
        flash("議程項目已刪除", "success")
    except Exception as e:
        flash(str(e), "error")
    return redirect(url_for("meeting_detail", meeting_id=meeting_id, tab="agenda"))


# ════════════════════════════════════════════════════════
# 會議記錄
# ════════════════════════════════════════════════════════
@app.route("/meetings/<int:meeting_id>/notes/add", methods=["POST"])
def note_add(meeting_id: int):
    try:
        data = MeetingNoteCreate(content=request.form["content"])
        with get_session() as session:
            NoteService(session).add(meeting_id, data)
        flash("記錄已新增", "success")
    except Exception as e:
        flash(str(e), "error")
    return redirect(url_for("meeting_detail", meeting_id=meeting_id, tab="notes"))


# ════════════════════════════════════════════════════════
# 待辦事項
# ════════════════════════════════════════════════════════
@app.route("/meetings/<int:meeting_id>/actions/add", methods=["POST"])
def action_add(meeting_id: int):
    try:
        due = request.form.get("due_date") or None
        data = ActionItemCreate(
            description=request.form["description"],
            owner=request.form.get("owner") or None,
            due_date=due,
        )
        with get_session() as session:
            ActionItemService(session).add(meeting_id, data)
        flash("待辦事項已新增", "success")
    except Exception as e:
        flash(str(e), "error")
    return redirect(url_for("meeting_detail", meeting_id=meeting_id, tab="actions"))


@app.route("/actions/<int:action_id>/update", methods=["POST"])
def action_update(action_id: int):
    meeting_id = int(request.form.get("meeting_id", 0))
    try:
        new_status = request.form.get("status")
        data = ActionItemUpdate(status=ActionItemStatus(new_status) if new_status else None)
        with get_session() as session:
            ActionItemService(session).update(action_id, data)
        flash("待辦事項已更新", "success")
    except Exception as e:
        flash(str(e), "error")
    return redirect(url_for("meeting_detail", meeting_id=meeting_id, tab="actions"))


@app.route("/actions/<int:action_id>/delete", methods=["POST"])
def action_delete(action_id: int):
    meeting_id = int(request.form.get("meeting_id", 0))
    try:
        with get_session() as session:
            ActionItemService(session).delete(action_id)
        flash("待辦事項已刪除", "success")
    except Exception as e:
        flash(str(e), "error")
    return redirect(url_for("meeting_detail", meeting_id=meeting_id, tab="actions"))


# ════════════════════════════════════════════════════════
# 逐字稿
# ════════════════════════════════════════════════════════
@app.route("/meetings/<int:meeting_id>/transcript/import", methods=["POST"])
def transcript_import(meeting_id: int):
    try:
        file = request.files.get("file")
        if not file or file.filename == "":
            raise ValueError("請選擇逐字稿檔案")
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False, mode="wb") as tmp:
            tmp_path = tmp.name
            file.save(tmp)
        with get_session() as session:
            TranscriptService(session).import_file(
                meeting_id=meeting_id,
                file_path=tmp_path,
            )
        os.unlink(tmp_path)
        flash("逐字稿已匯入", "success")
    except Exception as e:
        flash(str(e), "error")
    return redirect(url_for("meeting_detail", meeting_id=meeting_id, tab="transcript"))


@app.route("/meetings/<int:meeting_id>/transcript/summarize", methods=["POST"])
def transcript_summarize(meeting_id: int):
    try:
        with get_session() as session:
            transcript = TranscriptService(session).get_by_meeting(meeting_id)

        if not transcript or not transcript.segments:
            flash("沒有逐字稿內容可供摘要", "error")
            return redirect(url_for("meeting_detail", meeting_id=meeting_id, tab="transcript"))

        lines = []
        for seg in transcript.segments:
            prefix = f"[{seg.timestamp}] " if seg.timestamp else ""
            lines.append(f"{prefix}{seg.speaker}: {seg.content}")
        transcript_text = "\n".join(lines)

        import anthropic
        client = anthropic.Anthropic()
        message = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=2048,
            messages=[{
                "role": "user",
                "content": (
                    "以下是一場會議的逐字稿，請以繁體中文生成結構化會議紀錄：\n\n"
                    "【會議摘要】（100–200 字）\n"
                    "【主要討論事項】（條列式整理各議題）\n"
                    "【決議與行動項目】（列出明確決議及後續行動，含負責人與截止日期若有提及）\n\n"
                    f"逐字稿：\n{transcript_text}"
                ),
            }],
        )
        flask_session[f"summary_{meeting_id}"] = message.content[0].text
        flash("AI 會議紀錄已生成", "success")
    except ValueError as e:
        flash(str(e), "error")
    except Exception as e:
        flash(f"摘要生成失敗：{e}", "error")
    return redirect(url_for("meeting_detail", meeting_id=meeting_id, tab="transcript"))


if __name__ == "__main__":
    print("🚀  meet-record_system Web UI")
    print("     http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
