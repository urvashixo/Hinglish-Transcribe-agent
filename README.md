# Hinglish Transcription Agent

A lightweight English + Hindi (Hinglish) transcription agent.

This repository contains a transcription pipeline, API, and utilities for extracting audio, transcribing using Whisper-style components, and exporting structured JSON output with timestamps and optional translation.

Contents
- backend/: Flask API and run script
- transcription_agent/: core transcription pipeline and helpers
  - audio/: audio extraction and preprocessing
  - whisper/: language/timestamp helpers and transcriber
  - translation/: translator for Hindi/English
  - output/: JSON export utilities
  - utils/: helpers and logger
- tests/: pytest tests

Features
- Audio extraction and preprocessing
- Language-aware transcription for English and Hindi (Hinglish)
- Timestamps and structured segments
- Optional translation pipeline
- Export results as JSON

Quickstart (development)
1. Create a Python virtual environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
```

2. Run the API locally:

```powershell
python backend/run.py
```

3. Call the transcription endpoint (example):

```bash
curl -X POST http://localhost:8000/transcribe \
  -F "audio=@/path/to/file.wav" \
  -F "language=auto" \
  -F "translate=true"
```

Usage notes
- The API routes are defined in backend/api/routes.py.
- The pipeline entrypoint is in transcription_agent/pipeline.py.
- Configure model and behavior in transcription_agent/config.py.

Testing
Run the unit tests with pytest from the workspace root:

```powershell
pytest -q
```

Extending
- Swap or configure the transcriber in transcription_agent/whisper/transcriber.py to use a different model or provider.
- Add language-specific postprocessing in transcription_agent/translation/translator.py.

Files to check
- [backend/run.py](backend/run.py)
- [backend/api/routes.py](backend/api/routes.py)
- [transcription_agent/pipeline.py](transcription_agent/pipeline.py)
- [transcription_agent/config.py](transcription_agent/config.py)

Contact
If you want help running or packaging this agent, open an issue or ask for step-by-step setup.
