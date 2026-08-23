# AI Learning Studio

A deployable Streamlit tutor for AI, machine learning, data science, statistics, LLMs, and related finance/risk topics. It uses a learner's Groq API key to retrieve live models and stream structured, progressive explanations.

## What it includes

- Beginner through Expert learning levels, including Adaptive progression.
- Explanation, Socratic, Interview, and Hands-on teaching modes.
- Live Groq model discovery and lightweight API-key validation—no hard-coded model list.
- Streamed answers, session-only conversation memory, suggested follow-ups, Markdown exports, and safe errors.
- A modular Groq adapter so future LLM providers can be added without changing tutor logic.

## Project structure

```text
ai-learning-studio/
├── app.py                 # Streamlit UI and session orchestration
├── config/config.py       # Defaults
├── prompts/tutor_prompt.py
├── services/              # Groq provider, model and tutor logic
├── utils/                 # Validation and export helpers
├── requirements.txt
├── .env.example
└── .gitignore
```

## Run locally

Requires Python 3.10+.

```bash
git clone <your-repository-url>
cd ai-learning-studio
python -m venv .venv
```

Activate the virtual environment:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Install and launch:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open the URL shown by Streamlit, paste a Groq API key into the password field, select a live model, and start a topic.

## Groq API key

Create a key in the [Groq Console](https://console.groq.com/keys). Pasting it in the sidebar is recommended: the key is used only for the current Streamlit session. You can alternatively set `GROQ_API_KEY` in the deployment environment.

For local development, copy `.env.example` to `.env` and export the variable in your shell before launching Streamlit. For Streamlit Community Cloud, configure `GROQ_API_KEY` in its secrets/environment settings instead of committing it.

The app does not log, expose, persist, or export API keys. `.env` and Streamlit secrets are excluded by `.gitignore`.

## Deploy to Streamlit

Push this folder to a Git repository. Create a Streamlit deployment whose entry point is `app.py`, keep `requirements.txt` at the repository root, and optionally configure `GROQ_API_KEY` as a deployment secret. Learners may also enter their own keys through the sidebar.

## Add another provider

Provider-specific code is isolated in `services/groq_service.py`. Implement the same two responsibilities—list models and stream a chat response—for an OpenAI, Anthropic, or local provider, then route provider selection in `app.py`; the tutor prompt and conversation management can remain unchanged.
