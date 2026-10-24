# Eğitim altyazıları için çeviri belleği önerisi

Doğal Dil İşleme dersi dönem projesi (2026). Öneri listesindeki **06 – Eski çeviriden uygun tümce önerme** konusuna dayanır.

Çevirmen yeni bir İngilizce eğitim videosu altyazısını Türkçeye çevirirken sistem, daha önce çevrilmiş altyazıların oluşturduğu çeviri belleğinde benzer tümceleri arar ve Türkçe karşılıklarını başlangıç önerisi olarak sıralar. Görev bir **bilgi erişimi** görevidir: sorgu bir tümce, koleksiyon çeviri belleğidir; sistem çeviri üretmez, var olan kayıtları sıralar.

| | |
|---|---|
| **Girdi** | Çevrilecek bir İngilizce altyazı tümcesi (sorgu) |
| **Çıktı** | Çeviri belleğinden en yüksek skorlu 5 kayıt: bellekteki İngilizce tümce, Türkçe karşılığı ve skor |
| **Veri** | OPUS QED v2.0a paralel derlemi (AMARA eğitim videosu altyazıları), İngilizce–Türkçe; 482.964 hizalama biriminden (4.836 video) ön işlem sonrası örneklem |
| **Karşılaştırma** | Sözcüksel erişim (BM25, karakter n-gram TF-IDF) ile çok dilli tümce gömmeleriyle yoğun erişim; rastgele sıralama başvuru yöntemi |
| **Ölçüm** | Doğru çeviri çiftinin ilk 5 sonuçta bulunması (Recall@5), MRR; önerilerde chrF |

Ayrıntılı tanım ve iş planı: [`docs/proje_tanimi.md`](docs/proje_tanimi.md). Metinlerde ders kitabının terimleri kullanılır; eşleme tablosu: [`docs/terimler.md`](docs/terimler.md).

## Kapsam ve sınırlar

- Tek dil çifti: İngilizce → Türkçe.
- Yalnız metin; ses, zamanlama veya video işlenmez.
- Sistem çeviri **üretmez**; yalnız çeviri belleğinde var olan karşılıkları bulur ve sıralar.
- Eğitim veya ince ayar yapılmaz; ön eğitimli modeller olduğu gibi kullanılır.
- Çeviri belleği varsayılan olarak 20.000 çifttir (`--memory-size` ile değiştirilebilir).

## Deneyler

**Deney 1 – Doğru çeviri çiftini bulma (diller arası erişim).** Bellekten seçilen 1.000 İngilizce tümce sorgu olarak verilir; sistem bellekteki 20.000 Türkçe tümceyi sıralar. Her sorgunun tek ilgili kaydı, paralel derlemde onunla eşlenmiş Türkçe tümcedir. İlgili kayıt sayısı 1 olduğu için Recall@k, “ilgili kaydın ilk k sonuçta bulunma oranı”na eşittir. MRR@100, ilk 100 sonuç içinde ters sıra ortalamasıdır; ilgili kayıt ilk 100'de yoksa sorgu 0 katkı verir. Sözcüksel yöntemler burada yalnız iki dilde aynen geçen dizgilerden (sayı, özel ad, alıntı sözcük) yararlanabilir.

**Deney 2 – Çeviri belleği önerisi.** Değerlendirme kümesindeki, bellekte bulunmayan 1.000 İngilizce tümce için bellekteki İngilizce tümceler sıralanır ve Türkçe karşılıkları öneri olarak sunulur. Önerinin, sorgunun referans çevirisine yakınlığı chrF ile ölçülür. İlk sıradaki bellek tümcesinin sorguya karakter düzeyinde benzerlik oranı da (çeviri belleği araçlarındaki “bulanık eşleşme yüzdesi”ne benzer) raporlanır.

**Deney 2b – Bellek boyutu.** Deney 2 aynı değerlendirme kümesiyle, iç içe büyüyen belleklerde (20 bin → 387 bin çift) tekrarlanır.

**Deney 2c – Video düzeyinde ayrım.** Ana deneylerde bellek ve değerlendirme kümesi tümce düzeyinde ayrılır; aynı videodan tümceler iki tarafa da düşebilir. Deney 2c'de videoların %10'u (469 video) yalnız değerlendirmeye ayrılır ve bellek kalan videolardan örneklenir. Böylece “bilinen videolardaki yeni tümceler” ile “hiç görülmemiş videolar” ayrı ölçülür.

**Belirsizlik.** Yöntem farkları için eşleştirilmiş bootstrap ile yüzde 95 güven aralığı hesaplanır (2.000 yeniden örnekleme). Aynı videodaki tümceler bağımsız olmadığı için yeniden örnekleme birimi videodur.

| Yöntem | Tür | Açıklama |
|---|---|---|
| `random` | Başvuru yöntemi | Rastgele sıralama; alt sınırı gösterir |
| `bm25` | Sözcüksel erişim | Okapi BM25; terim ağırlığı ln((N−nₜ+0,5)/(nₜ+0,5)+1), k₁ = 1,5, b = 0,75 |
| `char_tfidf` | Sözcüksel erişim | Karakter 2–4 gram TF-IDF (alt doğrusal terim sıklığı) ve kosinüs benzerliği |
| `dense:…/paraphrase-multilingual-MiniLM-L12-v2` | Yoğun erişim | Çok dilli tümce gömmesi (çift kodlayıcı), kosinüs benzerliği |
| `dense:…/LaBSE` | Yoğun erişim | Çeviri çifti bulmaya yönelik eğitilmiş çok dilli tümce gömmesi, kosinüs benzerliği |

BM25'in k₁ ve b değerleri yaygın varsayılanlardır; geliştirme kümesinde ayarlanmamıştır. Gömmeler birim uzunluğa normalleştirildiği için iç çarpım kosinüs benzerliğine eşittir. Skorlar olasılık değildir; yalnız aynı sorgu içindeki sıralama için anlamlıdır. Eşit skorda küçük kayıt numarası önce gelir.

chrF, sacreBLEU ile hesaplanır: karakter n-gramlarında en yüksek derece 6, β = 2 (duyarlılığa daha çok ağırlık), boşluklar sayılmaz, sözcük n-gramı kullanılmaz; tümce düzeyinde hesaplanıp sorgular üzerinden ortalanır. Benzerlik oranı `difflib.SequenceMatcher` oranıdır (2·M / toplam uzunluk; düzenleme uzaklığı değildir).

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

# 2. Temizle, yinelenen kayıtları at, çeviri belleği ve değerlendirme kümesini ayır
python -m ceviri_bellegi prepare --memory-size 20000 --n-queries 1000 --seed 42

# 3. Deneyleri çalıştır: Deney 1, Deney 2 ve video ayrımıyla Deney 2c
#    (yalnız hızlı yöntemler için: --methods random,bm25,char_tfidf)
python -m ceviri_bellegi evaluate --experiment all

# 3b. Yöntem farkları için eşleştirilmiş bootstrap → results/bootstrap.csv
python -m ceviri_bellegi significance

# 4. Tablo ve grafikleri üret → results/sonuclar.md
#    Hata örnekleri → artifacts/ornekler.md (veri alıntısı içerdiği için depoya eklenmez)
python -m ceviri_bellegi report

# Hizalama kalitesini elle etiketlemek için 100 rastgele çift → data/processed/elle_kontrol.csv
python -m ceviri_bellegi sample -n 100

# Deney 2'yi büyüyen bellekle tekrarla (20 bin → tüm veri, ~2 saat CPU) → results/tm_scale.csv
python -m ceviri_bellegi scale

# Deney 1 hata çözümlemesi: dışa aktar → artifacts/hata_etiketleri_*.csv içindeki "tur"
# sütununu docs/etiketleme_yonergesi.md'ye göre doldur → türleri say (results/hata_turleri.csv)
python -m ceviri_bellegi errors export
python -m ceviri_bellegi errors summary
# İkinci etiketleyici için ilk etiketleri gizleyen kopya, ardından uyum (Cohen'in kappa katsayısı)
python -m ceviri_bellegi errors blind
python -m ceviri_bellegi errors agreement

# Tek bir tümce için öneri
python -m ceviri_bellegi suggest "Let's find the area of this triangle." --method dense:sentence-transformers/LaBSE

# İsteğe bağlı arayüz
streamlit run app.py

# Birim testleri (veri indirmeden çalışır)
pytest
```

Otomatik indirme çalışmazsa [OPUS](https://opus.nlpl.eu) sitesinde QED derlemini bulup `en-tr` çifti için **Moses** biçimli zip dosyasını indirip `data/raw/` klasörüne koyun.

## Depo yapısı

```
ceviri_bellegi/
  data.py         indirme, okuma, temizleme, bölme
  normalize.py    Unicode (NFC) ve Türkçeye duyarlı büyük/küçük harf normalleştirmesi, tokenleştirme
  retrievers.py   rastgele, BM25, karakter TF-IDF, yoğun erişim (tümce gömmeleri)
  metrics.py      Recall@k, MRR@k, chrF, karakter düzeyinde benzerlik oranı
  experiments.py  Deney 1, Deney 2, bellek boyutu ve video ayrımı deneyleri
  significance.py eşleştirilmiş bootstrap
  errors.py       hata çözümlemesi için etiketleme ve tür sayımı
  report.py       tablolar, grafikler, hata örnekleri
  __main__.py     komut satırı
app.py            isteğe bağlı Streamlit arayüzü
tests/            birim ve uçtan uca testler (elle yazılmış küçük örnekle)
docs/             proje tanımı, terimler, etiketleme yönergesi, rapor taslağı
results/          ölçüm tabloları, grafikler, veri özeti, ortam bilgisi (depoya eklenir)
data/, artifacts/ indirilen veri, gömme önbelleği, tahminler, hata örnekleri (depoya eklenmez)
```

## Sonuçlar

Çalıştırma: QED v2.0a EN–TR, 20.000 çiftlik çeviri belleği, 1.000 sorgu, seed 42, 4 çekirdekli CPU (sürümler `results/ortam.json`); Deney 2b'nin LaBSE satırları GPU'da (`results/ortam_gpu.json`). Ön işlem sonrası 482.964 hizalama biriminden 387.970 çift kaldı (`results/veri_ozeti.json`). Bütün tablolar, grafikler ve güven aralıkları: [`results/sonuclar.md`](results/sonuclar.md).

**Deney 1 – doğru Türkçe karşılığı 20.000 aday arasından bulma** (yüksek olan daha iyi)

| Yöntem | R@1 | R@5 | R@10 | MRR@100 | Süre (sn)* |
|---|---|---|---|---|---|
| Rastgele | 0,000 | 0,000 | 0,001 | 0,000 | 0,8 |
| BM25 | 0,028 | 0,079 | 0,105 | 0,053 | 0,9 |
| Karakter TF-IDF | 0,062 | 0,113 | 0,136 | 0,089 | 4,0 |
| MiniLM (yoğun) | 0,785 | 0,854 | 0,878 | 0,818 | 120,8 |
| LaBSE (yoğun) | **0,881** | **0,921** | **0,933** | **0,900** | 325,3 |

\* İlk çalıştırmadaki süreler: dizinleme, gömme hesabı ve 1.000 sorgunun aranması dahil. Sonraki çalıştırmalarda gömmeler önbellekten okunduğu için CSV dosyalarındaki süreler daha kısadır.

**Deney 2 – bellekte olmayan yeni tümce için öneri** (chrF: önerinin referans çeviriye göre değeri; benzerlik oranı: ilk sıradaki bellek tümcesinin sorguya karakter düzeyinde benzerliği)

| Yöntem | chrF (1. öneri) | chrF (ilk 5'in en iyisi) | Ort. benzerlik oranı | Benzerlik ≥ 0,7 olan sorgu |
|---|---|---|---|---|
| Rastgele | 11,09 | 16,13 | 0,245 | %0,0 |
| BM25 | **16,75** | **23,29** | 0,394 | %2,7 |
| Karakter TF-IDF | 15,52 | 22,78 | **0,413** | **%3,4** |
| MiniLM (yoğun) | 15,44 | 21,63 | 0,356 | %1,5 |
| LaBSE (yoğun) | 16,68 | 23,02 | 0,389 | %1,8 |

**Deney 2b – bellek boyutunun etkisi** (aynı 1.000 değerlendirme tümcesi, iç içe büyüyen bellek; chrF, 1. öneri)

| Yöntem | 20 bin | 50 bin | 100 bin | 200 bin | 387 bin (tümü) |
|---|---|---|---|---|---|
| Rastgele | 11,09 | 11,19 | 11,23 | 10,90 | 11,05 |
| BM25 | **16,75** | 17,84 | 18,81 | 19,79 | 21,44 |
| Karakter TF-IDF | 15,52 | 16,26 | 17,08 | 18,17 | 19,41 |
| MiniLM (yoğun) | 15,44 | 16,70 | 17,86 | 18,94 | 20,05 |
| LaBSE (yoğun) | 16,68 | **18,03** | **18,93** | **19,93** | **22,15** |

Tüm bellekte sorguların %9,5–11,9'unda ilk sıradaki bellek tümcesinin benzerlik oranı 0,7'nin üzerinde (20 binde %1,5–3,4). LaBSE satırları, bulut ortamının CPU'sunda 2 saatlik iş sınırına takıldığı için proje sahibinin bilgisayarında GPU ile (NVIDIA RTX 3050 Ti; sürümler `results/ortam_gpu.json`), aynı veri paketiyle (sha256 aynı) üretildi; 20 binlik bellekteki sonuç CPU'daki çalıştırmayla birebir aynı. `arama_sure_sn` sütunu bu yüzden LaBSE için farklı donanımı yansıtır. Bu deneyde sorgu başına sonuç saklanmadığı için bootstrap yapılmadı.

**Deney 2c – tümce düzeyinde ve video düzeyinde ayrım** (chrF, 1. öneri, 20 bin bellek)

| Yöntem | Tümce düzeyinde ayrım | Video düzeyinde ayrım |
|---|---|---|
| Rastgele | 11,09 | 10,92 |
| BM25 | **16,75** | 16,05 |
| Karakter TF-IDF | 15,52 | 14,26 |
| MiniLM (yoğun) | 15,44 | 15,67 |
| LaBSE (yoğun) | 16,68 | **16,67** |

İki ayrımda bellek ve değerlendirme tümceleri farklı örneklemlerdir; sütunlar arasındaki farklar eşleştirilmiş değildir.

**Eşleştirilmiş bootstrap** (yüzde 95 güven aralığı, video birimiyle 2.000 yeniden örnekleme; bütün çiftler `results/bootstrap.csv`)

| Deney | Karşılaştırma | Fark | %95 güven aralığı |
|---|---|---|---|
| 1 (R@5) | LaBSE − MiniLM | +0,067 | [+0,049, +0,085] |
| 1 (R@5) | Karakter TF-IDF − BM25 | +0,034 | [+0,019, +0,050] |
| 2 (chrF) | BM25 − LaBSE | +0,07 | [−0,52, +0,70] |
| 2 (chrF) | LaBSE − MiniLM | +1,24 | [+0,66, +1,81] |
| 2c (chrF) | LaBSE − BM25 | +0,61 | [−0,01, +1,26] |
| 2c (chrF) | MiniLM − Karakter TF-IDF | +1,41 | [+0,89, +1,97] |

**Deney 1 hata çözümlemesi** (LaBSE'nin ilk 5'te bulamadığı 79 sorgu; türler [`docs/etiketleme_yonergesi.md`](docs/etiketleme_yonergesi.md)'de tanımlı. İlk etiketleme üretken bir yapay zekâ aracıyla yapıldı; proje sahibinin bağımsız etiketlemesi ve aradaki uyum henüz raporlanmadı.)

| Tür | Sayı | Oran |
|---|---|---|
| Yanlış hizalanmış çift: referans çeviri başka bir tümceye ait | 32 | %40,5 |
| Yanlış dil: referans tümce Türkçe değil | 11 | %13,9 |
| Kısmi hizalama: referans eksik ya da fazladan tümce taşıyor | 17 | %21,5 |
| Sıralama hatası: referans doğru, model başka bir kaydı üste koymuş | 15 | %19,0 |
| Birden çok geçerli karşılık: modelin ilk önerisi de geçerli çeviri | 4 | %5,1 |

Gözlemler (elle etiketleme kontrol edilince kesinleşecek):

- **Deney 1:** Yoğun erişim sözcüksel erişimden çok daha iyi (LaBSE'de Recall@5 0,921, karakter TF-IDF'te 0,113). LaBSE'nin MiniLM'e üstünlüğü de güven aralığıyla destekleniyor.
- **Hataların kaynağı:** LaBSE'nin hatalarının yarısından fazlası (43/79) yanlış referans etiketinden geliyor: paralel derlemdeki çift yanlış hizalanmış ya da hedef tümce Türkçe değil. Bu sorgularda hiçbir yöntem referansı bulamaz; ölçülen Recall@5, modelin gerçek başarısını olduğundan düşük gösterebilir.
- **Deney 2:** Aynı dildeki erişimde BM25 ile LaBSE arasında bu veride ayırt edilebilir bir fark gösterilemedi (güven aralığı sıfırı kapsıyor). İkisi de MiniLM'den ve karakter TF-IDF'ten iyi. “Yoğun erişim her zaman daha iyidir” sonucu çıkarılamaz.
- **Bellek boyutu:** Bellek büyüdükçe bütün yöntemler düzenli iyileşiyor, rastgele sıralama değişmiyor. Çeviri belleğinin yararı, bellekte sorguya gerçekten yakın tümceler bulunmasına bağlı. En büyük bellekte en yüksek değer LaBSE'de; bu boyut için güven aralığı hesaplanmadı.
- **Video düzeyinde ayrım:** Görülmemiş videolarda sözcüksel yöntemlerin değeri düşerken (BM25 16,75 → 16,05; karakter TF-IDF 15,52 → 14,26) yoğun yöntemler hemen hemen aynı kalıyor. Aynı videodan gelen ortak kalıpların sözcüksel eşleşmeyi kolaylaştırdığı düşünülebilir; ancak iki ayrımın örneklemleri farklı olduğu için bu fark kesin değildir.

## Veri ve lisans

QED derlemi OPUS üzerinden dağıtılır. İndirilen paketteki LICENSE dosyasına göre derlem Qatar Computing Research Institute'a aittir ("All rights reserved") ve **yalnız araştırma amacıyla** kullanıma açıktır. Bu nedenle veri ve veriden alınmış tümceler (tahmin dosyaları, hata örnekleri) depoya eklenmez; `download` komutu veriyi doğrudan OPUS'tan indirir. Depoda yalnız kod, ölçüm tabloları ve grafikler bulunur. Raporda yalnız hata çözümlemesi için kısa tümce örnekleri alıntılanır.

**Sayılar hakkında:** OPUS sayfası İngilizce–Türkçe QED için 612.411 tümce gösterir. İndirilen Moses paketinde 482.964 hizalama birimi vardır; bunlar 545.034 İngilizce ve 554.640 Türkçe tümceyi kapsar (109.584 birim birden çok tümceyi birleştirir). Bu çalışmada paketteki sayılar kullanılır; 612.411 sayısı pakette doğrulanamamıştır. Paketin sha256 özeti `results/veri_ozeti.json` dosyasındadır.

## Kaynaklar

- A. Abdelali, F. Guzman, H. Sajjad, S. Vogel. *The AMARA Corpus: Building Parallel Language Resources for the Educational Domain.* LREC 2014. (QED)
- J. Tiedemann. *Parallel Data, Tools and Interfaces in OPUS.* LREC 2012.
- S. Robertson, H. Zaragoza. *The Probabilistic Relevance Framework: BM25 and Beyond.* 2009.
- N. Reimers, I. Gurevych. *Making Monolingual Sentence Embeddings Multilingual using Knowledge Distillation.* EMNLP 2020. (paraphrase-multilingual-MiniLM-L12-v2)
- F. Feng, Y. Yang, D. Cer, N. Arivazhagan, W. Wang. *Language-agnostic BERT Sentence Embedding.* ACL 2022. (LaBSE)
- M. Popović. *chrF: character n-gram F-score for automatic MT evaluation.* WMT 2015.
- M. Post. *A Call for Clarity in Reporting BLEU Scores.* WMT 2018. (sacreBLEU)
- N. Reimers, I. Gurevych. *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks.* EMNLP 2019.
- Doğal Dil İşleme: Temeller, Modeller ve Yöntemler (ders kitabı, 2026), özellikle Bölüm 3, 4, 16, 17 ve Ek B.
- Kütüphaneler: scikit-learn, sentence-transformers, sacreBLEU, NumPy, SciPy, Matplotlib, Streamlit.

## Üretken yapay zekâ kullanımı

Deponun ilk iskeleti (kod yapısı, testler, README ve doküman taslakları) üretken bir yapay zekâ aracıyla oluşturulmuştur. Deneylerin çalıştırılması ve hata çözümlemesindeki ilk etiketleme de üretken bir yapay zekâ aracıyla yapıldı; etiketlerin kontrolü ve rapor metni proje sahibine aittir; yapay zekâ kullanımı sonuç raporunda ayrıca belirtilecektir.

## Katkılar

| Ad Soyad | Öğrenci no | Katkı |
|---|---|---|
| _doldurulacak_ | | |
