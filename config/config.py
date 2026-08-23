"""Application configuration and safe defaults."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


# Enables an optional local .env file; production platforms should inject secrets.
load_dotenv()


@dataclass(frozen=True)
class ModelSettings:
    """Generation settings exposed in the application UI."""

    temperature: float = 0.35
    max_completion_tokens: int = 2_000
    top_p: float = 0.9


APP_NAME = "AI Learning Studio"
APP_TAGLINE = "Learn AI from first principles to advanced concepts"
DEFAULT_MODEL_SETTINGS = ModelSettings()
MAX_HISTORY_MESSAGES = 14


def environment_api_key() -> str:
    """Return the optional deployment key without logging or persisting it."""
    return os.getenv("GROQ_API_KEY", "").strip()
