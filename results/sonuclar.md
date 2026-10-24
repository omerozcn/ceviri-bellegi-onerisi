# Sonuçlar

Bu dosya `python -m ceviri_bellegi report` ile üretilir; elle düzenlemeyin.
Hata örnekleri veri lisansı nedeniyle depoya eklenmez: `artifacts/ornekler.md`.

## Deney 1: diller arası erişim

Her sorgunun tek ilgili kaydı vardır; Recall@k, referans çevirinin ilk k sonuçta bulunma oranıdır.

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

## Deney 2b: bellek boyutunun etkisi

Aynı 1.000 değerlendirme tümcesi; her bellek bir sonrakinin ilk kayıtlarıdır.

| yontem | bellek | chrF_ilk1 | chrF_en_iyi5 | bulanik_eslesme_ort | bulanik_eslesme>=0.7 | arama_sure_sn |
|---|---|---|---|---|---|---|
| random | 20000 | 11.09 | 16.13 | 0.239 | 0.0 | 0.5 |
| random | 50000 | 11.19 | 15.92 | 0.235 | 0.0 | 1.8 |
| random | 100000 | 11.23 | 16.06 | 0.24 | 0.0 | 3.7 |
| random | 200000 | 10.9 | 16.02 | 0.237 | 0.0 | 7.1 |
| random | 386970 | 11.05 | 16.03 | 0.233 | 0.0 | 12.0 |
| bm25 | 20000 | 16.79 | 23.31 | 0.39 | 0.028 | 1.2 |
| bm25 | 50000 | 17.81 | 24.74 | 0.408 | 0.041 | 2.1 |
| bm25 | 100000 | 18.9 | 26.05 | 0.429 | 0.056 | 6.9 |
| bm25 | 200000 | 19.79 | 27.45 | 0.442 | 0.076 | 15.9 |
| bm25 | 386970 | 21.42 | 29.12 | 0.463 | 0.095 | 31.8 |
| char_tfidf | 20000 | 15.52 | 22.78 | 0.408 | 0.034 | 4.3 |
| char_tfidf | 50000 | 16.26 | 23.99 | 0.425 | 0.052 | 13.1 |
| char_tfidf | 100000 | 17.08 | 24.92 | 0.443 | 0.066 | 28.1 |
| char_tfidf | 200000 | 18.17 | 25.97 | 0.468 | 0.099 | 60.6 |
| char_tfidf | 386970 | 19.42 | 27.31 | 0.477 | 0.119 | 124.5 |
| dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | 20000 | 15.44 | 21.63 | 0.35 | 0.015 | 0.4 |
| dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | 50000 | 16.7 | 23.22 | 0.367 | 0.025 | 0.9 |
| dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | 100000 | 17.86 | 24.48 | 0.385 | 0.048 | 1.4 |
| dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | 200000 | 18.94 | 25.7 | 0.403 | 0.075 | 3.5 |
| dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | 386970 | 20.05 | 27.7 | 0.425 | 0.096 | 6.2 |
| dense:sentence-transformers/LaBSE | 20000 | 16.68 | 23.02 | 0.377 | 0.018 | 0.5 |
| dense:sentence-transformers/LaBSE | 50000 | 18.03 | 24.44 | 0.402 | 0.039 | 0.6 |
| dense:sentence-transformers/LaBSE | 100000 | 18.93 | 25.89 | 0.42 | 0.054 | 1.0 |
| dense:sentence-transformers/LaBSE | 200000 | 19.93 | 27.26 | 0.442 | 0.085 | 1.9 |
| dense:sentence-transformers/LaBSE | 386970 | 22.15 | 29.2 | 0.458 | 0.112 | 3.6 |

![Bellek boyutu](tm_scale.png)

## Deney 1 hata çözümlemesi (LaBSE, referansı ilk 5'te bulunamayan sorgular)

Türler `docs/etiketleme_yonergesi.md` dosyasında tanımlıdır. İlk etiketleme üretken bir yapay zekâ aracıyla yapılmıştır.

| tur | aciklama | sayi | oran | matematik_icerikli |
|---|---|---|---|---|
| hizalama_hatasi | Veride doğru diye kayıtlı Türkçe tümce, sorgunun çevirisi değil | 32 | 0.405 | 10 |
| yanlis_dil | Hedef tümce Türkçe değil ya da kaynak İngilizce değil | 11 | 0.139 | 0 |
| kismi_hizalama | Doğru çeviri sorgunun yalnız bir kısmını içeriyor ya da fazladan tümce taşıyor | 17 | 0.215 | 6 |
| model_hatasi | Doğru çeviri sağlam; model başka bir tümceyi daha üste koymuş | 15 | 0.19 | 5 |
| birden_cok_dogru | Doğru çeviri sağlam; modelin ilk önerisi de geçerli bir çeviri | 4 | 0.051 | 0 |
| toplam |  | 79 | 1.0 | 21 |
