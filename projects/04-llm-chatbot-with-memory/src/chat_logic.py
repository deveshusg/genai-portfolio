"""Pure helpers used by the UI. No Streamlit here, so they are easy to test."""

from datetime import datetime


def make_chat_title(prompt, max_words=6):
    """Title a new chat from the first words of its first message."""
    words = prompt.strip().split()
    title = " ".join(words[:max_words])
    if len(words) > max_words:
        title += "..."
    return title


def is_repeat_of_last_user_message(messages, prompt):
    return (
        len(messages) > 0
        and messages[-1]["role"] == "user"
        and messages[-1]["content"] == prompt
    )


def user_message(content):
    return {"role": "user", "content": content, "timestamp": datetime.now().isoformat()}


def assistant_message(content, model_name):
    return {
        "role": "assistant",
        "content": content,
        "model": model_name,
        "timestamp": datetime.now().isoformat(),
    }


def collect_stream(events):
    """Drain a stream_llm generator into (text, finish_reason). Errors are dropped."""
    text, finish_reason = "", None
    for event in events:
        if event["type"] == "token":
            text += event["content"]
        elif event["type"] == "finish":
            finish_reason = event["reason"]
    return text, finish_reason


def last_assistant_index(messages):
    for index in range(len(messages) - 1, -1, -1):
        if messages[index]["role"] == "assistant":
            return index
    return None


def conversation_stats(chat):
    messages = chat["messages"]
    return {
        "total": len(messages),
        "user": sum(1 for m in messages if m["role"] == "user"),
        "assistant": sum(1 for m in messages if m["role"] == "assistant"),
    }


def selected_chat_first(chats, current_chat_id):
    """Move the open chat to the top of the sidebar list."""
    if not current_chat_id:
        return chats
    selected = [c for c in chats if c["chat_id"] == current_chat_id]
    others = [c for c in chats if c["chat_id"] != current_chat_id]
    return selected + others


def feedback_chat_log(messages, last_n=20):
    return "\n\n".join(
        f"{m['role'].upper()}: {m['content']}" for m in messages[-last_n:]
    )
