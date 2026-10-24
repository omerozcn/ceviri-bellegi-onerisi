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
