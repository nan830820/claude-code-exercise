from datetime import datetime
from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from schemas.meeting import MeetingCreate
from services.meeting_service import MeetingService
from services.transcript_service import TranscriptService, _parse_segments


# --- Unit tests for the parser (no DB needed) ---

class TestParseSegments:
    def test_format_bracket_timestamp(self) -> None:
        text = "[00:01:23] 張三: 今天討論主題"
        segs = _parse_segments(text)
        assert len(segs) == 1
        assert segs[0]["speaker"] == "張三"
        assert segs[0]["timestamp"] == "00:01:23"
        assert segs[0]["content"] == "今天討論主題"

    def test_format_parenthesis_timestamp(self) -> None:
        text = "李四 (00:05:00): 我來補充"
        segs = _parse_segments(text)
        assert segs[0]["speaker"] == "李四"
        assert segs[0]["timestamp"] == "00:05:00"
        assert segs[0]["content"] == "我來補充"

    def test_format_plain_speaker(self) -> None:
        text = "王五: 好的沒問題"
        segs = _parse_segments(text)
        assert segs[0]["speaker"] == "王五"
        assert segs[0]["timestamp"] is None
        assert segs[0]["content"] == "好的沒問題"

    def test_continuation_appends_to_previous(self) -> None:
        text = "張三: 第一句話\n這是接續的內容"
        segs = _parse_segments(text)
        assert len(segs) == 1
        assert "接續" in segs[0]["content"]

    def test_unmatched_first_line_becomes_unknown(self) -> None:
        text = "這是無法解析的第一行"
        segs = _parse_segments(text)
        assert segs[0]["speaker"] == "未知"

    def test_empty_lines_skipped(self) -> None:
        text = "\n\n[00:00:01] 張三: 開始\n\n"
        segs = _parse_segments(text)
        assert len(segs) == 1

    def test_multiple_speakers(self) -> None:
        text = "[00:00:05] 張三: A\n[00:00:10] 李四: B\n[00:00:15] 張三: C"
        segs = _parse_segments(text)
        assert len(segs) == 3
        assert [s["speaker"] for s in segs] == ["張三", "李四", "張三"]

    def test_short_timestamp_mm_ss(self) -> None:
        text = "[01:30] 張三: 短格式時間戳"
        segs = _parse_segments(text)
        assert segs[0]["timestamp"] == "01:30"

    def test_mixed_formats(self) -> None:
        text = "[00:01:00] 張三: 格式一\n李四 (00:02:00): 格式二\n王五: 格式三"
        segs = _parse_segments(text)
        assert len(segs) == 3


# --- Integration tests with DB ---

def _meeting_id(session: Session) -> int:
    data = MeetingCreate(title="逐字稿測試", scheduled_at=datetime(2026, 6, 1, 10, 0))
    return MeetingService(session).create(data).id


class TestImportFile:
    def test_import_txt_file(self, session: Session, tmp_path: Path) -> None:
        mid = _meeting_id(session)
        f = tmp_path / "transcript.txt"
        f.write_text("[00:00:10] 張三: 開場白\n[00:00:30] 李四: 謝謝", encoding="utf-8")

        result = TranscriptService(session).import_file(mid, str(f))
        assert result.source_filename == "transcript.txt"
        assert len(result.segments) == 2
        assert result.segments[0].speaker == "張三"

    def test_import_overwrites_existing(self, session: Session, tmp_path: Path) -> None:
        mid = _meeting_id(session)
        f = tmp_path / "t.txt"

        f.write_text("張三: 第一次", encoding="utf-8")
        TranscriptService(session).import_file(mid, str(f))

        f.write_text("李四: 第二次", encoding="utf-8")
        result = TranscriptService(session).import_file(mid, str(f))

        assert len(result.segments) == 1
        assert result.segments[0].speaker == "李四"

    def test_import_nonexistent_file_raises(self, session: Session) -> None:
        mid = _meeting_id(session)
        with pytest.raises(ValueError, match="找不到檔案"):
            TranscriptService(session).import_file(mid, "nonexistent.txt")

    def test_import_non_txt_raises(self, session: Session, tmp_path: Path) -> None:
        mid = _meeting_id(session)
        f = tmp_path / "transcript.csv"
        f.write_text("data", encoding="utf-8")
        with pytest.raises(ValueError, match=".txt"):
            TranscriptService(session).import_file(mid, str(f))

    def test_import_nonexistent_meeting_raises(self, session: Session, tmp_path: Path) -> None:
        f = tmp_path / "t.txt"
        f.write_text("張三: 內容", encoding="utf-8")
        with pytest.raises(ValueError, match="找不到會議"):
            TranscriptService(session).import_file(999, str(f))


class TestGetByMeeting:
    def test_get_after_import(self, session: Session, tmp_path: Path) -> None:
        mid = _meeting_id(session)
        f = tmp_path / "t.txt"
        f.write_text("張三: 內容", encoding="utf-8")
        TranscriptService(session).import_file(mid, str(f))

        result = TranscriptService(session).get_by_meeting(mid)
        assert result.meeting_id == mid
        assert len(result.segments) == 1

    def test_get_without_import_raises(self, session: Session) -> None:
        mid = _meeting_id(session)
        with pytest.raises(ValueError, match="尚未匯入"):
            TranscriptService(session).get_by_meeting(mid)

    def test_get_nonexistent_meeting_raises(self, session: Session) -> None:
        with pytest.raises(ValueError, match="找不到會議"):
            TranscriptService(session).get_by_meeting(999)
