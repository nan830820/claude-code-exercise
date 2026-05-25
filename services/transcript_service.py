import re
from pathlib import Path

from sqlalchemy.orm import Session

from models.meeting import Meeting
from models.transcript import Transcript
from schemas.transcript import TranscriptRead, TranscriptSegmentRead

_PATTERNS = [
    # [00:01:23] 張三: content
    re.compile(r"^\[(\d{1,2}:\d{2}(?::\d{2})?)\]\s+(.+?):\s+(.+)$"),
    # 張三 (00:01:23): content
    re.compile(r"^(.+?)\s+\((\d{1,2}:\d{2}(?::\d{2})?)\):\s+(.+)$"),
    # 張三: content
    re.compile(r"^(.+?):\s+(.+)$"),
]


def _parse_segments(raw_text: str) -> list[dict]:
    segments: list[dict] = []

    for line in raw_text.splitlines():
        line = line.strip()
        if not line:
            continue

        matched = False

        m = _PATTERNS[0].match(line)
        if m:
            segments.append({"speaker": m.group(2), "timestamp": m.group(1), "content": m.group(3)})
            matched = True

        if not matched:
            m = _PATTERNS[1].match(line)
            if m:
                segments.append({"speaker": m.group(1), "timestamp": m.group(2), "content": m.group(3)})
                matched = True

        if not matched:
            m = _PATTERNS[2].match(line)
            if m:
                segments.append({"speaker": m.group(1), "timestamp": None, "content": m.group(2)})
                matched = True

        if not matched:
            if segments:
                segments[-1]["content"] += "\n" + line
            else:
                segments.append({"speaker": "未知", "timestamp": None, "content": line})

    return segments


class TranscriptService:
    def __init__(self, session: Session) -> None:
        self._session = session

    def import_file(self, meeting_id: int, file_path: str) -> TranscriptRead:
        self._assert_meeting_exists(meeting_id)
        path = Path(file_path)
        if not path.exists():
            raise ValueError(f"找不到檔案：{file_path}")
        if path.suffix.lower() != ".txt":
            raise ValueError("僅支援 .txt 格式的逐字稿")

        raw_text = path.read_text(encoding="utf-8")
        segments = _parse_segments(raw_text)

        existing = (
            self._session.query(Transcript)
            .filter(Transcript.meeting_id == meeting_id)
            .first()
        )
        if existing:
            existing.raw_text = raw_text
            existing.segments = segments
            existing.source_filename = path.name
            self._session.flush()
            return self._to_read(existing)

        transcript = Transcript(
            meeting_id=meeting_id,
            raw_text=raw_text,
            segments=segments,
            source_filename=path.name,
        )
        self._session.add(transcript)
        self._session.flush()
        return self._to_read(transcript)

    def get_by_meeting(self, meeting_id: int) -> TranscriptRead:
        self._assert_meeting_exists(meeting_id)
        transcript = (
            self._session.query(Transcript)
            .filter(Transcript.meeting_id == meeting_id)
            .first()
        )
        if not transcript:
            raise ValueError(f"會議 {meeting_id} 尚未匯入逐字稿")
        return self._to_read(transcript)

    def _to_read(self, transcript: Transcript) -> TranscriptRead:
        segments = [TranscriptSegmentRead(**s) for s in transcript.segments]
        return TranscriptRead(
            id=transcript.id,
            meeting_id=transcript.meeting_id,
            raw_text=transcript.raw_text,
            segments=segments,
            source_filename=transcript.source_filename,
            imported_at=transcript.imported_at,
        )

    def _assert_meeting_exists(self, meeting_id: int) -> None:
        if not self._session.get(Meeting, meeting_id):
            raise ValueError(f"找不到會議 ID：{meeting_id}")
