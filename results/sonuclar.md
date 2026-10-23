# Sonuçlar

Bu dosya `python -m ceviri_bellegi report` ile üretilir; elle düzenlemeyin.
Hata örnekleri veri lisansı nedeniyle depoya eklenmez: `artifacts/ornekler.md`.

## Deney 1: diller arası çift bulma

| yontem | R@1 | R@5 | R@10 | MRR@100 | sure_sn |
|---|---|---|---|---|---|
| random | 0.0 | 0.0 | 0.001 | 0.0004 | 0.8 |
| bm25 | 0.028 | 0.077 | 0.105 | 0.0529 | 0.9 |
| char_tfidf | 0.062 | 0.113 | 0.136 | 0.0887 | 4.0 |
| dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | 0.785 | 0.854 | 0.878 | 0.8175 | 120.8 |
| dense:sentence-transformers/LaBSE | 0.881 | 0.921 | 0.933 | 0.9 | 325.3 |

![Deney 1](xling_recall.png)

## Deney 2: çeviri belleği önerisi

| yontem | chrF_ilk1 | chrF_en_iyi5 | bulanik_eslesme_ort | bulanik_eslesme>=0.7 | sure_sn |
|---|---|---|---|---|---|
| random | 11.09 | 16.13 | 0.239 | 0.0 | 0.3 |
| bm25 | 16.79 | 23.31 | 0.39 | 0.028 | 1.6 |
| char_tfidf | 15.52 | 22.78 | 0.408 | 0.034 | 4.5 |
| dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | 15.44 | 21.63 | 0.35 | 0.015 | 85.1 |
| dense:sentence-transformers/LaBSE | 16.68 | 23.02 | 0.377 | 0.018 | 277.1 |

![Deney 2](tm_chrf.png)
