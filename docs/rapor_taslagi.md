# Sonuç raporu taslağı

> **Not (22 Aralık 2026):** Rapor tamamlandı ve PDF olarak e-postayla teslim ediliyor. Bu dosya hazırlık notlarıdır; rapor ile fark varsa rapor geçerlidir.

> Rapor TÜBİTAK 2209-A Sonuç Raporu Formatıyla PDF olarak teslim edilir; son gün 22 Aralık 2026, 23.59. PDF ve çalışan GitHub bağlantısı dersin öğretim üyesine e-postayla gönderilir. Aşağıdaki bölümler şablonun başlıklarını aynı sırayla izler. Her başlığın altında ders kurallarının o bölümde istediği içerik ve depodaki kaynağı var; rapor metnini proje sahibi yazar. Terimler için [`terimler.md`](terimler.md) dosyasına bakın; parantez içindeki numaralar ders kitabının bölümleridir.

## Kontrol listesi (ders kuralları)

Parantez içinde, maddenin bu taslaktaki bölümü.

- [ ] Amaç ve kapsam (1)
- [ ] Kullanılan veri: kaynak, lisans, ön işlem adımları ve sayıları, veri beyanı (2.1)
- [ ] Yöntem: her yöntemin kısa açıklaması, ayarları ve kaynağı (2.2)
- [ ] Uygulama süreci (2.3)
- [ ] Sonuçlar: tablolar ve grafikler (2.4)
- [ ] Başvuru yöntemiyle karşılaştırma (2.4)
- [ ] Değerlendirme ve hata örnekleri (2.5)
- [ ] Sınırlılıklar (3)
- [ ] Planlanan ile yapılanın ayrımı; tamamlanamayan adımlar, başarısız denemeler ve nedenleri (2.3, 2.6)
- [ ] Katkılar (2.7)
- [ ] Üretken yapay zekâ araçlarının hangi işlerde kullanıldığı (2.7)
- [ ] Kullanılan veri, model, kod ve yayınların kaynakları (Kaynaklar)
- [ ] Çalışan GitHub deposu bağlantısı (4)
- [ ] Görsel kanıtlar, her biri kısa açıklamalı: arayüz ekran alıntısı, örnek giriş-çıkış, sonuç tabloları, grafikler (4)

## Kapak

- PROJE BAŞLIĞI (koyu harflerle): **Eğitim altyazıları için çeviri belleği önerisi**
- PROJE YÜRÜTÜCÜSÜNÜN ADI: Ömer Özcan
- DANIŞMANININ ADI: _dersin öğretim üyesi; adı PDF'te yazılır_

## Bilgi tablosu

| | |
|---|---|
| PROJENİN KONUSU | Eski çeviriden uygun tümce önerme (öneri 06): İngilizce eğitim videosu altyazıları için Türkçe çeviri belleğinde benzer tümce erişimi |
| PROJE YÜRÜTÜCÜSÜNÜN ADI | Ömer Özcan |
| DANIŞMANIN ADI | _PDF'te yazılı_ |
| PROJE BAŞLANGIÇ VE BİTİŞ TARİHLERİ | 23 Ekim 2026 – 22 Aralık 2026 |

Öğrenci numarası depoda tutulmaz (24 Ekim'de kaldırıldı); gerekiyorsa yalnız PDF'e yazılır.

## 1. Giriş (Proje konusu hakkında kısa bilgi)

- Problem: eğitim videolarında aynı terimler ve kalıplar videolar arasında tekrarlanır; önceki çeviriler görünmeyince aynı ifade farklı biçimlerde çevrilir ([`proje_tanimi.md`](proje_tanimi.md), "Problem").
- Görev bir bilgi erişimi görevi olarak tanımlanır (16.1): sorgu çevrilecek İngilizce tümce, koleksiyon çeviri belleğidir. Sistem yeni çeviri üretmez; bellekteki kayıtları sıralar ve ilk 5'ini önerir.
- Girdi, çıktı ve sınırlar: tek dil çifti (EN→TR), yalnız metin, eğitim ya da ince ayar yok; 20.000 çiftlik bellek ve 1.000 sorgu.
- Konu bildirimindeki plan: BM25 ve karakter n-gram TF-IDF ile paraphrase-multilingual-MiniLM ve LaBSE'nin karşılaştırılması, alt sınır olarak rastgele sıralama; Deney 1'de Recall@5, Deney 2'de bellekte olmayan tümcelerde chrF; bulunamayan örneklerde hata çözümlemesi. Planın hangi kısmının yapıldığı 2.6'daki tabloda.

## 2. Rapor dönemlerinde yapılan çalışmalar

### 2.1 Veri

- QED v2.0a paralel derlemi (AMARA eğitim videosu altyazıları), İngilizce-Türkçe Moses paketi: 4.836 videoda 482.964 hizalama birimi (545.034 İngilizce, 554.640 Türkçe tümce; 109.584 birim birden çok tümceyi birleştiriyor). Bu sayılar `results/veri_ozeti.json` dosyasının `paket` alanındadır. Ön işlem sonrası 387.970 çift ve 4.691 video kaldı; atılan satırlar nedenlerine göre ve paketin sha256 özeti aynı dosyada.
- Konu bildirimi e-postasında OPUS sayfasındaki 612.411 sayısı "tümce çifti" olarak verildi. Bu sayı tam hizalama dosyasındaki (`xml/en-tr.xml.gz`, 5.272 video) bağlantı sayısıdır: 489.648 iki taraflı, 81.807 yalnız İngilizce, 40.956 yalnız Türkçe. OPUS API'si Moses paketi için 482.964 bildirir; iki taraflı bağlantıların 6.684'ü pakette yoktur (261 video tümüyle, paketteki 825 videoda 1.092 bağlantı). Raporda paketteki sayılar kullanılır ve bu döküm verilir.
- Ön işlem: saklanan metinde yalnız boşluklar tek boşluğa indirilir, ham dosya ayrı korunur (3.2.1). Unicode NFC normalleştirmesi ve Türkçeye duyarlı büyük/küçük harf dönüşümü (3.2.2) yalnız yinelenen kayıtları bulan anahtarda (3.6.3) ve sözcüksel dizinlemede uygulanır; yoğun modeller tümceyi olduğu gibi alır.
- Çeviri belleği (20.000) ve değerlendirme kümesi (1.000) boyutları; ana ayrımın tümce düzeyinde yapıldığı, ek olarak video düzeyinde bir ayrım (469 değerlendirme videosu) kurulduğu.
- Veri beyanı tablosu (3.6.1): metin türü, hizalama yöntemi, lisans ([`proje_tanimi.md`](proje_tanimi.md), "Veri beyanı"). Lisans yalnız araştırma amaçlı kullanıma izin verdiği için veri ve veriden alınmış tümceler depoya konmaz.
- 100 rastgele çiftin hizalama kontrolü (`results/hizalama_kontrolu.csv`): ilk etiketleme yapay zekâ ile yapıldı (80 doğru, 20 kısmen, 0 yanlış). Etiketi kimin verdiği `etiketleyen` sütununda tutulur; proje sahibinin kontrolünden sonra tablo `sample-summary` ile yeniden üretilir. Hata çözümlemesindeki yanlış hizalama oranıyla (32/79, %40,5) karşılaştırılır.

### 2.2 Yöntemler

- Başvuru yöntemi: rastgele sıralama (4.7.1).
- Sözcüksel erişim: BM25 (16.4; kullanılan terim ağırlığı biçimi ve k₁ = 1,5, b = 0,75 belirtilir) ve karakter n-gram TF-IDF (5.2.2, 5.3). Eşit skorda küçük kayıt numarası önce gelir (16.4.2).
- Yoğun erişim: çok dilli tümce gömmeleriyle çift kodlayıcı düzeni (8.8.3, 16.5); MiniLM ve LaBSE. Gömmeler birim uzunlukta olduğu için iç çarpım ile kosinüs benzerliği aynıdır (16.5.2).
- Ölçütler: Recall@k ve MRR@k (16.8; ilgili kayıt sayısının 1 olduğu belirtilir), chrF (17.9.2; derece 6, β = 2, boşluklar sayılmaz), karakter düzeyinde benzerlik oranı.

### 2.3 Uygulama süreci

- Sistem bir Python komut satırı aracıdır (`python -m ceviri_bellegi`): veri indirme, ön işlem, deneyler, rapor tabloları, etiketleme tabloları ve `suggest` ile tek tümceye 5 öneri. İsteğe bağlı Streamlit arayüzü aynı aramayı gösterir. Komutların sırası README'nin "Çalıştırma" bölümünde.
- Testler pytest ile yazıldı ve her değişiklikte GitHub Actions'ta çalışır. Testler elle yazılmış küçük örnekler kullanır, veri tümcesi içermez.
- Deneyler 4 çekirdekli bir CPU'da çalıştırıldı (`results/ortam.json`); Deney 2b'nin LaBSE satırları proje sahibinin bilgisayarında GPU ile üretildi (`results/ortam_gpu.json`).

Planlanan ve gerçekleşen takvim (iş planı [`proje_tanimi.md`](proje_tanimi.md) dosyasında, gerçekleşen tarihler git geçmişinden):

| İş planı | Gerçekleşen |
|---|---|
| 23 Eki – 2 Kas: veri indirme, ön işlem, 100 çiftin elle etiketlenmesi | 23 Eki: depo iskeleti, indirme, ön işlem, gerçek veriyle ilk çalıştırma. 24 Eki: 100 çiftin ilk etiketlemesi (yapay zekâ); proje sahibi kontrol etmedi |
| 3 – 16 Kas: rastgele, BM25, karakter TF-IDF; Deney 1 ve 2 | 23 Eki |
| 17 – 30 Kas: yoğun erişim modelleri; karşılaştırma tabloları | 23 Eki: MiniLM, LaBSE ve Deney 2b. LaBSE'nin Deney 2b satırları 23–24 Eki'de GPU ile |
| 1 – 7 Ara: hata çözümlemesi, 50 önerinin insan değerlendirmesi, arayüz ekran görüntüleri | 23 Eki: hata türlerinin ilk etiketlemesi. 24 Eki: ders kitabına ve kurallara göre gözden geçirme, video düzeyinde ayrım, bootstrap, deneylerin yeniden çalıştırılması. 6 Ara: proje temiz bir kopyada baştan çalıştırıldı, arayüz ekran görüntüleri alındı. 16 Ara: insan değerlendirmesi aracı eklendi; değerlendirme 22 Ara'da yapıldı |
| 8 – 20 Ara: raporun yazılması | 4 Ara: depo ders kurallarıyla ve konu bildirimiyle karşılaştırıldı. 16 Ara: eksikler düzeltildi, bu taslak şablona göre düzenlendi. 17 Ara: depo, geçmişi derlem alıntılarından temizlenerek yeni bir özel depoya taşındı. 21–22 Ara: rapor yazıldı, depo herkese açıldı |
| 22 Ara, 23.59: PDF ve GitHub bağlantısının gönderilmesi | |

Kod ve deneylerin büyük kısmı plandan önce, 23–24 Ekim'de yapıldı. 79 hata etiketinin kontrolü ve insan değerlendirmesi 21–22 Aralık'ta yapıldı; bağımsız ikinci etiketleme yapılmadı.

Başarısız denemeler ve düzeltmeler (raporda nedenleriyle yazılır):

- LaBSE'nin bellek boyutu deneyi bulut ortamının CPU'sunda 2 saatlik iş sınırını aştı; proje sahibinin bilgisayarında GPU ile, aynı veri paketiyle tamamlandı. 20 binlik bellekteki sonuç CPU'dakiyle aynı çıktı.
- İlk sürümde eşit skorlu kayıtların sırası tanımlı değildi. Eşit skorda küçük kayıt numarasını öne alan kuralla deneyler yeniden çalıştırıldı (24 Eki): BM25'in R@5 değeri 0,077'den 0,079'a, ilk önerinin chrF'i 16,79'dan 16,75'e değişti.
- Benzerlik oranı önce `difflib`'in varsayılan ayarıyla (autojunk açık) hesaplandı; 200 karakterden uzun satırlarda oran olduğundan düşük çıkıyordu. Ayar kapatılınca ortalama benzerlik oranları 0,004–0,012 arttı (ör. LaBSE 0,377 → 0,389).
- README'deki Deney 1 süre sütunu ilk çalıştırmanın sürelerini (model yükleme ve gömme hesabı dahil) gösteriyordu ve sonraki çalıştırmalarla yeniden üretilemiyordu; 16 Ara'da kaldırıldı. Süreler CSV dosyalarındaki `sure_sn` sütunlarındadır.
- Önerilerdeki artık noktaları ("bulalım. .") temizleyen ilk kural gerçek üç noktaları da bozuyordu; kural daraltıldı (6 Ara). Temizlik yalnız gösterimde yapılır, ölçümler ham metinle hesaplanır.
- Konu bildirimindeki 612.411 sayısı önce pakette doğrulanamadı; 4 Ara'da OPUS API'si ve tam hizalama dosyası sayılarak açıklandı (2.1).
- Etiketleme yönergesinin 24 Ekim'deki ilk sürümlerinde derlemden 4 örnek çift alıntılanmıştı; aynı gün elle yazılmış örneklerle değiştirildi. 16 Ara'da depo indirilen paketin bütün satırlarıyla tarandı: elle yazılmış örneklerden ikisi sıradan kalıplar olduğu için derlemde de aynen geçiyordu, bunlar da değiştirildi. Veri testi artık örneklemi değil paketin tamamını tarıyor. Eski deponun geçmişinde bu alıntılar durduğu için depo 17 Ara'da yeni bir özel depoya (`ceviri-bellegi-onerisi`) taşındı: geçmiş yeniden yazıldı, eski sürümlerde derlem tümcelerinin yerinde "[derlem alıntısı kaldırıldı]" işareti var; commit tarihleri ve mesajları korundu. Değerlendirme için bu depo kullanılır.

### 2.4 Deneyler ve sonuçlar

- Tablolar `results/sonuclar.md` dosyasında; grafikler `xling_recall.png`, `tm_chrf.png`, `tm_scale.png`. Kütüphane sürümleri ve aygıt `results/ortam.json` dosyasında. LaBSE'nin büyük bellek deneyinin GPU'da, diğerlerinin CPU'da çalıştırıldığı belirtilir.
- Deney 1 (doğru Türkçe karşılığı 20.000 aday arasından bulma): LaBSE R@5 0,921, MiniLM 0,854; karakter TF-IDF 0,113, BM25 0,079, rastgele 0,000. Bootstrap'a giren dört yöntemin bütün çiftlerinde güven aralığı sıfırı kapsamıyor.
- Deney 2 (bellekte olmayan tümceye öneri, ilk önerinin chrF'i): BM25 16,75, LaBSE 16,68, karakter TF-IDF 15,52, MiniLM 15,44, rastgele 11,09. BM25 ile LaBSE arasında fark gösterilemedi (fark 0,07; %95 güven aralığı −0,52 ile 0,70).
- Deney 2b (bellek boyutu): bellek büyüdükçe bütün yöntemler iyileşiyor, rastgele sıralama değişmiyor. En büyük bellekte en yüksek değer LaBSE'de (22,15); bu boyut için güven aralığı hesaplanmadı.
- Deney 2c (video düzeyinde ayrım): görülmemiş videolarda sözcüksel yöntemlerin chrF'i düşüyor (BM25 16,75 → 16,05; karakter TF-IDF 15,52 → 14,26), yoğun yöntemlerinki hemen hemen aynı kalıyor.
- Başvuru yöntemiyle karşılaştırma: rastgele sıralama alt sınırdır; sözcüksel yöntemler (BM25, karakter TF-IDF) ikinci karşılaştırma noktasıdır.
- Çalışma süreleri `sure_sn` sütunlarında; gömmeler önbellekten okunduğunda gömme hesabını içermez.

### 2.5 Değerlendirme ve hata çözümlemesi

- Hata türleri tablosu (`results/hata_turleri.csv`): LaBSE'nin referansı ilk 5'te bulamadığı 79 sorgu. Türlerin tanımı etiketleme yönergesinde (3.7.1).
- Baskın neden yanlış referans etiketi (4.7.3): 32 yanlış hizalanmış çift ve 11 yanlış dil, toplam 43/79. Bu sorgularda hiçbir yöntem referansı bulamaz; ölçülen Recall@5 modelin başarısını olduğundan düşük gösterebilir.
- Matematik içerikli sorgular alt grubu (21/79; 4.7.3); örnek sayısının küçük olduğu belirtilir.
- Hata örnekleri `artifacts/ornekler.md` ve etiket dosyasından kısa alıntılarla verilir; veri lisansı nedeniyle depoya eklenmez.
- İlk etiketleme yapay zekâ ile yapıldı. Proje sahibinin bağımsız etiketlemesiyle ham uyum ve Cohen'in kappa katsayısı hesaplanır (`errors blind`, `errors agreement`; 3.7.2, 3.9, 17.9.3); sonuç `results/etiket_uyumu.csv` dosyasına yazılır. Bağımsız etiketleme yapılmadı; proje sahibi 79 etiketi yapay zekânın etiketlerini görerek kontrol etti ve değişiklik yapmadı.
- Yöntem farklarının eşleştirilmiş bootstrap (4.8.4) güven aralıkları (`results/bootstrap.csv`); yeniden örnekleme birimi videodur. Aralığı sıfırı kapsayan farklar için "fark gösterilemedi" denir.
- Tümce düzeyinde ve video düzeyinde ayrımın karşılaştırılması (Deney 2c; 4.3.3, 17.6.1).
- Deney 2'de 50 önerinin insan değerlendirmesi (17.10): komut ve ölçüt hazır (`human-eval export`, `human-eval summary`; [`etiketleme_yonergesi.md`](etiketleme_yonergesi.md)). Proje sahibi LaBSE'nin 50 önerisini değerlendirdi: 1 kullanılabilir, 2 kısmen, 47 kullanılamaz (`results/insan_degerlendirmesi_dense_sentence-transformers_LaBSE.csv`).

### 2.6 Planlanan ve yapılan

| Planlanan | Durum | Not |
|---|---|---|
| Veri indirme ve ön işlem | Yapıldı | 387.970 çift kaldı |
| 100 çiftin elle etiketlenmesi | İlk etiketleme yapıldı | Yapay zekâ ile etiketlendi: 80 doğru, 20 kısmen, 0 yanlış. Proje sahibi kontrol etmedi |
| Başvuru ve sözcüksel yöntemler, Deney 1 ve 2 | Yapıldı | |
| Yoğun erişim (MiniLM, LaBSE), Deney 1 ve 2 | Yapıldı | |
| Bellek boyutu deneyi (Deney 2b) | Yapıldı | LaBSE bulut ortamında CPU'da 2 saatlik sınıra takıldı, proje sahibinin bilgisayarında GPU ile tamamlandı |
| Hata çözümlemesi (79 sorgu) | Yapıldı | Yapay zekâ etiketledi, proje sahibi 79'unu kontrol etti; bağımsız ikinci etiketleme ve uyum hesabı yapılmadı |
| Deney 2'de 50 önerinin insan değerlendirmesi | Yapıldı | LaBSE, 20 bin bellek: 1 kullanılabilir, 2 kısmen, 47 kullanılamaz |
| Arayüz ekran görüntüleri | Yapıldı | 6 Ara; veri tümceleri içerdiği için depoya eklenmez, rapora konur |
| Eşleştirilmiş bootstrap | Yapıldı | Video birimiyle; bellek boyutu deneyi için yapılmadı (sorgu başına sonuç saklanmıyor) |
| Belge (video) düzeyinde ayrım | Yapıldı (ek deney) | Deney 2c, 20 bin bellek; ana deneyler tümce düzeyinde kaldı |
| Rapor | Yapıldı | PDF, e-postayla teslim |

### 2.7 Katkılar ve üretken yapay zekâ kullanımı

Proje tek kişiliktir.

| Üye | Katkı |
|---|---|
| Ömer Özcan | README'deki "Katkılar" bölümünde |

Üretken yapay zekâ kullanılan işler (raporda aracın adı ve sürümü yazılır):

| Tarih | İş |
|---|---|
| 23–24 Eki | Depo iskeleti, kod ve testler, belge taslakları; deneylerin bulut ortamında çalıştırılması; hata çözümlemesinde ve 100 çiftin hizalama kontrolünde ilk etiketleme; ders kitabına ve kurallara göre gözden geçirme |
| 4 Ara | Deponun ders kuralları, öneri listesi ve konu bildirimiyle karşılaştırılması |
| 6 Ara | Projenin temiz bir kopyada baştan çalıştırılıp sonuçların karşılaştırılması, arayüz ekran görüntüleri, `sample` için üzerine yazma koruması, önerilerde nokta temizliği |
| 16 Ara | `etiketleyen` sütunu ve not eşleşmesi, insan değerlendirmesi komutu ve yönergesi, paket sayıları ve 612.411 açıklaması, belge düzeltmeleri, bu taslağın şablona göre düzenlenmesi; depo ve geçmişinin indirilen paketin bütün satırlarıyla taranması, veri testinin güçlendirilmesi |
| 17 Ara | Geçmişin derlem tümcelerinden temizlenmesi ve deponun yeni özel depoya taşınması |
| 21–22 Ara | Tekrarlanabilirlik kontrolleri ve testi, kaynakçanın doğrulanması, rapor taslağı ve LaTeX dizgisi |

Proje sahibinin yaptıkları: konunun seçimi ve bildirimi, LaBSE bellek boyutu deneyinin GPU ile çalıştırılması; 79 hata etiketinin kontrolü, 50 önerinin insan değerlendirmesi.

## 3. Sonuç

- Dil sınırı ötesinde erişimde (Deney 1) çok dilli tümce gömmeleri sözcüksel yöntemlerden çok daha iyi: LaBSE doğru karşılığı sorguların %92'sinde ilk 5'te buluyor, sözcüksel yöntemler en çok %11'inde.
- Bellekte olmayan tümceye öneride (Deney 2) BM25 ile LaBSE arasında bu veride fark gösterilemedi; ikisi de MiniLM'den ve karakter TF-IDF'ten iyi. Bellek büyüdükçe bütün yöntemler iyileşiyor; görülmemiş videolarda sözcüksel yöntemlerin değeri düşüyor.
- LaBSE'nin hatalarının yarısından fazlası (43/79) yanlış referans etiketinden geliyor; derlemdeki hizalama hataları ölçümü sınırlıyor.

Sınırlılıklar:

- Tek dil çifti; tek alan (eğitim videosu altyazıları).
- Otomatik hizalamadan gelen yanlış referans etiketleri.
- Ana deneyler tümce düzeyinde ayrımla yapıldı; aynı videodan tümceler bellekte ve değerlendirme kümesinde bulunabilir. Etkisi Deney 2c'de video düzeyinde ayrımla ölçüldü (3.8, 4.3.3, 17.6.1).
- Geliştirme kümesi yok; BM25 parametreleri ayarlanmadı (4.7.1, 16.4.3).
- chrF kısmi karakter örtüşmesini ödüllendirir; yüksek chrF doğru çevirinin kanıtı değildir (17.9.2).
- Gerçek çevirmenlerle kullanıcı testi yapılmadı.

Bundan sonra yapılabilecekler (isteğe bağlı): yanlış hizalanmış çiftlerin bellekten ayıklanıp ölçümün yinelenmesi; gerçek çevirmenlerle kullanıcı testi.

## 4. Çıktılar (Yayınlar, sunumlar v.b.)

- Yayın ya da sunum yok; ders sunum istemiyor.
- GitHub deposu: https://github.com/omerozcn/ceviri-bellegi-onerisi (22 Aralık'ta herkese açıldı).
- Çeviri belleği öneri sistemi: komut satırı aracı (`suggest` ile tek tümceye 5 öneri) ve Streamlit arayüzü.
- Sonuç tabloları ve grafikler (`results/`), testler (`tests/`), belgeler (`docs/`).
- Görsel kanıtlar, her biri kısa açıklamayla: arayüz ekran alıntısı (6 Ara'da alındı), örnek giriş-çıkış (`suggest` çıktısı), sonuç tabloları, grafikler. Ekran alıntısı ve örnek çıktı veri tümceleri içerdiği için depoya konmaz, yalnız rapora eklenir.

## 5. Proje ile ilgili harcama kalemleri hakkında ayrıntılı bilgi

Projeye bütçe ayrılmadı ve harcama yapılmadı. Veri, ön eğitimli modeller ve kütüphaneler ücretsizdir. Ücretli bir araç ya da abonelik kullanıldıysa burada belirtilir.

## Kaynaklar

README'deki "Kaynaklar" listesi bağlantılarıyla rapora aktarılır. Ders kitabının PDF'inde yazar ve yayınevi yazmadığı için kitap yazarsız gösterildi.

## İmza ve tarih

| PROJE YÜRÜTÜCÜSÜNÜN ADI–SOYADI–İMZA | DANIŞMANIN ADI–SOYADI–İMZA |
|---|---|
| Ömer Özcan | |

Tarih:
