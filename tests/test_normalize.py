from ceviri_bellegi.normalize import dedup_key, lower, normalize, tokenize


def test_turkish_lowercase():
    assert lower("IŞIK İSTANBUL", "tr") == "ışık istanbul"
    assert lower("I am", "en") == "i am"


def test_normalize_collapses_whitespace():
    assert normalize("  Merhaba \t DÜNYA ", "tr") == "merhaba dünya"


def test_tokenize_drops_punctuation():
    assert tokenize("Bu üçgenin alanını bulalım!", "tr") == ["bu", "üçgenin", "alanını", "bulalım"]


def test_dedup_key_ignores_punctuation():
    assert dedup_key("Let's go.", "en") == dedup_key("let's   go!", "en")


def test_nfc_makes_composed_and_decomposed_equal():
    decomposed = "şif"  # s + birleşen çengel
    assert normalize(decomposed, "tr") == normalize("şif", "tr")
    assert tokenize("ŞİF", "tr") == ["şif"]
