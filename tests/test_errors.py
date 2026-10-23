import csv

import pytest

from ceviri_bellegi.data import write_jsonl
from ceviri_bellegi.errors import export_failures, summarize


def _predictions(path):
    write_jsonl(path, [
        {"query": "a", "gold_tgt": "A", "gold_rank": 1, "top5": [{"tgt": "A"}]},
        {"query": "b", "gold_tgt": "B", "gold_rank": 0, "top5": [{"tgt": "X"}]},
        {"query": "c", "gold_tgt": "C", "gold_rank": 7, "top5": [{"tgt": "Y"}]},
    ])


def test_export_keeps_existing_labels(tmp_path):
    preds, labels = tmp_path / "p.jsonl", tmp_path / "l.csv"
    _predictions(preds)
    assert export_failures(preds, labels) == 2
    rows = list(csv.DictReader(open(labels, encoding="utf-8-sig")))
    assert [r["dogru_sira"] for r in rows] == ["100+", "7"]

    rows[0]["tur"] = "hizalama_hatasi"
    rows[1]["tur"] = "model_hatasi"
    rows[1]["matematik"] = "e"
    with open(labels, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    export_failures(preds, labels)  # yeniden dışa aktarma etiketleri silmemeli

    summary = {r["tur"]: r for r in summarize(labels, tmp_path / "s.csv")}
    assert summary["hizalama_hatasi"]["sayi"] == 1
    assert summary["model_hatasi"]["matematik_icerikli"] == 1
    assert summary["toplam"]["sayi"] == 2


def test_summarize_rejects_unlabeled(tmp_path):
    preds, labels = tmp_path / "p.jsonl", tmp_path / "l.csv"
    _predictions(preds)
    export_failures(preds, labels)
    with pytest.raises(ValueError):
        summarize(labels, tmp_path / "s.csv")


def test_reads_excel_semicolon_csv(tmp_path):
    preds, labels = tmp_path / "p.jsonl", tmp_path / "l.csv"
    _predictions(preds)
    export_failures(preds, labels)
    rows = list(csv.DictReader(open(labels, encoding="utf-8-sig")))
    for row in rows:
        row["tur"] = "yanlis_dil"
    with open(labels, "w", newline="", encoding="utf-8-sig") as f:  # Türkçe Excel biçimi
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=";")
        writer.writeheader()
        writer.writerows(rows)
    summary = {r["tur"]: r for r in summarize(labels, tmp_path / "s.csv")}
    assert summary["yanlis_dil"]["sayi"] == 2
