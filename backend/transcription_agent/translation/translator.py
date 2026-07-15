from typing import Optional


class TranslationError(Exception):
    pass


class Translator:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self._client = None

    def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        raise NotImplementedError("Translation module not yet implemented")
