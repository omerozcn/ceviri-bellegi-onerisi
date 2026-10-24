"""Yoğun erişimin testleri. Gerçek modeller CI'da indirilemediği için
sentence-transformers yerine aynı arayüzü sunan sahte bir model kullanılır."""

import numpy as np
import pytest

from ceviri_bellegi.experiments import run_tm, run_tm_scale, run_xling
from ceviri_bellegi.retrievers import DenseRetriever, build_retriever

VOCAB = ["area", "alan", "triangle", "üçgen", "water", "su", "boils", "kaynar", "cell", "hücre"]
# Aynı anlamdaki İngilizce ve Türkçe sözcük aynı boyuta düşer: çok dilli ortak uzay
DIM = {w: i // 2 for i, w in enumerate(VOCAB)}


class FakeModel:
    def __init__(self):
        self.calls = []

    def encode(self, texts, batch_size, normalize_embeddings, convert_to_numpy, show_progress_bar):
        self.calls.append(list(texts))
        out = np.full((len(texts), 5), 1e-3)  # sıfır vektörü önlemek için küçük taban
        for row, text in enumerate(texts):
            for word in text.lower().replace(".", "").split():
                if word in DIM:
                    out[row, DIM[word]] += 1
        if normalize_embeddings:
            out /= np.linalg.norm(out, axis=1, keepdims=True)
        return out


@pytest.fixture
def fake_model(monkeypatch):
    model = FakeModel()
    monkeypatch.setattr(DenseRetriever, "_load", lambda self: model)
    return model


def test_crosslingual_search_and_unit_norm(fake_model):
    retriever = DenseRetriever("fake-model").fit(["Su kaynar.", "Üçgen alan.", "Hücre."], "tr")
    assert np.allclose(np.linalg.norm(retriever.doc_embeddings, axis=1), 1.0)
    ids, scores = retriever.search(["The triangle area.", "Water boils."], "en", k=3)
    assert ids[:, 0].tolist() == [1, 0]
    assert np.all(np.diff(scores, axis=1) <= 0)  # büyükten küçüğe


def test_cache_avoids_second_encoding(fake_model, tmp_path):
    docs = ["Su kaynar.", "Hücre."]
    first = DenseRetriever("fake/model", cache_dir=tmp_path).encode(docs)
    second = DenseRetriever("fake/model", cache_dir=tmp_path).encode(docs)
    assert len(fake_model.calls) == 1
    assert np.array_equal(first, second)
    assert list(tmp_path.glob("fake_model-*.npy"))  # model adındaki "/" dosya adına girmez

    DenseRetriever("fake/model", cache_dir=tmp_path).encode(docs + ["Üçgen."])
    assert len(fake_model.calls) == 2  # farklı metinler farklı önbellek anahtarı


def test_e5_models_get_prefix(fake_model):
    DenseRetriever("intfloat/multilingual-e5-small").encode(["Su kaynar."])
    DenseRetriever("sentence-transformers/LaBSE").encode(["Su kaynar."])
    assert fake_model.calls == [["query: Su kaynar."], ["Su kaynar."]]


def test_build_retriever_dense_spec(tmp_path):
    retriever = build_retriever("dense:sentence-transformers/LaBSE", cache_dir=tmp_path)
    assert isinstance(retriever, DenseRetriever)
    assert retriever.model_name == "sentence-transformers/LaBSE" and retriever.cache_dir == tmp_path


def _memory():
    pairs = [("The water boils.", "Su kaynar."), ("Find the triangle area.", "Üçgenin alanını bul."),
             ("The cell divides.", "Hücre bölünür."), ("Water and cell.", "Su ve hücre.")]
    return [{"id": i, "src": s, "tgt": t, "video": f"v{i}"} for i, (s, t) in enumerate(pairs)]


def test_experiments_run_with_dense_method(fake_model, tmp_path):
    memory = _memory()
    test = [{"id": 0, "src": "Water boils fast.", "tgt": "Su hızla kaynar.", "video": "v9"}]
    rows = run_xling(memory, [0, 1, 2], ["dense:fake"], tmp_path / "r", tmp_path / "a", depth=4)
    assert rows[0]["R@1"] == 1.0
    rows = run_tm(memory, test, ["dense:fake"], tmp_path / "r", tmp_path / "a", k=2)
    assert rows[0]["chrF_ilk1"] > 0


def test_scale_encodes_memory_once(fake_model, tmp_path):
    memory = _memory()
    test = [{"id": 0, "src": "Water boils fast.", "tgt": "Su hızla kaynar."}]
    rows = run_tm_scale(memory, test, ["dense:fake"], [2, 4], tmp_path / "r", tmp_path / "a", k=1)
    assert [r["bellek"] for r in rows] == [2, 4]
    memory_calls = [c for c in fake_model.calls if len(c) == len(memory)]
    assert len(memory_calls) == 1  # gömmeler bellek boyutu başına yeniden hesaplanmaz
