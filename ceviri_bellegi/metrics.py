"""Değerlendirme ölçütleri."""

from difflib import SequenceMatcher
from functools import lru_cache

import numpy as np


def gold_ranks(pred_ids: np.ndarray, gold_ids: np.ndarray) -> np.ndarray:
    """Doğru kaydın 1'den başlayan sırası; ilk k sonuçta yoksa 0."""
    hits = pred_ids == np.asarray(gold_ids)[:, None]
    return np.where(hits.any(axis=1), hits.argmax(axis=1) + 1, 0)


def recall_at(ranks: np.ndarray, k: int) -> float:
    return float(np.mean((ranks > 0) & (ranks <= k)))


def mrr(ranks: np.ndarray) -> float:
    return float(np.mean(np.where(ranks > 0, 1.0 / np.maximum(ranks, 1), 0.0)))


@lru_cache(maxsize=1)
def _chrf_metric():
    from sacrebleu.metrics import CHRF
    return CHRF()


def chrf(hypothesis: str, reference: str) -> float:
    return _chrf_metric().sentence_score(hypothesis, [reference]).score


def fuzzy_match(a: str, b: str) -> float:
    """Karakter düzeyinde benzerlik oranı (0-1): 2·M / (|a| + |b|), M ortak blokların
    toplam uzunluğu. Çeviri belleği araçlarındaki 'bulanık eşleşme yüzdesi'ne benzer;
    düzenleme uzaklığı değildir. autojunk kapalıdır: açıkken 200 karakterden uzun
    metinlerde sık karakterler yok sayılır ve oran olduğundan düşük çıkar."""
    return SequenceMatcher(None, a.lower(), b.lower(), autojunk=False).ratio()
