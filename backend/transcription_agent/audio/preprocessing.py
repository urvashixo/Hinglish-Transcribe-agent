from pathlib import Path
from typing import Optional

from transcription_agent.utils.helpers import run_ffmpeg


class AudioPreprocessingError(Exception):
    pass


class AudioPreprocessor:
    def process(self, input_path: str, target_rate: int = 16000) -> str:
        stem = Path(input_path).stem
        output_path = str(Path(input_path).with_name(f"{stem}_processed.wav"))

        try:
            run_ffmpeg([
                "-i", input_path,
                "-ac", "1",
                "-ar", str(target_rate),
                "-sample_fmt", "s16",
                output_path, "-y",
            ])
            return output_path
        except Exception as e:
            raise AudioPreprocessingError(f"Failed to preprocess audio: {e}")
