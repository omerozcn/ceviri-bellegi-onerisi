import zipfile

import pytest

# Testler için elle yazılmış küçük örnek; QED verisinden alınmamıştır.
PAIRS = [
    ("Let's find the area of this triangle.", "Bu üçgenin alanını bulalım."),
    ("Let's find the area of this rectangle.", "Bu dikdörtgenin alanını bulalım."),
    ("The derivative tells us the slope of the curve.", "Türev bize eğrinin eğimini söyler."),
    ("Water boils at 100 degrees Celsius.", "Su 100 santigrat derecede kaynar."),
    ("Istanbul is the largest city in Turkey.", "İstanbul Türkiye'nin en büyük şehridir."),
    ("Photosynthesis happens in the leaves.", "Fotosentez yapraklarda gerçekleşir."),
    ("Now let's multiply both sides by two.", "Şimdi iki tarafı da ikiyle çarpalım."),
    ("This is a very important idea in physics.", "Bu fizikte çok önemli bir fikir."),
    ("We can check our answer by substitution.", "Cevabımızı yerine koyarak kontrol edebiliriz."),
    ("The cell membrane controls what enters the cell.", "Hücre zarı hücreye neyin gireceğini denetler."),
    ("Thanks for staying with us until the end of this lesson.", "Bu dersin sonuna kadar bizimle kaldığınız için teşekkürler."),
    ("Let me draw a number line here.", "Buraya bir sayı doğrusu çizeyim."),
]


@pytest.fixture
def pairs():
    return list(PAIRS)


@pytest.fixture
def moses_zip(tmp_path):
    path = tmp_path / "QED.en-tr.txt.zip"
    noisy = PAIRS + [
        ("(Music)", "(Müzik)"),
        ("Let's find the area of this triangle!", "Bu üçgenin alanını bulalım!"),
        ("OK.", "Tamam."),
        ("Khan Academy", "Khan Academy"),
        ("Line separator inside text here.", "Metnin içinde satır ayırıcı var."),
    ]
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("QED.en-tr.en", "\n".join(s for s, _ in noisy) + "\n")
        zf.writestr("QED.en-tr.tr", "\n".join(t for _, t in noisy) + "\n")
        zf.writestr("README", "test")
    return path
