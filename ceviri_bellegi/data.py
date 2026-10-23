"""OPUS QED verisini indirme, okuma, temizleme ve bölme."""

from __future__ import annotations

import json
import random
import re
import zipfile
from collections import Counter
from pathlib import Path

from .normalize import dedup_key

OPUS_API = "https://opus.nlpl.eu/opusapi/"
FALLBACK_URL = "https://object.pouta.csc.fi/OPUS-QED/v2.0a/moses/{pair}.txt.zip"

# "(Müzik)", "[Alkış]", "♪ ... ♪" gibi yalnız ses betimleyen altyazı satırları
_SOUND_TAG = re.compile(r"^\s*(\(.*\)|\[.*\]|♪.*♪?)\s*$")

Pair = tuple[str, str]


def _pair_name(src: str, tgt: str) -> str:
    return "-".join(sorted((src, tgt)))


def opus_url(src: str, tgt: str, corpus: str = "QED") -> str:
    """OPUS API'sinden Moses biçimli zip bağlantısını bulur; API yanıt vermezse
    bilinen v2.0a bağlantısına düşer."""
    import requests

    params = {"source": src, "target": tgt, "corpus": corpus,
              "version": "latest", "preprocessing": "moses"}
    try:
        response = requests.get(OPUS_API, params=params, timeout=30)
        response.raise_for_status()
        for entry in response.json().get("corpora", []):
            if entry.get("url", "").endswith(".zip"):
                return entry["url"]
    except (requests.RequestException, ValueError):
        pass
    return FALLBACK_URL.format(pair=_pair_name(src, tgt))


def download(raw_dir: Path, src: str, tgt: str, force: bool = False) -> Path:
    import requests
    from tqdm import tqdm

    raw_dir.mkdir(parents=True, exist_ok=True)
    target = raw_dir / f"QED.{_pair_name(src, tgt)}.txt.zip"
    if target.exists() and not force:
        return target
    url = opus_url(src, tgt)
    print(f"İndiriliyor: {url}")
    with requests.get(url, stream=True, timeout=60) as response:
        response.raise_for_status()
        total = int(response.headers.get("content-length", 0))
        partial = target.with_suffix(".part")
        with open(partial, "wb") as f, tqdm(total=total, unit="B", unit_scale=True) as bar:
            for chunk in response.iter_content(chunk_size=1 << 20):
                f.write(chunk)
                bar.update(len(chunk))
        partial.rename(target)
    return target


def _member(names: list[str], lang: str) -> str:
    matches = [n for n in names if n.endswith(f".{lang}") and not n.endswith("/")]
    if len(matches) != 1:
        raise ValueError(f"Zip içinde '.{lang}' uzantılı tek dosya bekleniyordu: {matches}")
    return matches[0]


def _read_lines(zf: zipfile.ZipFile, name: str) -> list[str]:
    # splitlines() U+2028 gibi karakterlerde de böler ve hizalamayı bozar
    lines = zf.read(name).decode("utf-8").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return [line.rstrip("\r") for line in lines]


def read_moses_zip(path: Path, src: str, tgt: str) -> list[Pair]:
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        src_lines = _read_lines(zf, _member(names, src))
        tgt_lines = _read_lines(zf, _member(names, tgt))
    if len(src_lines) != len(tgt_lines):
        raise ValueError(f"Satır sayıları farklı: {len(src_lines)} / {len(tgt_lines)}")
    return list(zip(src_lines, tgt_lines))


def clean_pairs(pairs: list[Pair], src_lang: str, tgt_lang: str,
                min_tokens: int = 3, max_tokens: int = 60,
                max_char_ratio: float = 2.5) -> tuple[list[Pair], Counter]:
    """Gürültülü çiftleri eler; her eleme nedeni için sayaç döndürür."""
    kept: list[Pair] = []
    stats: Counter = Counter()
    seen_src: set[str] = set()
    seen_tgt: set[str] = set()
    for src, tgt in pairs:
        stats["toplam"] += 1
        src, tgt = " ".join(src.split()), " ".join(tgt.split())
        if not src or not tgt:
            stats["bos"] += 1
            continue
        if _SOUND_TAG.match(src) or _SOUND_TAG.match(tgt):
            stats["ses_etiketi"] += 1
            continue
        n_tokens = len(src.split())
        if not min_tokens <= n_tokens <= max_tokens:
            stats["uzunluk"] += 1
            continue
        if max(len(src), len(tgt)) / min(len(src), len(tgt)) > max_char_ratio:
            stats["uzunluk_orani"] += 1
            continue
        if src.casefold() == tgt.casefold():
            stats["cevrilmemis"] += 1
            continue
        key_src, key_tgt = dedup_key(src, src_lang), dedup_key(tgt, tgt_lang)
        if key_src in seen_src or key_tgt in seen_tgt:
            stats["tekrar"] += 1
            continue
        seen_src.add(key_src)
        seen_tgt.add(key_tgt)
        kept.append((src, tgt))
    stats["kalan"] = len(kept)
    return kept, stats


def make_splits(pairs: list[Pair], memory_size: int, n_queries: int,
                seed: int) -> tuple[list[dict], list[dict], list[int]]:
    """Çeviri belleği, bellekte olmayan test tümceleri ve diller arası arama
    sorguları için bellekten seçilmiş kimlikleri döndürür."""
    if len(pairs) < memory_size + n_queries:
        raise ValueError(f"Yetersiz veri: {len(pairs)} çift var, "
                         f"{memory_size + n_queries} gerekiyor")
    if n_queries > memory_size:
        raise ValueError("Sorgu sayısı bellek boyutunu aşamaz")
    rng = random.Random(seed)
    order = list(range(len(pairs)))
    rng.shuffle(order)
    test = [{"id": i, "src": pairs[j][0], "tgt": pairs[j][1]}
            for i, j in enumerate(order[:n_queries])]
    memory = [{"id": i, "src": pairs[j][0], "tgt": pairs[j][1]}
              for i, j in enumerate(order[n_queries:n_queries + memory_size])]
    xling_ids = sorted(rng.sample(range(memory_size), n_queries))
    return memory, test, xling_ids


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def read_jsonl(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]
