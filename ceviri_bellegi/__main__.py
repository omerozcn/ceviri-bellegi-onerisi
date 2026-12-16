"""Komut satırı: python -m ceviri_bellegi <komut>"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
from importlib import metadata

from . import data, errors
from .experiments import DEFAULT_METHODS, run_tm, run_tm_scale, run_xling, safe_name
from .normalize import lower, tidy_dots
from .significance import compare_methods
from .paths import ARTIFACTS_DIR, PROCESSED_DIR, RAW_DIR, RESULTS_DIR, SRC_LANG, TGT_LANG
from .report import build_report
from .retrievers import build_retriever


def cmd_download(args):
    path = data.download(RAW_DIR, SRC_LANG, TGT_LANG, force=args.force)
    print(f"Hazır: {path}")


def _cleaned_pairs():
    zips = sorted(RAW_DIR.glob("*.zip"))
    if not zips:
        raise SystemExit(f"{RAW_DIR} içinde zip yok; önce 'download' komutunu çalıştırın.")
    pairs = data.read_moses_zip(zips[0], SRC_LANG, TGT_LANG, documents=True)
    cleaned, stats = data.clean_pairs(pairs, SRC_LANG, TGT_LANG)
    return zips[0], cleaned, stats


def _sha256(path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _write_environment():
    """Sonuçların hangi sürümlerle üretildiğini kaydeder (kitap, 3.8)."""
    versions = {}
    for package in ("numpy", "scipy", "scikit-learn", "sacrebleu", "torch", "sentence-transformers"):
        try:
            versions[package] = metadata.version(package)
        except metadata.PackageNotFoundError:
            versions[package] = None
    device = "cpu"
    try:
        import torch
        if torch.cuda.is_available():
            device = torch.cuda.get_device_name(0)
    except ImportError:
        pass
    env = {"python": platform.python_version(), "platform": platform.platform(),
           "aygit": device, "paketler": versions}
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / "ortam.json").write_text(json.dumps(env, ensure_ascii=False, indent=2), encoding="utf-8")


def cmd_prepare(args):
    source, cleaned, stats = _cleaned_pairs()
    memory, test, xling_ids = data.make_splits(cleaned, args.memory_size, args.n_queries, args.seed)
    data.write_jsonl(PROCESSED_DIR / "memory.jsonl", memory)
    data.write_jsonl(PROCESSED_DIR / "test.jsonl", test)
    data.write_jsonl(PROCESSED_DIR / "xling_queries.jsonl", [{"memory_id": i} for i in xling_ids])
    summary = {"kaynak": source.name, "kaynak_sha256": _sha256(source),
               "hizalama_birimi": stats["toplam"], "temizleme": dict(stats),
               "bellek": len(memory), "test": len(test), "xling_sorgu": len(xling_ids), "seed": args.seed}
    if cleaned and len(cleaned[0]) > 2:
        video_memory, video_test, n_test_videos = data.make_video_splits(
            cleaned, args.memory_size, args.n_queries, args.seed)
        data.write_jsonl(PROCESSED_DIR / "video_memory.jsonl", video_memory)
        data.write_jsonl(PROCESSED_DIR / "video_test.jsonl", video_test)
        summary["video"] = len({pair[2] for pair in cleaned})
        summary["video_ayrimi"] = {"degerlendirme_videosu": n_test_videos,
                                   "bellek": len(video_memory), "test": len(video_test)}
    # Ön işlemden önceki paket: README'deki birim, video ve tümce sayılarının kaynağı
    package = data.package_stats(source, SRC_LANG, TGT_LANG)
    if package:
        summary["paket"] = package
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / "veri_ozeti.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def _methods(value: str) -> list[str]:
    return DEFAULT_METHODS if value == "default" else [m.strip() for m in value.split(",") if m.strip()]


def cmd_evaluate(args):
    _write_environment()
    memory = data.read_jsonl(PROCESSED_DIR / "memory.jsonl")
    methods = _methods(args.methods)
    if args.experiment in ("xling", "all"):
        ids = [r["memory_id"] for r in data.read_jsonl(PROCESSED_DIR / "xling_queries.jsonl")]
        run_xling(memory, ids, methods, RESULTS_DIR, ARTIFACTS_DIR)
    if args.experiment in ("tm", "all"):
        test = data.read_jsonl(PROCESSED_DIR / "test.jsonl")
        run_tm(memory, test, methods, RESULTS_DIR, ARTIFACTS_DIR)
    if args.experiment in ("tm-video", "all"):
        if not (PROCESSED_DIR / "video_memory.jsonl").exists():
            raise SystemExit("Video düzeyinde ayrım yok; 'prepare' komutunu yeniden çalıştırın.")
        run_tm(data.read_jsonl(PROCESSED_DIR / "video_memory.jsonl"),
               data.read_jsonl(PROCESSED_DIR / "video_test.jsonl"),
               methods, RESULTS_DIR, ARTIFACTS_DIR, name="tm_video")


def cmd_significance(args):
    rows = compare_methods(ARTIFACTS_DIR / "predictions", _methods(args.methods), RESULTS_DIR,
                           n_resamples=args.resamples)
    for r in rows:
        mark = " (fark sıfırı kapsıyor)" if r["sifir_aralikta"] else ""
        print(f"{r['deney']:<9} {r['olcut']:<10} {r['yontem_a'].split('/')[-1]} − {r['yontem_b'].split('/')[-1]}: "
              f"{r['fark_a_eksi_b']:+.4f} [{r['ga95_alt']:+.4f}, {r['ga95_ust']:+.4f}]{mark}")


def cmd_scale(args):
    _write_environment()
    source, cleaned, _ = _cleaned_pairs()
    test = data.read_jsonl(PROCESSED_DIR / "test.jsonl")
    largest = len(cleaned) - len(test)
    seed = args.seed
    if seed is None:
        summary_path = RESULTS_DIR / "veri_ozeti.json"
        seed = json.loads(summary_path.read_text(encoding="utf-8"))["seed"] if summary_path.exists() else 42
    # prepare ile aynı seed ve sorgu sayısı: değerlendirme kümesi aynı, bellekler iç içe kalır
    memory, scale_test, _ = data.make_splits(cleaned, largest, len(test), seed)
    if [t["src"] for t in scale_test] != [t["src"] for t in test]:
        raise SystemExit("Değerlendirme kümesi 'prepare' çıktısıyla uyuşmuyor; aynı --seed ile çalıştırın.")
    sizes = sorted({min(int(x), largest) if x != "all" else largest for x in args.sizes.split(",")})
    run_tm_scale(memory, test, _methods(args.methods), sizes, RESULTS_DIR, ARTIFACTS_DIR)


def cmd_errors(args):
    labels = ARTIFACTS_DIR / f"hata_etiketleri_{safe_name(args.method)}.csv"
    if args.action == "export":
        n = errors.export_failures(ARTIFACTS_DIR / "predictions" / f"xling_{safe_name(args.method)}.jsonl", labels)
        print(f"{n} hata yazıldı: {labels}")
        print("Türler: " + ", ".join(errors.ERROR_TYPES))
        return
    if not labels.exists():
        raise SystemExit(f"Etiket dosyası yok: {labels}\n"
                         "Önce 'errors export' çalıştırıp 'tur' sütununu doldurun "
                         "ya da etiketlenmiş dosyayı bu konuma koyun.")
    second = labels.with_name(labels.stem + "_ikinci.csv")
    if args.action == "summary":
        for row in errors.summarize(labels, RESULTS_DIR / "hata_turleri.csv"):
            print(f"{row['tur']:<18} {row['sayi']:>4}  {row['oran']:.1%}")
    elif args.action == "blind":
        if second.exists():
            raise SystemExit(f"{second} zaten var; üzerine yazılmadı.")
        n = errors.export_blind(labels, second)
        print(f"{n} satırlık etiketsiz kopya: {second}\n"
              "İlk etiketlere bakmadan 'tur' ve 'matematik' sütunlarını doldurun.")
    else:
        result = errors.agreement(labels, second, RESULTS_DIR / "etiket_uyumu.csv")
        print(f"Örnek: {result['ornek']}  ham uyum: {result['ham_uyum']}  "
              f"beklenen uyum: {result['beklenen_uyum']}  kappa: {result['kappa']}")
        for (a, b), n in result["uyusmazliklar"].most_common():
            print(f"  {a} → {b}: {n}")


ALIGNMENT_LABELS = ("dogru", "kismen", "yanlis")
ALIGNMENT_COLUMNS = ["id", "ingilizce", "turkce", "etiket (dogru/kismen/yanlis)", "etiketleyen", "not"]
# `not` sütununda aranan ifadeler (büyük/küçük harf fark etmez). Yönergede yazılması
# istenen ifadenin yanında yönergenin eski sürümündeki yazım da sayılır.
NOTE_KINDS = {
    "kodlama": ("karakter kodlaması bozuk", "bozuk karakter kodlaması"),
    "turkce_karakter_yok": ("türkçe karakter yok", "türkçe karakter kullanılmamış",
                            "türkçe karakter kullanılmaması"),
    "html_artigi": ("html",),
}


def cmd_sample_summary(args):
    """Elle etiketlenen hizalama örnekleminin sayılarını depoya girebilecek biçimde yazar."""
    import csv
    from collections import Counter

    path = PROCESSED_DIR / "elle_kontrol.csv"
    if not path.exists():
        raise SystemExit(f"{path} yok; önce 'sample' komutunu çalıştırıp etiketleyin.")
    rows = errors.read_labels(path)
    label_column = next(c for c in rows[0] if c.startswith("etiket") and c != "etiketleyen")
    labels = Counter(r[label_column].strip() for r in rows)
    unknown = set(labels) - set(ALIGNMENT_LABELS)
    if unknown:
        raise SystemExit(f"Etiketlenmemiş ya da bilinmeyen etiket: {sorted(unknown)}")
    annotators = Counter((r.get("etiketleyen") or "").strip() or "belirtilmemiş" for r in rows)
    summary = [{"olcu": f"etiket_{label}", "sayi": labels[label]} for label in ALIGNMENT_LABELS]
    notes = [lower(r.get("not") or "", "tr") for r in rows]
    summary += [{"olcu": f"not_{key}", "sayi": sum(any(p in note for p in phrases) for note in notes)}
                for key, phrases in NOTE_KINDS.items()]
    summary += [{"olcu": f"etiketleyen: {name}", "sayi": n} for name, n in annotators.items()]
    summary.append({"olcu": "toplam", "sayi": len(rows)})
    out = RESULTS_DIR / "hizalama_kontrolu.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["olcu", "sayi"])
        writer.writeheader()
        writer.writerows(summary)
    for row in summary:
        print(f"{row['olcu']:<45} {row['sayi']}")


HUMAN_LABELS = ("kullanilabilir", "kismen", "kullanilamaz")
HUMAN_COLUMNS = ["no", "sorgu", "bellekteki_kaynak", "oneri",
                 "degerlendirme (kullanilabilir/kismen/kullanilamaz)", "degerlendiren", "not"]


def cmd_human_eval(args):
    """Deney 2'de ilk önerilerin insan değerlendirmesi: rastgele sorguların ilk önerisini
    etiketleme tablosuna yazar ya da doldurulmuş tabloyu sayar. Tabloda skor ve chrF
    gösterilmez; chrF yalnız sayımda, insan kararıyla karşılaştırmak için kullanılır."""
    import csv
    import random
    from collections import Counter

    predictions = ARTIFACTS_DIR / "predictions" / f"tm_{safe_name(args.method)}.jsonl"
    path = ARTIFACTS_DIR / f"insan_degerlendirmesi_{safe_name(args.method)}.csv"
    if args.action == "export":
        if path.exists() and not args.force:
            raise SystemExit(f"{path} zaten var; üzerine yazılmadı.\n"
                             "Yeni örneklem için --force ekleyin; dosyadaki değerlendirmeler silinir.")
        if not predictions.exists():
            raise SystemExit(f"{predictions} yok; önce 'evaluate --experiment tm' çalıştırın.")
        records = data.read_jsonl(predictions)
        picked = sorted(random.Random(args.seed).sample(range(len(records)), min(args.n, len(records))))
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(HUMAN_COLUMNS)
            for no, i in enumerate(picked, start=1):
                top = records[i]["suggestions"][0]
                # Öneri, arayüzdeki gibi artık noktaları atılmış olarak gösterilir
                writer.writerow([no, records[i]["query"], tidy_dots(top["src"]), tidy_dots(top["tgt"]),
                                 "", "", ""])
        print(f"{len(picked)} öneri yazıldı: {path}")
        return

    if not path.exists():
        raise SystemExit(f"Değerlendirme dosyası yok: {path}\n"
                         "Önce 'human-eval export' çalıştırıp değerlendirme sütununu doldurun.")
    rows = errors.read_labels(path)
    if not rows:
        raise SystemExit(f"{path} boş.")
    labels = [(r.get(HUMAN_COLUMNS[4]) or "").strip() for r in rows]
    unknown = set(labels) - set(HUMAN_LABELS)
    if unknown:
        raise SystemExit(f"Değerlendirilmemiş ya da bilinmeyen etiket: {sorted(unknown)}")
    chrf = ({r["query"].strip(): r["suggestions"][0]["chrf"] for r in data.read_jsonl(predictions)}
            if predictions.exists() else {})
    values = [chrf.get((r.get("sorgu") or "").strip()) for r in rows]

    def mean_chrf(selected):
        found = [v for v in selected if v is not None]
        return round(sum(found) / len(found), 2) if found else ""

    counts = Counter(labels)
    summary = [{"olcu": f"etiket_{label}", "sayi": counts[label], "oran": round(counts[label] / len(rows), 3),
                "ort_chrf_ilk1": mean_chrf([v for v, lab in zip(values, labels) if lab == label])}
               for label in HUMAN_LABELS]
    judges = Counter((r.get("degerlendiren") or "").strip() or "belirtilmemiş" for r in rows)
    summary += [{"olcu": f"degerlendiren: {name}", "sayi": n, "oran": "", "ort_chrf_ilk1": ""}
                for name, n in judges.items()]
    summary.append({"olcu": "toplam", "sayi": len(rows), "oran": 1.0, "ort_chrf_ilk1": mean_chrf(values)})
    out = RESULTS_DIR / f"insan_degerlendirmesi_{safe_name(args.method)}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary[0]))
        writer.writeheader()
        writer.writerows(summary)
    for row in summary:
        print(f"{row['olcu']:<40} {row['sayi']:>4}  {row['ort_chrf_ilk1']}")
    missing = sum(v is None for v in values)
    if missing:
        print(f"Uyarı: {missing} satırın sorgusu tahmin dosyasında bulunamadı; chrF ortalamasına girmedi.")


def cmd_report(args):
    for path in build_report(RESULTS_DIR, ARTIFACTS_DIR, args.examples):
        print(f"Yazıldı: {path}")


def cmd_sample(args):
    """Hizalama kalitesini elle etiketlemek için bellekten rastgele çiftler seçer."""
    import csv
    import random

    path = PROCESSED_DIR / "elle_kontrol.csv"
    if path.exists() and not args.force:
        raise SystemExit(f"{path} zaten var; üzerine yazılmadı.\n"
                         "Yeni örneklem için --force ekleyin; dosyadaki etiketler silinir.")
    memory = data.read_jsonl(PROCESSED_DIR / "memory.jsonl")
    picked = random.Random(args.seed).sample(memory, args.n)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(ALIGNMENT_COLUMNS)
        writer.writerows([row["id"], row["src"], row["tgt"], "", "", ""] for row in picked)
    print(f"Yazıldı: {path}")


def cmd_suggest(args):
    memory = data.read_jsonl(PROCESSED_DIR / "memory.jsonl")
    retriever = build_retriever(args.method, cache_dir=ARTIFACTS_DIR / "embeddings")
    retriever.fit([m["src"] for m in memory], SRC_LANG)
    ids, scores = retriever.search([args.text], SRC_LANG, k=args.k)
    for rank, (i, score) in enumerate(zip(ids[0], scores[0]), start=1):
        print(f"{rank}. [{score:.3f}] {tidy_dots(memory[i]['src'])}\n   → {tidy_dots(memory[i]['tgt'])}")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m ceviri_bellegi",
                                     description="Eğitim altyazıları için çeviri belleği önerisi")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("download", help="OPUS QED en-tr verisini indir")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_download)

    p = sub.add_parser("prepare", help="Ön işlemi uygula; çeviri belleğini ve değerlendirme kümesini ayır")
    p.add_argument("--memory-size", type=int, default=20000)
    p.add_argument("--n-queries", type=int, default=1000)
    p.add_argument("--seed", type=int, default=42)
    p.set_defaults(func=cmd_prepare)

    p = sub.add_parser("evaluate", help="Deneyleri çalıştır")
    p.add_argument("--experiment", choices=["xling", "tm", "tm-video", "all"], default="all")
    p.add_argument("--methods", default="default",
                   help="Virgülle ayrılmış: random,bm25,char_tfidf,dense:<model> (varsayılan: hepsi)")
    p.set_defaults(func=cmd_evaluate)

    p = sub.add_parser("scale", help="Deney 2'yi büyüyen bellek boyutlarıyla tekrarla")
    p.add_argument("--sizes", default="20000,50000,100000,200000,all")
    p.add_argument("--methods", default="default")
    p.add_argument("--seed", type=int, default=None,
                   help="Varsayılan: 'prepare' komutunun kullandığı seed (results/veri_ozeti.json)")
    p.set_defaults(func=cmd_scale)

    p = sub.add_parser("significance", help="Yöntem farkları için eşleştirilmiş bootstrap güven aralıkları")
    p.add_argument("--methods", default="default")
    p.add_argument("--resamples", type=int, default=2000)
    p.set_defaults(func=cmd_significance)

    p = sub.add_parser("errors", help="Deney 1 hata çözümlemesi: dışa aktar, say, etiketsiz kopya, uyum")
    p.add_argument("action", choices=["export", "summary", "blind", "agreement"])
    p.add_argument("--method", default="dense:sentence-transformers/LaBSE")
    p.set_defaults(func=cmd_errors)

    p = sub.add_parser("report", help="Tablo, grafik ve hata çözümlemesi örneklerini üret")
    p.add_argument("--examples", type=int, default=10)
    p.set_defaults(func=cmd_report)

    p = sub.add_parser("sample", help="Hizalama kalitesini elle etiketlemek için rastgele çift örneklemi çıkar")
    p.add_argument("-n", type=int, default=100)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--force", action="store_true",
                   help="Var olan elle_kontrol.csv dosyasının üzerine yaz (etiketler silinir)")
    p.set_defaults(func=cmd_sample)

    p = sub.add_parser("sample-summary", help="Etiketlenmiş hizalama örnekleminin sayılarını yaz")
    p.set_defaults(func=cmd_sample_summary)

    p = sub.add_parser("human-eval", help="Deney 2 ilk önerilerinin insan değerlendirmesi: dışa aktar, say")
    p.add_argument("action", choices=["export", "summary"])
    p.add_argument("--method", default="bm25")
    p.add_argument("-n", type=int, default=50)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--force", action="store_true",
                   help="Var olan değerlendirme dosyasının üzerine yaz (değerlendirmeler silinir)")
    p.set_defaults(func=cmd_human_eval)

    p = sub.add_parser("suggest", help="Bir İngilizce tümce için çeviri önerisi göster")
    p.add_argument("text")
    p.add_argument("--method", default="char_tfidf")
    p.add_argument("-k", type=int, default=5)
    p.set_defaults(func=cmd_suggest)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
