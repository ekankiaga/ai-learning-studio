"""Small presentation and export helpers."""

from __future__ import annotations

from datetime import datetime
from typing import Iterable, Mapping


def conversation_as_markdown(messages: Iterable[Mapping[str, str]]) -> str:
    """Create a portable Markdown export without system instructions."""
    title = "# AI Learning Studio — Learning Session\n"
    timestamp = datetime.now().strftime("Exported %Y-%m-%d %H:%M")
    parts = [title, f"_{timestamp}_\n"]
    for message in messages:
        role = "You" if message["role"] == "user" else "AI Learning Studio"
        parts.append(f"## {role}\n\n{message['content'].strip()}\n")
    return "\n".join(parts)


def model_label(model: Mapping[str, object]) -> str:
    """Make a concise selectbox label while retaining the exact model ID."""
    model_id = str(model["id"])
    context = model.get("context_window")
    return f"{model_id} — {int(context):,} context" if isinstance(context, int) else model_id
