# Proje tanımı

Proje adı: Eğitim altyazıları için çeviri belleği önerisi
Dayandığı öneri: 06, "Eski çeviriden uygun tümce önerme" (Doğal dil işleme dersi öneri listesi)

Terimler ders kitabını izler; eşleme tablosu [`terimler.md`](terimler.md) dosyasında.

## Problem

Eğitim videoları (Khan Academy vb.) gönüllüler tarafından çok sayıda dile çevrilir. Aynı terimler ve kalıplar ("Let's find the area of…", "Now let's multiply both sides by…") videolar arasında sık tekrarlanır. Daha önce yapılmış çeviriler görünmezse aynı ifade farklı biçimlerde çevrilir ve aynı emek yeniden harcanır. Bu proje, çevrilecek bir altyazı tümcesi için daha önce çevrilmiş benzer tümceleri bulup çevirmene başlangıç önerisi sunmayı amaçlar.

Görev bir bilgi erişimi görevi olarak tanımlanır: sorgu çevrilecek tümce, koleksiyon çeviri belleğidir. Sistem yeni çeviri üretmez, bellekteki kayıtları skorlarına göre sıralar.

## Girdi, çıktı, sınırlar

Girdi tek bir İngilizce altyazı tümcesidir (sorgu). Çıktı, çeviri belleğinden en yüksek skorlu 5 kayıttır; her kayıtta bellekteki İngilizce tümce, Türkçe karşılığı ve skor bulunur. Skor olasılık olarak okunamaz, yalnız aynı sorgunun adaylarını sıralar.

Sınırlar:

- Tek dil çifti (EN→TR) ve yalnız metin.
- Makine çevirisi üretilmez.
- Eğitim veya ince ayar yapılmaz; ön eğitimli modeller olduğu gibi kullanılır.
- OPUS QED paralel derleminden bir örneklem kullanılır: varsayılan olarak 20.000 çiftlik çeviri belleği ve 1.000 sorgu.

## Veri

Veri, OPUS QED v2.0a (QCRI Educational Domain / AMARA) paralel derleminin İngilizce-Türkçe Moses biçimli sürümüdür. Ham dosya `data/raw/` altında olduğu gibi korunur, işlenmiş kayıtlar `data/processed/` altına ayrı yazılır. Paketteki hizalama dosyası (`QED.en-tr.xml`) her satırı bir videoya bağlar ve video kimliği kayıtlarla birlikte taşınır.

Ön işlem adımları:

1. Saklanan metinde yalnız boşluklar tek boşluğa indirilir; tümceler başka bir değişiklik yapılmadan kaydedilir. Unicode NFC normalleştirmesi ve dile göre büyük/küçük harf dönüşümü (Türkçede I → ı, İ → i) yalnız iki yerde uygulanır: yinelenen kayıtları bulan anahtarda (adım 5) ve sözcüksel yöntemlerin (BM25, karakter TF-IDF) dizinlemesinde. Yoğun modeller tümceyi olduğu gibi alır.
2. Boş, yalnız ses betimleyen (`(Müzik)`, `[Alkış]`), çok kısa (<3 sözcük) veya çok uzun (>60 sözcük) satırlar atılır.
3. Kaynak ile hedefin karakter uzunluğu oranı 2,5'i geçerse çift, olası bir yanlış hizalama olarak atılır.
4. Çevrilmemiş (kaynakla aynı) satırlar atılır.
5. Yinelenen kayıtlar atılır: tokenleştirmeden sonra yalnız noktalama veya büyük/küçük harfle ayrılan tümcelerden, iki dilde de yalnız ilk görülen kalır. Böylece aynı tümce hem çeviri belleğinde hem değerlendirme kümesinde bulunamaz.
6. Çeviri belleği ve değerlendirme kümesi sabit tohumla (seed = 42) ayrılır. Ana ayrım tümce düzeyindedir. Ek olarak video düzeyinde bir ayrım kurulur: videoların %10'u (469 video) yalnız değerlendirmeye ayrılır, bellek kalan videolardan örneklenir.

Her adımda atılan satır sayısı `results/veri_ozeti.json` dosyasına yazılır. Hizalama kalitesini ölçmek için bellekten rastgele 100 çift (`python -m ceviri_bellegi sample`) elle etiketlenecek.

### Veri beyanı (özet)

| | |
|---|---|
| Kaynak | OPUS QED v2.0a, `en-tr` Moses paketi: 482.964 hizalama birimi, 4.836 video. Birimlerin 109.584'ü birden çok tümceyi birleştirir (545.034 İngilizce, 554.640 Türkçe tümce). OPUS sayfasındaki 612.411, tam hizalama dosyasının bağlantı sayısıdır: 122.763'ü tek dillidir ve çift oluşturmaz, iki taraflı 489.648 bağlantının 482.964'ü Moses paketindedir (README, "Veri ve lisans") |
| Metin türü | Eğitim videoları ve konuşmaların gönüllü altyazıları (matematik, fen, TED benzeri konuşmalar, bazı dizi/film altyazıları) |
| Hizalama | Otomatik tümce hizalaması; yanlış hizalanmış çiftler içerir |
| Lisans | Yalnız araştırma amacıyla kullanım; tüm hakları QCRI'ye ait. Veri depoya eklenmez |
| Kişisel bilgi | Beklenmez; raporda yalnız kısa tümce alıntıları kullanılır |

## Yöntemler

| Tür | Yöntem |
|---|---|
| Başvuru yöntemi | Rastgele sıralama |
| Sözcüksel erişim | Okapi BM25 (sözcük tokenleri), karakter 2-4 gram TF-IDF ve kosinüs benzerliği |
| Yoğun erişim | Çok dilli tümce gömmeleri (çift kodlayıcı): paraphrase-multilingual-MiniLM-L12-v2, LaBSE; kosinüs benzerliği |

## Değerlendirme

Deney 1, öneri listesindeki ölçütü uygular. İngilizce tümce sorgudur, bellekteki 20.000 Türkçe tümce adaydır ve her sorgunun tek ilgili kaydı paralel derlemdeki Türkçe karşılığıdır. Ölçütler Recall@1/5/10 ile MRR@100'dür. Recall@k ilk k sonuçtaki duyarlılıktır; ilgili kayıt sayısı 1 olduğundan ilgili kaydın ilk k'da bulunma oranına eşittir. MRR@100 ters sıra ortalamasıdır.

Deney 2 gerçek kullanımı ölçer: bellekte olmayan yeni bir tümce için aynı dilde (İngilizce-İngilizce) erişim yapılır. İlk önerinin ve ilk 5 önerinin en iyisinin, sorgunun referans çevirisine göre chrF değeri hesaplanır. İlk sıradaki bellek tümcesinin sorguya karakter düzeyinde benzerlik oranı da raporlanır.

Deney 2b, Deney 2'yi iç içe büyüyen belleklerle (20 bin → 387 bin) tekrarlar. Deney 2c ise onu video düzeyinde ayrımla tekrarlar; değerlendirme tümceleri bellekte hiç bulunmayan videolardan gelir. Böylece aynı kaynaktaki yeni tümceler ile yeni kaynaklar ayrı ölçülür (kitap, 4.3.3).

Yöntem farklarının yüzde 95 güven aralıkları eşleştirilmiş bootstrap ile hesaplanır (kitap, 4.8.4). Aynı videodaki tümceler birbirinden bağımsız olmadığı için yeniden örnekleme birimi videodur.

Hata çözümlemesinde LaBSE'nin Deney 1'de ilk 5'te bulamadığı sorgular [`etiketleme_yonergesi.md`](etiketleme_yonergesi.md) dosyasındaki türlere göre etiketlenir. İlk etiketleme yapay zekâ ile yapıldığı için proje sahibi sorguları bağımsız olarak yeniden etiketler. İki etiketleme arasındaki etiketleyiciler arası uyum (ham uyum ve Cohen'in kappa katsayısı) raporlanır. Matematik içerikli sorgular ayrı bir alt grup olarak incelenir.

Ayrıca Deney 2'de LaBSE'nin rastgele 50 önerisi "kullanılabilir / kısmen / kullanılamaz" diye bir insan tarafından değerlendirildi (sonuç README'de). Tablo `python -m ceviri_bellegi human-eval export` ile çıkarılır, ölçüt [`etiketleme_yonergesi.md`](etiketleme_yonergesi.md) dosyasındadır.

## İş planı (23 Ekim - 22 Aralık 2026)

| Tarih | İş |
|---|---|
| 23 Eki - 2 Kas | Veri indirme, ön işlem, 100 çiftin elle etiketlenmesi |
| 3 - 16 Kas | Rastgele, BM25, karakter TF-IDF; Deney 1 ve 2 ilk sonuçları |
| 17 - 30 Kas | Yoğun erişim modelleri; karşılaştırma tabloları |
| 1 - 7 Ara | Hata çözümlemesi, 50 önerinin insan değerlendirmesi, arayüz ekran görüntüleri |
| 8 - 20 Ara | TÜBİTAK 2209-A sonuç raporu formatında raporun yazılması |
| 22 Ara 23.59 | PDF rapor ve GitHub bağlantısının oaslan@aku.edu.tr adresine gönderilmesi |

## Riskler ve sınırlılıklar

QED otomatik hizalanmıştır. Yanlış hizalanmış çiftler yanlış referans etiketi demektir ve ölçülen başarıyı düşürür; oranları ön işlem kuralları ve elle etiketleme ile raporlanacak.

Ana deneylerde aynı videodan gelen tümceler hem bellekte hem değerlendirme kümesinde bulunabilir. Bu, Deney 2'de başarıyı olduğundan yüksek gösterebilir. Etkisi Deney 2c'de video düzeyinde ayrımla ölçülür; bellek boyutu deneyi (2b) yalnız tümce düzeyinde yapıldı.

BM25 parametreleri geliştirme kümesinde ayarlanmadı, yaygın varsayılanlar kullanıldı; ayrı bir geliştirme kümesi de yok. Değerlendirme sonuçları görüldükten sonra yöntemlerin ayarları değiştirilmedi. Sonradan yapılan değişiklikler ölçüm ve raporlama düzeltmeleridir (eşit skor kuralı, benzerlik oranındaki `autojunk` hatası); bütün yöntemler bu düzeltmelerle yeniden çalıştırıldı.

LaBSE CPU'da yavaş çalışır. Gömmeler önbelleğe alınır ve büyük bellek deneyi GPU'da çalıştırıldı.

Veri yeniden dağıtılmaz; depoda yalnız indirme kodu bulunur.
