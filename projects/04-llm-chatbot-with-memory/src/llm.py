"""Groq chat completions: streaming, friendly errors and rolling summary memory."""

from groq import Groq

from src.config import (
    GROQ_API_KEY,
    MAX_HISTORY_MESSAGES,
    SUMMARY_TRIGGER_MESSAGES,
)

client = Groq(api_key=GROQ_API_KEY)

SUMMARY_MODEL = "groq/compound"

SUMMARY_SYSTEM_PROMPT = """
Summarize the conversation.

Keep:

- facts
- preferences
- decisions
- tasks
- constraints

Return only the summary.
"""

# (keywords to look for, title, message, suggestion), checked in order.
_ERROR_RULES = [
    (
        ("429", "rate_limit", "tokens per day", "quota"),
        "Model Usage Limit Reached",
        "This model has reached its daily usage limit.",
        "Wait for the limit to reset or choose another model.",
    ),
    (
        ("413", "request_too_large"),
        "Request Too Large",
        "The conversation became too large to process.",
        "Start a new chat or generate a summary.",
    ),
    (
        ("401", "authentication", "api key"),
        "Authentication Error",
        "The API key was rejected.",
        "Check your API key configuration.",
    ),
    (
        ("timeout",),
        "Request Timeout",
        "The model did not respond in time.",
        "Try again or use a different model.",
    ),
]


def get_error_details(error_text):
    """Turn a raw API error into a title, message and suggestion for the user."""
    lower_text = str(error_text).lower()
    for keywords, title, message, suggestion in _ERROR_RULES:
        if any(keyword in lower_text for keyword in keywords):
            return {"title": title, "message": message, "suggestion": suggestion}
    return {
        "title": "Unexpected Error",
        "message": "The model returned an unexpected error.",
        "suggestion": "Try again.",
    }


def normalize_messages(messages):
    """Keep only non-empty user/assistant turns, in the shape the API expects."""
    cleaned = []
    for message in messages:
        role = message.get("role")
        if role not in ("user", "assistant"):
            continue
        content = str(message.get("content", "")).strip()
        if not content:
            continue
        cleaned.append({"role": role, "content": content})
    return cleaned


def stream_llm(messages, model_name):
    """Yield token, finish and model_error events from a streaming completion."""
    try:
        stream = client.chat.completions.create(
            model=model_name,
            messages=normalize_messages(messages),
            stream=True,
        )
        for chunk in stream:
            content = chunk.choices[0].delta.content
            if content:
                yield {"type": "token", "content": content}
        yield {"type": "finish", "reason": "stop"}
    except Exception as e:
        yield {
            "type": "model_error",
            "error": str(e),
            "model": model_name,
            "friendly": get_error_details(str(e)),
        }


def continue_response(messages, model_name):
    return stream_llm(messages, model_name)


def generate_summary(messages, model_name, previous_summary=""):
    """Fold the last 20 messages into the running summary."""
    transcript = "\n".join(f"{m['role']}: {m['content']}" for m in messages[-20:])
    prompt = f"""
Previous Summary:

{previous_summary}

Conversation:

{transcript}

Generate an updated summary.
"""
    response = client.chat.completions.create(
        model=SUMMARY_MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content


def build_context_for_llm(chat):
    """Short chats go in full; long ones as summary + the most recent messages."""
    messages = normalize_messages(chat["messages"])
    if len(messages) < SUMMARY_TRIGGER_MESSAGES:
        return messages

    context = []
    summary = chat.get("summary", "")
    if summary:
        context.append(
            {"role": "system", "content": f"Conversation Summary:\n{summary}"}
        )
    context.extend(messages[-MAX_HISTORY_MESSAGES:])
    return context


def update_summary_if_needed(chat, model_name):
    """Refresh the summary every SUMMARY_TRIGGER_MESSAGES new messages."""
    messages = chat.get("messages", [])
    current_count = len(messages)
    last_summary_count = chat.get("last_summary_count", 0)

    if current_count < SUMMARY_TRIGGER_MESSAGES:
        return chat
    if current_count < last_summary_count + SUMMARY_TRIGGER_MESSAGES:
        return chat

    try:
        chat["summary"] = generate_summary(
            messages=messages,
            model_name=model_name,
            previous_summary=chat.get("summary", ""),
        )
        chat["last_summary_count"] = current_count
    except Exception as e:
        print(f"Summary Error: {e}")
    return chat
