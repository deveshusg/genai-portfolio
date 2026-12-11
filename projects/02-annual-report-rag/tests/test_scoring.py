from src.scoring import answer_correct, normalize, retrieval_hit, summarize


def test_normalize_strips_separators_and_rupee():
    assert normalize("\u20b963,672  Crore") == "63672 crore"
    assert normalize("A,B") == "a,b"


def test_retrieval_hit_ignores_spacing_and_case():
    chunks = ["noise", "Revenue from Operations  63,672 51,262"]
    assert retrieval_hit("revenue from operations 63,672", chunks)
    assert not retrieval_hit("EBITDA 2,482", chunks)


def test_answer_correct_number_written_differently():
    assert answer_correct("Revenue was \u20b963672 crore.", "63,672")


def test_answer_correct_needs_every_group():
    assert answer_correct("CARE AA- (Stable)", "AA-;CARE")
    assert not answer_correct("AA- from ICRA", "AA-;CARE")


def test_answer_correct_accepts_alternatives():
    assert answer_correct("The auditor is SRBC & Co LLP", "S R B C|SRBC")
    assert answer_correct("The board did not recommend a dividend.", "not recommend|did not")


def test_summarize():
    rows = [
        {"retrieval_hit": True, "answer_in_context": True, "answer_correct": True},
        {"retrieval_hit": True, "answer_in_context": True, "answer_correct": False},
        {"retrieval_hit": False, "answer_in_context": False, "answer_correct": None},
        {"retrieval_hit": True, "answer_in_context": False, "answer_correct": True},
    ]
    summary = summarize(rows)
    assert summary["questions"] == 4
    assert summary["retrieval_hit_rate"] == 0.75
    assert summary["answer_in_context_rate"] == 0.5
    assert summary["answer_accuracy"] == 2 / 3


def test_summarize_retrieval_only():
    summary = summarize([{"retrieval_hit": True, "answer_correct": None}])
    assert summary["answer_accuracy"] is None
