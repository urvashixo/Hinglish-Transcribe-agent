from pydantic import BaseModel, Field
from typing import Optional


class TranscriptionSegment(BaseModel):
    id: int = Field(..., ge=0)
    start: float = Field(..., ge=0.0)
    end: float = Field(..., ge=0.0)
    speaker: Optional[str] = None
    text: str
    confidence: Optional[float] = None
    words: Optional[list[dict]] = None


class TranscriptionMetadata(BaseModel):
    duration: float = Field(..., ge=0.0)
    language: str
    model: str
    created_at: str
    file_name: str
    file_size: int = Field(..., ge=0)


class TranscriptionResult(BaseModel):
    metadata: TranscriptionMetadata
    segments: list[TranscriptionSegment]
    text: str
