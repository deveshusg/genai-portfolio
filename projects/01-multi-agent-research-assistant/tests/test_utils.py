import pytest
from utils.pdf_generator import create_pdf
from utils.prompt_loader import load_prompt


@pytest.mark.parametrize(
    "name", ["planner_prompt.txt", "search_prompt.txt", "summarizer_prompt.txt"]
)
def test_prompts_load(name):
    assert load_prompt(name).strip()


def test_create_pdf_returns_pdf_bytes():
    pdf = create_pdf(
        "# Executive Summary\nLine one\nLine two",
        [{"title": "Source", "url": "https://example.com"}],
    )

    assert pdf.startswith(b"%PDF")
    assert len(pdf) > 500
