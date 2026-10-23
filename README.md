# Eğitim altyazıları için çeviri belleği önerisi

Doğal Dil İşleme dersi dönem projesi (2026). Öneri listesindeki **06 – Eski çeviriden uygun tümce önerme** konusuna dayanır.

Çevirmen yeni bir İngilizce eğitim videosu altyazısını Türkçeye çevirirken sistem, daha önce çevrilmiş altyazılar arasından benzer tümceleri bulur ve Türkçe çevirilerini başlangıç önerisi olarak gösterir. Böylece aynı terim ve kalıpların tutarlı çevrilmesi kolaylaşır.

| | |
|---|---|
| **Girdi** | Çevrilecek bir İngilizce altyazı tümcesi |
| **Çıktı** | Çeviri belleğinden en benzer 5 kayıt: bellekteki İngilizce tümce, Türkçe çevirisi ve benzerlik skoru |
| **Veri** | OPUS QED v2.0a (AMARA eğitim videosu altyazıları), İngilizce–Türkçe; 482.964 satır çiftinden temizleme sonrası örneklenmiş altküme |
| **Karşılaştırma** | Sözcük/karakter benzerliği (BM25, karakter n-gram TF-IDF) ile hazır çok dilli tümce vektörleri |
| **Ölçüm** | Doğru çeviri çiftinin ilk 5 sonuçta bulunması (Recall@5); ek olarak önerinin chrF puanı |

Ayrıntılı tanım ve iş planı: [`docs/proje_tanimi.md`](docs/proje_tanimi.md).

## Kapsam ve sınırlar

- Tek dil çifti: İngilizce → Türkçe.
- Yalnız metin; ses, zamanlama veya video işlenmez.
- Sistem çeviri **üretmez**; yalnız bellekte var olan çevirileri bulur ve sıralar.
- Model eğitimi yapılmaz; hazır modeller olduğu gibi kullanılır.
- Bellek boyutu varsayılan olarak 20.000 çifttir (`--memory-size` ile değiştirilebilir).

## Deneyler

**Deney 1 – Doğru çeviri çiftini bulma (diller arası).** Bellekten seçilen 1.000 İngilizce tümce sorgu olarak verilir; sistem bellekteki 20.000 Türkçe tümce arasında doğru çevirisini arar. Sözcük benzerliği burada yalnız ortak dizgilerden (sayı, özel ad, alıntı sözcük) yararlanabilir; çok dilli vektörler ise anlam üzerinden eşleştirir. Ölçüt: Recall@1/5/10 ve MRR.

**Deney 2 – Çeviri belleği önerisi.** Bellekte bulunmayan 1.000 yeni İngilizce tümce için bellekteki benzer İngilizce tümceler bulunur ve Türkçe çevirileri önerilir. Önerinin, tümcenin gerçek çevirisine ne kadar yakın olduğu chrF ile ölçülür. Kaynak tarafındaki bulanık eşleşme oranı da (çeviri belleği araçlarındaki “%70 eşleşme” gibi) raporlanır.

| Yöntem | Açıklama |
|---|---|
| `random` | Rastgele sıralama (alt sınır) |
| `bm25` | Sözcük temelli Okapi BM25 |
| `char_tfidf` | Karakter 2–4 gram TF-IDF ve kosinüs benzerliği |
| `dense:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | Küçük çok dilli tümce vektörü modeli |
| `dense:sentence-transformers/LaBSE` | Çeviri çifti bulma için eğitilmiş çok dilli model |

## Kurulum

Python 3.10 veya üstü gerekir.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

`sentence-transformers` PyTorch'u da kurar. Yalnız GPU'suz bir bilgisayarda çalışılacaksa önce CPU sürümü kurulabilir: `pip install torch --index-url https://download.pytorch.org/whl/cpu`. Modeller ilk kullanımda Hugging Face'ten indirilir (LaBSE yaklaşık 1,8 GB).

## Çalıştırma

```bash
# 1. Veriyi indir (data/raw/ altına; depoya eklenmez)
python -m ceviri_bellegi download

# 2. Temizle, tekrarları at, bellek/test bölümlerini oluştur
python -m ceviri_bellegi prepare --memory-size 20000 --n-queries 1000 --seed 42

# 3. Deneyleri çalıştır (yalnız hızlı yöntemler için: --methods random,bm25,char_tfidf)
python -m ceviri_bellegi evaluate --experiment all

# 4. Tablo ve grafikleri üret → results/sonuclar.md
#    Hata örnekleri → artifacts/ornekler.md (veri alıntısı içerdiği için depoya eklenmez)
python -m ceviri_bellegi report

# Hizalama kalitesini elle incelemek için 100 rastgele çift → data/processed/elle_kontrol.csv
python -m ceviri_bellegi sample -n 100

# Deney 2'yi büyüyen bellekle tekrarla (20 bin → tüm veri, ~2 saat CPU) → results/tm_scale.csv
python -m ceviri_bellegi scale

# Deney 1 hatalarını etiketle: dışa aktar → artifacts/hata_etiketleri_*.csv içindeki "tur"
# sütununu doldur → türleri say (results/hata_turleri.csv)
python -m ceviri_bellegi errors export
python -m ceviri_bellegi errors summary

# Tek bir tümce için öneri
python -m ceviri_bellegi suggest "Let's find the area of this triangle." --method dense:sentence-transformers/LaBSE

# İsteğe bağlı arayüz
streamlit run app.py

# Birim testleri (veri indirmeden çalışır)
pytest
```

Otomatik indirme çalışmazsa [OPUS](https://opus.nlpl.eu) sitesinde QED korpusunu bulup `en-tr` çifti için **Moses** biçimli zip dosyasını indirip `data/raw/` klasörüne koyun.

## Depo yapısı

```
ceviri_bellegi/
  data.py         indirme, okuma, temizleme, bölme
  normalize.py    Türkçeye duyarlı küçük harf ve sözcüklere ayırma
  retrievers.py   random, BM25, karakter TF-IDF, çok dilli vektör arama
  metrics.py      Recall@k, MRR, chrF, bulanık eşleşme
  experiments.py  Deney 1, Deney 2 ve bellek boyutu deneyi
  errors.py       hata örneklerini etiketleme ve tür sayımı
  report.py       tablolar, grafikler, hata örnekleri
  __main__.py     komut satırı
app.py            isteğe bağlı Streamlit arayüzü
tests/            birim ve uçtan uca testler (elle yazılmış küçük örnekle)
docs/             proje tanımı ve rapor taslağı
results/          ölçüm tabloları, grafikler, veri özeti (depoya eklenir)
data/, artifacts/ indirilen veri, vektör önbelleği, tahminler, hata örnekleri (depoya eklenmez)
```

## Sonuçlar

İlk çalıştırma: QED v2.0a EN–TR, 20.000 çiftlik bellek, 1.000 sorgu, seed 42, 4 çekirdekli CPU. Temizleme sonrası 482.964 satırdan 387.970 çift kaldı (`results/veri_ozeti.json`). Ayrıntılar ve grafikler: [`results/sonuclar.md`](results/sonuclar.md).

**Deney 1 – doğru Türkçe çeviriyi 20.000 aday arasından bulma**

| Yöntem | R@1 | R@5 | R@10 | MRR@100 | Süre (sn) |
|---|---|---|---|---|---|
| Rastgele | 0,000 | 0,000 | 0,001 | 0,000 | 0,8 |
| BM25 | 0,028 | 0,077 | 0,105 | 0,053 | 0,9 |
| Karakter TF-IDF | 0,062 | 0,113 | 0,136 | 0,089 | 4,0 |
| MiniLM (çok dilli) | 0,785 | 0,854 | 0,878 | 0,818 | 120,8 |
| LaBSE | **0,881** | **0,921** | **0,933** | **0,900** | 325,3 |

**Deney 2 – bellekte olmayan yeni tümce için öneri**

| Yöntem | chrF (1. öneri) | chrF (en iyi 5) | Ort. bulanık eşleşme | Eşleşme ≥ %70 olan sorgu |
|---|---|---|---|---|
| Rastgele | 11,09 | 16,13 | 0,239 | %0,0 |
| BM25 | 16,79 | **23,31** | 0,390 | %2,8 |
| Karakter TF-IDF | 15,52 | 22,78 | **0,408** | **%3,4** |
| MiniLM (çok dilli) | 15,44 | 21,63 | 0,350 | %1,5 |
| LaBSE | **16,68** | 23,02 | 0,377 | %1,8 |

**Deney 2b – bellek boyutunun etkisi** (aynı 1.000 test tümcesi, iç içe büyüyen bellek; chrF, 1. öneri)

| Yöntem | 20 bin | 50 bin | 100 bin | 200 bin | 387 bin (tümü) |
|---|---|---|---|---|---|
| Rastgele | 11,09 | 11,19 | 11,23 | 10,90 | 11,05 |
| BM25 | 16,79 | 17,81 | 18,90 | 19,79 | **21,42** |
| Karakter TF-IDF | 15,52 | 16,26 | 17,08 | 18,17 | 19,42 |
| MiniLM (çok dilli) | 15,44 | 16,70 | 17,86 | 18,94 | 20,05 |
| LaBSE | 16,68 | 18,03 | **18,93** | **19,93** | **22,15** |

Tüm bellekte sorguların %9,5–11,9'u için %70 üstü benzer bir tümce bulunuyor (20 binde %1,5–3,4). LaBSE satırları, bulut ortamının CPU'sunda 2 saatlik iş sınırına takıldığı için proje sahibinin bilgisayarında GPU ile üretildi; 20 binlik bellekteki sonuç CPU'daki çalıştırmayla birebir aynı. `arama_sure_sn` sütunu bu yüzden LaBSE için farklı donanımı yansıtır.

**Deney 1 hata türleri** (LaBSE'nin ilk 5'te bulamadığı 79 sorgu; ilk etiketleme üretken bir yapay zekâ aracıyla yapıldı, proje sahibi tarafından kontrol edilecek)

| Tür | Sayı | Oran |
|---|---|---|
| Hizalama hatası (kayıtlı çeviri başka tümceye ait) | 32 | %40,5 |
| Yanlış dil (hedef tümce Türkçe değil) | 11 | %13,9 |
| Kısmi hizalama (eksik ya da fazladan tümce) | 17 | %21,5 |
| Model hatası (çeviri doğru, model başka tümce seçmiş) | 15 | %19,0 |
| Modelin önerisi de geçerli çeviri | 4 | %5,1 |

İlk gözlemler (elle inceleme tamamlanınca kesinleşecek):

- Deney 1'de çok dilli vektörler sözcük tabanlı yöntemlerden çok daha iyi. LaBSE'nin ilk 5'te bulamadığı 79 sorgunun bir kısmında veride "doğru çeviri" olarak kayıtlı Türkçe tümce aslında başka bir tümcenin çevirisi (hizalama hatası); bu yüzden gerçek başarı tablodakinden yüksek olabilir.
- Deney 1 hatalarının yarısından fazlası (43/79) veriden kaynaklanıyor; bu sorgularda hiçbir yöntem doğru cevabı bulamaz.
- Deney 2'de tüm yöntemler rastgeleden iyi ama aralarındaki fark küçük. Bellek büyüdükçe bütün yöntemler düzenli iyileşiyor, rastgele sıralama değişmiyor: çeviri belleğinin yararı, bellekte gerçekten yakın tümceler bulunmasına bağlı.
- Deney 1'in tersine, aynı dildeki aramada (Deney 2) yöntemler birbirine yakın: basit BM25 her bellek boyutunda MiniLM'den biraz önde. LaBSE yalnız 20 binde BM25'in az gerisinde (16,68'e karşı 16,79); 50 binden itibaren önde ya da başa baş, tüm bellekte en iyi sonucu veriyor (22,15'e karşı 21,42). Farklar küçük olduğu için anlamlılığı ayrıca sınanmalı.

## Veri ve lisans

QED korpusu OPUS üzerinden dağıtılır. İndirilen paketteki LICENSE dosyasına göre korpus Qatar Computing Research Institute'a aittir ("All rights reserved") ve **yalnız araştırma amacıyla** kullanıma açıktır. Bu nedenle veri ve veriden alınmış tümceler (tahmin dosyaları, hata örnekleri) depoya eklenmez; `download` komutu veriyi doğrudan OPUS'tan indirir. Depoda yalnız kod, ölçüm tabloları ve grafikler bulunur. Raporda yalnız hata analizi için kısa tümce örnekleri alıntılanır.

## Kaynaklar

- A. Abdelali, F. Guzman, H. Sajjad, S. Vogel. *The AMARA Corpus: Building Parallel Language Resources for the Educational Domain.* LREC 2014. (QED)
- J. Tiedemann. *Parallel Data, Tools and Interfaces in OPUS.* LREC 2012.
- S. Robertson, H. Zaragoza. *The Probabilistic Relevance Framework: BM25 and Beyond.* 2009.
- N. Reimers, I. Gurevych. *Making Monolingual Sentence Embeddings Multilingual using Knowledge Distillation.* EMNLP 2020. (paraphrase-multilingual-MiniLM-L12-v2)
- F. Feng, Y. Yang, D. Cer, N. Arivazhagan, W. Wang. *Language-agnostic BERT Sentence Embedding.* ACL 2022. (LaBSE)
- M. Popović. *chrF: character n-gram F-score for automatic MT evaluation.* WMT 2015.
- M. Post. *A Call for Clarity in Reporting BLEU Scores.* WMT 2018. (sacreBLEU)
- Kütüphaneler: scikit-learn, sentence-transformers, sacreBLEU, NumPy, SciPy, Matplotlib, Streamlit.

## Üretken yapay zekâ kullanımı

Deponun ilk iskeleti (kod yapısı, testler, README ve doküman taslakları) üretken bir yapay zekâ aracıyla oluşturulmuştur. Deney sonuçları, hata analizi ve rapor metni proje sahibi tarafından üretilecek; yapay zekâ kullanımı sonuç raporunda ayrıca belirtilecektir.

## Katkılar

| Ad Soyad | Öğrenci no | Katkı |
|---|---|---|
| _doldurulacak_ | | |
