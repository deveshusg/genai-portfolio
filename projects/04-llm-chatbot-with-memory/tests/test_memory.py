import json

import pytest
import src.memory as memory


@pytest.fixture(autouse=True)
def temp_dirs(tmp_path, monkeypatch):
    conversations = tmp_path / "conversations"
    exports = tmp_path / "exports"
    conversations.mkdir()
    exports.mkdir()
    monkeypatch.setattr(memory, "CONVERSATIONS_DIR", conversations)
    monkeypatch.setattr(memory, "EXPORTS_DIR", exports)
    return conversations, exports


def _saved_chat(chat_id="chat_1", title="First"):
    chat = memory.create_chat("groq/compound")
    chat["chat_id"] = chat_id
    chat["title"] = title
    chat["messages"] = [
        {"role": "user", "content": "What is RAG?"},
        {"role": "assistant", "content": "Retrieval-augmented generation."},
    ]
    memory.save_chat(chat)
    return chat


def test_new_chat_defaults():
    chat = memory.create_chat("groq/compound")
    assert chat["title"] == "New Chat"
    assert chat["messages"] == []
    assert chat["chat_id"].startswith("chat_")


def test_save_and_load_round_trip():
    chat = _saved_chat()
    assert memory.load_chat("chat_1")["messages"] == chat["messages"]
    assert memory.load_chat("missing") is None


def test_list_chats_newest_first(temp_dirs):
    _saved_chat("chat_1", "First")
    _saved_chat("chat_2", "Second")
    # Two saves can share a timestamp, so set the update times explicitly.
    for chat_id, stamp in (("chat_1", "2026-01-01T10:00:00"), ("chat_2", "2026-01-02T10:00:00")):
        path = temp_dirs[0] / f"{chat_id}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["updated_at"] = stamp
        path.write_text(json.dumps(data), encoding="utf-8")
    assert [c["title"] for c in memory.list_chats()] == ["Second", "First"]


def test_list_chats_skips_broken_files(temp_dirs):
    _saved_chat()
    (temp_dirs[0] / "broken.json").write_text("{not json", encoding="utf-8")
    assert len(memory.list_chats()) == 1


def test_rename_and_delete():
    _saved_chat()
    assert memory.rename_chat("chat_1", "Renamed")
    assert memory.load_chat("chat_1")["title"] == "Renamed"
    assert memory.delete_chat("chat_1")
    assert not memory.delete_chat("chat_1")
    assert not memory.rename_chat("chat_1", "x")


def test_exports(temp_dirs):
    _saved_chat()
    assert memory.export_chat_json("chat_1")
    assert memory.export_chat_markdown("chat_1")

    markdown = (temp_dirs[1] / "chat_1.md").read_text(encoding="utf-8")
    assert markdown.startswith("# First")
    assert "## Assistant" in markdown
    assert not memory.export_chat_json("missing")
