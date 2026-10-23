"""Metin normalleştirme ve sözcüklere ayırma.

Türkçede büyük/küçük harf dönüşümü İngilizceden farklıdır (I → ı, İ → i);
Python'un str.lower() işlevi bunu bilmediği için ayrıca ele alınır.
"""

import re
import unicodedata

_WHITESPACE = re.compile(r"\s+")
_TOKEN = re.compile(r"\w+")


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
