# Etiketleme yönergesi: Deney 1 hata çözümlemesi

Bu yönerge, LaBSE'nin Deney 1'de doğru Türkçe karşılığı ilk 5 sonuçta bulamadığı sorguların hangi türe ayrılacağını tanımlar. Etiket adları kararı tek başına belirlemediği için (kitap, 3.7.1) aşağıdaki karar sırası izlenir.

## Etiketleme birimi ve görünen bilgi

Her sorgu bir satırdır ve bir ana tür etiketi alır. Etiketleyici şunları görür: İngilizce sorgu, veride bu sorgunun karşılığı olarak kayıtlı Türkçe tümce (*referans*), referansın modelin sıralamasındaki yeri ve modelin ilk önerisi. Videonun önceki ve sonraki tümceleri görünmez; bağlam olmadan karar verilemeyen satırlarda bu durum `not` sütununa yazılır.

## Karar sırası

Her satır için sorular sırayla sorulur ve ilk "evet" yanıtı türü belirler. Örnekler bu yönerge için elle yazıldı, veriden alınmadı.

1. Referans Türkçe değil mi, ya da sorgu İngilizce değil mi? → `yanlis_dil`
   Örnek: sorgu "Let's add the two fractions.", referans "[derlem alıntısı kaldırıldı]"
2. Referans sorgunun çevirisi değil mi, yani anlamca ilgisiz, başka bir tümcenin çevirisi mi? → `hizalama_hatasi`
   Örnek: "Now we multiply both sides by three." ↔ "Yarın sabah erkenden yola çıkacağız."
3. Referans sorgunun yalnız bir kısmını mı çeviriyor, ya da fazladan bir tümce mi taşıyor? Ortak anlam vardır ama sınırlar uyuşmaz. → `kismi_hizalama`
   Örnek: "This is the radius. Now let's find the area." ↔ "Bu yarıçap."
4. Referans doğru bir çeviri ve modelin ilk önerisi de sorgunun kabul edilebilir bir çevirisi mi? → `birden_cok_dogru`
   Örnek: sorgu "[derlem alıntısı kaldırıldı]", referans "[derlem alıntısı kaldırıldı]", öneri "Sonucumuzu doğrulayalım."
5. Referans doğru bir çeviri, modelin ilk önerisi yanlış. → `model_hatasi`
   Serbest çeviri (birim dönüştürme, sayıların yazıyla yazılması, deyimin karşılığıyla çevrilmesi) referansı yanlış yapmaz; bu satırlar da `model_hatasi` alır.

## Ek sütunlar

- `matematik`: Sorgu formül, sayı ya da matematiksel işlem içeriyorsa `e`, değilse `h`. Alt grup çözümlemesi için kullanılır.
- `not`: Kararın gerekçesi; özellikle 2 ile 3, 4 ile 5 arasında kararsız kalınan satırlarda doldurulur.
- `kontrol`: İkinci etiketleyici satıra baktıysa `e`.

## Kararsız durumlar

- Referans sorgunun yarısından azını karşılıyorsa `hizalama_hatasi`, yarısı ya da fazlasını karşılıyorsa `kismi_hizalama` verilir.
- Bozuk ya da anlamsız bir Türkçe çeviri sorguyla kısmen ilgiliyse `kismi_hizalama`, hiç ilgili değilse `hizalama_hatasi` verilir.
- Bir satırda iki tür birden varsa (ör. hem matematik içerikli hem kısmi hizalama), ana tür karar sırasına göre seçilir; diğer bilgi `matematik` ya da `not` sütununa yazılır.

## Uyumun ölçülmesi

İlk etiketleme üretken bir yapay zekâ aracıyla yapıldı. Uyumu ölçebilmek için ikinci etiketleyici, ilk etiketlere bakmadan kendi etiketlerini ayrı bir kopyaya yazar (`python -m ceviri_bellegi errors blind`). Ham uyum ve Cohen'in kappa katsayısı (kitap, 3.9) bu bağımsız etiketler üzerinden hesaplanır. Uyuşmazlıklar tartışılıp ortak karara varıldıktan sonraki etiketler ayrı raporlanır. Tartışma sonrası etiketlerin birbirini tutması, ilk bağımsız kararların uyumunu ölçmez (kitap, 3.7.2).

## Hizalama kontrolü (100 rastgele çift)

`python -m ceviri_bellegi sample` ile bellekten seçilen 100 çiftin her biri bir etiket alır:

- `dogru`: Türkçe tümce İngilizcenin karşılığıdır ve anlam büyük ölçüde korunmuştur. Serbest ya da kusurlu çeviri bu etiketi değiştirmez.
- `kismen`: Karşılık vardır, ama eksik veya fazladan içerik ya da anlamı değiştiren bir hata (kişi, koşul, sayı) bulunur.
- `yanlis`: Türkçe tümce başka bir tümcenin çevirisidir ya da ilgisizdir.

Hizalamayı etkilemeyen veri sorunları `not` sütununa yazılır: bozuk karakter kodlaması, Türkçe karakter kullanılmaması, HTML artığı. `etiketleyen` sütunu etiketi kimin verdiğini gösterir. Sayılar `python -m ceviri_bellegi sample-summary` ile `results/hizalama_kontrolu.csv` dosyasına yazılır.
