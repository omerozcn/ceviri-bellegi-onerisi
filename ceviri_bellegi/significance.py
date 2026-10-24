"""Yöntem farkları için eşleştirilmiş bootstrap (kitap, 4.8.4).

İki yöntemin aynı sorgulardaki sonuçları birlikte yeniden örneklenir. Aynı
videodan gelen tümceler bağımsız olmadığı için yeniden örnekleme birimi,
biliniyorsa video, bilinmiyorsa sorgudur. Sonuç bir güven aralığıdır;
bootstrap dağılımından p-değeri okunmaz.
"""

from __future__ import annotations

from itertools import combinations
from pathlib import Path

import numpy as np

from .data import read_jsonl
from .experiments import safe_name, write_csv


def paired_bootstrap(a: np.ndarray, b: np.ndarray, groups: list | None = None,
                     n_resamples: int = 2000, seed: int = 0) -> dict:
    """Ortalama farkı (a - b) ve yüzde 95'lik yüzdelik güven aralığı."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    if a.shape != b.shape or not len(a):
        raise ValueError("İki yöntemin sonuçları aynı sorgulara ait olmalı")
    diff = a - b
    if groups is None:
        units = [np.array([i]) for i in range(len(diff))]
    else:
        index: dict = {}
        for i, g in enumerate(groups):
            index.setdefault(g, []).append(i)
        units = [np.array(v) for v in index.values()]
    rng = np.random.default_rng(seed)
    sums = np.array([diff[u].sum() for u in units])
    sizes = np.array([len(u) for u in units])
    draws = rng.integers(0, len(units), size=(n_resamples, len(units)))
    resampled = sums[draws].sum(axis=1) / sizes[draws].sum(axis=1)
    low, high = np.percentile(resampled, [2.5, 97.5])
    return {"fark": float(diff.mean()), "ga_alt": float(low), "ga_ust": float(high),
            "birim": "video" if groups is not None else "sorgu", "birim_sayisi": len(units)}


def _load(predictions: Path, experiment: str, spec: str) -> tuple[np.ndarray, list | None]:
    records = read_jsonl(predictions / f"{experiment}_{safe_name(spec)}.jsonl")
    if experiment == "xling":
        values = np.array([0 < r["gold_rank"] <= 5 for r in records], dtype=float)
    else:
        values = np.array([r["suggestions"][0]["chrf"] for r in records])
    videos = [r.get("video") for r in records]
    return values, (videos if all(v is not None for v in videos) else None)


METRIC = {"xling": "R@5", "tm": "chrF_ilk1", "tm_video": "chrF_ilk1"}


def compare_methods(predictions: Path, methods: list[str], results_dir: Path,
                    n_resamples: int = 2000, seed: int = 0) -> list[dict]:
    rows = []
    for experiment, metric in METRIC.items():
        available = [m for m in methods
                     if (predictions / f"{experiment}_{safe_name(m)}.jsonl").exists() and m != "random"]
        loaded = {m: _load(predictions, experiment, m) for m in available}
        for first, second in combinations(available, 2):
            (a, groups), (b, _) = loaded[first], loaded[second]
            result = paired_bootstrap(a, b, groups, n_resamples, seed)
            rows.append({"deney": experiment, "olcut": metric, "yontem_a": first, "yontem_b": second,
                         "fark_a_eksi_b": round(result["fark"], 4),
                         "ga95_alt": round(result["ga_alt"], 4), "ga95_ust": round(result["ga_ust"], 4),
                         "sifir_aralikta": result["ga_alt"] <= 0 <= result["ga_ust"],
                         "yeniden_ornekleme_birimi": result["birim"],
                         "birim_sayisi": result["birim_sayisi"]})
    if rows:
        write_csv(results_dir / "bootstrap.csv", rows, key=("deney", "yontem_a", "yontem_b"))
    return rows
