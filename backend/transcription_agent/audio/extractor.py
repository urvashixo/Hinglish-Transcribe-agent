from pathlib import Path
from typing import Optional

from transcription_agent.utils.helpers import run_ffmpeg


class AudioExtractionError(Exception):
    pass


class AudioExtractor:
    VIDEO_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".webm", ".flv", ".mpeg", ".mpg"}
    AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".flac", ".ogg", ".aac", ".wma"}

    def extract(self, input_path: str, output_path: Optional[str] = None) -> str:
        ext = Path(input_path).suffix.lower()

        if ext in self.AUDIO_EXTENSIONS:
            return input_path

        if ext not in self.VIDEO_EXTENSIONS:
            raise AudioExtractionError(f"Unsupported file format: {ext}")

        if output_path is None:
            output_path = str(Path(input_path).with_suffix(".wav"))

        try:
            run_ffmpeg([
                "-i", input_path,
                "-vn",
                "-acodec", "pcm_s16le",
                "-ar", "16000",
                "-ac", "1",
                output_path, "-y",
            ])
            return output_path
        except Exception as e:
            raise AudioExtractionError(f"Failed to extract audio: {e}")

    def convert_format(self, input_path: str, output_ext: str = ".wav") -> str:
        output_path = str(Path(input_path).with_suffix(output_ext))
        try:
            run_ffmpeg(["-i", input_path, output_path, "-y"])
            return output_path
        except Exception as e:
            raise AudioExtractionError(f"Failed to convert format: {e}")
