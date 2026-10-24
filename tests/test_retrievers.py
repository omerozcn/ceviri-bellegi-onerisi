import numpy as np
import pytest

from ceviri_bellegi.metrics import fuzzy_match, gold_ranks, mrr, recall_at
from ceviri_bellegi.retrievers import BM25Retriever, CharTfidfRetriever, build_retriever, top_k


def test_top_k_breaks_ties_by_index():
    ids, scores = top_k(np.array([[0.0, 0.5, 0.0, 0.0, 0.5]]), 3)
    assert ids.tolist() == [[1, 4, 0]]
    assert scores.tolist() == [[0.5, 0.5, 0.0]]


def test_top_k_sorted():
    ids, scores = top_k(np.array([[0.1, 0.9, 0.5, 0.7]]), 3)
    assert ids.tolist() == [[1, 3, 2]]
    assert scores.tolist() == [[0.9, 0.7, 0.5]]


@pytest.mark.parametrize("cls", [BM25Retriever, CharTfidfRetriever])
def test_monolingual_search_finds_closest(cls, pairs):
    docs = [s for s, _ in pairs]
    retriever = cls().fit(docs, "en")
    ids, _ = retriever.search(["Let's find the area of this square."], "en", k=2)
    assert set(ids[0]) == {0, 1}


def test_crosslingual_char_tfidf_uses_shared_strings(pairs):
    retriever = CharTfidfRetriever().fit([t for _, t in pairs], "tr")
    ids, _ = retriever.search(["Water boils at 100 degrees Celsius."], "en", k=1)
    assert ids[0, 0] == 3


def test_search_batches_match_single_pass(pairs):
    docs = [s for s, _ in pairs]
    retriever = BM25Retriever().fit(docs, "en")
    a, _ = retriever.search(docs, "en", k=3, batch_size=2)
    b, _ = retriever.search(docs, "en", k=3, batch_size=100)
    assert (a == b).all()
    assert (a[:, 0] == np.arange(len(docs))).all()


def test_build_retriever_rejects_unknown():
    with pytest.raises(ValueError):
        build_retriever("nope")


def test_metrics():
    ranks = gold_ranks(np.array([[3, 1, 2], [0, 5, 6], [9, 8, 7]]), np.array([3, 5, 1]))
    assert ranks.tolist() == [1, 2, 0]
    assert recall_at(ranks, 1) == pytest.approx(1 / 3)
    assert recall_at(ranks, 5) == pytest.approx(2 / 3)
    assert mrr(ranks) == pytest.approx((1 + 0.5) / 3)
    assert fuzzy_match("abc", "abc") == 1.0
    long_text = "the same words repeated in a long subtitle line " * 6  # 200 karakterden uzun
    assert fuzzy_match(long_text, long_text + "x") > 0.99
