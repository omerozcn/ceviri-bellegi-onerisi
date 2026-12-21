# Eğitim altyazıları için çeviri belleği önerisi

Doğal Dil İşleme dersi dönem projesi (2026). Öneri listesindeki 06 numaralı konuya ("Eski çeviriden uygun tümce önerme") dayanır.

Çevirmen yeni bir İngilizce eğitim videosu altyazısını Türkçeye çevirirken sistem, daha önce çevrilmiş altyazılardan oluşan çeviri belleğinde benzer tümceleri arar ve bunların Türkçe karşılıklarını başlangıç önerisi olarak sıralar. Görev bir bilgi erişimi görevidir: sorgu çevrilecek tümce, koleksiyon çeviri belleğidir.

| | |
|---|---|
| Girdi | Çevrilecek bir İngilizce altyazı tümcesi (sorgu) |
| Çıktı | Çeviri belleğinden en yüksek skorlu 5 kayıt: bellekteki İngilizce tümce, Türkçe karşılığı ve skor |
| Veri | OPUS QED v2.0a paralel derlemi (AMARA eğitim videosu altyazıları), İngilizce-Türkçe; 482.964 hizalama biriminden (4.836 video) ön işlem sonrası örneklem |
| Karşılaştırma | Sözcüksel erişim (BM25, karakter n-gram TF-IDF) ile çok dilli tümce gömmeleriyle yoğun erişim; rastgele sıralama başvuru yöntemi |
| Ölçüm | Doğru çeviri çiftinin ilk 5 sonuçta bulunması (Recall@5), MRR; önerilerde chrF |

Ayrıntılı tanım ve iş planı: [`docs/proje_tanimi.md`](docs/proje_tanimi.md). Metinlerde ders kitabının terimleri kullanılır; eşleme tablosu: [`docs/terimler.md`](docs/terimler.md).

## Kapsam ve sınırlar

- Tek dil çifti: İngilizce → Türkçe.
- Yalnız metin; ses, zamanlama veya video işlenmez.
- Sistem yeni çeviri üretmez; çeviri belleğinde var olan karşılıkları bulup sıralar.
- Eğitim veya ince ayar yapılmaz; ön eğitimli modeller olduğu gibi kullanılır.
- Çeviri belleği varsayılan olarak 20.000 çifttir (`--memory-size` ile değiştirilebilir).

## Deneyler

### Deney 1: doğru çeviri çiftini bulma (diller arası erişim)

Bellekten seçilen 1.000 İngilizce tümce sorgu olarak verilir ve sistem bellekteki 20.000 Türkçe tümceyi sıralar. Her sorgunun tek ilgili kaydı, paralel derlemde onunla eşlenmiş Türkçe tümcedir. İlgili kayıt sayısı 1 olduğundan Recall@k, ilgili kaydın ilk k sonuçta bulunma oranına eşittir. MRR@100 ilk 100 sonuçtaki ters sıra ortalamasıdır; ilgili kayıt ilk 100'de yoksa sorgunun katkısı 0'dır. Sözcüksel yöntemler bu deneyde yalnız iki dilde aynen geçen dizgilerden (sayı, özel ad, alıntı sözcük) yararlanabilir.

### Deney 2: çeviri belleği önerisi

Değerlendirme kümesinde bellekte bulunmayan 1.000 İngilizce tümce vardır. Her biri için bellekteki İngilizce tümceler sıralanır ve Türkçe karşılıkları öneri olarak sunulur. Önerinin sorgunun referans çevirisine yakınlığını chrF ölçer. Ayrıca ilk sıradaki bellek tümcesinin sorguya karakter düzeyinde benzerlik oranı raporlanır; bu oran çeviri belleği araçlarındaki "bulanık eşleşme yüzdesi"ne benzer.

### Deney 2b: bellek boyutu

Deney 2, aynı değerlendirme kümesiyle ve iç içe büyüyen belleklerle (20 bin → 387 bin çift) tekrarlanır.

### Deney 2c: video düzeyinde ayrım

Ana deneylerde bellek ile değerlendirme kümesi tümce düzeyinde ayrılır, bu yüzden aynı videonun tümceleri iki tarafa da düşebilir. Deney 2c'de videoların %10'u (469 video) yalnız değerlendirmeye ayrılır, bellek kalan videolardan örneklenir. Böylece bilinen videolardaki yeni tümceler ile hiç görülmemiş videolar ayrı ayrı ölçülür.

### Yöntemler ve belirsizlik

Yöntem farklarının yüzde 95 güven aralığı eşleştirilmiş bootstrap ile hesaplanır (2.000 yeniden örnekleme). Aynı videodaki tümceler birbirinden bağımsız olmadığı için yeniden örnekleme birimi videodur.

| Yöntem | Tür | Açıklama |
|---|---|---|
| `random` | Başvuru yöntemi | Rastgele sıralama; alt sınırı gösterir |
| `bm25` | Sözcüksel erişim | Okapi BM25; terim ağırlığı ln((N−nₜ+0,5)/(nₜ+0,5)+1), k₁ = 1,5, b = 0,75 |
| `char_tfidf` | Sözcüksel erişim | Karakter 2-4 gram TF-IDF (alt doğrusal terim sıklığı) ve kosinüs benzerliği |
| `dense:…/paraphrase-multilingual-MiniLM-L12-v2` | Yoğun erişim | Çok dilli tümce gömmesi (çift kodlayıcı), kosinüs benzerliği |
| `dense:…/LaBSE` | Yoğun erişim | Çeviri çifti bulmaya yönelik eğitilmiş çok dilli tümce gömmesi, kosinüs benzerliği |

BM25'in k₁ ve b değerleri yaygın varsayılanlardır; geliştirme kümesinde ayarlanmadı. Gömmeler birim uzunluğa normalleştirildiği için iç çarpım kosinüs benzerliğine eşittir. Skorlar olasılık olarak okunamaz, yalnız aynı sorgunun adaylarını sıralar. Eşit skorda küçük kayıt numarası önce gelir.

chrF sacreBLEU ile hesaplanır. Karakter n-gramlarında en yüksek derece 6'dır, β = 2 olduğu için duyarlılık daha ağır basar, boşluklar sayılmaz ve sözcük n-gramı kullanılmaz. Değer her tümce için ayrı hesaplanıp sorgular üzerinden ortalanır. Benzerlik oranı `difflib.SequenceMatcher` oranıdır (2·M / toplam uzunluk), düzenleme uzaklığıyla aynı ölçü sayılmamalıdır.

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
# (dosya varsa üzerine yazılmaz; yeni örneklem için --force eklenir, etiketler silinir)
# Etiketledikten sonra sayıları yaz → results/hizalama_kontrolu.csv
python -m ceviri_bellegi sample -n 100
python -m ceviri_bellegi sample-summary

# Deney 2'yi büyüyen bellekle tekrarla (20 bin → tüm veri, ~2 saat CPU) → results/tm_scale.csv
python -m ceviri_bellegi scale

# Deney 1 hata çözümlemesi: dışa aktar → artifacts/hata_etiketleri_*.csv içindeki "tur"
# sütununu docs/etiketleme_yonergesi.md'ye göre doldur → türleri say (results/hata_turleri.csv)
python -m ceviri_bellegi errors export
python -m ceviri_bellegi errors summary
# İkinci etiketleyici için ilk etiketleri gizleyen kopya, ardından uyum (Cohen'in kappa katsayısı)
python -m ceviri_bellegi errors blind
python -m ceviri_bellegi errors agreement

# Deney 2'de ilk önerilerin insan değerlendirmesi: rastgele 50 öneri → artifacts/insan_degerlendirmesi_*.csv
# "degerlendirme" sütununu docs/etiketleme_yonergesi.md'ye göre doldur → say (results/insan_degerlendirmesi_*.csv)
# (varsayılan yöntem bm25; raporlanan değerlendirme: --method dense:sentence-transformers/LaBSE --seed 42)
python -m ceviri_bellegi human-eval export
python -m ceviri_bellegi human-eval summary

# Tek bir tümce için öneri
python -m ceviri_bellegi suggest "Let's find the area of this triangle." --method dense:sentence-transformers/LaBSE

# İsteğe bağlı arayüz
streamlit run app.py

# Birim testleri (veri indirmeden çalışır)
pytest
```

`suggest` ve arayüz, bellekteki tümceleri gösterirken altyazılardan kalan artık noktaları atar ("bulalım. ." → "bulalım."). Bu yalnız gösterimi etkiler; deneyler, ölçüler ve etiketleme dosyaları ham metni kullanır.

Otomatik indirme çalışmazsa [OPUS](https://opus.nlpl.eu) sitesinden QED derleminin `en-tr` çifti için Moses biçimli zip dosyasını indirip `data/raw/` klasörüne koyun.

## Depo yapısı

```
ceviri_bellegi/
  data.py         indirme, okuma, temizleme, bölme
  normalize.py    Unicode (NFC) ve Türkçeye duyarlı büyük/küçük harf normalleştirmesi, tokenleştirme,
                  gösterim için artık nokta temizliği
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

Çalıştırma: QED v2.0a EN-TR, 20.000 çiftlik çeviri belleği, 1.000 sorgu, seed 42, 4 çekirdekli CPU (sürümler `results/ortam.json`); Deney 2b'nin LaBSE satırları GPU'da (`results/ortam_gpu.json`). Ön işlem sonrası 482.964 hizalama biriminden 387.970 çift kaldı (`results/veri_ozeti.json`). Bütün tablolar, grafikler ve güven aralıkları: [`results/sonuclar.md`](results/sonuclar.md).

### Deney 1: doğru Türkçe karşılığı 20.000 aday arasından bulma

Yüksek değer daha iyidir.

| Yöntem | R@1 | R@5 | R@10 | MRR@100 |
|---|---|---|---|---|
| Rastgele | 0,000 | 0,000 | 0,001 | 0,000 |
| BM25 | 0,028 | 0,079 | 0,105 | 0,053 |
| Karakter TF-IDF | 0,062 | 0,113 | 0,136 | 0,089 |
| MiniLM (yoğun) | 0,785 | 0,854 | 0,878 | 0,818 |
| LaBSE (yoğun) | **0,881** | **0,921** | **0,933** | **0,900** |

Çalışma süreleri `results/xling_metrics.csv` ve `results/tm_metrics.csv` dosyalarının `sure_sn` sütunundadır: belleğin dizinlenmesi ve 1.000 sorgunun aranması. Gömmeler `artifacts/embeddings/` önbelleğinden okunduğunda model yüklenmez ve gömme hesaplanmaz; bu yüzden yoğun yöntemlerin bu süreleri hesaplama maliyetlerini göstermez.

### Deney 2: bellekte olmayan yeni tümce için öneri

chrF önerinin referans çeviriye göre değeridir; benzerlik oranı ilk sıradaki bellek tümcesinin sorguya karakter düzeyindeki benzerliğidir.

| Yöntem | chrF (1. öneri) | chrF (ilk 5'in en iyisi) | Ort. benzerlik oranı | Benzerlik ≥ 0,7 olan sorgu |
|---|---|---|---|---|
| Rastgele | 11,09 | 16,13 | 0,245 | %0,0 |
| BM25 | **16,75** | **23,29** | 0,394 | %2,7 |
| Karakter TF-IDF | 15,52 | 22,78 | **0,413** | **%3,4** |
| MiniLM (yoğun) | 15,44 | 21,63 | 0,356 | %1,5 |
| LaBSE (yoğun) | 16,68 | 23,02 | 0,389 | %1,8 |

### Deney 2b: bellek boyutunun etkisi

Aynı 1.000 değerlendirme tümcesi, iç içe büyüyen bellek; değerler ilk önerinin chrF'idir.

| Yöntem | 20 bin | 50 bin | 100 bin | 200 bin | 387 bin (tümü) |
|---|---|---|---|---|---|
| Rastgele | 11,09 | 11,19 | 11,23 | 10,90 | 11,05 |
| BM25 | **16,75** | 17,84 | 18,81 | 19,79 | 21,44 |
| Karakter TF-IDF | 15,52 | 16,26 | 17,08 | 18,17 | 19,41 |
| MiniLM (yoğun) | 15,44 | 16,70 | 17,86 | 18,94 | 20,05 |
| LaBSE (yoğun) | 16,68 | **18,03** | **18,93** | **19,93** | **22,15** |

Tüm bellekte sorguların %9,5-11,9'unda ilk sıradaki bellek tümcesinin benzerlik oranı 0,7'yi geçiyor; 20 binlik bellekte bu oran %1,5-3,4.

LaBSE satırları bulut ortamının CPU'sunda 2 saatlik iş sınırını aştığı için proje sahibinin bilgisayarında, GPU ile ve aynı veri paketiyle (sha256 aynı) üretildi; donanım ve sürümler `results/ortam_gpu.json` dosyasında. 20 binlik bellekteki sonuç CPU'daki çalıştırmayla birebir aynı. `arama_sure_sn` sütunu bu yüzden LaBSE için başka bir donanımı gösterir. Bu deneyde sorgu başına sonuç saklanmadığından bootstrap yapılmadı.

### Deney 2c: tümce düzeyinde ve video düzeyinde ayrım

İlk önerinin chrF'i, 20 bin bellek.

| Yöntem | Tümce düzeyinde ayrım | Video düzeyinde ayrım |
|---|---|---|
| Rastgele | 11,09 | 10,92 |
| BM25 | **16,75** | 16,05 |
| Karakter TF-IDF | 15,52 | 14,26 |
| MiniLM (yoğun) | 15,44 | 15,67 |
| LaBSE (yoğun) | 16,68 | **16,67** |

İki ayrımın bellekleri ve değerlendirme tümceleri farklı örneklemlerden geldiği için sütunlar arasındaki farklar eşleştirilmiş bir karşılaştırma sayılmaz.

### Eşleştirilmiş bootstrap

Yüzde 95 güven aralığı, video birimiyle 2.000 yeniden örnekleme. Bütün yöntem çiftleri `results/bootstrap.csv` dosyasında.

| Deney | Karşılaştırma | Fark | %95 güven aralığı |
|---|---|---|---|
| 1 (R@5) | LaBSE − MiniLM | +0,067 | [+0,049, +0,085] |
| 1 (R@5) | Karakter TF-IDF − BM25 | +0,034 | [+0,019, +0,050] |
| 2 (chrF) | BM25 − LaBSE | +0,07 | [−0,52, +0,70] |
| 2 (chrF) | LaBSE − MiniLM | +1,24 | [+0,66, +1,81] |
| 2c (chrF) | LaBSE − BM25 | +0,61 | [−0,01, +1,26] |
| 2c (chrF) | MiniLM − Karakter TF-IDF | +1,41 | [+0,89, +1,97] |

### Tekrarlanabilirlik

Aynı veri ve ayarlarla sistem aynı sonucu verir. Veri ayrımı, rastgele sıralama ve bootstrap sabit tohum kullanır, eşit skorda küçük kayıt numarası önce gelir. 21-22 Aralık 2026'daki kontroller:

| Kontrol | Sonuç |
|---|---|
| Aynı bilgisayarda sıfırdan iki çalıştırma: 5 veri dosyası, 15 tahmin dosyası, güven aralıkları | Bayt bayt aynı |
| Ekim (Linux, bulut) ve Aralık (Windows, daha yeni kütüphaneler): Deney 1, 2, 2c ölçümleri ve güven aralıkları | Aynı |
| LaBSE ekran kartında ve işlemcide: Deney 2'deki 1.000 sorgunun ilk 5 önerisi | 1.000/1.000 aynı, aynı sırada |
| Bellek boyutu deneyi: rastgele, BM25 ve karakter TF-IDF'in 15 sonucu | Aynı |

Yalnız çalışma süreleri değişir. Farklı donanımda vektör bileşenleri en çok 2,5 × 10⁻⁷ oynar; bu, sıralamayı değiştirmedi. Bellek boyutu deneyinin yoğun yöntemleri baştan çalıştırılmadı. Kullanılan model sürümleri (Hugging Face commit): LaBSE `836121a`, MiniLM `e8f8c21`. `tests/test_cli.py` içindeki `test_full_run_is_deterministic`, sentetik derlemde iki tam çalıştırmayı karşılaştırır.

### Önerilerin insan değerlendirmesi

Deney 2'de LaBSE'nin 1.000 ilk önerisinden rastgele 50'sini (`human-eval export --method dense:sentence-transformers/LaBSE --seed 42`) proje sahibi değerlendirdi; skor, chrF ve referans çeviri gösterilmedi.

| Değerlendirme | Sayı | Oran | Ortalama chrF |
|---|---|---|---|
| Kullanılabilir | 1 | %2 | 60,48 |
| Kısmen | 2 | %4 | 19,91 |
| Kullanılamaz | 47 | %94 (%95 güven aralığı %84-98) | 14,53 |

20 bin çiftlik bellekte önerilerin çoğu çevirmenin işine yaramıyor. Bu, benzerlik oranı 0,7'yi geçen sorguların LaBSE'de yalnız %1,8 olmasıyla uyumlu. Değerlendiren tek kişidir ve daha büyük bellekler değerlendirilmedi. Sayılar `results/insan_degerlendirmesi_dense_sentence-transformers_LaBSE.csv` dosyasında.

### Deney 1 hata çözümlemesi

LaBSE'nin referansı ilk 5'te bulamadığı 79 sorgu incelendi. Türler [`docs/etiketleme_yonergesi.md`](docs/etiketleme_yonergesi.md) dosyasında tanımlı. Etiketleme üretken bir yapay zekâ aracıyla yapıldı; proje sahibi 79 etiketin tamamını kontrol etti ve değişiklik yapmadı. Bağımsız ikinci etiketleme yapılmadığı için uyum katsayısı hesaplanmadı.

| Tür | Sayı | Oran |
|---|---|---|
| Yanlış hizalanmış çift: referans çeviri başka bir tümceye ait | 32 | %40,5 |
| Yanlış dil: referans tümce Türkçe değil | 11 | %13,9 |
| Kısmi hizalama: referans eksik ya da fazladan tümce taşıyor | 17 | %21,5 |
| Sıralama hatası: referans doğru, model başka bir kaydı üste koymuş | 15 | %19,0 |
| Birden çok geçerli karşılık: modelin ilk önerisi de geçerli çeviri | 4 | %5,1 |

### Hizalama kontrolü

Bellekten rastgele seçilen 100 çift, [`docs/etiketleme_yonergesi.md`](docs/etiketleme_yonergesi.md) dosyasındaki ölçüte göre etiketlendi. Bu etiketleme de üretken bir yapay zekâ aracıyla yapıldı ve proje sahibi tarafından kontrol edilmedi.

| Etiket | Sayı |
|---|---|
| Doğru karşılık | 80 |
| Kısmen (eksik ya da fazla içerik, anlam hatası) | 20 |
| Yanlış (başka tümcenin çevirisi) | 0 |

Hizalamayı etkilemeyen sorunlar: 4 çiftte bozuk karakter kodlaması (ţ, ý, đ gibi), 3 çiftte Türkçe karakter kullanılmamış, 1 çiftte HTML artığı. Sayılar `results/hizalama_kontrolu.csv` dosyasında.

### Gözlemler

Deney 1'de yoğun erişim sözcüksel erişimden çok daha iyi: Recall@5 LaBSE'de 0,921, karakter TF-IDF'te 0,113. LaBSE'nin MiniLM'den iyi olduğu da güven aralığıyla destekleniyor.

LaBSE'nin hatalarının yarısından fazlası (43/79) yanlış referans etiketinden geliyor. Bu sorgularda paralel derlemdeki çift yanlış hizalanmış ya da hedef tümce Türkçe değil, dolayısıyla hiçbir yöntem referansı bulamaz. Ölçülen Recall@5 bu yüzden modelin gerçek başarısını olduğundan düşük gösterebilir. Sorgular bellekten rastgele seçildiği için bu 43 sorgu, verideki yanlış karşılık oranı hakkında da bilgi verir: en az %4,3 (43/1.000; %95 güven aralığı %3,2-5,7). Rastgele 100 çiftlik hizalama kontrolünde ise hiç yanlış çift çıkmadı; gerçek oran %4,3 olsaydı bunun olasılığı yaklaşık %1 olurdu. Fark rastlantı olabilir ya da iki etiketlemede "yanlış" ile "kısmen" sınırı aynı çekilmemiş olabilir. Kesin yanıt için insan etiketlemesi gerekir.

Deney 2'de, yani aynı dildeki erişimde, BM25 ile LaBSE arasında bu veride ayırt edilebilir bir fark gösterilemedi; güven aralığı sıfırı kapsıyor. İkisi de MiniLM'den ve karakter TF-IDF'ten iyi.

Bellek büyüdükçe bütün yöntemler düzenli olarak iyileşiyor, rastgele sıralama ise değişmiyor. Çeviri belleğinin yararı, bellekte sorguya gerçekten yakın tümceler bulunmasına bağlı. En büyük bellekte en yüksek değer LaBSE'de, ama bu boyut için güven aralığı hesaplanmadı.

Görülmemiş videolarda sözcüksel yöntemlerin değeri düşüyor (BM25 16,75 → 16,05; karakter TF-IDF 15,52 → 14,26), yoğun yöntemlerinki hemen hemen aynı kalıyor. Aynı videodaki ortak kalıplar sözcüksel eşleşmeyi kolaylaştırıyor olabilir. İki ayrımın örneklemleri farklı olduğu için bu fark kesin değil.

## Veri ve lisans

QED derlemi OPUS üzerinden dağıtılır. İndirilen paketteki LICENSE dosyasına göre derlem Qatar Computing Research Institute'a aittir ("All rights reserved") ve yalnız araştırma amacıyla kullanılabilir. Bu yüzden veri ve veriden alınmış tümceler (tahmin dosyaları, hata örnekleri) depoya eklenmez; `download` komutu veriyi doğrudan OPUS'tan indirir. Depoda kod, ölçüm tabloları ve grafikler bulunur. Raporda yalnız hata çözümlemesi, örnek giriş-çıkışlar ve arayüz görüntüsü için kısa tümceler alıntılanır.

OPUS sayfasında İngilizce-Türkçe QED için görünen 612.411, tam hizalama dosyasındaki (`xml/en-tr.xml.gz`, 5.272 video) bağlantı sayısıdır. Bu bağlantıların 489.648'i iki dilde de tümce içerir; 81.807'si yalnız İngilizce, 40.956'sı yalnız Türkçe tümce içerdiği için çeviri çifti oluşturmaz. OPUS API'si Moses paketi için 482.964 bağlantı bildirir. Bu çalışma Moses paketini kullanır: 4.836 videoda 482.964 hizalama birimi, 545.034 İngilizce ve 554.640 Türkçe tümce; 109.584 birim birden çok tümceyi birleştirir. Tam dosyadaki iki taraflı bağlantıların 6.684'ü pakette yok: 5.592'si pakete hiç girmemiş 261 videoya, 1.092'si paketteki 825 videoya ait. Paket, tam dosyada olmayan bir bağlantı eklemez.

Paketteki sayıları `prepare` komutu `results/veri_ozeti.json` dosyasının `paket` alanına yazar; paketin sha256 özeti de bu dosyadadır. Tam dosyayla karşılaştırma bir kez elle yapıldı, kodda yoktur.

## Kaynaklar

- A. Abdelali, F. Guzmán, H. Sajjad, S. Vogel. *The AMARA Corpus: Building Parallel Language Resources for the Educational Domain.* LREC 2014. (QED) <https://aclanthology.org/L14-1675/>
- J. Tiedemann. *Parallel Data, Tools and Interfaces in OPUS.* LREC 2012. <https://aclanthology.org/L12-1246/>
- S. Robertson, H. Zaragoza. *The Probabilistic Relevance Framework: BM25 and Beyond.* Foundations and Trends in Information Retrieval, 2009. <https://doi.org/10.1561/1500000019>
- G. Salton, C. Buckley. *Term-weighting approaches in automatic text retrieval.* Information Processing & Management, 1988. (TF-IDF) <https://doi.org/10.1016/0306-4573(88)90021-0>
- N. Reimers, I. Gurevych. *Making Monolingual Sentence Embeddings Multilingual using Knowledge Distillation.* EMNLP 2020. (paraphrase-multilingual-MiniLM-L12-v2) <https://aclanthology.org/2020.emnlp-main.365/>
- F. Feng, Y. Yang, D. Cer, N. Arivazhagan, W. Wang. *Language-agnostic BERT Sentence Embedding.* ACL 2022. (LaBSE) <https://aclanthology.org/2022.acl-long.62/>
- M. Popović. *chrF: character n-gram F-score for automatic MT evaluation.* WMT 2015. <https://aclanthology.org/W15-3049/>
- M. Post. *A Call for Clarity in Reporting BLEU Scores.* WMT 2018. (sacreBLEU) <https://aclanthology.org/W18-6319/>
- P. Koehn. *Statistical Significance Tests for Machine Translation Evaluation.* EMNLP 2004. (eşleştirilmiş bootstrap) <https://aclanthology.org/W04-3250/>
- N. Reimers, I. Gurevych. *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks.* EMNLP 2019. <https://aclanthology.org/D19-1410/>
- Veri: OPUS QED v2.0a, İngilizce-Türkçe Moses paketi <https://object.pouta.csc.fi/OPUS-QED/v2.0a/moses/en-tr.txt.zip>; tam hizalama dosyası <https://object.pouta.csc.fi/OPUS-QED/v2.0a/xml/en-tr.xml.gz>; OPUS <https://opus.nlpl.eu>
- Modeller: <https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2>, <https://huggingface.co/sentence-transformers/LaBSE>
- Doğal Dil İşleme: Temeller, Modeller ve Yöntemler (ders kitabı, 2026), özellikle Bölüm 3, 4, 16, 17 ve Ek B.
- Kütüphaneler (hepsi açık kaynak; PyPI adları `requirements.txt` dosyasında, deneylerde kullanılan sürümler `results/ortam.json` dosyasında): NumPy, SciPy, scikit-learn, sacreBLEU, Matplotlib, requests, tqdm, sentence-transformers (PyTorch ile), pytest, Streamlit.

## Üretken yapay zekâ kullanımı

Kod, testler ve doküman taslakları üretken bir yapay zekâ aracının desteğiyle hazırlandı. Deneylerin bir kısmı, hata çözümlemesindeki ve 100 çiftlik hizalama kontrolündeki ilk etiketleme de bu araçla yapıldı. Sonuç raporunun taslağı da bu destekle yazıldı. 79 hata etiketinin kontrolü ve 50 önerinin insan değerlendirmesi proje sahibine aittir. İşlerin tarihli listesi [`docs/rapor_taslagi.md`](docs/rapor_taslagi.md) dosyasında (2.7); hangi işte hangi aracın kullanıldığı sonuç raporunda ayrıntılı olarak belirtilir.

## Katkılar

Proje tek kişiliktir.

| Ad Soyad | Katkı |
|---|---|
| Ömer Özcan | Proje fikri ve konu seçimi, kapsam ve değerlendirme planı (konu bildirimi), LaBSE bellek boyutu deneyinin kendi bilgisayarında GPU ile çalıştırılması, 79 hata etiketinin kontrolü, 50 önerinin değerlendirilmesi, yapay zekâ destekli sürecin yönetimi |
