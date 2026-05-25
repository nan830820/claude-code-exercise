import typer

from services.transcript_service import TranscriptService
from utils.db import get_session
from utils import display

app = typer.Typer(help="逐字稿管理")


@app.command("import")
def import_transcript(
    meeting_id: int,
    file_path: str,
) -> None:
    try:
        with get_session() as session:
            transcript = TranscriptService(session).import_file(meeting_id, file_path)
        display.success(
            f"已匯入逐字稿（{len(transcript.segments)} 個片段，來源：{transcript.source_filename}）"
        )
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)


@app.command("show")
def show_transcript(meeting_id: int) -> None:
    try:
        with get_session() as session:
            transcript = TranscriptService(session).get_by_meeting(meeting_id)
        display.print_transcript(transcript)
    except ValueError as e:
        display.error(str(e))
        raise typer.Exit(1)
