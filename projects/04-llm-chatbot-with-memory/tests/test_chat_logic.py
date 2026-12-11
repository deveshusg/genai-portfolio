from src.chat_logic import (
    collect_stream,
    conversation_stats,
    feedback_chat_log,
    is_repeat_of_last_user_message,
    last_assistant_index,
    make_chat_title,
    selected_chat_first,
)


def test_short_title_is_kept_whole():
    assert make_chat_title("  explain transformers  ") == "explain transformers"


def test_long_title_is_cut_to_six_words():
    title = make_chat_title("one two three four five six seven eight")
    assert title == "one two three four five six..."


def test_repeat_detection_only_matches_last_user_turn():
    messages = [{"role": "user", "content": "hi"}]
    assert is_repeat_of_last_user_message(messages, "hi")
    assert not is_repeat_of_last_user_message(messages, "hello")
    assert not is_repeat_of_last_user_message([], "hi")
    assert not is_repeat_of_last_user_message(
        [{"role": "assistant", "content": "hi"}], "hi"
    )


def test_collect_stream_joins_tokens_and_keeps_finish_reason():
    events = [
        {"type": "token", "content": "Hel"},
        {"type": "token", "content": "lo"},
        {"type": "finish", "reason": "stop"},
    ]
    assert collect_stream(iter(events)) == ("Hello", "stop")


def test_collect_stream_ignores_errors():
    events = [{"type": "model_error", "error": "boom"}]
    assert collect_stream(iter(events)) == ("", None)


def test_last_assistant_index():
    messages = [
        {"role": "user"},
        {"role": "assistant"},
        {"role": "user"},
    ]
    assert last_assistant_index(messages) == 1
    assert last_assistant_index([{"role": "user"}]) is None


def test_conversation_stats():
    chat = {
        "messages": [
            {"role": "user"},
            {"role": "assistant"},
            {"role": "user"},
        ]
    }
    assert conversation_stats(chat) == {"total": 3, "user": 2, "assistant": 1}


def test_selected_chat_moves_to_top():
    chats = [{"chat_id": "a"}, {"chat_id": "b"}, {"chat_id": "c"}]
    ordered = selected_chat_first(chats, "b")
    assert [c["chat_id"] for c in ordered] == ["b", "a", "c"]
    assert selected_chat_first(chats, None) == chats


def test_feedback_log_keeps_last_messages():
    messages = [{"role": "user", "content": str(i)} for i in range(25)]
    log = feedback_chat_log(messages)
    assert log.startswith("USER: 5")
    assert log.endswith("USER: 24")
