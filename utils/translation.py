"""
Translation Module
Handles language detection and translation using Google Cloud Translation API.
"""

from google.cloud import translate_v2 as translate
import logging
from typing import Optional, Dict


logger = logging.getLogger(__name__)


class Translator:
    """Google Cloud Translation API handler."""

    def __init__(self, project_id: str):
        self.client = translate.Client()
        self.project_id = project_id

    def detect_language(self, text: str) -> Optional[str]:
        try:
            result = self.client.detect_language(text)
            return result["language"]
        except Exception:
            logger.exception("Error detecting language")
            return None

    def translate_text(
        self,
        text: str,
        target_language: str,
        source_language: str | None = None,
    ) -> Optional[str]:
        try:
            if not text or not text.strip():
                return text
            result = self.client.translate(
                text,
                target_language=target_language,
                source_language=source_language,
            )
            return result["translatedText"]
        except Exception:
            logger.exception("Error translating text")
            return None

    def get_supported_languages(self) -> Dict[str, str]:
        try:
            results = self.client.get_languages()
            return {lang["language"]: lang["name"] for lang in results}
        except Exception:
            logger.exception("Error getting supported languages")
            return {}
