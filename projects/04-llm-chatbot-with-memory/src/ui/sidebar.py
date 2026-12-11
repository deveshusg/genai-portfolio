"""Sidebar: model picker, stats, new chat, feedback and the chat list."""

import streamlit as st

from src.chat_logic import conversation_stats, selected_chat_first
from src.config import MODEL_INFO, SUMMARY_TRIGGER_MESSAGES
from src.llm import generate_summary
from src.memory import (
    create_chat,
    delete_chat,
    export_chat_json,
    export_chat_markdown,
    list_chats,
    load_chat,
    save_chat,
)
from src.model_manager import clean_model_name, get_sorted_models, initialize_model_state
from src.ui.dialogs import feedback_dialog


def _model_selector():
    initialize_model_state(st.session_state)
    models = get_sorted_models(st.session_state)
    if not models:
        st.error("No models available.")
        st.stop()

    current_model = clean_model_name(st.session_state.get("selected_model"))
    if current_model is None:
        current_model = clean_model_name(models[0])

    model_lookup = {clean_model_name(model): index for index, model in enumerate(models)}
    if current_model not in model_lookup:
        current_model = clean_model_name(models[0])

    selected_model = clean_model_name(
        st.sidebar.selectbox("Model", models, index=model_lookup[current_model])
    )
    st.session_state.selected_model = selected_model
    return selected_model


def _model_details(selected_model):
    info = MODEL_INFO.get(selected_model, {})
    with st.sidebar.expander("Model Details", expanded=False):
        for label, key in (
            ("Family", "family"),
            ("Parameters", "parameters"),
            ("Type", "type"),
            ("Speed", "speed"),
        ):
            st.write(f"{label}: {info.get(key, 'Unknown')}")


def _conversation_stats(selected_model):
    with st.sidebar.expander("Conversation Stats", expanded=False):
        chat = st.session_state.current_chat
        if chat is None:
            return

        stats = conversation_stats(chat)
        st.write(f"Messages: {stats['total']}")
        st.write(f"User Messages: {stats['user']}")
        st.write(f"Assistant Messages: {stats['assistant']}")
        st.write(f"Created: {chat['created_at']}")
        st.write(f"Updated: {chat['updated_at']}")
        st.write(f"Last Model: {chat['model']}")
        st.write(f"Summary Available: {'Yes' if chat['summary'] else 'No'}")
        st.write(f"Summary Length: {len(chat['summary'])}")
        st.write(f"Last Summary Count: {chat.get('last_summary_count', 0)}")
        st.write(f"Summary Trigger: {SUMMARY_TRIGGER_MESSAGES}")

        if st.button("Generate Summary Now"):
            try:
                chat["summary"] = generate_summary(chat["messages"], selected_model)
                chat["last_summary_count"] = len(chat["messages"])
                save_chat(chat)
                st.session_state.current_chat = chat
                st.success("Summary generated.")
                st.rerun()
            except Exception as error:
                st.error(f"Summary failed: {error}")


def _open_chat(chat):
    st.session_state.current_chat = chat
    st.session_state.current_chat_id = chat["chat_id"] if chat else None


def _chat_actions(chat_id):
    with st.sidebar.expander("Chat Actions", expanded=False):
        if st.button("✏ Rename", key=f"rename_{chat_id}"):
            st.session_state.rename_chat = True

        if st.button("🗑 Delete", key=f"delete_{chat_id}"):
            delete_chat(chat_id)
            _open_chat(None)
            st.rerun()

        if st.button("⬇ Export JSON", key=f"json_{chat_id}"):
            export_chat_json(chat_id)
            st.toast("JSON exported")

        if st.button("⬇ Export Markdown", key=f"md_{chat_id}"):
            export_chat_markdown(chat_id)
            st.toast("Markdown exported")


def _chat_list():
    st.sidebar.subheader("Chats")
    current_id = st.session_state.current_chat_id

    for chat_info in selected_chat_first(list_chats(), current_id):
        chat_id = chat_info["chat_id"]
        is_selected = chat_id == current_id
        label = f"▶ {chat_info['title']}" if is_selected else chat_info["title"]

        if st.sidebar.button(label, key=chat_id):
            st.session_state.current_chat = load_chat(chat_id)
            st.session_state.current_chat_id = chat_id
            st.rerun()

        if is_selected:
            _chat_actions(chat_id)


def render_sidebar():
    """Draw the sidebar and return the model the next answer should use."""
    st.sidebar.title("🤖 AI Chatbot")

    selected_model = _model_selector()
    _model_details(selected_model)
    _conversation_stats(selected_model)

    if st.sidebar.button("+ New Chat"):
        chat = create_chat(selected_model)
        _open_chat(chat)
        save_chat(chat)
        st.rerun()

    st.sidebar.divider()
    if st.sidebar.button("📝 Feedback"):
        feedback_dialog()
    st.sidebar.caption("Help improve the chatbot")
    st.sidebar.divider()

    _chat_list()
    return selected_model
