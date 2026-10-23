"""Komut satırı: python -m ceviri_bellegi <komut>"""

from __future__ import annotations

import argparse
import json

from . import data
from .experiments import DEFAULT_METHODS, run_tm, run_xling
from .paths import ARTIFACTS_DIR, PROCESSED_DIR, RAW_DIR, RESULTS_DIR, SRC_LANG, TGT_LANG
from .report import build_report
from .retrievers import build_retriever


def cmd_download(args):
    path = data.download(RAW_DIR, SRC_LANG, TGT_LANG, force=args.force)
    print(f"Hazır: {path}")


def cmd_prepare(args):
    zips = sorted(RAW_DIR.glob("*.zip"))
    if not zips:
        raise SystemExit(f"{RAW_DIR} içinde zip yok; önce 'download' komutunu çalıştırın.")
    pairs = data.read_moses_zip(zips[0], SRC_LANG, TGT_LANG)
    cleaned, stats = data.clean_pairs(pairs, SRC_LANG, TGT_LANG)
    memory, test, xling_ids = data.make_splits(cleaned, args.memory_size, args.n_queries, args.seed)
    data.write_jsonl(PROCESSED_DIR / "memory.jsonl", memory)
    data.write_jsonl(PROCESSED_DIR / "test.jsonl", test)
    data.write_jsonl(PROCESSED_DIR / "xling_queries.jsonl", [{"memory_id": i} for i in xling_ids])
    summary = {"kaynak": zips[0].name, "temizleme": dict(stats), "bellek": len(memory),
               "test": len(test), "xling_sorgu": len(xling_ids), "seed": args.seed}
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / "veri_ozeti.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def _methods(value: str) -> list[str]:
    return DEFAULT_METHODS if value == "default" else [m.strip() for m in value.split(",") if m.strip()]


def cmd_evaluate(args):
    memory = data.read_jsonl(PROCESSED_DIR / "memory.jsonl")
    methods = _methods(args.methods)
    if args.experiment in ("xling", "all"):
        ids = [r["memory_id"] for r in data.read_jsonl(PROCESSED_DIR / "xling_queries.jsonl")]
        run_xling(memory, ids, methods, RESULTS_DIR, ARTIFACTS_DIR)
    if args.experiment in ("tm", "all"):
        test = data.read_jsonl(PROCESSED_DIR / "test.jsonl")
        run_tm(memory, test, methods, RESULTS_DIR, ARTIFACTS_DIR)


def cmd_report(args):
    for path in build_report(RESULTS_DIR, ARTIFACTS_DIR, args.examples):
        print(f"Yazıldı: {path}")


def cmd_sample(args):
    """Hizalama kalitesini elle incelemek için bellekten rastgele çiftler seçer."""
    import csv
    import random

    memory = data.read_jsonl(PROCESSED_DIR / "memory.jsonl")
    picked = random.Random(args.seed).sample(memory, args.n)
    path = PROCESSED_DIR / "elle_kontrol.csv"
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "ingilizce", "turkce", "etiket (dogru/kismen/yanlis)", "not"])
        writer.writerows([row["id"], row["src"], row["tgt"], "", ""] for row in picked)
    print(f"Yazıldı: {path}")


def cmd_suggest(args):
    memory = data.read_jsonl(PROCESSED_DIR / "memory.jsonl")
    retriever = build_retriever(args.method, cache_dir=ARTIFACTS_DIR / "embeddings")
    retriever.fit([m["src"] for m in memory], SRC_LANG)
    ids, scores = retriever.search([args.text], SRC_LANG, k=args.k)
    for rank, (i, score) in enumerate(zip(ids[0], scores[0]), start=1):
        print(f"{rank}. [{score:.3f}] {memory[i]['src']}\n   → {memory[i]['tgt']}")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m ceviri_bellegi",
                                     description="Eğitim altyazıları için çeviri belleği önerisi")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("download", help="OPUS QED en-tr verisini indir")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_download)

    p = sub.add_parser("prepare", help="Temizle ve bellek/test bölümlerini oluştur")
    p.add_argument("--memory-size", type=int, default=20000)
    p.add_argument("--n-queries", type=int, default=1000)
    p.add_argument("--seed", type=int, default=42)
    p.set_defaults(func=cmd_prepare)

    p = sub.add_parser("evaluate", help="Deneyleri çalıştır")
    p.add_argument("--experiment", choices=["xling", "tm", "all"], default="all")
    p.add_argument("--methods", default="default",
                   help="Virgülle ayrılmış: random,bm25,char_tfidf,dense:<model> (varsayılan: hepsi)")
    p.set_defaults(func=cmd_evaluate)

    p = sub.add_parser("report", help="Tablo, grafik ve hata örneklerini üret")
    p.add_argument("--examples", type=int, default=10)
    p.set_defaults(func=cmd_report)

    p = sub.add_parser("sample", help="Elle kalite kontrolü için rastgele çift örneği çıkar")
    p.add_argument("-n", type=int, default=100)
    p.add_argument("--seed", type=int, default=0)
    p.set_defaults(func=cmd_sample)

    p = sub.add_parser("suggest", help="Bir İngilizce tümce için çeviri önerisi göster")
    p.add_argument("text")
    p.add_argument("--method", default="char_tfidf")
    p.add_argument("-k", type=int, default=5)
    p.set_defaults(func=cmd_suggest)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
