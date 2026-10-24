"""Deney çıktılarından rapora girecek tablo, grafik ve hata örneklerini üretir."""

from __future__ import annotations

import csv
import random
from pathlib import Path

from .data import read_jsonl
from .experiments import safe_name


def _read_csv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def markdown_table(rows: list[dict]) -> str:
    header = list(rows[0])
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(r[h]) for h in header) + " |" for r in rows]
    return "\n".join(lines)


def _short(spec: str) -> str:
    return spec.split("/")[-1]


def _bar_chart(rows: list[dict], columns: list[str], ylabel: str, title: str, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    labels = [_short(r["yontem"]) for r in rows]
    x = np.arange(len(labels))
    width = 0.8 / len(columns)
    fig, ax = plt.subplots(figsize=(max(6, 1.6 * len(labels)), 4))
    for i, col in enumerate(columns):
        values = [float(r[col]) for r in rows]
        bars = ax.bar(x + (i - (len(columns) - 1) / 2) * width, values, width, label=col)
        ax.bar_label(bars, fmt="%.2f", fontsize=7)
    ax.set_xticks(x, labels, rotation=15, ha="right")
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _scale_chart(rows: list[dict], path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    threshold_col = next(c for c in rows[0] if c.startswith("bulanik_eslesme>="))
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for spec in dict.fromkeys(r["yontem"] for r in rows):
        series = sorted((int(r["bellek"]), r) for r in rows if r["yontem"] == spec)
        sizes = [size for size, _ in series]
        axes[0].plot(sizes, [float(r["chrF_ilk1"]) for _, r in series], marker="o", label=_short(spec))
        axes[1].plot(sizes, [100 * float(r[threshold_col]) for _, r in series], marker="o", label=_short(spec))
    axes[0].set_ylabel("chrF (1. öneri)")
    threshold = threshold_col.split(">=")[1]
    axes[1].set_ylabel(f"Benzerlik oranı ≥ {threshold} olan sorgu (%)")
    all_sizes = sorted({int(r["bellek"]) for r in rows})
    for ax in axes:
        ax.set_xscale("log")
        ax.set_xticks(all_sizes, [f"{round(size / 1000)} bin" for size in all_sizes])
        ax.minorticks_off()
        ax.set_xlabel("Bellek boyutu (çift)")
        ax.grid(alpha=0.3)
    axes[0].legend(fontsize=8)
    fig.suptitle("Bellek büyüdükçe öneri kalitesi")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _xling_errors(predictions: Path, methods: list[str], n: int, seed: int) -> list[str]:
    lines = ["## Deney 1 hata örnekleri (referans çeviri ilk 5 sonuçta değil)", ""]
    for spec in methods:
        path = predictions / f"xling_{safe_name(spec)}.jsonl"
        if not path.exists():
            continue
        misses = [r for r in read_jsonl(path) if not 0 < r["gold_rank"] <= 5]
        lines += [f"### {spec} — {len(misses)} hata", ""]
        for r in random.Random(seed).sample(misses, min(n, len(misses))):
            rank = r["gold_rank"] or "ilk 100'de yok"
            lines += [f"- **Sorgu:** {r['query']}",
                      f"  - Referans çeviri (sıra: {rank}): {r['gold_tgt']}",
                      f"  - 1. öneri: {r['top5'][0]['tgt']}", ""]
    return lines


def _tm_examples(predictions: Path, methods: list[str], n: int, seed: int, name: str = "tm") -> list[str]:
    per_method = {spec: read_jsonl(p) for spec in methods
                  if (p := predictions / f"{name}_{safe_name(spec)}.jsonl").exists()}
    if not per_method:
        return []
    n_queries = len(next(iter(per_method.values())))
    picked = random.Random(seed).sample(range(n_queries), min(n, n_queries))
    title = "Deney 2c örnekleri (video ayrımı)" if name == "tm_video" else "Deney 2 örnekleri"
    lines = [f"## {title}: aynı sorgu için yöntemlerin ilk önerisi", ""]
    for q in picked:
        first = next(iter(per_method.values()))[q]
        lines += [f"- **Sorgu:** {first['query']}", f"  - Referans çeviri: {first['ref_tgt']}"]
        for spec, records in per_method.items():
            top = records[q]["suggestions"][0]
            lines.append(f"  - `{_short(spec)}` (chrF {top['chrf']}): {top['src']} → {top['tgt']}")
        lines.append("")
    return lines


def build_report(results_dir: Path, artifacts_dir: Path, n_examples: int = 10, seed: int = 0) -> tuple[Path, Path]:
    """Ölçüm tabloları ve grafikleri results/ altına, veriden alıntı içeren
    örnekleri (lisans gereği depoya eklenmez) artifacts/ altına yazar."""
    predictions = artifacts_dir / "predictions"
    out = ["# Sonuçlar", "",
           "Bu dosya `python -m ceviri_bellegi report` ile üretilir; elle düzenlemeyin.",
           "Hata örnekleri veri lisansı nedeniyle depoya eklenmez: `artifacts/ornekler.md`.", ""]
    examples = ["# Örnekler ve hata örnekleri", ""]
    xling_csv, tm_csv = results_dir / "xling_metrics.csv", results_dir / "tm_metrics.csv"
    if xling_csv.exists():
        rows = _read_csv(xling_csv)
        _bar_chart(rows, ["R@1", "R@5", "R@10"], "Recall@k", "Deney 1: referans çevirinin ilk k sonuçta bulunması",
                   results_dir / "xling_recall.png")
        out += ["## Deney 1: diller arası erişim", "",
                "Her sorgunun tek ilgili kaydı vardır; Recall@k, referans çevirinin ilk k sonuçta bulunma oranıdır.", "",
                markdown_table(rows), "",
                "![Deney 1](xling_recall.png)", ""]
        examples += _xling_errors(predictions, [r["yontem"] for r in rows], n_examples, seed)
    if tm_csv.exists():
        rows = _read_csv(tm_csv)
        chrf_cols = [c for c in rows[0] if c.startswith("chrF")]
        _bar_chart(rows, chrf_cols, "chrF", "Deney 2: önerinin referans çeviriye göre chrF değeri",
                   results_dir / "tm_chrf.png")
        out += ["## Deney 2: çeviri belleği önerisi", "", markdown_table(rows), "",
                "![Deney 2](tm_chrf.png)", ""]
        examples += _tm_examples(predictions, [r["yontem"] for r in rows], n_examples, seed)
    video_csv = results_dir / "tm_video_metrics.csv"
    if video_csv.exists() and tm_csv.exists():
        sentence = {r["yontem"]: r for r in _read_csv(tm_csv)}
        rows = [{"yontem": r["yontem"],
                 "chrF_ilk1_tumce_ayrimi": sentence.get(r["yontem"], {}).get("chrF_ilk1", "—"),
                 "chrF_ilk1_video_ayrimi": r["chrF_ilk1"],
                 "benzerlik>=0.7_tumce_ayrimi": sentence.get(r["yontem"], {}).get("bulanik_eslesme>=0.7", "—"),
                 "benzerlik>=0.7_video_ayrimi": r["bulanik_eslesme>=0.7"]}
                for r in _read_csv(video_csv)]
        out += ["## Deney 2c: tümce düzeyinde ve video düzeyinde ayrım", "",
                "Video ayrımında değerlendirme tümceleri, çeviri belleğinde hiç tümcesi bulunmayan videolardan alınır.", "",
                markdown_table(rows), ""]
        examples += _tm_examples(predictions, [r["yontem"] for r in rows], n_examples, seed, name="tm_video")
    bootstrap_csv = results_dir / "bootstrap.csv"
    if bootstrap_csv.exists():
        out += ["## Eşleştirilmiş bootstrap (yüzde 95 güven aralığı)", "",
                "Fark = yöntem A − yöntem B. Aralık sıfırı kapsıyorsa iki yöntem arasında bu veride ayırt edilebilir bir fark gösterilememiştir.", "",
                markdown_table(_read_csv(bootstrap_csv)), ""]
    scale_csv = results_dir / "tm_scale.csv"
    if scale_csv.exists():
        rows = _read_csv(scale_csv)
        _scale_chart(rows, results_dir / "tm_scale.png")
        out += ["## Deney 2b: bellek boyutunun etkisi", "",
                "Aynı 1.000 değerlendirme tümcesi; her bellek bir sonrakinin ilk kayıtlarıdır.", "",
                markdown_table(rows), "", "![Bellek boyutu](tm_scale.png)", ""]
    errors_csv = results_dir / "hata_turleri.csv"
    if errors_csv.exists():
        out += ["## Deney 1 hata çözümlemesi (LaBSE, referansı ilk 5'te bulunamayan sorgular)", "",
                "Türler `docs/etiketleme_yonergesi.md` dosyasında tanımlıdır. İlk etiketleme üretken bir yapay zekâ aracıyla yapılmıştır.", "",
                markdown_table(_read_csv(errors_csv)), ""]
    agreement_csv = results_dir / "etiket_uyumu.csv"
    if agreement_csv.exists():
        out += ["### Etiketleyiciler arası uyum (yapay zekâ aracı ve proje sahibi, bağımsız etiketleme)", "",
                "```", agreement_csv.read_text(encoding="utf-8").strip(), "```", ""]
    summary = results_dir / "sonuclar.md"
    summary.write_text("\n".join(out), encoding="utf-8")
    examples_path = artifacts_dir / "ornekler.md"
    examples_path.parent.mkdir(parents=True, exist_ok=True)
    examples_path.write_text("\n".join(examples), encoding="utf-8")
    return summary, examples_path
