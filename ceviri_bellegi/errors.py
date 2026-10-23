"""Deney 1 hatalarını elle etiketlemek için dışa aktarma ve etiket sayımı.

Etiket dosyası veriden alıntı içerdiği için artifacts/ altında tutulur;
depoya yalnız tür sayıları (results/hata_turleri.csv) eklenir.
"""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

from .data import read_jsonl

ERROR_TYPES = {
    "hizalama_hatasi": "Veride doğru diye kayıtlı Türkçe tümce, sorgunun çevirisi değil",
    "yanlis_dil": "Hedef tümce Türkçe değil ya da kaynak İngilizce değil",
    "kismi_hizalama": "Doğru çeviri sorgunun yalnız bir kısmını içeriyor ya da fazladan tümce taşıyor",
    "model_hatasi": "Doğru çeviri sağlam; model başka bir tümceyi daha üste koymuş",
    "birden_cok_dogru": "Doğru çeviri sağlam; modelin ilk önerisi de geçerli bir çeviri",
}
FIELDS = ["no", "sorgu", "dogru_ceviri", "dogru_sira", "oneri1", "tur", "matematik", "not", "kontrol"]


def read_labels(path: Path) -> list[dict]:
    """Etiket tablosunu okur. Türkçe Excel CSV'yi noktalı virgülle kaydettiği
    için ayırıcı başlık satırından anlaşılır."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        header = f.readline()
        f.seek(0)
        delimiter = ";" if header.count(";") > header.count(",") else ","
        return list(csv.DictReader(f, delimiter=delimiter))


def export_failures(predictions: Path, out_csv: Path, k: int = 5) -> int:
    """İlk k'da bulunamayan sorguları etiketleme tablosuna yazar; dosyada var olan
    etiketler korunur."""
    existing = {row["sorgu"]: row for row in read_labels(out_csv)} if out_csv.exists() else {}
    misses = [r for r in read_jsonl(predictions) if not 0 < r["gold_rank"] <= k]
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with open(out_csv, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for no, r in enumerate(misses, start=1):
            old = existing.get(r["query"], {})
            writer.writerow({
                "no": no, "sorgu": r["query"], "dogru_ceviri": r["gold_tgt"],
                "dogru_sira": r["gold_rank"] or "100+", "oneri1": r["top5"][0]["tgt"],
                **{key: old.get(key, "") for key in ("tur", "matematik", "not", "kontrol")},
            })
    return len(misses)


def summarize(labels_csv: Path, out_csv: Path) -> list[dict]:
    rows = read_labels(labels_csv)
    unknown = {r["tur"] for r in rows} - set(ERROR_TYPES)
    if unknown:
        raise ValueError(f"Etiketlenmemiş ya da bilinmeyen tür: {sorted(unknown)}")
    counts = Counter(r["tur"] for r in rows)
    math = Counter(r["tur"] for r in rows if r["matematik"] == "e")
    summary = [{"tur": t, "aciklama": desc, "sayi": counts[t],
                "oran": round(counts[t] / len(rows), 3), "matematik_icerikli": math[t]}
               for t, desc in ERROR_TYPES.items()]
    summary.append({"tur": "toplam", "aciklama": "", "sayi": len(rows), "oran": 1.0,
                    "matematik_icerikli": sum(math.values())})
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary[0]))
        writer.writeheader()
        writer.writerows(summary)
    return summary
