"""Ders kuralı: paylaşma hakkı olmayan veri depoya konmaz. Veri yerelde varsa,
git'in izlediği metin dosyalarında derlem tümcesi geçmediğini doğrular. İndirilen
paket varsa onun bütün satırlarına, yoksa işlenmiş örnekleme bakılır. Veri yoksa
(ör. CI) test atlanır."""

import json
import subprocess
import zipfile

import pytest

from ceviri_bellegi.paths import PROCESSED_DIR, RAW_DIR, ROOT, SRC_LANG, TGT_LANG

MIN_LENGTH = 26  # daha kısa satırlar çoğunlukla "Thank you." gibi sıradan kalıplardır
PREFIX = 20


def _corpus_sentences() -> set[str] | None:
    packages = sorted(RAW_DIR.glob("*.zip")) if RAW_DIR.exists() else []
    sentences = set()
    if packages:
        for package in packages:
            with zipfile.ZipFile(package) as zf:
                for name in zf.namelist():
                    if name.endswith((f".{SRC_LANG}", f".{TGT_LANG}")):
                        for line in zf.read(name).decode("utf-8").splitlines():
                            sentences.add(" ".join(line.split()))
    else:
        splits = [PROCESSED_DIR / f"{name}.jsonl" for name in ("memory", "test", "video_memory", "video_test")]
        if not all(path.exists() for path in splits):
            return None
        for path in splits:
            for line in open(path, encoding="utf-8"):
                record = json.loads(line)
                sentences.update((record["src"], record["tgt"]))
    return {s for s in sentences if len(s) >= MIN_LENGTH}


def _occurring(sentences: set[str], text: str) -> set[str]:
    """Metinde geçen tümceler. Her tümceyi bütün metinde tek tek aramak yüz binlerce
    tümcede yavaş olduğu için metin boyunca tümce başlarına bakılır."""
    by_prefix: dict[str, list[str]] = {}
    for s in sentences:
        by_prefix.setdefault(s[:PREFIX], []).append(s)
    return {s for i in range(len(text) - PREFIX + 1)
            for s in by_prefix.get(text[i:i + PREFIX], ()) if text.startswith(s, i)}


def test_occurring_finds_sentence_inside_text():
    sentences = {"Mor uçurtma yedi tepenin üstünde yükseliyor.", "Bu tümce metinde hiç geçmiyor ama uzun."}
    text = 'Örnek: "Mor uçurtma yedi tepenin üstünde yükseliyor." ve başka bir şey.'
    assert _occurring(sentences, text) == {"Mor uçurtma yedi tepenin üstünde yükseliyor."}


def test_tracked_files_do_not_contain_corpus_sentences():
    sentences = _corpus_sentences()
    if sentences is None:
        pytest.skip("Veri yok")
    try:
        tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True,
                                 text=True, check=True).stdout.splitlines()
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("git bulunamadı")
    text = "\n".join((ROOT / f).read_text(encoding="utf-8", errors="ignore")
                     for f in tracked if not f.endswith(".png") and (ROOT / f).exists())
    found = sorted(_occurring(sentences, text))
    assert not found, f"Depoda veriden {len(found)} tümce var, ör. {found[:3]}"
