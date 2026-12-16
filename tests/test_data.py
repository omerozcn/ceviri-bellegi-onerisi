import pytest

from ceviri_bellegi.data import (clean_pairs, make_splits, package_stats, read_jsonl, read_moses_zip,
                                 write_jsonl)


def test_read_moses_zip_keeps_alignment(moses_zip):
    pairs = read_moses_zip(moses_zip, "en", "tr")
    assert len(pairs) == 17
    assert pairs[-1][1].startswith("Metnin")  # U+2028 satırı bölmemeli


def test_clean_pairs_reasons(moses_zip):
    kept, stats = clean_pairs(read_moses_zip(moses_zip, "en", "tr"), "en", "tr")
    assert stats["ses_etiketi"] == 1
    assert stats["tekrar"] == 1
    assert stats["uzunluk"] >= 1
    assert stats["cevrilmemis"] == 0  # "Khan Academy" uzunluk filtresine takılır
    assert stats["kalan"] == len(kept) == 13
    assert stats["toplam"] == sum(v for k, v in stats.items() if k not in ("toplam", "kalan")) + len(kept)


def test_clean_pairs_untranslated():
    _, stats = clean_pairs([("This line was not translated.", "This line was not translated.")], "en", "tr")
    assert stats["cevrilmemis"] == 1


def test_make_splits_disjoint(pairs):
    memory, test, xling = make_splits(pairs, memory_size=8, n_queries=3, seed=1)
    assert len(memory) == 8 and len(test) == 3 and len(xling) == 3
    assert not {m["src"] for m in memory} & {t["src"] for t in test}
    assert all(0 <= i < 8 for i in xling)
    assert make_splits(pairs, 8, 3, seed=1) == (memory, test, xling)


def test_make_splits_too_small(pairs):
    with pytest.raises(ValueError):
        make_splits(pairs, memory_size=20, n_queries=5, seed=0)


def test_jsonl_roundtrip(tmp_path):
    rows = [{"src": "a", "tgt": "ğüşıöç"}]
    write_jsonl(tmp_path / "x.jsonl", rows)
    assert read_jsonl(tmp_path / "x.jsonl") == rows


def _zip_with_alignment(tmp_path, pairs, docs):
    import zipfile

    path = tmp_path / "QED.en-tr.txt.zip"
    xml = ['<?xml version="1.0" encoding="utf-8"?>', "<cesAlign>"]
    current = None
    for n, doc in enumerate(docs, start=1):
        if doc != current:
            if current is not None:
                xml.append("</linkGrp>")
            xml.append(f'<linkGrp targType="s" fromDoc="en/{doc}.xml.gz" toDoc="tr/{doc}.xml.gz">')
            current = doc
        xml.append(f'<link xtargets="{n};{n}" />')
        if n == 2:
            xml.append('<link xtargets="99;" />')  # boş taraflı bağlantı Moses satırı değildir
    xml += ["</linkGrp>", "</cesAlign>"]
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("QED.en-tr.en", "\n".join(s for s, _ in pairs) + "\n")
        zf.writestr("QED.en-tr.tr", "\n".join(t for _, t in pairs) + "\n")
        zf.writestr("QED.en-tr.xml", "\n".join(xml))
    return path


def test_read_documents_from_alignment(tmp_path, pairs):
    docs = ["v1"] * 4 + ["v2"] * 4 + ["v3"] * 4
    path = _zip_with_alignment(tmp_path, pairs, docs)
    with_docs = read_moses_zip(path, "en", "tr", documents=True)
    assert [p[2] for p in with_docs] == docs
    assert read_moses_zip(path, "en", "tr") == pairs  # varsayılan: belge kimliği yok


def test_video_split_keeps_videos_apart(pairs):
    from ceviri_bellegi.data import make_video_splits

    with_docs = [(s, t, f"v{i // 2}") for i, (s, t) in enumerate(pairs)]  # 6 video, ikişer tümce
    memory, test, n_test_videos = make_video_splits(with_docs, memory_size=6, n_queries=2, seed=0,
                                                    test_video_share=0.34)
    assert n_test_videos == 2
    assert not {m["video"] for m in memory} & {t["video"] for t in test}
    assert make_video_splits(with_docs, 6, 2, 0, 0.34) == (memory, test, n_test_videos)


def test_clean_pairs_keeps_document_ids():
    kept, _ = clean_pairs([("This sentence has words.", "Bu tümcede sözcükler var.", "v9")], "en", "tr")
    assert kept == [("This sentence has words.", "Bu tümcede sözcükler var.", "v9")]


def test_package_stats_counts_multi_sentence_units(tmp_path, moses_zip):
    import zipfile

    path = tmp_path / "xml_paketi.zip"  # moses_zip ile aynı adı taşırsa onun üzerine yazar
    xml = "\n".join([
        "<cesAlign>",
        '<linkGrp targType="s" fromDoc="en/a.xml.gz" toDoc="tr/a.xml.gz">',
        '<link xtargets="1;1" />', '<link xtargets="2 3;2" />', '<link xtargets="4;" />',
        "</linkGrp>",
        '<linkGrp targType="s" fromDoc="en/b.xml.gz" toDoc="tr/b.xml.gz">',
        '<link xtargets="1;1 2 3" />',
        "</linkGrp>", "</cesAlign>",
    ])
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("QED.en-tr.en", "a\nb\nc\n")
        zf.writestr("QED.en-tr.tr", "a\nb\nc\n")
        zf.writestr("QED.en-tr.xml", xml)
    # Boş taraflı bağlantı (4;) birim sayılmaz; "2 3;2" ve "1;1 2 3" birden çok tümcelidir
    assert package_stats(path, "en", "tr") == {"hizalama_birimi": 3, "video": 2, "tumce_en": 4,
                                               "tumce_tr": 5, "birden_cok_tumceli_birim": 2}
    assert package_stats(moses_zip, "en", "tr") is None  # hizalama XML'i olmayan paket


def test_read_moses_zip_rejects_misaligned_files(tmp_path):
    import zipfile

    path = tmp_path / "bozuk.zip"
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("QED.en-tr.en", "a\nb\n")
        zf.writestr("QED.en-tr.tr", "a\n")
    with pytest.raises(ValueError, match="Satır sayıları"):
        read_moses_zip(path, "en", "tr")


def test_read_moses_zip_rejects_alignment_count_mismatch(tmp_path, pairs):
    from conftest import write_qed_zip

    path = tmp_path / "QED.en-tr.txt.zip"
    write_qed_zip(path, pairs, ["v1"] * (len(pairs) - 1))
    with pytest.raises(ValueError, match="Hizalama XML"):
        read_moses_zip(path, "en", "tr", documents=True)


def test_clean_pairs_length_ratio_and_sound_tags():
    pairs = [("This is a fairly long English sentence here.", "Kısa."),
             ("[Applause] ", "[Alkış]"), ("♪ la la la ♪", "♪ la la ♪")]
    kept, stats = clean_pairs(pairs, "en", "tr")
    assert kept == []
    assert stats["uzunluk_orani"] == 1 and stats["ses_etiketi"] == 2


def test_make_splits_rejects_more_queries_than_memory(pairs):
    with pytest.raises(ValueError, match="bellek"):
        make_splits(pairs, memory_size=3, n_queries=4, seed=0)


def test_video_split_needs_document_ids(pairs):
    from ceviri_bellegi.data import make_video_splits

    with pytest.raises(ValueError, match="belge kimliği"):
        make_video_splits(pairs, memory_size=4, n_queries=2, seed=0)
