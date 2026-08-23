"""Prompt construction and conversation handling independent of Streamlit."""

from __future__ import annotations

from config.config import MAX_HISTORY_MESSAGES
from prompts.tutor_prompt import TUTOR_SYSTEM_PROMPT


MODE_INSTRUCTIONS = {
    "Explanation": "Teach directly, adapting depth to the requested learning level.",
    "Socratic": "Use Socratic teaching: begin with one diagnostic question, then teach from the answer.",
    "Interview": "Frame the response for a technical interview at the requested learning level.",
    "Hands-on": "Prioritise a small practical exercise or implementation path with helpful checkpoints.",
}


def build_messages(
    history: list[dict[str, str]], *, learning_level: str, teaching_mode: str
) -> list[dict[str, str]]:
    """Create bounded chat context plus the instructor's durable system prompt."""
    context = history[-MAX_HISTORY_MESSAGES:]
    session_instruction = (
        f"Current requested learning level: {learning_level}. "
        f"Teaching mode: {teaching_mode}. {MODE_INSTRUCTIONS[teaching_mode]}"
    )
    return [
        {"role": "system", "content": TUTOR_SYSTEM_PROMPT},
        {"role": "system", "content": session_instruction},
        *context,
    ]


def follow_up_prompt(action: str) -> str:
    prompts = {
        "Numerical example": "Show a small, worked numerical example for the current concept.",
        "Mathematics": "Go deeper into the mathematics. Introduce each equation gradually and explain every symbol.",
        "Python implementation": "Show a minimal runnable Python implementation and explain it line by line.",
        "Compare concepts": "Compare this with the most relevant related concept in a concise table, then explain the trade-offs.",
        "Go deeper": "Take the current concept one level deeper, building directly on what we already covered.",
        "Test my understanding": "Give me a short quiz with conceptual, practical, and (if relevant) numerical questions. Do not reveal answers yet.",
    }
    return prompts[action]
