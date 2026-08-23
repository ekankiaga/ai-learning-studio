"""Groq-specific provider implementation.

This module is the only place that knows the Groq SDK, which keeps a future
provider swap small and contained.
"""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from typing import Any

from groq import Groq

from config.config import ModelSettings


class GroqServiceError(RuntimeError):
    """A user-safe description of a Groq request failure."""


@dataclass(frozen=True)
class ModelInfo:
    id: str
    context_window: int | None = None
    max_completion_tokens: int | None = None
    owned_by: str | None = None

    def as_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "context_window": self.context_window,
            "max_completion_tokens": self.max_completion_tokens,
            "owned_by": self.owned_by,
        }


def _safe_error_message(error: Exception) -> str:
    name = error.__class__.__name__.lower()
    if "authentication" in name or "permission" in name:
        return "Groq could not verify this API key. Check the key and try again."
    if "rate" in name:
        return "Groq rate limit reached. Wait a moment, then try again."
    if "timeout" in name or "connection" in name or "api_connection" in name:
        return "Unable to reach Groq right now. Check your connection and try again."
    if "notfound" in name or "badrequest" in name:
        return "That model is unavailable or cannot process this request. Choose another model."
    return "Groq could not complete the request. Please try again shortly."


class GroqService:
    """Thin, synchronous adapter around the supported Groq Python SDK."""

    def __init__(self, api_key: str) -> None:
        if not api_key.strip():
            raise GroqServiceError("A Groq API key is required.")
        self._client = Groq(api_key=api_key.strip(), timeout=45.0, max_retries=1)

    def list_models(self) -> list[ModelInfo]:
        """Fetch currently active models from Groq; no static model list is used."""
        try:
            response = self._client.models.list()
            raw_models: Sequence[Any] = getattr(response, "data", response)
            models = [
                ModelInfo(
                    id=str(getattr(item, "id", "")),
                    context_window=getattr(item, "context_window", None),
                    max_completion_tokens=getattr(item, "max_completion_tokens", None),
                    owned_by=getattr(item, "owned_by", None),
                )
                for item in raw_models
                if getattr(item, "id", None)
            ]
            return sorted(models, key=lambda item: item.id.lower())
        except Exception as error:  # SDK exception classes change between releases.
            raise GroqServiceError(_safe_error_message(error)) from error

    def stream_chat(
        self,
        *,
        model: str,
        messages: list[dict[str, str]],
        settings: ModelSettings,
    ) -> Iterator[str]:
        """Yield text deltas for Streamlit's live response rendering."""
        try:
            stream = self._client.chat.completions.create(
                model=model,
                messages=messages,  # type: ignore[arg-type]
                temperature=settings.temperature,
                top_p=settings.top_p,
                max_completion_tokens=settings.max_completion_tokens,
                stream=True,
            )
            yielded = False
            for chunk in stream:
                choices = getattr(chunk, "choices", [])
                if not choices:
                    continue
                content = getattr(getattr(choices[0], "delta", None), "content", None)
                if content:
                    yielded = True
                    yield content
            if not yielded:
                raise GroqServiceError("The model returned an empty response. Please try again.")
        except GroqServiceError:
            raise
        except Exception as error:
            raise GroqServiceError(_safe_error_message(error)) from error
