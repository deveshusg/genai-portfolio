# Gen AI Portfolio — Devesh Gupta

I'm a credit risk professional who builds Gen AI applications: multi-agent systems, RAG, chat apps with memory, and fine-tuned models. Two of them are live.

| # | Project | What it does | Stack | Demo |
|---|---|---|---|---|
| 01 | [Multi-agent research assistant](projects/01-multi-agent-research-assistant) | Planner, web-search and summarizer agents turn a topic into a sourced research report with PDF export | LangGraph, OpenAI, Tavily, Streamlit | [Live](https://devesh-research-assistant.streamlit.app/) |
| 02 | [Annual report RAG + evaluation](projects/02-annual-report-rag) | Answers questions about a 485-page annual report, scored on 15 questions with known answers | sentence-transformers, FAISS, OpenAI | Notebook |
| 03 | [Agentic customer support](projects/03-agentic-customer-support) | Routes support questions to specialist agents that answer from a knowledge base | LangGraph, FAISS, OpenAI | Notebook |
| 04 | [LLM chatbot with memory](projects/04-llm-chatbot-with-memory) | Multi-model chat app with rolling summary memory, saved chats and feedback collection | Streamlit, Groq, Google Sheets API | [Live](https://chatbot-devesh.streamlit.app/) |
| 05 | [LoRA fine-tuning](projects/05-lora-fine-tuning) | Fine-tunes Qwen2.5-1.5B with LoRA to write marketing emails (0.14% of weights trained) | Transformers, PEFT, PyTorch | Notebook |
| 06 | [Prompt engineering](projects/06-prompt-engineering) | Compares gpt-4o-mini and Qwen3-32B at turning a business rule into boundary test cases | OpenAI, Groq | Notebook |

![LLM chatbot with memory](projects/04-llm-chatbot-with-memory/assets/project03_chatbot_screenshot.png)

## What's covered

- **Agents and orchestration:** LangGraph state graphs, conditional routing, tool use (web search).
- **Retrieval:** chunking, embeddings, FAISS vector search, grounded prompting, and an evaluation set with retrieval hit rate and answer accuracy.
- **Applications:** streaming chat UIs, context-window management, persistence, error handling, deployment on Streamlit Cloud.
- **Model adaptation:** parameter-efficient fine-tuning with LoRA on a single GPU.
- **Engineering:** modular code, mocked unit tests that run in CI without API keys, `.env`-based secrets.

## Repository layout

```text
projects/   one folder per project, each with its own README, requirements and .env.example
docs/       llm-concepts.md: short notes on the ideas these projects use
```

Each project runs on its own. See its README for setup. Tests run on every push via GitHub Actions.

These projects began as coursework in EXL's Gen AI programme; I've since extended them with tests, evaluation, refactoring and deployment.

## Contact

[LinkedIn](https://www.linkedin.com/in/gupta-devesh/) · [GitHub](https://github.com/deveshusg)
