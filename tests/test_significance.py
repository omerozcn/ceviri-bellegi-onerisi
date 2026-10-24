import numpy as np
import pytest

from ceviri_bellegi.significance import paired_bootstrap


def test_identical_systems_have_zero_difference():
    a = np.array([1.0, 0.0, 1.0, 1.0])
    result = paired_bootstrap(a, a.copy(), n_resamples=200)
    assert result["fark"] == 0 and result["ga_alt"] == 0 and result["ga_ust"] == 0


def test_clear_difference_excludes_zero():
    rng = np.random.default_rng(1)
    b = rng.random(300)
    result = paired_bootstrap(b + 0.2, b, n_resamples=500)
    assert result["fark"] == pytest.approx(0.2)
    assert result["ga_alt"] > 0


def test_group_resampling_uses_groups_as_units():
    a, b = np.array([1.0, 1.0, 0.0, 0.0]), np.zeros(4)
    result = paired_bootstrap(a, b, groups=["v1", "v1", "v2", "v2"], n_resamples=500)
    assert result["birim"] == "video" and result["birim_sayisi"] == 2
    # Yalnız iki birim var: yeniden örneklemede fark 0, 0,5 ya da 1 olabilir
    assert result["ga_alt"] >= 0 and result["ga_ust"] <= 1


def test_rejects_mismatched_lengths():
    with pytest.raises(ValueError):
        paired_bootstrap(np.ones(3), np.ones(4))


def test_compare_methods_reads_predictions(tmp_path):
    import csv

    from ceviri_bellegi.data import write_jsonl
    from ceviri_bellegi.significance import compare_methods

    predictions = tmp_path / "predictions"
    ranks = {"random": [9, 9, 9, 9], "bm25": [1, 9, 1, 9], "char_tfidf": [1, 1, 1, 9]}
    for method, values in ranks.items():
        write_jsonl(predictions / f"xling_{method}.jsonl",
                    [{"gold_rank": r, "video": None} for r in values])  # video yok → sorgu birimi
    rows = compare_methods(predictions, list(ranks), tmp_path, n_resamples=200)
    assert len(rows) == 1  # rastgele sıralama karşılaştırılmaz
    row = rows[0]
    assert (row["yontem_a"], row["yontem_b"]) == ("bm25", "char_tfidf")
    assert row["fark_a_eksi_b"] == pytest.approx(-0.25)
    assert row["yeniden_ornekleme_birimi"] == "sorgu"
    with open(tmp_path / "bootstrap.csv", encoding="utf-8") as f:
        assert len(list(csv.DictReader(f))) == 1
