import json
import os
import tempfile
from pathlib import Path

import pytest

from transcription_agent.models import TranscriptionResult, TranscriptionSegment, TranscriptionMetadata
from transcription_agent.output.json_export import JSONExporter
from transcription_agent.utils.helpers import validate_file, get_file_size, format_duration
from transcription_agent.whisper.timestamps import TimestampProcessor


class TestModels:
    def test_transcription_segment(self):
        seg = TranscriptionSegment(id=0, start=0.0, end=1.5, text="hello")
        assert seg.id == 0
        assert seg.start == 0.0
        assert seg.end == 1.5
        assert seg.text == "hello"
        assert seg.speaker is None

    def test_transcription_result_roundtrip(self):
        meta = TranscriptionMetadata(
            duration=120.5,
            language="English",
            model="base",
            created_at="2025-01-01T00:00:00Z",
            file_name="test.mp3",
            file_size=1000,
        )
        segs = [
            TranscriptionSegment(id=0, start=0.0, end=1.5, text="hello"),
            TranscriptionSegment(id=1, start=1.5, end=3.0, text="world"),
        ]
        result = TranscriptionResult(metadata=meta, segments=segs, text="hello world")
        data = result.model_dump()
        assert data["metadata"]["duration"] == 120.5
        assert len(data["segments"]) == 2
        assert data["text"] == "hello world"

        restored = TranscriptionResult(**data)
        assert restored.metadata.duration == 120.5
        assert len(restored.segments) == 2


class TestTimestampProcessor:
    def test_process_empty(self):
        assert TimestampProcessor.process([]) == []

    def test_process_segments(self):
        raw = [
            {"start": 0.0, "end": 1.5, "text": " hello "},
            {"start": 1.5, "end": 3.0, "text": " world"},
        ]
        segs = TimestampProcessor.process(raw)
        assert len(segs) == 2
        assert segs[0].text == "hello"
        assert segs[0].start == 0.0
        assert segs[1].text == "world"

    def test_fix_overlapping(self):
        raw = [
            {"start": 0.0, "end": 2.0, "text": "a"},
            {"start": 1.0, "end": 3.0, "text": "b"},
        ]
        segs = TimestampProcessor.process(raw)
        fixed = TimestampProcessor.fix(segs)
        assert fixed[1].start >= fixed[0].end


class TestJSONExporter:
    def test_export(self):
        meta = TranscriptionMetadata(
            duration=10.0,
            language="English",
            model="base",
            created_at="2025-01-01T00:00:00Z",
            file_name="test.mp3",
            file_size=500,
        )
        segs = [TranscriptionSegment(id=0, start=0.0, end=1.0, text="hello")]
        result = TranscriptionResult(metadata=meta, segments=segs, text="hello")

        with tempfile.NamedTemporaryFile(suffix=".json", delete=False, mode="w") as f:
            f.close()
            exported = JSONExporter.export(result, f.name)
            with open(exported) as f2:
                data = json.load(f2)
            assert data["metadata"]["language"] == "English"
            assert len(data["segments"]) == 1
            os.unlink(exported)


class TestHelpers:
    def test_format_duration(self):
        assert format_duration(30) == "30.0s"
        assert format_duration(90) == "1m 30.0s"
        assert format_duration(3661) == "1h 1m 1.0s"

    def test_validate_file_nonexistent(self):
        with pytest.raises(FileNotFoundError):
            validate_file("/nonexistent/file.mp3")

    def test_validate_file_unsupported_format(self):
        with tempfile.NamedTemporaryFile(suffix=".xyz") as f:
            with pytest.raises(ValueError, match="Unsupported format"):
                validate_file(f.name, supported_formats=[".mp3"])

    def test_get_file_size(self):
        with tempfile.NamedTemporaryFile() as f:
            f.write(b"test data")
            f.flush()
            assert get_file_size(f.name) > 0
