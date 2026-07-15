from pydantic_settings import BaseSettings
from typing import Optional


class Config(BaseSettings):
    whisper_model: str = "base"
    whisper_device: Optional[str] = None
    language: Optional[str] = None
    sample_rate: int = 16000
    remove_silence: bool = False
    output_dir: str = "./output"
    max_file_size_mb: int = 500
    supported_formats: list[str] = [
        ".mp3", ".wav", ".m4a", ".flac",
        ".mp4", ".avi", ".mov", ".mkv", ".webm",
    ]
    word_timestamps: bool = True
    beam_size: int = 5
    temperature: tuple = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)
    log_level: str = "INFO"

    class Config:
        env_prefix = "TRANSCRIPTION_"
        env_file = ".env"
