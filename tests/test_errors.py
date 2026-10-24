import csv

import pytest

from ceviri_bellegi.data import write_jsonl
from ceviri_bellegi.errors import agreement, cohen_kappa, export_blind, export_failures, read_labels, summarize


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


def test_cohen_kappa_book_example():
    # Kitap 3.9: 20 kararın 17'si aynı; A 10/10, B 9/11 → p_o = 0,85, p_e = 0,50, kappa = 0,70
    first = ["istek"] * 10 + ["diger"] * 10
    second = ["istek"] * 8 + ["diger"] * 2 + ["istek"] + ["diger"] * 9
    observed, expected, kappa = cohen_kappa(first, second)
    assert observed == pytest.approx(0.85)
    assert expected == pytest.approx(0.50)
    assert kappa == pytest.approx(0.70)


def test_blind_copy_and_agreement(tmp_path):
    preds, labels = tmp_path / "p.jsonl", tmp_path / "l.csv"
    _predictions(preds)
    export_failures(preds, labels)
    rows = read_labels(labels)
    rows[0]["tur"], rows[1]["tur"] = "hizalama_hatasi", "model_hatasi"
    with open(labels, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    blind = tmp_path / "ikinci.csv"
    assert export_blind(labels, blind) == 2
    blind_rows = read_labels(blind)
    assert all(r["tur"] == "" for r in blind_rows)  # ilk etiketler görünmemeli

    blind_rows[0]["tur"], blind_rows[1]["tur"] = "hizalama_hatasi", "birden_cok_dogru"
    with open(blind, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(blind_rows[0]))
        writer.writeheader()
        writer.writerows(blind_rows)
    result = agreement(labels, blind, tmp_path / "uyum.csv")
    assert result["ham_uyum"] == 0.5
    assert result["uyusmazliklar"] == {("model_hatasi", "birden_cok_dogru"): 1}


def test_kappa_undefined_when_single_label():
    with pytest.raises(ValueError, match="tanımsız"):
        cohen_kappa(["a", "a"], ["a", "a"])


def test_agreement_requires_same_queries(tmp_path):
    preds, labels = tmp_path / "p.jsonl", tmp_path / "l.csv"
    _predictions(preds)
    export_failures(preds, labels)
    other = tmp_path / "o.csv"
    rows = read_labels(labels)[:1]
    with open(other, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with pytest.raises(ValueError, match="sorgular aynı değil"):
        agreement(labels, other, tmp_path / "u.csv")
