import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from transcription_agent.models import TranscriptionResult


class JSONExportError(Exception):
    pass


class JSONExporter:
    @staticmethod
    def export(result: TranscriptionResult, output_path: Optional[str] = None) -> str:
        if output_path is None:
            output_dir = Path("output")
            output_dir.mkdir(exist_ok=True)
            stem = Path(result.metadata.file_name).stem
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = str(output_dir / f"{stem}_{timestamp}.json")

        data = result.model_dump()
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        return output_path

    @staticmethod
    def to_dict(result: TranscriptionResult) -> dict:
        return result.model_dump()
