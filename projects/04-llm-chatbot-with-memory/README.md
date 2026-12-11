# Multi-Model LLM Chatbot with Memory

A Streamlit chat app where you can switch between seven Groq-hosted models mid-conversation. Chats are saved, long conversations are compressed into a rolling summary, and user feedback goes to a Google Sheet.

**Live demo:** https://chatbot-devesh.streamlit.app/

![Chatbot screenshot](assets/project03_chatbot_screenshot.png)

## Problem

Chat apps hit two practical limits quickly. Long conversations overflow the model's context window and get expensive, and no single model is best at everything. This app manages context with summary memory and lets the user change models without losing the conversation.

## Demo

Open the [live app](https://chatbot-devesh.streamlit.app/), start a new chat and switch models from the sidebar. Each answer is labelled with the model that wrote it. You can regenerate the last answer with a different model, rename, delete or export chats, and send feedback.

## How it works

```mermaid
flowchart TD
    U[User message] --> C{Messages in chat<br/>&lt; 20?}
    C -- yes --> F[Send full history]
    C -- no --> S[Send summary + last 10 messages]
    F --> G[Groq API<br/>selected model, streamed]
    S --> G
    G --> R[Streamed answer]
    R --> M[(JSON chat file)]
    M --> T{20 new messages<br/>since last summary?}
    T -- yes --> SUM[Update rolling summary]
    SUM --> M
```

- **Context management:** short chats go to the model in full. Past 20 messages, the model gets a rolling summary plus the 10 most recent messages. Both thresholds are configurable.
- **Model switching:** seven Groq models (Llama 3.3 70B, Llama 4 Scout, Qwen3 32B, GPT-OSS 20B/120B, Groq Compound), chosen per message, with regenerate using a different model.
- **Streaming and errors:** tokens stream as they arrive. API errors (rate limit, request too large, auth, timeout) become a plain-language message with a suggested fix, plus the raw error for debugging.
- **Persistence:** each chat is a JSON file with title, messages, summary and timestamps, and can be exported as JSON or Markdown.
- **Feedback:** a dialog writes name, feedback and the last 20 messages to Google Sheets through a service account.

Code layout: `app.py` (entry point), `src/ui/` (sidebar, chat view, dialogs), `src/llm.py` (Groq calls and memory), `src/memory.py` (storage), `src/chat_logic.py` (pure helpers), `src/feedback.py`.

## Stack

Python, Streamlit, Groq API, Google Sheets API (gspread, google-auth), pytest.

## Results

- Deployed on Streamlit Community Cloud and collecting user feedback.
- 28 tests (including a headless run of the app itself) cover the memory policy, streaming, error mapping, storage and UI helpers, with the Groq client faked. They run in CI without an API key.

## How it evolved

This app grew out of two earlier steps, kept in `evolution/`:

1. **Terminal chatbot** (`evolution/01_terminal_chatbot`): a command-line loop that sends one question at a time to a local model (Qwen2.5 1.5B in LM Studio) through the OpenAI SDK. No memory.
2. **Chat memory** (`evolution/02_chat_memory`): the same loop, now sending the whole conversation history every turn, with settings moved to `.env`. This showed the context window filling up, which led to the summary memory used here.

## Run it locally

```powershell
cd projects/04-llm-chatbot-with-memory
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
copy .env.example .env   # add GROQ_API_KEY
streamlit run app.py
pytest
```

Feedback needs a Google service account in `.streamlit/secrets.toml` under `[gcp_service_account]`. Without it the chat works but the feedback form shows an error.

## What I'd do next

- Move chat storage from local JSON to a database (SQLite or Postgres), because Streamlit Cloud's disk resets on restart.
- Count tokens rather than messages when deciding to summarise, using each model's actual context limit.
- Keep the error message visible after a failed answer (the app currently reruns straight away, which clears it).
- Track latency, tokens and cost per model, and let feedback be tied to a specific answer.
