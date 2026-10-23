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

    report = build_report(results, artifacts, n_examples=2)
    text = report.read_text(encoding="utf-8")
    assert "Deney 1" in text and "Deney 2" in text
    assert (results / "xling_recall.png").exists() and (results / "tm_chrf.png").exists()
    with open(results / "tm_metrics.csv", encoding="utf-8") as f:
        assert len(list(csv.DictReader(f))) == 3
