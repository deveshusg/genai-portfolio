"""Run the real Streamlit script headlessly with a fake Groq client."""

from types import SimpleNamespace

import pytest
import src.llm as llm
import src.memory as memory
from streamlit.testing.v1 import AppTest


def _chunk(text):
    return SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content=text))])


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    for name in ("conversations", "exports"):
        (tmp_path / name).mkdir()
    monkeypatch.setattr(memory, "CONVERSATIONS_DIR", tmp_path / "conversations")
    monkeypatch.setattr(memory, "EXPORTS_DIR", tmp_path / "exports")

    def create(**kwargs):
        return iter([_chunk("Hello"), _chunk(" from the fake model")])

    fake = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    monkeypatch.setattr(llm, "client", fake)


def test_empty_state_then_new_chat_and_reply():
    app = AppTest.from_file("app.py", default_timeout=30).run()
    assert not app.exception
    assert app.info[0].value == "No chats available. Click New Chat to begin."

    app.sidebar.button[0].click().run()  # "+ New Chat"
    assert not app.exception
    assert app.title[0].value == "New Chat"

    app.chat_input[0].set_value("What is retrieval augmented generation used for").run()
    assert not app.exception

    chat = app.session_state.current_chat
    assert chat["title"] == "What is retrieval augmented generation used..."
    assert [m["role"] for m in chat["messages"]] == ["user", "assistant"]
    assert chat["messages"][1]["content"] == "Hello from the fake model"
    assert len(memory.list_chats()) == 1
