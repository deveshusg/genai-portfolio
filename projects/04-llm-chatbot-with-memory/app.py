"""Multi-model Streamlit chatbot with persistent chats and summary memory."""

import uuid

import streamlit as st
from src.ui.chat_view import render_chat
from src.ui.dialogs import rename_chat_dialog
from src.ui.sidebar import render_sidebar

st.set_page_config(page_title="AI Chatbot", page_icon="🤖", layout="wide")

for key, default in (
    ("current_chat", None),
    ("current_chat_id", None),
    ("selected_model", None),
    ("rename_chat", False),
):
    if key not in st.session_state:
        st.session_state[key] = default

if "chat_id" not in st.session_state:
    st.session_state.chat_id = str(uuid.uuid4())[:8]

selected_model = render_sidebar()

if st.session_state.rename_chat:
    rename_chat_dialog()

if st.session_state.current_chat is None:
    st.title("🤖 AI Chatbot")
    st.info("No chats available. Click New Chat to begin.")
    st.stop()

render_chat(st.session_state.current_chat, selected_model)
