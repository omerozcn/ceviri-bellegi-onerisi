"""Çeviri belleğinde arama yöntemleri.

Her yöntem önce belleği (``fit``) dizinler, sonra sorgular için en yüksek
skorlu k kaydı (``search``) döndürür. Sorgu ve bellek dili farklı olabilir:
diller arası aramada İngilizce sorgu doğrudan Türkçe tümcelerle karşılaştırılır.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer

from .normalize import normalize, tokenize


def top_k(scores: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
    """Her satırdaki en yüksek k skoru büyükten küçüğe döndürür. Eşit skorlarda
    küçük kayıt numarası önce gelir; sıralama böylece tanımlı ve tekrarlanabilir olur."""
    n_rows, n_docs = scores.shape
    k = min(k, n_docs)
    ids = np.empty((n_rows, k), dtype=np.int64)
    top = np.empty((n_rows, k), dtype=scores.dtype)
    for r, row in enumerate(scores):
        kth = np.partition(row, n_docs - k)[n_docs - k]
        above = np.flatnonzero(row > kth)
        ties = np.flatnonzero(row == kth)[:k - len(above)]
        chosen = np.concatenate([above, ties])
        order = np.lexsort((chosen, -row[chosen]))
        ids[r], top[r] = chosen[order], row[chosen][order]
    return ids, top


def _identity(tokens: list[str]) -> list[str]:
    return tokens


class Retriever:
    name = "base"

    def fit(self, docs: list[str], lang: str) -> "Retriever":
        raise NotImplementedError

    def encode_queries(self, queries: list[str], lang: str):
        raise NotImplementedError

    def _scores(self, encoded) -> np.ndarray:
        raise NotImplementedError

    def search(self, queries: list[str], lang: str, k: int = 10,
               batch_size: int = 256) -> tuple[np.ndarray, np.ndarray]:
        encoded = self.encode_queries(queries, lang)
        ids, scores = [], []
        for start in range(0, len(queries), batch_size):
            batch_ids, batch_scores = top_k(self._scores(encoded[start:start + batch_size]), k)
            ids.append(batch_ids)
            scores.append(batch_scores)
        return np.vstack(ids), np.vstack(scores)


class RandomRetriever(Retriever):
    """Başvuru yöntemi: belleği rastgele sıralar."""

    name = "random"

    def __init__(self, seed: int = 0):
        self.rng = np.random.default_rng(seed)

    def fit(self, docs, lang):
        self.n_docs = len(docs)
        return self

    def encode_queries(self, queries, lang):
        return np.arange(len(queries))

    def _scores(self, encoded):
        return self.rng.random((len(encoded), self.n_docs))


class BM25Retriever(Retriever):
    """Sözcüksel erişim: Okapi BM25 (seyrek matrislerle).

    Terim ağırlığı ln((N - n_t + 0,5) / (n_t + 0,5) + 1) biçimindedir; bu varyant
    negatif olmaz. Sorgu terimleri bir kez sayılır. k1 ve b yaygın varsayılanlardır,
    geliştirme kümesinde ayarlanmamıştır."""

    name = "bm25"

    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b

    def fit(self, docs, lang):
        self.vectorizer = CountVectorizer(analyzer=_identity)
        tf = self.vectorizer.fit_transform([tokenize(d, lang) for d in docs]).tocsr()
        tf = tf.astype(np.float64)
        n_docs = tf.shape[0]
        df = np.bincount(tf.indices, minlength=tf.shape[1])
        idf = np.log((n_docs - df + 0.5) / (df + 0.5) + 1.0)
        doc_len = np.asarray(tf.sum(axis=1)).ravel()
        norm = self.k1 * (1 - self.b + self.b * doc_len / doc_len.mean())
        rows = np.repeat(np.arange(n_docs), np.diff(tf.indptr))
        tf.data = idf[tf.indices] * tf.data * (self.k1 + 1) / (tf.data + norm[rows])
        self.weights = tf.T.tocsr()
        return self

    def encode_queries(self, queries, lang):
        encoded = self.vectorizer.transform([tokenize(q, lang) for q in queries]).tocsr()
        encoded.data[:] = 1.0  # her sorgu sözcüğü bir kez sayılır
        return encoded

    def _scores(self, encoded):
        return (encoded @ self.weights).toarray()


class CharTfidfRetriever(Retriever):
    """Sözcüksel erişim: karakter n-gram TF-IDF (alt doğrusal terim sıklığı) ve
    kosinüs benzerliği. Ters belge sıklığı yalnız bellekten öğrenilir."""

    name = "char_tfidf"

    def __init__(self, ngram_range: tuple[int, int] = (2, 4)):
        self.ngram_range = ngram_range

    def fit(self, docs, lang):
        self.vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=self.ngram_range,
                                          sublinear_tf=True, lowercase=False)
        self.matrix = self.vectorizer.fit_transform([normalize(d, lang) for d in docs]).T.tocsr()
        return self

    def encode_queries(self, queries, lang):
        return self.vectorizer.transform([normalize(q, lang) for q in queries]).tocsr()

    def _scores(self, encoded):
        return (encoded @ self.matrix).toarray()


class DenseRetriever(Retriever):
    """Yoğun erişim: ön eğitimli çok dilli tümce gömmeleri (sentence-transformers),
    çift kodlayıcı düzeni. Gömmeler birim uzunluğa normalleştirildiği için iç
    çarpım kosinüs benzerliğine eşittir."""

    def __init__(self, model_name: str, cache_dir: Path | None = None, batch_size: int = 64):
        self.model_name = model_name
        self.name = f"dense:{model_name}"
        self.cache_dir = cache_dir
        self.batch_size = batch_size
        self._model = None
        # E5 modelleri girdinin başında görev önekini bekler
        self.prefix = "query: " if "e5" in model_name.lower() else ""

    def _load(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def encode(self, texts: list[str]) -> np.ndarray:
        cache = None
        if self.cache_dir is not None:
            digest = hashlib.sha1("\n".join([self.model_name, *texts]).encode("utf-8")).hexdigest()
            safe = re.sub(r"[^A-Za-z0-9._-]+", "_", self.model_name)
            cache = self.cache_dir / f"{safe}-{digest[:16]}.npy"
            if cache.exists():
                return np.load(cache)
        embeddings = self._load().encode(
            [self.prefix + t for t in texts], batch_size=self.batch_size,
            normalize_embeddings=True, convert_to_numpy=True,
            show_progress_bar=len(texts) > 1000,
        ).astype(np.float32)
        if cache is not None:
            cache.parent.mkdir(parents=True, exist_ok=True)
            np.save(cache, embeddings)
        return embeddings

    def fit(self, docs, lang):
        return self.use_embeddings(self.encode(docs))

    def use_embeddings(self, embeddings: np.ndarray) -> "DenseRetriever":
        """Önceden hesaplanmış bellek vektörlerini kullanır (ör. büyük belleğin bir alt kümesi)."""
        self.doc_embeddings = embeddings
        return self

    def encode_queries(self, queries, lang):
        return self.encode(queries)

    def _scores(self, encoded):
        return encoded @ self.doc_embeddings.T


def build_retriever(spec: str, cache_dir: Path | None = None, seed: int = 0) -> Retriever:
    """Yöntem tanımından arayıcı üretir: random, bm25, char_tfidf veya dense:<model>."""
    if spec == "random":
        return RandomRetriever(seed)
    if spec == "bm25":
        return BM25Retriever()
    if spec == "char_tfidf":
        return CharTfidfRetriever()
    if spec.startswith("dense:"):
        return DenseRetriever(spec.split(":", 1)[1], cache_dir=cache_dir)
    raise ValueError(f"Bilinmeyen yöntem: {spec}")
