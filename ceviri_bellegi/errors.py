"""Deney 1 hata çözümlemesi: etiketleme tablosu, tür sayımı ve etiketleyiciler arası uyum.

Türler ve karar sırası docs/etiketleme_yonergesi.md dosyasındadır. Etiket
dosyası veriden alıntı içerdiği için artifacts/ altında tutulur; depoya yalnız
sayılar (results/hata_turleri.csv, results/etiket_uyumu.csv) eklenir.
"""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

from .data import read_jsonl

ERROR_TYPES = {
    "hizalama_hatasi": "Yanlış hizalanmış çift: referans çeviri başka bir tümceye ait",
    "yanlis_dil": "Yanlış dil: referans tümce Türkçe değil ya da sorgu İngilizce değil",
    "kismi_hizalama": "Kısmi hizalama: referans sorgunun bir kısmını karşılıyor ya da fazladan tümce taşıyor",
    "model_hatasi": "Sıralama hatası: referans doğru, model başka bir kaydı üste koymuş",
    "birden_cok_dogru": "Birden çok geçerli karşılık: referans doğru, modelin ilk önerisi de geçerli çeviri",
}
LABEL_COLUMNS = ("tur", "matematik", "not", "kontrol")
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
                **{key: old.get(key, "") for key in LABEL_COLUMNS},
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


def export_blind(labels_csv: Path, out_csv: Path) -> int:
    """Etiket sütunları boşaltılmış kopya üretir; ikinci etiketleyici ilk
    etiketleri görmeden karar verebilsin diye."""
    rows = read_labels(labels_csv)
    with open(out_csv, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows({**{k: row.get(k, "") for k in FIELDS}, **{k: "" for k in LABEL_COLUMNS}}
                         for row in rows)
    return len(rows)


def cohen_kappa(first: list[str], second: list[str]) -> tuple[float, float, float]:
    """Ham uyum, beklenen uyum ve Cohen'in kappa katsayısı (kitap, 3.9)."""
    if len(first) != len(second) or not first:
        raise ValueError("İki etiket listesi aynı uzunlukta ve boş olmamalı")
    n = len(first)
    observed = sum(a == b for a, b in zip(first, second)) / n
    counts_a, counts_b = Counter(first), Counter(second)
    expected = sum(counts_a[label] * counts_b[label] for label in counts_a) / (n * n)
    if expected == 1:
        raise ValueError("Beklenen uyum 1: kappa tanımsız (iki taraf da tek etiket kullanmış)")
    return observed, expected, (observed - expected) / (1 - expected)


def agreement(first_csv: Path, second_csv: Path, out_csv: Path) -> dict:
    """Aynı sorgular üzerinde iki etiketlemenin uyumunu hesaplar ve uyuşmayan
    tür çiftlerini sayar."""
    first = {row["sorgu"]: row["tur"] for row in read_labels(first_csv)}
    second = {row["sorgu"]: row["tur"] for row in read_labels(second_csv)}
    if set(first) != set(second):
        raise ValueError("İki dosyadaki sorgular aynı değil")
    unknown = (set(first.values()) | set(second.values())) - set(ERROR_TYPES)
    if unknown:
        raise ValueError(f"Etiketlenmemiş ya da bilinmeyen tür: {sorted(unknown)}")
    queries = sorted(first)
    labels_a = [first[q] for q in queries]
    labels_b = [second[q] for q in queries]
    observed, expected, kappa = cohen_kappa(labels_a, labels_b)
    disagreements = Counter((a, b) for a, b in zip(labels_a, labels_b) if a != b)
    summary = {"ornek": len(queries), "ham_uyum": round(observed, 3),
               "beklenen_uyum": round(expected, 3), "kappa": round(kappa, 3)}
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["olcu", "deger"])
        writer.writerows(summary.items())
        writer.writerow([])
        writer.writerow(["ilk_etiket", "ikinci_etiket", "sayi"])
        writer.writerows([a, b, n] for (a, b), n in disagreements.most_common())
    return {**summary, "uyusmazliklar": disagreements}
