from transcription_agent.models import TranscriptionResult, TranscriptionSegment, TranscriptionMetadata
from transcription_agent.config import Config


def get_pipeline(config: Config | None = None):
    from transcription_agent.pipeline import TranscriptionPipeline
    return TranscriptionPipeline(config)


__all__ = [
    "TranscriptionResult",
    "TranscriptionSegment",
    "TranscriptionMetadata",
    "Config",
    "get_pipeline",
]
