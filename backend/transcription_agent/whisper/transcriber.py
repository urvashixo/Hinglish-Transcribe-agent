from typing import Optional

import torch
import whisper

from transcription_agent.config import Config


class TranscriptionFailedError(Exception):
    pass


class WhisperTranscriber:
    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self._model = None

    def _load_model(self) -> whisper.Whisper:
        if self._model is None:
            device = self.config.whisper_device
            if device is None:
                device = "cuda" if torch.cuda.is_available() else "cpu"

            self._model = whisper.load_model(self.config.whisper_model, device=device)
        return self._model

    @property
    def model_name(self) -> str:
        return self.config.whisper_model

    @staticmethod
    def _validate_language(language: str) -> str | None:
        lang = language.strip().lower()
        valid = whisper.tokenizer.TO_LANGUAGE_CODE

        if lang in valid:
            return lang
        if lang in valid.values():
            return lang

        for name, code in valid.items():
            if language.strip().lower() == name.lower():
                return code

        return None

    def transcribe(self, audio_path: str, language: Optional[str] = None, **kwargs) -> dict:
        model = self._load_model()

        options = {
            "task": "transcribe",
            "verbose": False,
            "word_timestamps": self.config.word_timestamps,
            "beam_size": self.config.beam_size,
        }

        user_temperature = kwargs.pop("temperature", None)
        if user_temperature is not None:
            options["temperature"] = user_temperature
        else:
            options["temperature"] = self.config.temperature

        options.update(kwargs)

        if language:
            validated = self._validate_language(language)
            if validated:
                options["language"] = validated

        try:
            return whisper.transcribe(model, audio_path, **options)
        except Exception as e:
            raise TranscriptionFailedError(f"Whisper transcription failed: {e}")

    def unload_model(self):
        self._model = None
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
