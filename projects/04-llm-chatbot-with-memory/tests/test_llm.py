from types import SimpleNamespace

import pytest
import src.llm as llm


def test_error_details_rate_limit():
    details = llm.get_error_details("Error code: 429 - rate_limit_exceeded")
    assert details["title"] == "Model Usage Limit Reached"


@pytest.mark.parametrize(
    "error, title",
    [
        ("413 request_too_large", "Request Too Large"),
        ("401 invalid api key", "Authentication Error"),
        ("Read timeout", "Request Timeout"),
        ("something odd", "Unexpected Error"),
    ],
)
def test_error_details_categories(error, title):
    assert llm.get_error_details(error)["title"] == title


def test_normalize_drops_system_and_empty_messages():
    messages = [
        {"role": "system", "content": "be nice"},
        {"role": "user", "content": "  hi  ", "timestamp": "t"},
        {"role": "assistant", "content": "   "},
        {"role": "assistant", "content": "hello"},
    ]
    assert llm.normalize_messages(messages) == [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": "hello"},
    ]


def _chat(n, summary=""):
    roles = ["user", "assistant"]
    return {
        "messages": [{"role": roles[i % 2], "content": f"m{i}"} for i in range(n)],
        "summary": summary,
    }


def test_short_chat_is_sent_in_full(monkeypatch):
    monkeypatch.setattr(llm, "SUMMARY_TRIGGER_MESSAGES", 20)
    context = llm.build_context_for_llm(_chat(5))
    assert len(context) == 5


def test_long_chat_uses_summary_plus_recent_messages(monkeypatch):
    monkeypatch.setattr(llm, "SUMMARY_TRIGGER_MESSAGES", 20)
    monkeypatch.setattr(llm, "MAX_HISTORY_MESSAGES", 10)

    context = llm.build_context_for_llm(_chat(30, summary="user likes RAG"))

    assert context[0] == {
        "role": "system",
        "content": "Conversation Summary:\nuser likes RAG",
    }
    assert [m["content"] for m in context[1:]] == [f"m{i}" for i in range(20, 30)]


def test_summary_refreshes_only_every_trigger_messages(monkeypatch):
    monkeypatch.setattr(llm, "SUMMARY_TRIGGER_MESSAGES", 20)
    calls = []

    def fake_summary(messages, model_name, previous_summary=""):
        calls.append(len(messages))
        return f"summary of {len(messages)}"

    monkeypatch.setattr(llm, "generate_summary", fake_summary)

    chat = _chat(19)
    llm.update_summary_if_needed(chat, "m")
    assert calls == []

    chat = _chat(20)
    llm.update_summary_if_needed(chat, "m")
    assert chat["summary"] == "summary of 20"
    assert chat["last_summary_count"] == 20

    chat["messages"] += _chat(19)["messages"]
    llm.update_summary_if_needed(chat, "m")
    assert calls == [20]

    chat["messages"].append({"role": "user", "content": "x"})
    llm.update_summary_if_needed(chat, "m")
    assert calls == [20, 40]


def test_summary_failure_keeps_chat(monkeypatch):
    monkeypatch.setattr(llm, "SUMMARY_TRIGGER_MESSAGES", 2)

    def broken(**kwargs):
        raise RuntimeError("down")

    monkeypatch.setattr(llm, "generate_summary", broken)
    chat = _chat(4)
    assert llm.update_summary_if_needed(chat, "m") is chat
    assert chat["summary"] == ""


class FakeCompletions:
    def __init__(self, chunks=None, error=None):
        self.chunks, self.error, self.kwargs = chunks or [], error, None

    def create(self, **kwargs):
        self.kwargs = kwargs
        if self.error:
            raise self.error
        return iter(self.chunks)


def _chunk(text):
    return SimpleNamespace(
        choices=[SimpleNamespace(delta=SimpleNamespace(content=text))]
    )


def _fake_client(completions):
    return SimpleNamespace(chat=SimpleNamespace(completions=completions))


def test_stream_yields_tokens_then_finish(monkeypatch):
    completions = FakeCompletions(chunks=[_chunk("Hi"), _chunk(None), _chunk(" there")])
    monkeypatch.setattr(llm, "client", _fake_client(completions))

    events = list(llm.stream_llm([{"role": "user", "content": "hello"}], "model-x"))

    assert events == [
        {"type": "token", "content": "Hi"},
        {"type": "token", "content": " there"},
        {"type": "finish", "reason": "stop"},
    ]
    assert completions.kwargs["model"] == "model-x"
    assert completions.kwargs["stream"] is True


def test_stream_turns_api_error_into_event(monkeypatch):
    completions = FakeCompletions(error=RuntimeError("429 rate_limit"))
    monkeypatch.setattr(llm, "client", _fake_client(completions))

    events = list(llm.stream_llm([], "model-x"))

    assert len(events) == 1
    assert events[0]["type"] == "model_error"
    assert events[0]["friendly"]["title"] == "Model Usage Limit Reached"
