# Proje tanımı

**Proje adı:** Eğitim altyazıları için çeviri belleği önerisi
**Dayandığı öneri:** 06 – Eski çeviriden uygun tümce önerme (Doğal dil işleme dersi öneri listesi)

Terimler ders kitabını izler; eşleme tablosu [`terimler.md`](terimler.md) dosyasındadır.

## Problem

Eğitim videoları (Khan Academy vb.) gönüllüler tarafından çok sayıda dile çevrilir. Aynı terimler ve kalıplar ("Let's find the area of…", "Now let's multiply both sides by…") videolar arasında sık tekrarlanır. Daha önce yapılmış çeviriler görünmezse aynı ifade farklı biçimlerde çevrilir ve emek tekrarlanır. Bu proje, çevrilecek bir altyazı tümcesi için daha önce çevrilmiş benzer tümceleri bulup çevirmene başlangıç önerisi sunmayı amaçlar.

Görev bir **bilgi erişimi** görevi olarak tanımlanır: sorgu çevrilecek tümce, koleksiyon çeviri belleğidir. Sistem yeni çeviri üretmez; bellekteki kayıtları skorlarına göre sıralar.

## Girdi, çıktı, sınırlar

- **Girdi:** Tek bir İngilizce altyazı tümcesi (sorgu).
- **Çıktı:** Çeviri belleğinden en yüksek skorlu 5 kayıt; her biri için bellekteki İngilizce tümce, Türkçe karşılığı ve skor. Skor olasılık değildir, yalnız aynı sorgu içindeki sıralamayı belirler.
- **Sınırlar:** Tek dil çifti (EN→TR); yalnız metin; makine çevirisi üretilmez; eğitim veya ince ayar yapılmaz, ön eğitimli modeller olduğu gibi kullanılır; OPUS QED paralel derleminden alınmış bir örneklem (varsayılan 20.000 çiftlik çeviri belleği, 1.000 sorgu) kullanılır.

## Veri

OPUS QED v2.0a (QCRI Educational Domain / AMARA) paralel derleminin İngilizce–Türkçe Moses biçimli sürümü. Ham dosya `data/raw/` altında olduğu gibi korunur; işlenmiş kayıtlar `data/processed/` altına ayrı yazılır.

Ön işlem adımları:

1. **Normalleştirme:** Unicode NFC normalleştirmesi; Türkçe tarafta dile bağlı büyük/küçük harf dönüşümü (I → ı, İ → i); boşluklar tek boşluğa indirilir.
2. Boş, yalnız ses betimleyen (`(Müzik)`, `[Alkış]`), çok kısa (<3 sözcük) veya çok uzun (>60 sözcük) satırlar atılır.
3. Kaynak ve hedef karakter uzunluğu oranı 2,5'i geçen çiftler (olası yanlış hizalanmış çift) atılır.
4. Çevrilmemiş (kaynakla aynı) satırlar atılır.
5. **Yinelenen kayıtlar:** Tokenleştirmeden sonra yalnız noktalama veya büyük/küçük harf farkıyla ayrılan tümceler, her iki dilde de ilk görülen dışında atılır. Böylece aynı tümce hem çeviri belleğinde hem değerlendirme kümesinde bulunamaz.
6. Sabit tohumla (seed = 42) çeviri belleği ve değerlendirme kümesi ayrılır.

Her adımda atılan satır sayısı `results/veri_ozeti.json` dosyasına yazılır. Hizalama kalitesini ölçmek için bellekten rastgele 100 çift (`python -m ceviri_bellegi sample`) elle etiketlenecektir.

### Veri beyanı (özet)

| | |
|---|---|
| Kaynak | OPUS QED v2.0a, `en-tr` Moses paketi (482.964 satır çifti) |
| Metin türü | Eğitim videoları ve konuşmaların gönüllü altyazıları (matematik, fen, TED benzeri konuşmalar, bazı dizi/film altyazıları) |
| Hizalama | Otomatik tümce hizalaması; yanlış hizalanmış çiftler içerir |
| Lisans | Yalnız araştırma amacıyla kullanım; tüm hakları QCRI'ye ait. Veri depoya eklenmez |
| Kişisel bilgi | Beklenmez; raporda yalnız kısa tümce alıntıları kullanılır |

## Yöntemler

| Tür | Yöntem |
|---|---|
| Başvuru yöntemi | Rastgele sıralama |
| Sözcüksel erişim | Okapi BM25 (sözcük tokenleri), karakter 2–4 gram TF-IDF ve kosinüs benzerliği |
| Yoğun erişim | Çok dilli tümce gömmeleri (çift kodlayıcı): paraphrase-multilingual-MiniLM-L12-v2, LaBSE; kosinüs benzerliği |

## Değerlendirme

- **Deney 1 (öneri listesindeki ölçüt):** İngilizce tümce sorgu, bellekteki 20.000 Türkçe tümce aday. Her sorgunun tek ilgili kaydı, paralel derlemdeki Türkçe karşılığıdır. Ölçütler: Recall@1/5/10 (ilk k sonuçtaki duyarlılık; ilgili kayıt sayısı 1 olduğu için ilgili kaydın ilk k'da bulunma oranına eşittir) ve MRR@100 (ters sıra ortalaması).
- **Deney 2 (gerçek kullanım):** Bellekte olmayan yeni tümce için aynı dilde (İngilizce–İngilizce) erişim. İlk önerinin ve ilk 5 önerinin en iyisinin, sorgunun referans çevirisine chrF değeri; ilk sıradaki bellek tümcesinin sorguya karakter düzeyinde benzerlik oranı.
- **Deney 2b:** Deney 2'nin iç içe büyüyen belleklerle (20 bin → 387 bin) tekrarı.
- **Hata çözümlemesi:** LaBSE'nin Deney 1'de ilk 5'te bulamadığı sorgular, [`etiketleme_yonergesi.md`](etiketleme_yonergesi.md)'deki türlere göre etiketlenir. İlk etiketleme yapay zekâ ile yapıldığı için proje sahibi bağımsız olarak yeniden etiketler; iki etiketleme arasındaki etiketleyiciler arası uyum (ham uyum ve Cohen'in kappa katsayısı) raporlanır. Matematik içerikli sorgular ayrı bir alt grup olarak incelenir.
- **Planlanan:** Deney 2'de 50 önerinin "kullanılabilir / kısmen / kullanılamaz" diye insan değerlendirmesi; yöntem farkları için eşleştirilmiş bootstrap.

## İş planı (23 Ekim – 22 Aralık 2026)

| Tarih | İş |
|---|---|
| 23 Eki – 2 Kas | Veri indirme, ön işlem, 100 çiftin elle etiketlenmesi |
| 3 – 16 Kas | Rastgele, BM25, karakter TF-IDF; Deney 1 ve 2 ilk sonuçları |
| 17 – 30 Kas | Yoğun erişim modelleri; karşılaştırma tabloları |
| 1 – 7 Ara | Hata çözümlemesi, 50 önerinin insan değerlendirmesi, arayüz ekran görüntüleri |
| 8 – 20 Ara | TÜBİTAK 2209-A sonuç raporu formatında raporun yazılması |
| 22 Ara 23.59 | PDF rapor ve GitHub bağlantısının oaslan@aku.edu.tr adresine gönderilmesi |

## Riskler ve sınırlılıklar

- **Yanlış hizalanmış çiftler:** QED otomatik hizalanmıştır; yanlış referans etiketi, ölçülen başarıyı düşürür. Ön işlem kuralları ve elle etiketleme ile oranı raporlanacaktır.
- **Belge düzeyinde ayrım yok:** Çeviri belleği ile değerlendirme kümesi tümce düzeyinde rastgele ayrılmıştır. Aynı videodan gelen tümceler iki tarafa da düşebilir; bu, Deney 2'de başarıyı olduğundan yüksek gösterebilir. Moses dosyalarında video kimliği yoktur, ancak paketteki hizalama dosyası (`QED.en-tr.xml`) 482.964 satırın her birini 4.836 videodan birine bağlar. Belge düzeyinde ayrım bu bilgiyle kurulabilir; şu anki sonuçlarda kullanılmamıştır.
- **Ayar seçimi:** BM25 parametreleri geliştirme kümesinde ayarlanmamış, yaygın varsayılanlar kullanılmıştır. Ayrı bir geliştirme kümesi yoktur; değerlendirme kümesinde sonuçlara bakılarak yöntem değiştirilmemiştir.
- **Hesaplama:** LaBSE CPU'da yavaştır. Gömmeler önbelleğe alınır; büyük bellek deneyi GPU'da çalıştırılmıştır.
- **Lisans:** Veri yeniden dağıtılmaz; depoda yalnız indirme kodu bulunur.
