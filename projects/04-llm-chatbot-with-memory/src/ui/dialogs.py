"""Modal dialogs: feedback and rename."""

import streamlit as st

from src.chat_logic import feedback_chat_log
from src.feedback import save_feedback
from src.memory import rename_chat


@st.dialog("Feedback")
def feedback_dialog():
    name = st.text_input("Name")
    email = st.text_input("Email")
    feedback = st.text_area("Feedback", height=150)

    if st.button("Submit Feedback"):
        if feedback.strip():
            messages = st.session_state.current_chat.get("messages", [])
            save_feedback(
                name=name,
                email=email,
                feedback=feedback,
                chat_id=st.session_state.chat_id,
                chat_log=feedback_chat_log(messages),
            )
            st.success("Thank you for your feedback!")
        else:
            st.warning("Please enter feedback.")


@st.dialog("Rename Chat")
def rename_chat_dialog():
    chat = st.session_state.current_chat
    new_name = st.text_input("New Chat Name", value=chat["title"])

    if st.button("Save"):
        rename_chat(chat["chat_id"], new_name.strip())
        chat["title"] = new_name.strip()
        st.session_state.current_chat = chat
        st.session_state.rename_chat = False
        st.rerun()
