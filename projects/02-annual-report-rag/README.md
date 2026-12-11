# Annual Report Q&A with RAG, plus an evaluation set

Ask questions about a 485-page company annual report and get answers grounded in the report's own text. The pipeline is scored on 15 questions with known answers.

## Problem

Annual reports are long PDFs, and the figure you need is in a table on page 300. An LLM alone will guess. Retrieval-augmented generation finds the relevant passages first and makes the model answer from them only. Without measurement, though, you can't tell a lucky answer from a working system, so this project includes a small evaluation set.

## Demo

`annual_report_rag.ipynb` runs end to end on the AWL Agri Business (formerly Adani Wilmar) FY2024-25 annual report. Example from the notebook:

> **Q:** What was total revenue in 2024 for the standalone business?
> **A:** The total revenue for the standalone business in 2024 was ₹49,099.77 crore.

## How it works

```mermaid
flowchart LR
    PDF[Annual report PDF<br/>485 pages] --> X[pypdf text extraction]
    X --> C[1,000-character chunks<br/>~1,350 chunks]
    C --> E[MiniLM embeddings<br/>all-MiniLM-L6-v2]
    E --> I[(FAISS index<br/>exact L2)]
    Q[Question] --> QE[Embed question]
    QE --> I
    I --> K[Top-3 chunks]
    K --> L[gpt-4o-mini<br/>answer from context only]
    L --> A[Answer]
```

- Text is pulled from every page with `pypdf` and cut into fixed 1,000-character chunks.
- Chunks are embedded locally with `sentence-transformers/all-MiniLM-L6-v2` (384 dimensions) and stored in an exact FAISS `IndexFlatL2`.
- A question is embedded the same way, and its 3 nearest chunks become the context.
- `gpt-4o-mini` at temperature 0 is told to answer using only that context.
- `src/rag.py` holds the same pipeline as reusable functions, and `eval/run_eval.py` uses it to score the questions in `eval/questions.csv`.

## Stack

Python, pypdf, sentence-transformers, FAISS, OpenAI API (gpt-4o-mini), pandas, pytest.

## Results

`eval/questions.csv` has 15 questions with answers checked against the report: headline financials, segment revenue, leadership, auditor, credit rating, dividend, shareholding and CSR spend. Each question is scored two ways:

- **Retrieval hit (strict):** does one of the top-3 chunks contain the exact passage that holds the answer?
- **Answer in context (lenient):** does the answer's key figure or name appear anywhere in the top-3 chunks? This is the ceiling for answer accuracy: the model can't answer correctly from context it never sees.
- **Answer correct:** does the model's answer contain the key figure or name? This is a deterministic keyword check with numbers normalised, not an LLM judge.

| Metric (top-3 retrieval) | Score |
|---|---|
| Retrieval hit rate (strict) | **40%** (6 of 15) |
| Answer present in retrieved context | **67%** (10 of 15) |
| Answer accuracy (gpt-4o-mini) | run `python eval/run_eval.py` with an OpenAI key |

**What the numbers say:** headline figures that sit in summary pages (revenue, PAT, ROE, OFS shareholding) are found. Figures that only live in financial-statement tables (standalone revenue, segment revenue) and one-line facts buried in governance sections (auditor, credit rating, CSR spend) are missed. Fixed 1,000-character chunks cut tables mid-row, and a 384-dimension MiniLM embedding doesn't match "statutory auditors" to a block of names well. This is the baseline the next steps below are meant to improve.

Per-question results are written to `eval/results.csv`.

## Run it locally

```powershell
cd projects/02-annual-report-rag
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python download_data.py --from "C:\path\to\AWL annual report FY2024-25.pdf"   # see data/README.md
copy .env.example .env   # add OPENAI_API_KEY
python eval/run_eval.py --retrieval-only   # no API key needed
python eval/run_eval.py                    # full run with answers
pytest
```

## What I'd do next

- Chunk on page and paragraph boundaries with some overlap, and keep page numbers so each answer can cite its page.
- Add hybrid retrieval (BM25 plus embeddings), because exact figures and names are where pure embeddings miss.
- Extract financial tables separately, since flattened table text loses its row and column labels.
- Grow the evaluation set to 50+ questions and add an LLM-judge score next to the keyword check.
