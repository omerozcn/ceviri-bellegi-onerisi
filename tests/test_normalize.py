from ceviri_bellegi.normalize import dedup_key, lower, normalize, tidy_dots, tokenize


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


def test_tidy_dots_removes_leftover_dots():
    assert tidy_dots("Kedimiz bu sabah hapşırdı. .") == "Kedimiz bu sabah hapşırdı."
    assert tidy_dots("Toplamı yazalım. . . . .") == "Toplamı yazalım."
    assert tidy_dots("Payı bulduk. . Şimdi paydaya geçelim.") == "Payı bulduk. Şimdi paydaya geçelim."
    assert tidy_dots("Mor uçurtmanın hızı doğru mu? .") == "Mor uçurtmanın hızı doğru mu?"
    assert tidy_dots("Harika! . Devam edelim.") == "Harika! Devam edelim."


def test_tidy_dots_keeps_ellipses_and_numbers():
    for text in ("Bekleyin... ...ve sonra", "Önce şunu yapalım. ...sonra da bunu.",
                 "Sonra . . . bir anda durdu.", "Pi sayısı 3.14 civarındadır.", "Sonuç 2.5. Devam."):
        assert tidy_dots(text) == text
