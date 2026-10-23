import pytest

from ceviri_bellegi.data import clean_pairs, make_splits, read_jsonl, read_moses_zip, write_jsonl


def test_read_moses_zip_keeps_alignment(moses_zip):
    pairs = read_moses_zip(moses_zip, "en", "tr")
    assert len(pairs) == 17
    assert pairs[-1][1].startswith("Metnin")  # U+2028 satırı bölmemeli


def test_clean_pairs_reasons(moses_zip):
    kept, stats = clean_pairs(read_moses_zip(moses_zip, "en", "tr"), "en", "tr")
    assert stats["ses_etiketi"] == 1
    assert stats["tekrar"] == 1
    assert stats["uzunluk"] >= 1
    assert stats["cevrilmemis"] == 0  # "Khan Academy" uzunluk filtresine takılır
    assert stats["kalan"] == len(kept) == 13
    assert stats["toplam"] == sum(v for k, v in stats.items() if k not in ("toplam", "kalan")) + len(kept)


def test_clean_pairs_untranslated():
    _, stats = clean_pairs([("This line was not translated.", "This line was not translated.")], "en", "tr")
    assert stats["cevrilmemis"] == 1


def test_make_splits_disjoint(pairs):
    memory, test, xling = make_splits(pairs, memory_size=8, n_queries=3, seed=1)
    assert len(memory) == 8 and len(test) == 3 and len(xling) == 3
    assert not {m["src"] for m in memory} & {t["src"] for t in test}
    assert all(0 <= i < 8 for i in xling)
    assert make_splits(pairs, 8, 3, seed=1) == (memory, test, xling)


def test_make_splits_too_small(pairs):
    with pytest.raises(ValueError):
        make_splits(pairs, memory_size=20, n_queries=5, seed=0)


def test_jsonl_roundtrip(tmp_path):
    rows = [{"src": "a", "tgt": "ğüşıöç"}]
    write_jsonl(tmp_path / "x.jsonl", rows)
    assert read_jsonl(tmp_path / "x.jsonl") == rows
