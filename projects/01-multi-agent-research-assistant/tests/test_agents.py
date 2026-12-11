from types import SimpleNamespace
from unittest.mock import MagicMock

import agents.orchestrator as orchestrator
import agents.planner as planner
import agents.search as search
import agents.summarizer as summarizer


def fake_llm(reply):
    llm = MagicMock()
    llm.invoke.return_value = SimpleNamespace(content=reply)
    return llm


FAKE_RESULTS = {
    "results": [
        {"title": "Paper A", "url": "https://a.example", "content": "Finding A"},
        {"title": "Paper B", "url": "https://b.example", "content": "Finding B"},
    ]
}


def test_planner_writes_plan_and_sends_query(monkeypatch):
    llm = fake_llm("1. Define scope\n2. Find sources")
    monkeypatch.setattr(planner, "get_llm", lambda: llm)

    state = planner.planner_agent({"query": "AI in healthcare"})

    assert state["plan"].startswith("1. Define scope")
    prompt = llm.invoke.call_args.args[0]
    assert "AI in healthcare" in prompt
    assert "research planning expert" in prompt


def test_search_formats_results_and_collects_sources(monkeypatch):
    monkeypatch.setattr(search, "search_web", lambda query: FAKE_RESULTS)

    state = search.search_agent({"query": "AI in healthcare"})

    assert state["sources"] == [
        {"title": "Paper A", "url": "https://a.example"},
        {"title": "Paper B", "url": "https://b.example"},
    ]
    assert "Finding A" in state["search_results"]
    assert "Title: Paper B" in state["search_results"]


def test_search_handles_missing_fields(monkeypatch):
    monkeypatch.setattr(search, "search_web", lambda query: {"results": [{}]})

    state = search.search_agent({"query": "x"})

    assert state["sources"] == [{"title": "", "url": ""}]


def test_summarizer_uses_search_results(monkeypatch):
    llm = fake_llm("# Executive Summary\nAll good.")
    monkeypatch.setattr(summarizer, "get_llm", lambda: llm)

    state = summarizer.summarizer_agent(
        {"query": "AI in healthcare", "search_results": "Finding A"}
    )

    assert state["summary"].startswith("# Executive Summary")
    prompt = llm.invoke.call_args.args[0]
    assert "Finding A" in prompt
    assert "Executive Summary" in prompt


def test_graph_runs_planner_search_summarizer_in_order(monkeypatch):
    calls = []

    def fake_planner(state):
        calls.append("planner")
        return {**state, "plan": "plan"}

    def fake_search(state):
        calls.append("search")
        return {**state, "search_results": "results", "sources": []}

    def fake_summarizer(state):
        calls.append("summarizer")
        return {**state, "summary": "report"}

    monkeypatch.setattr(orchestrator, "planner_agent", fake_planner)
    monkeypatch.setattr(orchestrator, "search_agent", fake_search)
    monkeypatch.setattr(orchestrator, "summarizer_agent", fake_summarizer)

    result = orchestrator.build_graph().invoke({"query": "topic"})

    assert calls == ["planner", "search", "summarizer"]
    assert result["summary"] == "report"


def test_timed_runner_returns_state_and_elapsed(monkeypatch):
    monkeypatch.setattr(
        orchestrator, "planner_agent", lambda state: {**state, "plan": "p"}
    )

    state, elapsed = orchestrator.run_planner({"query": "topic"})

    assert state["plan"] == "p"
    assert elapsed >= 0
