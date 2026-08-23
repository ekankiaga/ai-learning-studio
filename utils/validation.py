"""Input checks kept independent of the user interface."""

from __future__ import annotations


def validate_topic(topic: str) -> tuple[bool, str]:
    cleaned = topic.strip()
    if not cleaned:
        return False, "Enter a topic or a follow-up question to begin."
    if len(cleaned) > 8_000:
        return False, "Please keep one message under 8,000 characters."
    return True, ""


def validate_api_key_format(api_key: str) -> tuple[bool, str]:
    if not api_key.strip():
        return False, "Add a Groq API key in the sidebar to start learning."
    return True, ""
