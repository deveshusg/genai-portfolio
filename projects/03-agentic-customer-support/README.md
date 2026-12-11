# Agentic Customer Support with LangGraph

A LangGraph workflow that routes a support question to the right specialist agent, retrieves matching knowledge-base entries and answers from them only.

## Problem

Support questions span different domains (IT access, products, HR policy), and one generic prompt over everything mixes them up. Routing each question to a specialist and grounding the answer in a knowledge base keeps answers on-topic and traceable.

## Demo

`customer_support_langgraph.ipynb` builds the graph and runs three questions, one per route:

| Question | Route | Answer |
|---|---|---|
| How can I get access to Mudbox? | technical | To get access to Mudbox, you need to obtain manager approval. |
| What is our budget product line? | product | The budget product line is called BasicPlus. |
| What is the sabbatical policy? | hr | Employees may take a sabbatical after five years. |

## How it works

```mermaid
flowchart TD
    START([Question]) --> R{Router agent<br/>keyword rules}
    R -- server / access / vpn --> T[Technical agent]
    R -- product / pricing / budget --> P[Product agent]
    R -- anything else --> H[HR agent]
    T --> KB[(FAISS knowledge base<br/>MiniLM embeddings)]
    P --> KB
    H --> KB
    KB --> QA[QA agent<br/>gpt-4o-mini, context only]
    QA --> END([Answer + history])
```

- State is a `TypedDict` holding the question, category, retrieved context, answer and a history list.
- The **router** sends the question to one of three branches with LangGraph conditional edges.
- Each **specialist** embeds the question with MiniLM and pulls the 2 nearest entries from a FAISS index.
- The **QA agent** answers with gpt-4o-mini at temperature 0, using only the retrieved context, and appends the turn to the history.
- The knowledge base is a small in-memory set of example policies, so the notebook runs in seconds.

## Stack

Python, LangGraph, OpenAI API (gpt-4o-mini), sentence-transformers, FAISS.

## Results

All three test questions were routed correctly and answered exactly from the knowledge base (table above).

## Run it locally

```powershell
cd projects/03-agentic-customer-support
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt notebook
copy .env.example .env   # add OPENAI_API_KEY
jupyter notebook customer_support_langgraph.ipynb
```

## What I'd do next

- Give each specialist its own index. Today all three search one shared index, so routing changes the path but not what is retrieved.
- Replace the keyword router with an LLM classifier that returns structured output and a confidence score, with a fallback when the question is ambiguous.
- Add a quality-check node that refuses or escalates to a human when the retrieved context doesn't support an answer.
- Keep history across turns with a LangGraph checkpointer, and load the knowledge base from real policy documents.
