"""Uçtan uca duman testi: zip → temizleme → bölme → iki deney → rapor."""

import csv

from ceviri_bellegi.data import clean_pairs, make_splits, read_moses_zip
from ceviri_bellegi.experiments import run_tm, run_xling
from ceviri_bellegi.report import build_report


def test_pipeline(moses_zip, tmp_path):
    cleaned, _ = clean_pairs(read_moses_zip(moses_zip, "en", "tr"), "en", "tr")
    memory, test, xling = make_splits(cleaned, memory_size=9, n_queries=3, seed=0)
    results, artifacts = tmp_path / "results", tmp_path / "artifacts"
    methods = ["random", "bm25", "char_tfidf"]

    xling_rows = run_xling(memory, xling, methods, results, artifacts, depth=9)
    assert all(row["R@10"] == 1.0 for row in xling_rows)  # bellek 9 kayıt, hepsi döner

    tm_rows = run_tm(memory, test, methods, results, artifacts, k=3)
    assert [r["yontem"] for r in tm_rows] == methods

    summary, examples = build_report(results, artifacts, n_examples=2)
    assert examples.parent == artifacts  # veri alıntıları depoya giden results/ altına yazılmamalı
    for path in (summary, examples):
        text = path.read_text(encoding="utf-8")
        assert "Deney 1" in text and "Deney 2" in text
    assert (results / "xling_recall.png").exists() and (results / "tm_chrf.png").exists()
    run_tm(memory, test, ["bm25"], results, artifacts, k=3)  # yeniden çalıştırma diğerlerini silmemeli
    with open(results / "tm_metrics.csv", encoding="utf-8") as f:
        assert [r["yontem"] for r in csv.DictReader(f)] == methods


def test_tm_scale_nested_memories(moses_zip, tmp_path):
    from ceviri_bellegi.experiments import run_tm_scale

    cleaned, _ = clean_pairs(read_moses_zip(moses_zip, "en", "tr"), "en", "tr")
    memory, test, _ = make_splits(cleaned, memory_size=10, n_queries=3, seed=0)
    small, small_test, _ = make_splits(cleaned, memory_size=5, n_queries=3, seed=0)
    assert small_test == test and small == memory[:5]  # aynı seed: aynı test, iç içe bellek

    rows = run_tm_scale(memory, test, ["bm25", "char_tfidf"], [5, 10],
                        tmp_path / "results", tmp_path / "artifacts", k=3)
    assert [(r["yontem"], r["bellek"]) for r in rows] == [
        ("bm25", 5), ("bm25", 10), ("char_tfidf", 5), ("char_tfidf", 10)]
    with open(tmp_path / "results" / "tm_scale.csv", encoding="utf-8") as f:
        assert len(list(csv.DictReader(f))) == 4
    summary, _ = build_report(tmp_path / "results", tmp_path / "artifacts")
    assert "Deney 2b" in summary.read_text(encoding="utf-8")
    assert (tmp_path / "results" / "tm_scale.png").exists()
