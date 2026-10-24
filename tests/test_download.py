"""İndirme kodunun testleri; ağa çıkılmaz, requests.get sahte yanıtla değiştirilir."""

import pytest
import requests

from ceviri_bellegi import data


class FakeResponse:
    def __init__(self, payload=None, chunks=(), status=200):
        self.payload, self.chunks, self.status = payload, list(chunks), status
        self.headers = {"content-length": str(sum(len(c) for c in self.chunks))}

    def raise_for_status(self):
        if self.status >= 400:
            raise requests.HTTPError(f"HTTP {self.status}")

    def json(self):
        return self.payload

    def iter_content(self, chunk_size):
        return iter(self.chunks)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_opus_url_uses_api_answer(monkeypatch):
    payload = {"corpora": [{"url": "https://example.org/x.tmx.gz"}, {"url": "https://example.org/en-tr.txt.zip"}]}
    seen = {}

    def fake_get(url, params, timeout):
        seen.update(params)
        return FakeResponse(payload)

    monkeypatch.setattr(requests, "get", fake_get)
    assert data.opus_url("en", "tr") == "https://example.org/en-tr.txt.zip"
    assert seen["corpus"] == "QED" and seen["preprocessing"] == "moses"


@pytest.mark.parametrize("failure", [requests.ConnectionError("yok"), ValueError("bozuk json")])
def test_opus_url_falls_back(monkeypatch, failure):
    def fake_get(*args, **kwargs):
        raise failure

    monkeypatch.setattr(requests, "get", fake_get)
    assert data.opus_url("tr", "en") == "https://object.pouta.csc.fi/OPUS-QED/v2.0a/moses/en-tr.txt.zip"


def test_download_writes_file_and_skips_existing(monkeypatch, tmp_path):
    calls = []

    def fake_get(url, stream=False, timeout=None, params=None):
        calls.append(url)
        if params is not None:  # OPUS API çağrısı
            return FakeResponse({"corpora": []})
        return FakeResponse(chunks=[b"PK", b"veri"])

    monkeypatch.setattr(requests, "get", fake_get)
    path = data.download(tmp_path, "en", "tr")
    assert path.read_bytes() == b"PKveri"
    assert not list(tmp_path.glob("*.part"))  # yarım dosya kalmamalı
    n_calls = len(calls)
    assert data.download(tmp_path, "en", "tr") == path and len(calls) == n_calls  # yeniden indirmez


def test_failed_download_leaves_no_file(monkeypatch, tmp_path):
    def fake_get(url, stream=False, timeout=None, params=None):
        return FakeResponse({"corpora": []}) if params is not None else FakeResponse(status=404)

    monkeypatch.setattr(requests, "get", fake_get)
    with pytest.raises(requests.HTTPError):
        data.download(tmp_path, "en", "tr")
    assert not list(tmp_path.glob("*.zip"))
