# Sonuç raporu taslağı

> Rapor TÜBİTAK 2209-A Sonuç Raporu Formatıyla PDF olarak teslim edilecek. Aşağıdaki başlıklar, ders kurallarının istediği içeriğin kontrol listesidir; bölüm adlarını ve sırasını resmî şablona göre uyarlayın. Terimler için [`terimler.md`](terimler.md) dosyasına bakın; parantez içindeki bölüm numaraları ders kitabına aittir.

## Kontrol listesi (ders kuralları)

- [ ] Amaç ve kapsam
- [ ] Kullanılan veri: kaynak, lisans, ön işlem adımları ve sayıları (`results/veri_ozeti.json`), veri beyanı
- [ ] Yöntem: her yöntemin kısa açıklaması, ayarları ve kaynağı
- [ ] Uygulama süreci
- [ ] Sonuçlar: tablolar ve grafikler (`results/`)
- [ ] Başvuru yöntemiyle karşılaştırma (rastgele sıralama; sözcüksel yöntemler olarak BM25 ve karakter TF-IDF)
- [ ] Hata çözümlemesi: türler, sayılar, örnekler (`artifacts/ornekler.md` ve etiket dosyasından alıntı; depoya eklenmez)
- [ ] Sınırlılıklar
- [ ] Planlanan ile gerçekten yapılan işin ayrımı; tamamlanamayan adımlar, başarısız denemeler ve nedenleri
- [ ] Her grup üyesinin katkısı
- [ ] Üretken yapay zekâ araçlarının hangi işlerde kullanıldığı
- [ ] Kullanılan veri, model, kod ve yayınların kaynakları
- [ ] Çalışan GitHub deposu bağlantısı
- [ ] Görsel kanıtlar (her biri kısa açıklamalı): arayüz ekran alıntısı, örnek giriş-çıkış, sonuç tabloları, grafikler

## Önerilen bölüm içerikleri

### Amaç ve kapsam
`docs/proje_tanimi.md` içindeki problem, girdi, çıktı ve sınırlar. Görevin bir bilgi erişimi görevi olarak tanımlandığı (16.1) ve sistemin çeviri üretmediği açıkça yazılır.

### Veri
- QED v2.0a paralel derlemi; Moses paketinde 482.964 hizalama birimi (545.034 İngilizce, 554.640 Türkçe tümce; 109.584 birim birden çok tümceyi birleştiriyor), 4.836 video. Ön işlem sonrası 387.970 çift, 4.691 video. Atılan satırlar nedenlerine göre ve paketin sha256 özeti `results/veri_ozeti.json` dosyasında.
- Konu bildirimi e-postasında OPUS sayfasındaki "612.411 tümce" sayısı verildi; indirilen pakette bu sayı doğrulanamadı. Raporda indirilen paketteki sayılar kullanılır ve fark açıklanır.
- Ön işlem: Unicode NFC normalleştirmesi, Türkçeye duyarlı büyük/küçük harf dönüşümü (3.2.2), yinelenen kayıtların atılması (3.6.3). Ham metin ayrı saklanır; normalleştirme yalnız dizinleme sırasında uygulanır (3.2.1).
- Çeviri belleği (20.000) ve değerlendirme kümesi (1.000) boyutları; ayrımın tümce düzeyinde yapıldığı.
- Veri beyanı tablosu (3.6.1): metin türü, hizalama yöntemi, lisans.
- 100 rastgele çiftin hizalama kontrolü (`results/hizalama_kontrolu.csv`): kimin etiketlediği belirtilir. Hata çözümlemesindeki %40 yanlış hizalama oranıyla karşılaştırılır.

### Yöntem
- Başvuru yöntemi: rastgele sıralama (4.7.1).
- Sözcüksel erişim: BM25 (16.4; kullanılan terim ağırlığı biçimi ve k₁ = 1,5, b = 0,75 belirtilir) ve karakter n-gram TF-IDF (5.2.2, 5.3). Eşit skorda küçük kayıt numarası önce gelir (16.4.2).
- Yoğun erişim: çok dilli tümce gömmeleriyle çift kodlayıcı düzeni (8.8.3, 16.5); MiniLM ve LaBSE. Gömmeler birim uzunlukta olduğu için iç çarpım ile kosinüs benzerliği aynıdır (16.5.2).
- Ölçütler: Recall@k ve MRR@k (16.8; ilgili kayıt sayısının 1 olduğu belirtilir), chrF (17.9.2; derece 6, β = 2, boşluklar sayılmaz), karakter düzeyinde benzerlik oranı.

### Sonuçlar
`results/sonuclar.md` içindeki tablolar; `xling_recall.png`, `tm_chrf.png`, `tm_scale.png` grafikleri; çalışma süreleri. Kütüphane sürümleri ve aygıt `results/ortam.json` dosyasındadır. LaBSE'nin büyük bellek deneyinin GPU'da, diğerlerinin CPU'da çalıştırıldığı belirtilir.

### Değerlendirme ve hata çözümlemesi
- Hata türleri tablosu (`results/hata_turleri.csv`); türlerin tanımı için etiketleme yönergesi (3.7.1).
- Baskın nedenin yanlış referans etiketi olduğu (4.7.3): yanlış hizalanmış çiftler ve yanlış dil.
- Matematik içerikli sorgular alt grubu (4.7.3); örnek sayısının küçük olduğu belirtilir.
- İlk etiketlemenin yapay zekâ ile yapıldığı; proje sahibinin bağımsız etiketlemesiyle ham uyum ve Cohen'in kappa katsayısı (3.7.2, 3.9, 17.9.3) (`results/etiket_uyumu.csv`).
- Yöntem farklarının eşleştirilmiş bootstrap (4.8.4) güven aralıkları (`results/bootstrap.csv`); yeniden örnekleme birimi videodur. Aralığı sıfırı kapsayan farklar için "fark gösterilemedi" denir.
- Tümce düzeyinde ve video düzeyinde ayrımın karşılaştırılması (Deney 2c; 4.3.3, 17.6.1).
- Planlandıysa Deney 2'de 50 önerinin insan değerlendirmesi (17.10).

### Sınırlılıklar
- Tek dil çifti; tek alan (eğitim videosu altyazıları).
- Otomatik hizalamadan gelen yanlış referans etiketleri.
- Ana deneyler tümce düzeyinde ayrımla yapıldı; aynı videodan tümceler bellekte ve değerlendirme kümesinde bulunabilir. Etkisi Deney 2c'de video düzeyinde ayrımla ölçüldü (3.8, 4.3.3, 17.6.1).
- Geliştirme kümesi yok; BM25 parametreleri ayarlanmadı (4.7.1, 16.4.3).
- chrF'nin kısmi karakter örtüşmesini ödüllendirmesi; yüksek chrF doğru çevirinin kanıtı değildir (17.9.2).
- Gerçek çevirmenlerle kullanıcı testi yapılmadı.

### Planlanan ve yapılan

| Planlanan | Durum | Not |
|---|---|---|
| Veri indirme ve ön işlem | Yapıldı | 387.970 çift kaldı |
| 100 çiftin elle etiketlenmesi | İlk etiketleme yapıldı | Yapay zekâ ile etiketlendi: 80 doğru, 20 kısmen, 0 yanlış. Proje sahibinin kontrolü yapılacak |
| Başvuru ve sözcüksel yöntemler, Deney 1 ve 2 | Yapıldı | |
| Yoğun erişim (MiniLM, LaBSE), Deney 1 ve 2 | Yapıldı | |
| Bellek boyutu deneyi (Deney 2b) | Yapıldı | LaBSE bulut ortamında CPU'da 2 saatlik sınıra takıldı, proje sahibinin bilgisayarında GPU ile tamamlandı |
| Hata çözümlemesi (79 sorgu) | İlk etiketleme yapıldı | Bağımsız ikinci etiketleme ve uyum hesabı yapılacak |
| Deney 2'de 50 önerinin insan değerlendirmesi | Yapılacak | |
| Eşleştirilmiş bootstrap | Yapıldı | Video birimiyle; bellek boyutu deneyi için yapılmadı (sorgu başına sonuç saklanmıyor) |
| Belge düzeyinde ayrım | Yapıldı (ek deney) | Deney 2c, 20 bin bellek; ana deneyler tümce düzeyinde kaldı |

### Katkılar ve yapay zekâ kullanımı

| Üye | Katkı |
|---|---|
| Ömer Özcan | |

Üretken yapay zekâ kullanılan işler (raporda aracın adı ve sürümü yazılır): depo iskeleti, kod ve testler, doküman taslakları, deneylerin bulut ortamında çalıştırılması, hata çözümlemesinde ilk etiketleme. Proje sahibinin yaptıkları: (buraya yazılacak; ör. LaBSE büyük bellek deneyinin çalıştırılması, etiketlerin bağımsız kontrolü, rapor metni).
