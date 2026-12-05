from retrieval.metrics import evaluate, load_queries

BASELINE, MARGIN = 0.887, 0.02


def test_recall_at_10_gate(retriever):
    r = evaluate(retriever, load_queries("visible.jsonl"), k=10)
    assert r.recall >= BASELINE - MARGIN, (
        f"Recall@10 fell to {r.recall:.3f}, below {BASELINE} - {MARGIN}. "
        f"Run `python -m retrieval.report --misses` to see which queries broke."
    )
