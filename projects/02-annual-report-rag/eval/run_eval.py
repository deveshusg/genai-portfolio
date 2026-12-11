"""Score the RAG pipeline on eval/questions.csv.

    python eval/run_eval.py                    # retrieval + answers (needs OPENAI_API_KEY)
    python eval/run_eval.py --retrieval-only   # no API key needed

Writes eval/results.csv and prints retrieval hit rate and answer accuracy.
"""

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.rag import DEFAULT_PDF, AnnualReportRAG  # noqa: E402
from src.scoring import answer_correct, retrieval_hit, summarize  # noqa: E402


def load_questions(path):
    with open(path, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", default=str(DEFAULT_PDF))
    parser.add_argument("--questions", default=str(ROOT / "eval" / "questions.csv"))
    parser.add_argument("--out", default=str(ROOT / "eval" / "results.csv"))
    parser.add_argument("--k", type=int, default=3)
    parser.add_argument("--retrieval-only", action="store_true")
    args = parser.parse_args()

    if not Path(args.pdf).exists():
        sys.exit(f"PDF not found at {args.pdf}. See data/README.md.")

    client = None
    if not args.retrieval_only:
        from dotenv import load_dotenv
        from openai import OpenAI

        load_dotenv()
        client = OpenAI()

    rag = AnnualReportRAG.from_pdf(args.pdf)
    rows = []
    for q in load_questions(args.questions):
        if client is None:
            answer, chunks = "", rag.retrieve(q["question"], args.k)
            correct = None
        else:
            answer, chunks = rag.answer(q["question"], client, k=args.k)
            correct = answer_correct(answer, q["answer_keywords"])
        hit = retrieval_hit(q["evidence"], chunks)
        in_context = answer_correct(" ".join(chunks), q["answer_keywords"])
        rows.append(
            {
                "id": q["id"],
                "question": q["question"],
                "expected_answer": q["expected_answer"],
                "answer": answer,
                "retrieval_hit": hit,
                "answer_in_context": in_context,
                "answer_correct": correct,
            }
        )
        mark = lambda v: "-" if v is None else ("Y" if v else "N")  # noqa: E731
        print(
            f"[{q['id']:>2}] hit={mark(hit)} in_context={mark(in_context)} "
            f"correct={mark(correct)}  {q['question']}"
        )

    with open(args.out, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    summary = summarize(rows)
    print(f"\nQuestions:          {summary['questions']}")
    print(f"Retrieval hit rate: {summary['retrieval_hit_rate']:.0%} (top-{args.k})")
    print(f"Answer in context:  {summary['answer_in_context_rate']:.0%}")
    if summary["answer_accuracy"] is not None:
        print(f"Answer accuracy:    {summary['answer_accuracy']:.0%}")
    print(f"Per-question results: {args.out}")


if __name__ == "__main__":
    main()
