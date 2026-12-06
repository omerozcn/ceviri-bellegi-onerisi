"""Metin normalleştirme, sözcüklere ayırma ve gösterim için nokta temizliği.

Türkçede büyük/küçük harf dönüşümü İngilizceden farklıdır (I → ı, İ → i);
Python'un str.lower() işlevi bunu bilmediği için ayrıca ele alınır.
"""

import re
import unicodedata

_WHITESPACE = re.compile(r"\s+")
_TOKEN = re.compile(r"\w+")
# Altyazılarda, çoğunlukla Türkçe tarafta, tümce sonu noktasından sonra boşlukla ayrılmış
# artık noktalar kalabiliyor ("bulalım. ."). Bitişik üç nokta (...) ve boşluktan sonra
# gelen ". . ." bu desenlere uymaz, olduğu gibi kalır.
_EXTRA_DOTS = re.compile(r"(?<=[^\s.])\.(?:\s+\.(?!\.))+(?=\s|$)")
_DOTS_AFTER_MARK = re.compile(r"(?<=[?!])(?:\s+\.(?!\.))+(?=\s|$)")


def lower(text: str, lang: str) -> str:
    if lang == "tr":
        text = text.replace("I", "ı").replace("İ", "i")
    return text.lower()


def normalize(text: str, lang: str) -> str:
    text = unicodedata.normalize("NFC", text)
    return _WHITESPACE.sub(" ", lower(text, lang)).strip()


def tokenize(text: str, lang: str) -> list[str]:
    return _TOKEN.findall(normalize(text, lang))


def dedup_key(text: str, lang: str) -> str:
    """Yalnız noktalama veya boşlukla ayrılan tümceleri aynı sayan anahtar."""
    return " ".join(tokenize(text, lang))


def tidy_dots(text: str) -> str:
    """Öneri gösterilirken artık noktaları atar: "bulalım. ." → "bulalım.",
    "doğru mu? ." → "doğru mu?". Yalnız gösterim içindir; deneyler, ölçüler ve
    etiketleme dosyaları ham metni kullanır."""
    return _DOTS_AFTER_MARK.sub("", _EXTRA_DOTS.sub(".", text))
