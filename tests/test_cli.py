"""Komut satırının uçtan uca testi: kullanıcının çalıştırdığı komutlar, sentetik
derlemle ve geçici dizinlerde, README'deki sırayla çalıştırılır."""

import csv
import json
import shutil

import pytest

import ceviri_bellegi.__main__ as cli
from ceviri_bellegi.data import read_jsonl, write_jsonl
from conftest import synthetic_corpus, write_qed_zip

FAST = "random,bm25,char_tfidf"


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    dirs = {name: tmp_path / name for name in ("raw", "processed", "artifacts", "results")}
    monkeypatch.setattr(cli, "RAW_DIR", dirs["raw"])
    monkeypatch.setattr(cli, "PROCESSED_DIR", dirs["processed"])
    monkeypatch.setattr(cli, "ARTIFACTS_DIR", dirs["artifacts"])
    monkeypatch.setattr(cli, "RESULTS_DIR", dirs["results"])
    dirs["raw"].mkdir()
    pairs, videos = synthetic_corpus()
    write_qed_zip(dirs["raw"] / "QED.en-tr.txt.zip", pairs, videos)
    return dirs


def _prepare(workspace):
    cli.main(["prepare", "--memory-size", "30", "--n-queries", "5", "--seed", "1"])


def _write_labels(path, labels):
    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    for row, label in zip(rows, labels):
        row["tur"] = label
        row["matematik"] = "h"
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def test_prepare_writes_splits_and_summary(workspace):
    _prepare(workspace)
    processed, results = workspace["processed"], workspace["results"]
    memory, test = read_jsonl(processed / "memory.jsonl"), read_jsonl(processed / "test.jsonl")
    assert len(memory) == 30 and len(test) == 5
    assert not {m["src"] for m in memory} & {t["src"] for t in test}
    assert all("video" in r for r in memory + test)

    video_memory = read_jsonl(processed / "video_memory.jsonl")
    video_test = read_jsonl(processed / "video_test.jsonl")
    assert not {r["video"] for r in video_memory} & {r["video"] for r in video_test}

    summary = json.loads((results / "veri_ozeti.json").read_text(encoding="utf-8"))
    assert summary["hizalama_birimi"] == 60 and summary["video"] == 10
    assert len(summary["kaynak_sha256"]) == 64
    assert summary["video_ayrimi"]["degerlendirme_videosu"] == 1
    assert summary["paket"] == {"hizalama_birimi": 60, "video": 10, "tumce_en": 60, "tumce_tr": 60,
                                "birden_cok_tumceli_birim": 0}


def test_prepare_is_reproducible(workspace):
    _prepare(workspace)
    first = (workspace["processed"] / "test.jsonl").read_text(encoding="utf-8")
    _prepare(workspace)
    assert (workspace["processed"] / "test.jsonl").read_text(encoding="utf-8") == first


def test_full_run_is_deterministic(workspace):
    """Sıfırdan iki çalıştırma aynı tahminleri, ölçümleri ve güven aralıklarını verir (süreler hariç)."""
    def run():
        for name in ("processed", "artifacts", "results"):
            shutil.rmtree(workspace[name], ignore_errors=True)
        _prepare(workspace)
        cli.main(["evaluate", "--experiment", "all", "--methods", FAST])
        cli.main(["significance", "--methods", FAST, "--resamples", "100"])
        predictions = {p.name: p.read_bytes() for p in (workspace["artifacts"] / "predictions").iterdir()}
        metrics = {}
        for path in workspace["results"].glob("*.csv"):
            with open(path, encoding="utf-8") as f:
                metrics[path.name] = [{k: v for k, v in row.items() if k != "sure_sn"} for row in csv.DictReader(f)]
        return predictions, metrics

    first = run()
    assert len(first[0]) == 9 and set(first[1]) == {"xling_metrics.csv", "tm_metrics.csv",
                                                    "tm_video_metrics.csv", "bootstrap.csv"}
    assert run() == first


def test_full_workflow(workspace, capsys):
    results, artifacts = workspace["results"], workspace["artifacts"]
    _prepare(workspace)

    cli.main(["evaluate", "--experiment", "all", "--methods", FAST])
    for name in ("xling_metrics.csv", "tm_metrics.csv", "tm_video_metrics.csv", "ortam.json"):
        assert (results / name).exists(), name
    with open(results / "xling_metrics.csv", encoding="utf-8") as f:
        assert [r["yontem"] for r in csv.DictReader(f)] == FAST.split(",")

    cli.main(["significance", "--methods", FAST, "--resamples", "100"])
    with open(results / "bootstrap.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    # Rastgele sıralama karşılaştırılmaz: her deneyde yalnız bm25 − char_tfidf
    assert {r["deney"] for r in rows} == {"xling", "tm", "tm_video"}
    assert all({r["yontem_a"], r["yontem_b"]} == {"bm25", "char_tfidf"} for r in rows)
    assert all(r["yeniden_ornekleme_birimi"] == "video" for r in rows)

    cli.main(["report"])
    summary = (results / "sonuclar.md").read_text(encoding="utf-8")
    for heading in ("Deney 1", "Deney 2c", "Eşleştirilmiş bootstrap"):
        assert heading in summary
    # Veriden alınmış tümceler depoya giden sonuç dosyasında bulunmamalı
    memory = read_jsonl(workspace["processed"] / "memory.jsonl")
    assert not any(record["tgt"] in summary for record in memory)
    assert (artifacts / "ornekler.md").exists()

    cli.main(["sample", "-n", "4"])
    sample_path = workspace["processed"] / "elle_kontrol.csv"
    with open(sample_path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 4 and list(rows[0]) == cli.ALIGNMENT_COLUMNS
    with pytest.raises(SystemExit, match="Etiketlenmemiş"):  # boş etiketler sayılmaz
        cli.main(["sample-summary"])
    label_column = "etiket (dogru/kismen/yanlis)"
    for row, label in zip(rows, ["dogru", "dogru", "kismen", "yanlis"]):
        row[label_column] = label
        row["etiketleyen"] = "deneme"
    rows[0]["not"] = "karakter kodlaması bozuk"
    rows[1]["not"] = "Bozuk karakter kodlaması; HTML artığı da var"  # yönergenin eski yazımı
    rows[2]["not"] = "TÜRKÇE KARAKTER KULLANILMAMIŞ"
    with open(sample_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    cli.main(["sample-summary"])
    with open(results / "hizalama_kontrolu.csv", encoding="utf-8") as f:
        counts = {r["olcu"]: int(r["sayi"]) for r in csv.DictReader(f)}
    assert counts["etiket_dogru"] == 2 and counts["etiket_yanlis"] == 1
    assert counts["not_kodlama"] == 2 and counts["not_html_artigi"] == 1
    assert counts["not_turkce_karakter_yok"] == 1 and counts["etiketleyen: deneme"] == 4
    assert counts["toplam"] == 4

    # Etiketlenmiş dosyanın üzerine yazılmaz; yeni örneklem yalnız --force ile çıkar
    with pytest.raises(SystemExit, match="üzerine yazılmadı"):
        cli.main(["sample", "-n", "4"])
    with open(sample_path, encoding="utf-8-sig") as f:
        assert [r[label_column] for r in csv.DictReader(f)] == ["dogru", "dogru", "kismen", "yanlis"]
    cli.main(["sample", "-n", "3", "--force"])
    with open(sample_path, encoding="utf-8-sig") as f:
        assert [r[label_column] for r in csv.DictReader(f)] == ["", "", ""]

    capsys.readouterr()
    cli.main(["suggest", "In lesson 3 part 2 we study interest rates carefully.", "--method", "bm25", "-k", "2"])
    output = capsys.readouterr().out
    assert output.startswith("1. [") and "faiz oranları" in output


def test_errors_workflow(workspace, capsys):
    results, artifacts = workspace["results"], workspace["artifacts"]
    _prepare(workspace)
    cli.main(["evaluate", "--experiment", "xling", "--methods", "random"])

    predictions = read_jsonl(artifacts / "predictions" / "xling_random.jsonl")
    misses = sum(not 0 < r["gold_rank"] <= 5 for r in predictions)
    assert misses > 0

    cli.main(["errors", "export", "--method", "random"])
    labels = artifacts / "hata_etiketleri_random.csv"
    assert _write_labels(labels, ["hizalama_hatasi"] + ["model_hatasi"] * 4) == misses

    cli.main(["errors", "summary", "--method", "random"])
    with open(results / "hata_turleri.csv", encoding="utf-8") as f:
        counts = {r["tur"]: int(r["sayi"]) for r in csv.DictReader(f)}
    assert counts["toplam"] == misses and counts["hizalama_hatasi"] == 1

    cli.main(["errors", "blind", "--method", "random"])
    second = artifacts / "hata_etiketleri_random_ikinci.csv"
    with open(second, encoding="utf-8-sig") as f:
        assert all(r["tur"] == "" for r in csv.DictReader(f))
    with pytest.raises(SystemExit):  # var olan kopyanın üzerine yazılmaz
        cli.main(["errors", "blind", "--method", "random"])

    _write_labels(second, ["hizalama_hatasi"] * misses)
    capsys.readouterr()
    cli.main(["errors", "agreement", "--method", "random"])
    assert "kappa" in capsys.readouterr().out
    assert (results / "etiket_uyumu.csv").exists()


def test_suggest_shows_text_without_leftover_dots(workspace, capsys):
    # Elle yazılmış iki kayıtlık bellek: gösterimde artık noktalar atılır, bellek değişmez
    memory_path = workspace["processed"] / "memory.jsonl"
    write_jsonl(memory_path, [
        {"id": 0, "src": "This handwritten test line ends with extra dots.",
         "tgt": "Elle yazılmış bu deneme satırı fazladan noktayla biter. ."},
        {"id": 1, "src": "A second handwritten line about a teapot.",
         "tgt": "Çaydanlık hakkında elle yazılmış ikinci satır."},
    ])
    cli.main(["suggest", "handwritten test line with extra dots", "--method", "bm25", "-k", "1"])
    assert "→ Elle yazılmış bu deneme satırı fazladan noktayla biter.\n" in capsys.readouterr().out
    assert read_jsonl(memory_path)[0]["tgt"].endswith("biter. .")


def test_human_eval_workflow(workspace):
    results, artifacts = workspace["results"], workspace["artifacts"]
    _prepare(workspace)
    cli.main(["evaluate", "--experiment", "tm", "--methods", "bm25"])
    with pytest.raises(SystemExit, match="evaluate"):  # bu yöntemin tahmini yok
        cli.main(["human-eval", "export", "--method", "char_tfidf"])

    cli.main(["human-eval", "export", "--method", "bm25", "-n", "3"])
    path = artifacts / "insan_degerlendirmesi_bm25.csv"
    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 3 and list(rows[0]) == cli.HUMAN_COLUMNS  # skor ve chrF gösterilmez
    with pytest.raises(SystemExit, match="üzerine yazılmadı"):
        cli.main(["human-eval", "export", "--method", "bm25", "-n", "3"])
    with pytest.raises(SystemExit, match="Değerlendirilmemiş"):
        cli.main(["human-eval", "summary", "--method", "bm25"])

    for row, label in zip(rows, ["kullanilabilir", "kismen", "kullanilamaz"]):
        row[cli.HUMAN_COLUMNS[4]] = label
        row["degerlendiren"] = "deneme"
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    cli.main(["human-eval", "summary", "--method", "bm25"])
    with open(results / "insan_degerlendirmesi_bm25.csv", encoding="utf-8") as f:
        summary = {r["olcu"]: r for r in csv.DictReader(f)}
    assert summary["etiket_kismen"]["sayi"] == "1" and summary["toplam"]["sayi"] == "3"
    assert summary["degerlendiren: deneme"]["sayi"] == "3"
    assert summary["toplam"]["ort_chrf_ilk1"] != ""  # sorgular tahmin dosyasıyla eşleşti


def test_human_eval_export_shows_suggestion_as_displayed(workspace):
    from ceviri_bellegi.data import write_jsonl

    write_jsonl(workspace["artifacts"] / "predictions" / "tm_bm25.jsonl", [
        {"query": "Our purple kite rises over seven hills.",
         "suggestions": [{"src": "A purple kite rises over hills. .", "tgt": "Mor uçurtma tepelerin üstünde yükseliyor. .",
                          "chrf": 40.0}]}])
    cli.main(["human-eval", "export", "-n", "1"])
    with open(workspace["artifacts"] / "insan_degerlendirmesi_bm25.csv", encoding="utf-8-sig") as f:
        row = next(csv.DictReader(f))
    assert row["sorgu"] == "Our purple kite rises over seven hills."
    assert row["bellekteki_kaynak"] == "A purple kite rises over hills."
    assert row["oneri"] == "Mor uçurtma tepelerin üstünde yükseliyor."


def test_errors_summary_without_labels_explains(workspace):
    _prepare(workspace)
    with pytest.raises(SystemExit, match="Etiket dosyası yok"):
        cli.main(["errors", "summary", "--method", "random"])


def test_scale_reuses_test_set(workspace):
    _prepare(workspace)  # seed 1; scale seed'i veri özetinden okumalı
    cli.main(["scale", "--sizes", "10,all", "--methods", "bm25"])
    with open(workspace["results"] / "tm_scale.csv", encoding="utf-8") as f:
        sizes = [int(r["bellek"]) for r in csv.DictReader(f)]
    assert sizes == [10, 55]  # 60 çift − 5 değerlendirme tümcesi


def test_scale_rejects_mismatched_test_set(workspace):
    _prepare(workspace)
    with pytest.raises(SystemExit, match="Değerlendirme kümesi"):
        cli.main(["scale", "--sizes", "10", "--methods", "bm25", "--seed", "2"])


def test_prepare_without_data_explains(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "RAW_DIR", tmp_path / "bos")
    (tmp_path / "bos").mkdir()
    with pytest.raises(SystemExit, match="download"):
        cli.main(["prepare"])
