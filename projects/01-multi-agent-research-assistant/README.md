# Multi-Agent Research Assistant

Type a topic, get a structured research report with sources, downloadable as a PDF. Three agents (planner, web search, summarizer) run as a LangGraph workflow.

**Live demo:** https://devesh-research-assistant.streamlit.app/

## Problem

A plain chatbot answers from its training data, which is stale and comes without sources. A research request needs current information, a clear structure and links the reader can check.

## Demo

Open the [live app](https://devesh-research-assistant.streamlit.app/), enter a topic such as *Future of small language models*, and pick an execution mode. The report appears with its sources and a **Download Report as PDF** button.

## How it works

```mermaid
flowchart LR
    U[User topic] --> P[Planner agent<br/>gpt-4o-mini]
    P --> S[Search agent<br/>Tavily, top 5 results]
    S --> M[Summarizer agent<br/>gpt-4o-mini]
    M --> R[Report + sources]
    R --> PDF[PDF export<br/>ReportLab]
```

- The three agents are nodes in a LangGraph `StateGraph` that share one typed state (`query`, `plan`, `search_results`, `sources`, `summary`).
- The **planner** breaks the topic into a numbered list of research tasks.
- The **search** agent calls Tavily and keeps each result's title, URL and content. The URLs become the report's source list.
- The **summarizer** writes a fixed-structure report: executive summary, key findings, trends, risks, outlook and references. It is told to use only the search results and not to invent facts.
- Two execution modes: the compiled LangGraph graph, or the same agents run one at a time with per-agent timings, which is useful for seeing where latency goes.
- Prompts live in `prompts/*.txt`, so they can be changed without touching code.

## Stack

Python, LangGraph, LangChain (OpenAI), gpt-4o-mini, Tavily Search API, Streamlit, ReportLab, pytest.

## Results

- Deployed on Streamlit Community Cloud. A report typically takes a few seconds per agent, and Direct mode shows the exact timing for each.
- `tests/` covers every agent, the graph's execution order and the PDF export. The LLM and Tavily are mocked, so the tests need no API keys and run in CI.

## Run it locally

```powershell
cd projects/01-multi-agent-research-assistant
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
copy .env.example .env   # then add your OpenAI and Tavily keys
streamlit run app.py
pytest
```

## What I'd do next

- Feed the planner's tasks into search: run one Tavily query per task instead of one query for the whole topic. Right now the plan is generated but search uses the original query.
- Add a critic node that checks each claim in the report against the retrieved sources and loops back when support is missing.
- Run the agents' calls in parallel and cache search results to cut latency and cost.
- Score reports on a small topic set (source coverage, unsupported-claim rate) so prompt changes can be compared.
