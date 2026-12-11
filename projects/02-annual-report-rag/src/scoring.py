"""Scoring rules for the evaluation set. Deterministic: no LLM judge."""

import re


def normalize(text):
    """Lower-case, drop thousands separators and the rupee sign, collapse spaces."""
    text = str(text).lower().replace("\u20b9", " ")
    text = re.sub(r"(?<=\d),(?=\d)", "", text)
    return re.sub(r"\s+", " ", text).strip()


def retrieval_hit(evidence, chunks):
    """True if the evidence snippet appears in any retrieved chunk."""
    needle = normalize(evidence)
    return any(needle in normalize(chunk) for chunk in chunks)


def answer_correct(answer, keywords):
    """True if every keyword group is in the answer.

    keywords is a ';'-separated list of groups; inside a group, '|' separates
    accepted alternatives. "63,672;crore|cr" needs 63672 and crore or cr.
    """
    text = normalize(answer)
    for group in str(keywords).split(";"):
        options = [normalize(o) for o in group.split("|") if o.strip()]
        if options and not any(option in text for option in options):
            return False
    return True


def summarize(rows):
    """Hit rate and accuracy over a list of result dicts."""
    n = len(rows)
    if n == 0:
        return {
            "questions": 0,
            "retrieval_hit_rate": None,
            "answer_in_context_rate": None,
            "answer_accuracy": None,
        }
    hits = sum(bool(r["retrieval_hit"]) for r in rows)
    in_context = sum(bool(r.get("answer_in_context")) for r in rows)
    scored = [r for r in rows if r.get("answer_correct") is not None]
    correct = sum(bool(r["answer_correct"]) for r in scored)
    return {
        "questions": n,
        "retrieval_hit_rate": hits / n,
        "answer_in_context_rate": in_context / n,
        "answer_accuracy": correct / len(scored) if scored else None,
    }
