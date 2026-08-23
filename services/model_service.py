"""Model categorisation that operates on API-returned models only."""

from __future__ import annotations

from services.groq_service import ModelInfo


def is_likely_chat_model(model: ModelInfo) -> bool:
    """Exclude obvious audio and safety-only models from a text tutor selector."""
    lowered = model.id.lower()
    excluded = ("whisper", "guard", "tts", "speech")
    return not any(term in lowered for term in excluded)


def categorise_models(models: list[ModelInfo]) -> tuple[list[ModelInfo], list[ModelInfo]]:
    """Surface likely teaching-capable models while allowing every compatible model."""
    compatible = [model for model in models if is_likely_chat_model(model)]
    hints = ("gpt-oss", "llama", "qwen", "compound")
    recommended = [model for model in compatible if any(hint in model.id.lower() for hint in hints)]
    other = [model for model in compatible if model not in recommended]
    return recommended, other
