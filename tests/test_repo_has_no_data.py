"""Ders kuralı: paylaşma hakkı olmayan veri depoya konmaz. Veri yerelde varsa,
git'in izlediği metin dosyalarında QED tümcesi geçmediğini doğrular. Veri
yoksa (ör. CI) test atlanır."""

import json
import subprocess

import pytest

from ceviri_bellegi.paths import PROCESSED_DIR, ROOT


def test_tracked_files_do_not_contain_corpus_sentences():
    splits = [PROCESSED_DIR / f"{name}.jsonl" for name in ("memory", "test", "video_memory", "video_test")]
    if not all(path.exists() for path in splits):
        pytest.skip("İşlenmiş veri yok")
    try:
        tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True,
                                 text=True, check=True).stdout.split()
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("git bulunamadı")
    text = "\n".join((ROOT / f).read_text(encoding="utf-8", errors="ignore")
                     for f in tracked if not f.endswith(".png") and (ROOT / f).exists())
    sentences = {s for path in splits for line in open(path, encoding="utf-8")
                 for s in (json.loads(line)["src"], json.loads(line)["tgt"]) if len(s) > 25}
    found = sorted(s for s in sentences if s in text)
    assert not found, f"Depoda veriden {len(found)} tümce var, ör. {found[:3]}"
