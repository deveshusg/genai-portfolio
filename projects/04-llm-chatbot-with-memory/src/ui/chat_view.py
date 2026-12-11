"""Main panel: message history, regenerate/continue, and the chat input."""

import streamlit as st

from src.chat_logic import (
    assistant_message,
    collect_stream,
    is_repeat_of_last_user_message,
    last_assistant_index,
    make_chat_title,
    user_message,
)
from src.llm import (
    build_context_for_llm,
    continue_response,
    stream_llm,
    update_summary_if_needed,
)
from src.memory import save_chat


def _store_reply(chat, selected_model, finish_reason):
    """Record which model answered, refresh the summary if due, and persist."""
    chat["last_finish_reason"] = finish_reason
    chat["model"] = selected_model
    chat = update_summary_if_needed(chat, selected_model)
    save_chat(chat)
    st.session_state.current_chat = chat
    return chat


def _render_history(chat, selected_model):
    for message in chat["messages"]:
        with st.chat_message(message["role"]):
            if message["role"] == "assistant" and "model" in message:
                st.caption(f"Assistant • {message['model']}")
            st.markdown(message["content"])

    st.divider()
    col_1, col_2 = st.columns(2)
    with col_1:
        st.caption(f"Last answer came from: {chat['model']}")
    with col_2:
        st.caption(f"Next answer will come from: {selected_model}")


def _regenerate(chat, selected_model):
    chat["messages"].pop()
    with st.spinner("Regenerating..."):
        text, finish_reason = collect_stream(
            stream_llm(build_context_for_llm(chat), selected_model)
        )
    chat["messages"].append(assistant_message(text, selected_model))
    _store_reply(chat, selected_model, finish_reason)
    st.rerun()


def _continue(chat, selected_model):
    index = last_assistant_index(chat["messages"])
    if index is None:
        return
    with st.spinner("Generating more text..."):
        extra_text, finish_reason = collect_stream(
            continue_response(chat["messages"], selected_model)
        )
        chat["messages"][index]["content"] += "\n\n" + extra_text
        _store_reply(chat, selected_model, finish_reason)
        st.rerun()


def _render_actions(chat, selected_model):
    last_is_assistant = (
        len(chat["messages"]) > 0 and chat["messages"][-1]["role"] == "assistant"
    )
    col_1, col_2 = st.columns(2)

    with col_1:
        if last_is_assistant and st.button(
            f"🔄 Regenerate Using {selected_model}", use_container_width=True
        ):
            _regenerate(chat, selected_model)

    with col_2:
        if chat.get("last_finish_reason") == "length" and st.button(
            "⏩ Continue Generating", use_container_width=True
        ):
            _continue(chat, selected_model)


def _show_model_error(event, response_container):
    friendly = event.get("friendly", {})
    title = friendly.get("title", "Model Error")
    message = friendly.get("message", "An unexpected error occurred.")
    suggestion = friendly.get("suggestion", "Please try again.")

    response_container.empty()
    st.error(f"⚠ {title}")
    st.markdown(
        f"""
**What happened?**

{message}

**What can I do?**

{suggestion}
"""
    )
    with st.expander("Technical Details"):
        st.code(event["error"])
        st.caption("Copy the text above when reporting issues.")


def _answer(chat, user_prompt, selected_model):
    if chat["title"] == "New Chat":
        chat["title"] = make_chat_title(user_prompt)

    if not is_repeat_of_last_user_message(chat["messages"], user_prompt):
        chat["messages"].append(user_message(user_prompt))

    with st.chat_message("user"):
        st.markdown(user_prompt)

    full_response, finish_reason, failed = "", None, False
    with st.chat_message("assistant"):
        response_container = st.empty()
        for event in stream_llm(build_context_for_llm(chat), selected_model):
            if event["type"] == "token":
                full_response += event["content"]
                response_container.markdown(full_response)
            elif event["type"] == "finish":
                finish_reason = event["reason"]
            elif event["type"] == "model_error":
                failed = True
                _show_model_error(event, response_container)
                break

    if not failed and full_response.strip():
        chat["messages"].append(assistant_message(full_response, selected_model))
        _store_reply(chat, selected_model, finish_reason)

    st.rerun()


def render_chat(chat, selected_model):
    st.title(chat["title"])
    _render_history(chat, selected_model)
    _render_actions(chat, selected_model)
    st.divider()

    user_prompt = st.chat_input("Type your message...")
    if user_prompt:
        _answer(chat, user_prompt, selected_model)
