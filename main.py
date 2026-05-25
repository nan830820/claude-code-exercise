import sys

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

import typer

from models.base import init_db
from cli.meeting_cli import app as meeting_app
from cli.participant_cli import app as participant_app
from cli.agenda_cli import app as agenda_app
from cli.note_cli import app as note_app
from cli.action_item_cli import app as action_item_app
from cli.transcript_cli import app as transcript_app

app = typer.Typer(help="會議管理系統")

app.add_typer(meeting_app, name="meeting")
app.add_typer(participant_app, name="participant")
app.add_typer(agenda_app, name="agenda")
app.add_typer(note_app, name="note")
app.add_typer(action_item_app, name="action")
app.add_typer(transcript_app, name="transcript")


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context) -> None:
    init_db()
    if ctx.invoked_subcommand is None:
        typer.echo(ctx.get_help())


if __name__ == "__main__":
    app()
