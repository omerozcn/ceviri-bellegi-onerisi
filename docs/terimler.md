# Terimler

Rapor ve depo metinleri ders kitabının (*Doğal Dil İşleme: Temeller, Modeller ve Yöntemler*, 2026) terimlerini kullanır. Sol sütunda gündelik ya da İngilizce kullanım, diğer sütunlarda kitaptaki karşılığı ve ilgili bölüm var.

## Veri ve ön işlem

| Kaçınılan / gündelik kullanım | Kitaptaki terim | İngilizce | Bölüm |
|---|---|---|---|
| korpus | derlem; paralel derlem / paralel veri | corpus; parallel data | 3.6, 17.6.1 |
| test kümesi, test seti | değerlendirme kümesi (değerlendirme kısmı) | test set | 3.8, 4, Ek B.6 |
| (karşılığı yok) | geliştirme kümesi | development set | 4, Ek B.6 |
| temizleme | ön işlem; normalleştirme (nesnesiyle: "metin normalleştirmesi") | preprocessing; normalization | 3.2, Ek B.15.2 |
| küçük harfe çevirme | dile bağlı büyük/küçük harf dönüşümü | case mapping | 3.2.2 |
| sözcüklere ayırma | tokenleştirme | tokenization | 3.3, Ek B.5 |
| tekrar eden satırlar | yinelenen kayıtlar / tekrar | duplicates | 3.6.3 |
| test verisinin eğitime karışması | veri sızıntısı | data leakage | 4, Ek B.5 |
| veri açıklaması | veri beyanı | data statement | 3.6.1, Ek B.5 |
| metadata | üstveri | metadata | 3.6.3, Ek B.5 |
| hizalama hatası | yanlış hizalanmış çift | misaligned pair | 17.6.1 |

## Yöntemler

| Kaçınılan / gündelik kullanım | Kitaptaki terim | İngilizce | Bölüm |
|---|---|---|---|
| baseline, temel yöntem, alt sınır | başvuru yöntemi | baseline | 4.7.1, Ek B.6 |
| arama | bilgi erişimi; erişim | information retrieval | 16, Ek B.10 |
| sözcük benzerliği, sözcük tabanlı yöntem | sözcüksel erişim / sözcüksel yöntem | lexical retrieval | 16.4, 16.6 |
| vektör araması, embedding araması | yoğun erişim | dense retrieval | 16.5, Ek B.10 |
| (karşılığı yok) | çift kodlayıcı | bi-encoder | 16.5.1, Ek B.10 |
| anlamsal arama | anlamsal arama (modelin her anlam ayrımını koruduğu anlamına gelmez) | semantic search | 16.5.1 |
| tümce vektörü, embedding | tümce gömmesi; gömme | sentence embedding; embedding | 8.8.3, Ek B.7 |
| seyrek / yoğun vektör | seyrek / yoğun gösterim | sparse / dense representation | 5, 8, Ek B.7 |
| kosinüs | kosinüs benzerliği (yön karşılaştırır; olasılık değildir) | cosine similarity | 8, 16.5.2, Ek B.7 |
| benzerlik puanı | skor (olasılık değildir) | score | 16.4.3 |
| hazır model | ön eğitimli model | pre-trained model | 11 |
| karakter parçaları | karakter n-gramları (biçimbilimsel çözümleme değildir) | character n-grams | 5.2.2 |
| TF-IDF | terim sıklığı, ters belge sıklığı, TF-IDF | TF-IDF | 5.3, Ek B.5 |
| bellek / veritabanı | çeviri belleği; erişim bağlamında koleksiyon | translation memory; collection | 16, 17.6.1 |
| doğru cevap | ilgili kayıt / ilgili belge; referans | relevant document; reference | 16.8 |

## Değerlendirme

| Kaçınılan / gündelik kullanım | Kitaptaki terim | İngilizce | Bölüm |
|---|---|---|---|
| isabet oranı, ilk 5'te bulma | Recall@k: ilk k sonuçtaki duyarlılık (payda: ilgili kayıt sayısı) | recall at k | 16.8.1 |
| ortalama sıra puanı | MRR@k: ters sıra ortalaması | mean reciprocal rank | 16.8.2 |
| chrF puanı | chrF (karakter n-gram F puanı); derece, β ve boşluk kararı raporlanır | chrF | 17.9.2 |
| gerçek çeviri, doğru çeviri | referans çeviri | reference translation | 17.8, 17.9 |
| bulanık eşleşme | karakter düzeyinde benzerlik oranı (`difflib` oranı; düzenleme uzaklığıyla aynı değil) | (karşılığı yok) | 3.9 ile karşılaştırınız |
| anlamlılık testi | eşleştirilmiş bootstrap (eşleştirilmiş yeniden örnekleme) | paired bootstrap | 4.8.4 |
| hata analizi | hata çözümlemesi | error analysis | 4.7.3 |
| yanlış etiket | yanlış referans etiketi | wrong reference label | 4.7.3 |
| elle kontrol | etiketleme; etiketleme yönergesine göre | annotation | 3.7 |
| kontrol eden ile yapay zekânın uyuşması | etiketleyiciler arası uyum; Cohen'in kappa katsayısı | inter-annotator agreement | 3.7.2, 3.9 |
| insan kontrolü | insan değerlendirmesi | human evaluation | 17.10 |
| alt küme sonuçları | alt grup çözümlemesi | subgroup analysis | 4.7.3 |

## Dikkat edilecek ayrımlar

- Kitap (16.8.1) Recall@k ile "ilk k'da en az bir ilgili sonuç" ölçüsünü ayırır. Deney 1'de her sorgunun tek ilgili kaydı olduğu için ikisi aynı sayıyı verir; raporda bunu belirtin.
- BM25 ya da kosinüs skoru "yüzde şu kadar doğru" diye okunamaz, çünkü skor olasılık değildir (16.4.3).
- Yüksek chrF tek başına doğru çeviri kanıtı sayılmaz; kısmi karakter örtüşmesi anlamın korunduğunu göstermez (17.9.2).
- Uyum doğruluk demek değildir. Yapay zekânın ve proje sahibinin etiketleri uyuşsa bile ikisi aynı yönergeyi yanlış anlamış olabilir (3.7.2).
- "Normalleştirme" sözcüğünü nesnesiyle kullanın: "Unicode normalleştirmesi", "vektörün normalleştirilmesi" gibi (Ek B.15.2).
