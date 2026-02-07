"""
Configuration Module
Loads secrets from environment variables or JSON secret file.
"""

import json
import logging
import os
from typing import Dict, Optional


logger = logging.getLogger(__name__)


try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


_config: Optional[Dict[str, str]] = None


def load_config() -> Dict[str, str]:
    config: Dict[str, str] = {}

    secret_path = os.getenv("SECRET_PATH", "/secrets/app-secrets/latest")
    if os.path.exists(secret_path):
        try:
            with open(secret_path, "r") as handle:
                config = json.load(handle)
            logger.info("Loaded configuration from secret file: %s", secret_path)
        except Exception:
            logger.exception("Error loading secret file")

    if not config:
        config = {
            "FIREBASE_API_KEY": os.getenv("FIREBASE_API_KEY"),
            "GCP_PROJECT_ID": os.getenv("GCP_PROJECT_ID"),
            "GEMINI_API_KEY": os.getenv("GEMINI_API_KEY"),
        }

    missing_keys = [key for key, value in config.items() if not value]
    if missing_keys:
        logger.warning("Missing configuration keys: %s", ", ".join(missing_keys))

    return config


def get_config() -> Dict[str, str]:
    global _config
    if _config is None:
        _config = load_config()
    return _config


def get_env(key: str, default: str | None = None) -> Optional[str]:
    config = get_config()
    return config.get(key, default)
