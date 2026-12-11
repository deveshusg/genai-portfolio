import csv
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from src.rag import build_prompt, chunk_text

QUESTIONS = Path(__file__).resolve().parent.parent / "eval" / "questions.csv"


def test_chunks_cover_text_without_overlap():
    text = "x" * 2500
    chunks = chunk_text(text, 1000)
    assert [len(c) for c in chunks] == [1000, 1000, 500]
    assert "".join(chunks) == text


def test_prompt_restricts_model_to_context():
    prompt = build_prompt(["chunk one", "chunk two"], "What is revenue?")
    assert "ONLY" in prompt
    assert "chunk one\n\nchunk two" in prompt
    assert prompt.rstrip().endswith("What is revenue?")


def test_question_file_is_complete():
    with open(QUESTIONS, newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    assert len(rows) == 15
    for row in rows:
        assert row["question"] and row["expected_answer"]
        assert row["answer_keywords"] and row["evidence"]


class KeywordEmbedder:
    """Tiny stand-in for MiniLM: one dimension per vocabulary word."""

    vocab = ["revenue", "auditor", "dividend", "employees"]

    def encode(self, texts, convert_to_numpy=True):
        return np.array(
            [[float(word in t.lower()) for word in self.vocab] for t in texts],
            dtype="float32",
        )


def test_retrieve_and_answer_with_fakes():
    pytest.importorskip("faiss")
    from src.rag import AnnualReportRAG

    chunks = [
        "Revenue grew to 63,672 crore.",
        "The auditor is S R B C.",
        "No dividend was recommended.",
    ]
    rag = AnnualReportRAG(chunks, embedding_model=KeywordEmbedder())

    assert rag.retrieve("Who is the auditor?", k=1) == ["The auditor is S R B C."]

    sent = {}

    def create(**kwargs):
        sent.update(kwargs)
        message = SimpleNamespace(content="S R B C & Co. LLP")
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    answer, retrieved = rag.answer("Who is the auditor?", client, k=1)

    assert answer == "S R B C & Co. LLP"
    assert retrieved == ["The auditor is S R B C."]
    assert sent["model"] == "gpt-4o-mini" and sent["temperature"] == 0
