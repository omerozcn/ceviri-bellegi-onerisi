# Proje tanımı

**Proje adı:** Eğitim altyazıları için çeviri belleği önerisi
**Dayandığı öneri:** 06 – Eski çeviriden uygun tümce önerme (Doğal dil işleme dersi öneri listesi)

## Problem

Eğitim videoları (Khan Academy vb.) gönüllüler tarafından çok sayıda dile çevrilir. Aynı terimler ve kalıplar ("Let's find the area of…", "Now let's multiply both sides by…") videolar arasında sık tekrarlanır. Daha önce yapılmış çeviriler görünmezse aynı ifade farklı biçimlerde çevrilir ve emek tekrarlanır. Bu proje, çevrilecek bir altyazı tümcesi için daha önce çevrilmiş benzer tümceleri bulup çevirmene başlangıç önerisi sunmayı amaçlar.

## Girdi, çıktı, sınırlar

- **Girdi:** Tek bir İngilizce altyazı tümcesi.
- **Çıktı:** Çeviri belleğinden sıralı 5 öneri; her biri için bellekteki İngilizce tümce, Türkçe çevirisi ve benzerlik skoru.
- **Sınırlar:** Tek dil çifti (EN→TR); yalnız metin; makine çevirisi üretilmez; model eğitilmez; OPUS QED'in örneklenmiş bir altkümesi (varsayılan 20.000 çiftlik bellek, 1.000 sorgu) kullanılır.

## Veri

OPUS QED (QCRI Educational Domain / AMARA) korpusunun İngilizce–Türkçe Moses biçimli sürümü. İşleme adımları:

1. Boş, yalnız ses betimleyen (`(Müzik)`, `[Alkış]`), çok kısa (<3 sözcük) veya çok uzun (>60 sözcük) satırlar atılır.
2. Kaynak ve hedef uzunluk oranı 2,5'i geçen çiftler (olası hizalama hatası) atılır.
3. Çevrilmemiş (kaynakla aynı) satırlar atılır.
4. Noktalama/büyük harf farkı dışında aynı olan tekrarlar her iki dilde de atılır.
5. Sabit tohumla (seed=42) bellek ve test bölümleri ayrılır; test tümceleri bellekte yer almaz.

Her adımda atılan satır sayısı `results/veri_ozeti.json` dosyasına yazılır. Hizalama kalitesini görmek için bellekten rastgele 100 çift (`python -m ceviri_bellegi sample`) elle incelenecektir.

## Yöntemler

| Tür | Yöntem |
|---|---|
| Alt sınır | Rastgele sıralama |
| Sözcük benzerliği | Okapi BM25 (sözcük), karakter 2–4 gram TF-IDF |
| Çok dilli vektörler | paraphrase-multilingual-MiniLM-L12-v2, LaBSE (sentence-transformers) |

## Değerlendirme

- **Deney 1 (öneri listesindeki ölçüt):** İngilizce tümce sorgu, bellekteki Türkçe tümceler aday. Doğru çeviri çiftinin ilk 5 sonuçta bulunma oranı (Recall@5); ek olarak Recall@1, Recall@10, MRR.
- **Deney 2 (gerçek kullanım):** Bellekte olmayan yeni tümce için kaynak tarafı arama. İlk önerinin ve en iyi 5 önerinin, tümcenin gerçek çevirisine chrF benzerliği; ilk eşleşmenin bulanık eşleşme oranı.
- **Hata analizi:** Her yöntem için ilk 5'te bulunamayan örneklerden rastgele seçilenler incelenip türlerine ayrılacak (hizalama hatası, kısa/genel tümce, özel ad, eş anlamlı ifade vb.). Deney 2'de 50 öneri elle "kullanılabilir / kısmen / kullanılamaz" olarak işaretlenecek.

## İş planı (23 Ekim – 22 Aralık 2026)

| Tarih | İş |
|---|---|
| 23 Eki – 2 Kas | Veri indirme, temizleme, 100 çiftin elle incelenmesi |
| 3 – 16 Kas | Rastgele, BM25, karakter TF-IDF; Deney 1 ve 2 ilk sonuçları |
| 17 – 30 Kas | Çok dilli vektör modelleri; karşılaştırma tabloları |
| 1 – 7 Ara | Hata analizi, 50 önerinin elle değerlendirilmesi, arayüz ekran görüntüleri |
| 8 – 20 Ara | TÜBİTAK 2209-A sonuç raporu formatında raporun yazılması |
| 22 Ara 23.59 | PDF rapor ve GitHub bağlantısının oaslan@aku.edu.tr adresine gönderilmesi |

## Riskler

- **Hizalama gürültüsü:** QED otomatik hizalanmıştır; yanlış çiftler ölçümü düşürür. Temizleme kuralları ve elle inceleme ile oranı raporlanacak.
- **Hesaplama:** LaBSE CPU'da 20.000 tümce için yavaş olabilir. Vektörler önbelleğe alınır; gerekirse bellek küçültülür veya Google Colab kullanılır.
- **Lisans:** Veri yeniden dağıtılmaz; depoda yalnız indirme kodu bulunur.
