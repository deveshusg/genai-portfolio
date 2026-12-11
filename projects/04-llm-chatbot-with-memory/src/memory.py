"""Conversation persistence as one JSON file per chat, plus JSON/Markdown export."""

import json
import shutil
from datetime import datetime
from pathlib import Path

from src.prompts import DEFAULT_SYSTEM_PROMPT

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONVERSATIONS_DIR = PROJECT_ROOT / "data" / "conversations"
EXPORTS_DIR = PROJECT_ROOT / "data" / "exports"

CONVERSATIONS_DIR.mkdir(parents=True, exist_ok=True)
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)


def _chat_path(chat_id):
    return CONVERSATIONS_DIR / f"{chat_id}.json"


def create_chat(model_name):
    timestamp = datetime.now()
    return {
        "chat_id": timestamp.strftime("chat_%Y%m%d_%H%M%S"),
        "title": "New Chat",
        "model": model_name,
        "created_at": timestamp.isoformat(),
        "updated_at": timestamp.isoformat(),
        "system_prompt": DEFAULT_SYSTEM_PROMPT,
        "summary": "",
        "last_summary_count": 0,
        "last_finish_reason": None,
        "messages": [],
    }


def save_chat(chat_data):
    chat_data["updated_at"] = datetime.now().isoformat()
    with open(_chat_path(chat_data["chat_id"]), "w", encoding="utf-8") as file:
        json.dump(chat_data, file, indent=4, ensure_ascii=False)


def load_chat(chat_id):
    chat_file = _chat_path(chat_id)
    if not chat_file.exists():
        return None
    with open(chat_file, "r", encoding="utf-8") as file:
        return json.load(file)


def list_chats():
    """Metadata for every saved chat, most recently updated first."""
    chats = []
    for file in CONVERSATIONS_DIR.glob("*.json"):
        try:
            with open(file, "r", encoding="utf-8") as handle:
                chat = json.load(handle)
            chats.append(
                {
                    "chat_id": chat["chat_id"],
                    "title": chat["title"],
                    "model": chat["model"],
                    "updated_at": chat["updated_at"],
                }
            )
        except Exception:
            continue
    chats.sort(key=lambda item: item["updated_at"], reverse=True)
    return chats


def rename_chat(chat_id, new_title):
    chat = load_chat(chat_id)
    if chat is None:
        return False
    chat["title"] = new_title
    save_chat(chat)
    return True


def delete_chat(chat_id):
    chat_file = _chat_path(chat_id)
    if chat_file.exists():
        chat_file.unlink()
        return True
    return False


def export_chat_json(chat_id):
    source_file = _chat_path(chat_id)
    if not source_file.exists():
        return False
    shutil.copy2(source_file, EXPORTS_DIR / f"{chat_id}.json")
    return True


def export_chat_markdown(chat_id):
    chat = load_chat(chat_id)
    if chat is None:
        return False
    with open(EXPORTS_DIR / f"{chat_id}.md", "w", encoding="utf-8") as file:
        file.write(f"# {chat['title']}\n\n")
        file.write(f"Model: {chat['model']}\n\n")
        file.write(f"Created: {chat['created_at']}\n\n")
        file.write("---\n\n")
        for message in chat["messages"]:
            file.write(f"## {message['role'].title()}\n\n")
            file.write(f"{message['content']}\n\n")
    return True
