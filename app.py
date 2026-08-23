from __future__ import annotations

import hashlib
from typing import Any

import streamlit as st

from config.config import APP_NAME, APP_TAGLINE, DEFAULT_MODEL_SETTINGS, ModelSettings, environment_api_key
from services.groq_service import GroqService, GroqServiceError, ModelInfo
from services.model_service import categorise_models
from services.tutor_service import build_messages, follow_up_prompt
from utils.formatting import conversation_as_markdown, model_label
from utils.validation import validate_api_key_format, validate_topic


st.set_page_config(page_title=APP_NAME, page_icon="🎓", layout="wide")


def initialise_state() -> None:
    defaults: dict[str, Any] = {
        "api_key": environment_api_key(),
        "api_key_fingerprint": "",
        "models": [],
        "selected_model": "",
        "history": [],
        "current_topic": "",
        "pending_prompt": "",
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def reset_topic() -> None:
    st.session_state.history = []
    st.session_state.current_topic = ""
    st.session_state.pending_prompt = ""


def load_models(api_key: str) -> tuple[list[ModelInfo], str | None]:
    """Validate a new key with the live model endpoint and retain models per session."""
    fingerprint = hashlib.sha256(api_key.encode()).hexdigest()
    if fingerprint == st.session_state.api_key_fingerprint and st.session_state.models:
        return st.session_state.models, None
    try:
        models = GroqService(api_key).list_models()
    except GroqServiceError as error:
        st.session_state.models = []
        st.session_state.api_key_fingerprint = ""
        return [], str(error)
    st.session_state.api_key_fingerprint = fingerprint
    st.session_state.models = models
    available_ids = {model.id for model in models}
    if st.session_state.selected_model not in available_ids:
        recommended, other = categorise_models(models)
        st.session_state.selected_model = (recommended or other or models)[0].id if models else ""
    return models, None


def sidebar() -> tuple[str, str, ModelSettings, str, str]:
    with st.sidebar:
        st.header("Configuration")
        api_key = st.text_input(
            "Groq Cloud API Key",
            value=st.session_state.api_key,
            type="password",
            help="Used only for this browser session. It is never displayed or logged by this app.",
        ).strip()
        st.session_state.api_key = api_key

        models: list[ModelInfo] = []
        valid, message = validate_api_key_format(api_key)
        if valid:
            with st.spinner("Validating key and loading models..."):
                models, error = load_models(api_key)
            if error:
                st.warning(error)
            elif models:
                st.success("Groq API key validated")
            else:
                st.warning("The key worked, but Groq returned no available models.")
        else:
            st.info(message)

        model_id = ""
        if models:
            recommended, other = categorise_models(models)
            choices = recommended + other or models
            labels = {model.id: model_label(model.as_dict()) for model in choices}
            index = next((i for i, model in enumerate(choices) if model.id == st.session_state.selected_model), 0)
            model_id = st.selectbox(
                "Select Groq Model",
                options=[model.id for model in choices],
                index=index,
                format_func=lambda item: labels[item],
                help="Recommended models appear first; this list is fetched live from Groq.",
            )
            st.session_state.selected_model = model_id
            selected = next(item for item in choices if item.id == model_id)
            details = []
            if selected.owned_by:
                details.append(f"Provider: {selected.owned_by}")
            if selected.context_window:
                details.append(f"Context: {selected.context_window:,} tokens")
            if selected.max_completion_tokens:
                details.append(f"Max output: {selected.max_completion_tokens:,} tokens")
            if details:
                st.caption(" · ".join(details))

        learning_level = st.selectbox("Learning level", ["Adaptive", "Beginner", "Intermediate", "Advanced", "Expert"])
        teaching_mode = st.radio("Teaching mode", ["Explanation", "Socratic", "Interview", "Hands-on"], horizontal=False)

        with st.expander("Advanced model settings"):
            temperature = st.slider("Temperature", 0.0, 1.0, DEFAULT_MODEL_SETTINGS.temperature, 0.05)
            max_tokens = st.slider("Max output tokens", 256, 8_192, DEFAULT_MODEL_SETTINGS.max_completion_tokens, 128)
            top_p = st.slider("Top P", 0.1, 1.0, DEFAULT_MODEL_SETTINGS.top_p, 0.05)

        st.divider()
        if st.button("New Topic", use_container_width=True):
            reset_topic()
            st.rerun()
        if st.session_state.history:
            st.download_button(
                "Export explanation",
                data=conversation_as_markdown(st.session_state.history),
                file_name="ai-learning-studio-session.md",
                mime="text/markdown",
                use_container_width=True,
            )
        st.caption("Your API key stays in Streamlit session memory and is not included in exports.")
    return api_key, model_id, ModelSettings(temperature, max_tokens, top_p), learning_level, teaching_mode


def submit_prompt(prompt: str, api_key: str, model_id: str, settings: ModelSettings, level: str, mode: str) -> None:
    valid, error = validate_topic(prompt)
    if not valid:
        st.warning(error)
        return
    if not api_key or not model_id:
        st.warning("Add and validate a Groq API key, then select a model in the sidebar.")
        return
    st.session_state.current_topic = st.session_state.current_topic or prompt
    st.session_state.history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        response_box = st.empty()
        answer = ""
        try:
            service = GroqService(api_key)
            for token in service.stream_chat(
                model=model_id,
                messages=build_messages(st.session_state.history, learning_level=level, teaching_mode=mode),
                settings=settings,
            ):
                answer += token
                response_box.markdown(answer + "▌")
            response_box.markdown(answer)
        except GroqServiceError as service_error:
            response_box.empty()
            st.error(str(service_error))
            st.session_state.history.pop()
            return
    st.session_state.history.append({"role": "assistant", "content": answer})


def main() -> None:
    initialise_state()
    api_key, model_id, settings, level, mode = sidebar()

    st.title(f"🎓 {APP_NAME}")
    st.caption(APP_TAGLINE)
    st.markdown("Learn by building intuition first, then moving toward mathematics, code, trade-offs, and real-world use.")

    for message in st.session_state.history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if not st.session_state.history:
        st.subheader("What would you like to learn?")
        st.caption("Try a topic, a learning goal, or a question in your own words.")
        with st.form("start_learning_form", clear_on_submit=True):
            starting_topic = st.text_input(
                "Topic",
                placeholder="Explain Retrieval-Augmented Generation (RAG) from scratch...",
            )
            start_learning = st.form_submit_button("Start Learning", use_container_width=True)
        if start_learning:
            st.session_state.pending_prompt = starting_topic
            st.rerun()
        st.caption("Or choose an example:")
        examples = [
            "Explain neural networks from scratch",
            "How does RAG work?",
            "Teach me transformers",
            "Explain XGBoost with a numerical example",
            "What is an embedding?",
            "Teach logistic regression for an interview",
        ]
        columns = st.columns(2)
        for index, example in enumerate(examples):
            if columns[index % 2].button(example, key=f"example_{index}", use_container_width=True):
                st.session_state.pending_prompt = example
                st.rerun()

    if st.session_state.history:
        st.divider()
        st.caption("Continue this learning path")
        actions = ["Numerical example", "Mathematics", "Python implementation", "Compare concepts", "Go deeper", "Test my understanding"]
        columns = st.columns(3)
        for index, action in enumerate(actions):
            if columns[index % 3].button(action, key=f"action_{action}", use_container_width=True):
                st.session_state.pending_prompt = follow_up_prompt(action)
                st.rerun()

    pending = st.session_state.pending_prompt
    prompt = st.chat_input("Ask a topic or follow-up question…")
    if pending:
        st.session_state.pending_prompt = ""
        submit_prompt(pending, api_key, model_id, settings, level, mode)
    elif prompt:
        submit_prompt(prompt, api_key, model_id, settings, level, mode)


if __name__ == "__main__":
    main()
