from typing import Optional

import torch
import whisper


class LanguageDetectionError(Exception):
    pass


class LanguageDetector:
    def __init__(self, model: Optional[whisper.Whisper] = None):
        self._model = model

    def detect(self, audio_path: str) -> str:
        try:
            audio = whisper.load_audio(audio_path)
            audio = whisper.pad_or_trim(audio)

            if self._model is None:
                model = whisper.load_model("tiny")
            else:
                model = self._model

            mel = whisper.log_mel_spectrogram(audio, n_mels=model.dims.n_mels).to(model.device)
            _, probs = model.detect_language(mel)
            detected = max(probs, key=probs.get)
            return whisper.tokenizer.LANGUAGES[detected].title()
        except Exception as e:
            raise LanguageDetectionError(f"Failed to detect language: {e}")

    @staticmethod
    def name_from_code(code: str) -> str:
        return whisper.tokenizer.LANGUAGES.get(code, code).title()

    @staticmethod
    def code_from_name(name: str) -> Optional[str]:
        mapping = {v: k for k, v in whisper.tokenizer.LANGUAGES.items()}
        return mapping.get(name.lower())
