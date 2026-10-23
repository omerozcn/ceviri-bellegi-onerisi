"""İki deney:

1. Diller arası çift bulma (xling): İngilizce altyazı tümcesi sorgu olarak
   verilir, bellekteki Türkçe tümceler arasında doğru çevirisi aranır.
   Ölçüt: doğru çeviri çiftinin ilk 1/5/10 sonuçta bulunması (Recall@k) ve MRR.
2. Çeviri belleği önerisi (tm): bellekte bulunmayan yeni bir İngilizce tümce
   için bellekteki benzer İngilizce tümceler bulunur, Türkçe çevirileri öneri
   olarak sunulur. Ölçüt: önerinin başvuru çevirisine chrF benzerliği ve
   kaynak tarafı bulanık eşleşme oranı.
"""

from __future__ import annotations

import csv
import re
import time
from pathlib import Path

import numpy as np

from .data import write_jsonl
from .metrics import chrf, fuzzy_match, gold_ranks, mrr, recall_at
from .paths import SRC_LANG, TGT_LANG
from .retrievers import build_retriever

DEFAULT_METHODS = [
    "random",
    "bm25",
    "char_tfidf",
    "dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
    "dense:sentence-transformers/LaBSE",
]
RECALL_KS = (1, 5, 10)


def safe_name(spec: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", spec)


def write_csv(path: Path, rows: list[dict]) -> None:
    """Satırları yöntem adına göre günceller; dosyadaki diğer yöntemler korunur."""
    merged = {}
    if path.exists():
        with open(path, encoding="utf-8") as f:
            merged = {row["yontem"]: row for row in csv.DictReader(f)}
    merged.update({row["yontem"]: row for row in rows})
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(merged.values())


def run_xling(memory: list[dict], query_ids: list[int], methods: list[str],
              results_dir: Path, artifacts_dir: Path, depth: int = 100) -> list[dict]:
    docs = [m["tgt"] for m in memory]
    queries = [memory[i]["src"] for i in query_ids]
    gold = np.array(query_ids)
    rows = []
    for spec in methods:
        print(f"[xling] {spec}")
        retriever = build_retriever(spec, cache_dir=artifacts_dir / "embeddings")
        start = time.perf_counter()
        retriever.fit(docs, TGT_LANG)
        pred_ids, pred_scores = retriever.search(queries, SRC_LANG, k=depth)
        elapsed = time.perf_counter() - start
        ranks = gold_ranks(pred_ids, gold)
        row = {"yontem": spec}
        row.update({f"R@{k}": round(recall_at(ranks, k), 4) for k in RECALL_KS})
        row[f"MRR@{depth}"] = round(mrr(ranks), 4)
        row["sure_sn"] = round(elapsed, 1)
        rows.append(row)
        print("   ", row)
        write_jsonl(artifacts_dir / "predictions" / f"xling_{safe_name(spec)}.jsonl", [
            {"query": queries[q], "gold_id": int(gold[q]), "gold_tgt": memory[gold[q]]["tgt"],
             "gold_rank": int(ranks[q]),
             "top5": [{"id": int(i), "score": float(s), "tgt": memory[i]["tgt"]}
                      for i, s in zip(pred_ids[q, :5], pred_scores[q, :5])]}
            for q in range(len(queries))
        ])
    write_csv(results_dir / "xling_metrics.csv", rows)
    return rows


def run_tm(memory: list[dict], test: list[dict], methods: list[str],
           results_dir: Path, artifacts_dir: Path, k: int = 5,
           fuzzy_threshold: float = 0.7) -> list[dict]:
    docs = [m["src"] for m in memory]
    queries = [t["src"] for t in test]
    rows = []
    for spec in methods:
        print(f"[tm] {spec}")
        retriever = build_retriever(spec, cache_dir=artifacts_dir / "embeddings")
        start = time.perf_counter()
        retriever.fit(docs, SRC_LANG)
        pred_ids, pred_scores = retriever.search(queries, SRC_LANG, k=k)
        elapsed = time.perf_counter() - start
        records, top1_chrf, best_chrf, fuzzy = [], [], [], []
        for q, item in enumerate(test):
            suggestions = [memory[i] for i in pred_ids[q]]
            scores = [chrf(s["tgt"], item["tgt"]) for s in suggestions]
            match = fuzzy_match(item["src"], suggestions[0]["src"])
            top1_chrf.append(scores[0])
            best_chrf.append(max(scores))
            fuzzy.append(match)
            records.append({
                "query": item["src"], "ref_tgt": item["tgt"], "fuzzy_top1": round(match, 3),
                "suggestions": [{"id": s["id"], "score": float(sc), "src": s["src"],
                                 "tgt": s["tgt"], "chrf": round(c, 2)}
                                for s, sc, c in zip(suggestions, pred_scores[q], scores)],
            })
        row = {
            "yontem": spec,
            "chrF_ilk1": round(float(np.mean(top1_chrf)), 2),
            f"chrF_en_iyi{k}": round(float(np.mean(best_chrf)), 2),
            "bulanik_eslesme_ort": round(float(np.mean(fuzzy)), 3),
            f"bulanik_eslesme>={fuzzy_threshold:g}": round(float(np.mean(np.array(fuzzy) >= fuzzy_threshold)), 4),
            "sure_sn": round(elapsed, 1),
        }
        rows.append(row)
        print("   ", row)
        write_jsonl(artifacts_dir / "predictions" / f"tm_{safe_name(spec)}.jsonl", records)
    write_csv(results_dir / "tm_metrics.csv", rows)
    return rows
