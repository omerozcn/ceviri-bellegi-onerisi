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


_TOPICS = [
    ("triangle area", "üçgenin alanı"), ("prime numbers", "asal sayılar"),
    ("cell division", "hücre bölünmesi"), ("interest rates", "faiz oranları"),
    ("water cycle", "su döngüsü"), ("linear equations", "doğrusal denklemler"),
    ("plate tectonics", "levha tektoniği"), ("photosynthesis steps", "fotosentez adımları"),
    ("supply and demand", "arz ve talep"), ("vector addition", "vektör toplama"),
]


def synthetic_corpus(n_videos: int = 10, per_video: int = 6) -> tuple[list[tuple[str, str]], list[str]]:
    """Elle kurulmuş, birbirinden farklı tümcelerden oluşan küçük paralel derlem
    ve her satırın video kimliği. Gerçek veri değildir."""
    pairs, videos = [], []
    for v in range(n_videos):
        en_topic, tr_topic = _TOPICS[v % len(_TOPICS)]
        for i in range(per_video):
            pairs.append((f"In lesson {v} part {i} we study {en_topic} carefully.",
                          f"Ders {v} bölüm {i} içinde {tr_topic} konusunu dikkatle inceliyoruz."))
            videos.append(f"vid{v:02d}")
    return pairs, videos


def write_qed_zip(path, pairs, videos=None) -> None:
    """Moses dosyaları ve isteğe bağlı hizalama XML'iyle QED biçiminde zip yazar."""
    import zipfile

    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("QED.en-tr.en", "\n".join(s for s, _ in pairs) + "\n")
        zf.writestr("QED.en-tr.tr", "\n".join(t for _, t in pairs) + "\n")
        if videos is not None:
            xml, current = ['<?xml version="1.0" encoding="utf-8"?>', "<cesAlign>"], None
            for n, video in enumerate(videos, start=1):
                if video != current:
                    if current is not None:
                        xml.append("</linkGrp>")
                    xml.append(f'<linkGrp targType="s" fromDoc="en/{video}.xml.gz" toDoc="tr/{video}.xml.gz">')
                    current = video
                xml.append(f'<link xtargets="{n};{n}" />')
            xml += ["</linkGrp>", "</cesAlign>"]
            zf.writestr("QED.en-tr.xml", "\n".join(xml))
