import pytest

from retrieval.metrics import evaluate, load_queries
from retrieval.text import tok_stem, tok_words


def test_words_tokenizer_handles_bangla_digits_and_punctuation():
    assert tok_words("১৫ ডিসেম্বর,") == ["15", "ডিসেম্বর"]
    assert tok_stem("পরীক্ষার") == ["পরীক্ষা"]


def test_banglish_midterm_question_finds_the_revised_notice(retriever):
    top3 = [h["doc_id"] for h in retriever.search("CSE 4115 midterm kobe", user_role="student", k=3)]
    assert "IIT-2026-117" in top3


@pytest.mark.skip(reason="example: set MIN for your slice, then delete this line")
def test_bangla_slice_does_not_get_worse(retriever):
    MIN = 0.90
    bangla = [q for q in load_queries("visible.jsonl") if q["slice"] == "bangla"]
    assert evaluate(retriever, bangla, k=10).recall >= MIN


def test_partly_replaced_notice_stays_findable(retriever):
    top10 = [h["doc_id"] for h in retriever.search("CSE 4101 midterm date", user_role="student", k=10)]
    assert "IIT-2026-088" in top10


def test_date_slice_does_not_get_worse(retriever):
    MIN = 0.90
    dates = [q for q in load_queries("visible.jsonl") if q["slice"] == "date"]
    assert evaluate(retriever, dates, k=10).recall >= MIN
