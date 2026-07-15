import os
from functools import lru_cache

from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from fastapi.responses import JSONResponse

from transcription_agent.pipeline import TranscriptionPipeline
from transcription_agent.models import TranscriptionResult
from transcription_agent.config import Config
from transcription_agent.utils.helpers import get_temp_path, clean_temp_files

router = APIRouter()

ALLOWED_EXTENSIONS = {".mp3", ".wav", ".m4a", ".flac", ".mp4", ".avi", ".mov", ".mkv", ".webm"}


@lru_cache
def _pipeline() -> TranscriptionPipeline:
    return TranscriptionPipeline(Config())


@router.get("/health")
async def health():
    return {"status": "ok", "service": "LUMIN Transcription Agent", "version": "0.1.0"}


@router.post("/transcribe", response_model=TranscriptionResult)
async def transcribe(
    file: UploadFile = File(...),
    language: str = Query(None, description="Language hint (e.g. 'English', 'Hindi')"),
):
    ext = os.path.splitext(file.filename or "audio.mp3")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported file format: {ext}")

    temp_path = get_temp_path(suffix=ext)
    try:
        content = await file.read()
        with open(temp_path, "wb") as f:
            f.write(content)

        result = _pipeline().run(temp_path, language=language)
        return result

    except FileNotFoundError:
        raise HTTPException(status_code=400, detail="File not found")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        clean_temp_files([temp_path])


@router.get("/models")
async def list_models():
    cfg = _pipeline().config
    return {
        "available": ["tiny", "base", "small", "medium", "large", "turbo"],
        "current": cfg.whisper_model,
    }
