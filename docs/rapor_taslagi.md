# Sonuç raporu taslağı

> Rapor, TÜBİTAK 2209-A Sonuç Raporu Formatı kullanılarak PDF olarak teslim edilecektir. Aşağıdaki başlıklar ders kurallarında istenen içeriği karşılamak için bir kontrol listesidir; bölüm adlarını ve sırasını resmî şablona göre uyarlayın.

## Kontrol listesi (ders kuralları)

- [ ] Amaç ve kapsam
- [ ] Kullanılan veri (kaynak, lisans, temizleme adımları ve sayıları — `results/veri_ozeti.json`)
- [ ] Yöntem (her yöntemin kısa açıklaması ve kaynağı)
- [ ] Uygulama süreci
- [ ] Sonuçlar (tablolar ve grafikler — `results/`)
- [ ] Hata örnekleri `artifacts/ornekler.md` dosyasından seçilip rapora alıntılanır (depoya eklenmez)
- [ ] Basit başlangıç yöntemiyle karşılaştırma (rastgele, BM25, karakter TF-IDF)
- [ ] Hata örnekleri ve türleri
- [ ] Sınırlılıklar
- [ ] Planlanan ile gerçekten yapılan işin ayrımı; tamamlanamayan adımlar, başarısız denemeler ve nedenleri
- [ ] Her grup üyesinin katkısı
- [ ] Üretken yapay zekâ araçlarının hangi işlerde kullanıldığı
- [ ] Kullanılan veri, model, kod ve yayınların kaynakları
- [ ] Çalışan GitHub deposu bağlantısı
- [ ] Görsel kanıtlar (her biri kısa açıklamalı): arayüz ekran alıntısı, örnek giriş-çıkış, sonuç tabloları, grafikler

## Önerilen bölüm içerikleri

### Amaç ve kapsam
`docs/proje_tanimi.md` içindeki problem, girdi, çıktı ve sınırlar.

### Veri
QED açıklaması, EN–TR çift sayısı, temizleme adımlarında atılan satır sayıları, bellek/test boyutları, 100 çiftin elle incelenmesinde bulunan hizalama hatası oranı.

### Yöntem
BM25, karakter n-gram TF-IDF, çok dilli tümce vektörleri; Deney 1 ve Deney 2'nin kurgusu; ölçütler (Recall@k, MRR, chrF, bulanık eşleşme).

### Sonuçlar
`results/sonuclar.md` içindeki tablolar ve `xling_recall.png`, `tm_chrf.png` grafikleri. Çalışma süreleri.

### Değerlendirme ve hata analizi
Hata türleri tablosu (tür, sayı, örnek). Deney 2'de elle değerlendirilen 50 önerinin dağılımı.

### Sınırlılıklar
Tek dil çifti, otomatik hizalama gürültüsü, örneklenmiş bellek, gerçek çevirmenlerle kullanıcı testi yapılmaması, chrF'nin anlam eşdeğerliğini tam yansıtmaması.

### Planlanan ve yapılan
| Planlanan | Durum | Not |
|---|---|---|
| | | |

### Katkılar ve yapay zekâ kullanımı
| Üye | Katkı |
|---|---|
| | |

Üretken yapay zekâ: depo iskeleti, kod ve doküman taslakları üretken bir yapay zekâ aracıyla oluşturuldu; (diğer kullanımlar buraya).
