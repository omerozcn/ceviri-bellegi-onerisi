# Sonuçlar

Bu dosya `python -m ceviri_bellegi report` ile üretilir; elle düzenlemeyin.
Hata örnekleri veri lisansı nedeniyle depoya eklenmez: `artifacts/ornekler.md`.

## Deney 1: diller arası erişim

Her sorgunun tek ilgili kaydı vardır; Recall@k, referans çevirinin ilk k sonuçta bulunma oranıdır.

| yontem | R@1 | R@5 | R@10 | MRR@100 | sure_sn |
|---|---|---|---|---|---|
| random | 0.0 | 0.0 | 0.001 | 0.0004 | 0.4 |
| bm25 | 0.028 | 0.079 | 0.105 | 0.0529 | 0.9 |
| char_tfidf | 0.062 | 0.113 | 0.136 | 0.0887 | 3.5 |
| dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | 0.785 | 0.854 | 0.878 | 0.8175 | 0.1 |
| dense:sentence-transformers/LaBSE | 0.881 | 0.921 | 0.933 | 0.9 | 5.1 |

![Deney 1](xling_recall.png)

## Deney 2: çeviri belleği önerisi

| yontem | chrF_ilk1 | chrF_en_iyi5 | bulanik_eslesme_ort | bulanik_eslesme>=0.7 | sure_sn |
|---|---|---|---|---|---|
| random | 11.09 | 16.13 | 0.245 | 0.0 | 0.1 |
| bm25 | 16.75 | 23.29 | 0.394 | 0.027 | 0.8 |
| char_tfidf | 15.52 | 22.78 | 0.413 | 0.034 | 3.9 |
| dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | 15.44 | 21.63 | 0.356 | 0.015 | 2.3 |
| dense:sentence-transformers/LaBSE | 16.68 | 23.02 | 0.389 | 0.018 | 4.8 |

![Deney 2](tm_chrf.png)

## Deney 2c: tümce düzeyinde ve video düzeyinde ayrım

Video ayrımında değerlendirme tümceleri, çeviri belleğinde hiç tümcesi bulunmayan videolardan alınır.

| yontem | chrF_ilk1_tumce_ayrimi | chrF_ilk1_video_ayrimi | benzerlik>=0.7_tumce_ayrimi | benzerlik>=0.7_video_ayrimi |
|---|---|---|---|---|
| random | 11.09 | 10.92 | 0.0 | 0.0 |
| bm25 | 16.75 | 16.05 | 0.027 | 0.028 |
| char_tfidf | 15.52 | 14.26 | 0.034 | 0.025 |
| dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | 15.44 | 15.67 | 0.015 | 0.019 |
| dense:sentence-transformers/LaBSE | 16.68 | 16.67 | 0.018 | 0.024 |

## Eşleştirilmiş bootstrap (yüzde 95 güven aralığı)

Fark = yöntem A − yöntem B. Aralık sıfırı kapsıyorsa iki yöntem arasında bu veride ayırt edilebilir bir fark gösterilememiştir.

| deney | olcut | yontem_a | yontem_b | fark_a_eksi_b | ga95_alt | ga95_ust | sifir_aralikta | yeniden_ornekleme_birimi | birim_sayisi |
|---|---|---|---|---|---|---|---|---|---|
| xling | R@5 | bm25 | char_tfidf | -0.034 | -0.0498 | -0.0189 | False | video | 749 |
| xling | R@5 | bm25 | dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | -0.775 | -0.8022 | -0.7453 | False | video | 749 |
| xling | R@5 | bm25 | dense:sentence-transformers/LaBSE | -0.842 | -0.8663 | -0.8158 | False | video | 749 |
| xling | R@5 | char_tfidf | dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | -0.741 | -0.7692 | -0.7116 | False | video | 749 |
| xling | R@5 | char_tfidf | dense:sentence-transformers/LaBSE | -0.808 | -0.8344 | -0.779 | False | video | 749 |
| xling | R@5 | dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | dense:sentence-transformers/LaBSE | -0.067 | -0.0853 | -0.0489 | False | video | 749 |
| tm | chrF_ilk1 | bm25 | char_tfidf | 1.2304 | 0.6386 | 1.8133 | False | video | 769 |
| tm | chrF_ilk1 | bm25 | dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | 1.3106 | 0.7672 | 1.8949 | False | video | 769 |
| tm | chrF_ilk1 | bm25 | dense:sentence-transformers/LaBSE | 0.069 | -0.5215 | 0.7028 | True | video | 769 |
| tm | chrF_ilk1 | char_tfidf | dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | 0.0802 | -0.5275 | 0.7392 | True | video | 769 |
| tm | chrF_ilk1 | char_tfidf | dense:sentence-transformers/LaBSE | -1.1614 | -1.7893 | -0.498 | False | video | 769 |
| tm | chrF_ilk1 | dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | dense:sentence-transformers/LaBSE | -1.2417 | -1.8108 | -0.6584 | False | video | 769 |
| tm_video | chrF_ilk1 | bm25 | char_tfidf | 1.7959 | 1.1975 | 2.3838 | False | video | 302 |
| tm_video | chrF_ilk1 | bm25 | dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | 0.3821 | -0.2824 | 0.9861 | True | video | 302 |
| tm_video | chrF_ilk1 | bm25 | dense:sentence-transformers/LaBSE | -0.6125 | -1.2638 | 0.0059 | True | video | 302 |
| tm_video | chrF_ilk1 | char_tfidf | dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | -1.4138 | -1.9678 | -0.8947 | False | video | 302 |
| tm_video | chrF_ilk1 | char_tfidf | dense:sentence-transformers/LaBSE | -2.4083 | -3.0606 | -1.7032 | False | video | 302 |
| tm_video | chrF_ilk1 | dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | dense:sentence-transformers/LaBSE | -0.9946 | -1.5344 | -0.4141 | False | video | 302 |

## Deney 2b: bellek boyutunun etkisi

Aynı 1.000 değerlendirme tümcesi; her bellek bir sonrakinin ilk kayıtlarıdır.

| yontem | bellek | chrF_ilk1 | chrF_en_iyi5 | bulanik_eslesme_ort | bulanik_eslesme>=0.7 | arama_sure_sn |
|---|---|---|---|---|---|---|
| random | 20000 | 11.09 | 16.13 | 0.245 | 0.0 | 0.2 |
| random | 50000 | 11.19 | 15.92 | 0.24 | 0.0 | 0.5 |
| random | 100000 | 11.23 | 16.06 | 0.246 | 0.0 | 1.6 |
| random | 200000 | 10.9 | 16.02 | 0.243 | 0.0 | 2.4 |
| random | 386970 | 11.05 | 16.03 | 0.24 | 0.0 | 6.1 |
| bm25 | 20000 | 16.75 | 23.29 | 0.394 | 0.027 | 0.7 |
| bm25 | 50000 | 17.84 | 24.73 | 0.413 | 0.041 | 2.3 |
| bm25 | 100000 | 18.81 | 26.0 | 0.433 | 0.055 | 5.5 |
| bm25 | 200000 | 19.79 | 27.44 | 0.447 | 0.076 | 13.4 |
| bm25 | 386970 | 21.44 | 29.08 | 0.466 | 0.095 | 25.2 |
| char_tfidf | 20000 | 15.52 | 22.78 | 0.413 | 0.034 | 3.6 |
| char_tfidf | 50000 | 16.26 | 23.99 | 0.431 | 0.052 | 10.4 |
| char_tfidf | 100000 | 17.08 | 24.92 | 0.447 | 0.066 | 21.5 |
| char_tfidf | 200000 | 18.17 | 25.97 | 0.472 | 0.099 | 52.3 |
| char_tfidf | 386970 | 19.41 | 27.31 | 0.48 | 0.119 | 109.7 |
| dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | 20000 | 15.44 | 21.63 | 0.356 | 0.015 | 0.1 |
| dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | 50000 | 16.7 | 23.22 | 0.374 | 0.025 | 0.4 |
| dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | 100000 | 17.86 | 24.48 | 0.393 | 0.048 | 0.5 |
| dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | 200000 | 18.94 | 25.7 | 0.413 | 0.075 | 1.1 |
| dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | 386970 | 20.05 | 27.7 | 0.433 | 0.096 | 2.2 |
| dense:sentence-transformers/LaBSE | 20000 | 16.68 | 23.02 | 0.389 | 0.018 | 0.2 |
| dense:sentence-transformers/LaBSE | 50000 | 18.03 | 24.44 | 0.414 | 0.039 | 0.4 |
| dense:sentence-transformers/LaBSE | 100000 | 18.93 | 25.89 | 0.432 | 0.054 | 0.8 |
| dense:sentence-transformers/LaBSE | 200000 | 19.93 | 27.26 | 0.451 | 0.085 | 1.6 |
| dense:sentence-transformers/LaBSE | 386970 | 22.15 | 29.2 | 0.468 | 0.112 | 3.2 |

![Bellek boyutu](tm_scale.png)

## Deney 1 hata çözümlemesi (LaBSE, referansı ilk 5'te bulunamayan sorgular)

Türler `docs/etiketleme_yonergesi.md` dosyasında tanımlıdır. İlk etiketleme üretken bir yapay zekâ aracıyla yapılmıştır.

| tur | aciklama | sayi | oran | matematik_icerikli |
|---|---|---|---|---|
| hizalama_hatasi | Yanlış hizalanmış çift: referans çeviri başka bir tümceye ait | 32 | 0.405 | 10 |
| yanlis_dil | Yanlış dil: referans tümce Türkçe değil ya da sorgu İngilizce değil | 11 | 0.139 | 0 |
| kismi_hizalama | Kısmi hizalama: referans sorgunun bir kısmını karşılıyor ya da fazladan tümce taşıyor | 17 | 0.215 | 6 |
| model_hatasi | Sıralama hatası: referans doğru, model başka bir kaydı üste koymuş | 15 | 0.19 | 5 |
| birden_cok_dogru | Birden çok geçerli karşılık: referans doğru, modelin ilk önerisi de geçerli çeviri | 4 | 0.051 | 0 |
| toplam |  | 79 | 1.0 | 21 |
