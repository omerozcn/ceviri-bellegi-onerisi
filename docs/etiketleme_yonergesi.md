# Etiketleme yönergesi: Deney 1 hata çözümlemesi

Bu yönerge, LaBSE'nin Deney 1'de doğru Türkçe karşılığı ilk 5 sonuçta bulamadığı sorguların hangi türe ayrılacağını tanımlar. Etiket adları tek başına yeterli değildir (kitap, 3.7.1); aşağıdaki karar sırası izlenir.

## Etiketleme birimi ve görünen bilgi

- **Birim:** Bir sorgu = bir satır = bir ana tür etiketi.
- **Etiketleyicinin gördükleri:** İngilizce sorgu, veride bu sorgunun karşılığı olarak kayıtlı Türkçe tümce (*referans*), referansın modelin sıralamasındaki yeri ve modelin ilk önerisi.
- **Görülmeyenler:** Videonun önceki ve sonraki tümceleri. Bağlam olmadan karar verilemiyorsa bu `not` sütununa yazılır.

## Karar sırası

Her satır için sorular sırayla sorulur; ilk “evet” yanıtı türü belirler. Örnekler bu yönerge için elle yazılmıştır; veriden alınmamıştır.

1. **Referans Türkçe değil mi, ya da sorgu İngilizce değil mi?** → `yanlis_dil`
   Örnek: sorgu “Let's add the two fractions.”, referans “Let's add the two fractions.”
2. **Referans, sorgunun çevirisi değil mi?** Anlamca ilgisiz, başka bir tümcenin çevirisi. → `hizalama_hatasi`
   Örnek: “Now we multiply both sides by three.” ↔ “Yarın sabah erkenden yola çıkacağız.”
3. **Referans sorgunun yalnız bir kısmını mı çeviriyor, ya da fazladan bir tümce mi taşıyor?** Ortak anlam var ama sınırlar uyuşmuyor. → `kismi_hizalama`
   Örnek: “This is the radius. Now let's find the area.” ↔ “Bu yarıçap.”
4. **Referans doğru bir çeviri; modelin ilk önerisi de sorgunun kabul edilebilir bir çevirisi mi?** → `birden_cok_dogru`
   Örnek: sorgu “[derlem alıntısı kaldırıldı]”, referans “[derlem alıntısı kaldırıldı]”, öneri “Sonucumuzu doğrulayalım.”
5. **Referans doğru bir çeviri; modelin ilk önerisi yanlış.** → `model_hatasi`
   Serbest çeviri (birim dönüştürme, sayıların yazıyla yazılması, deyimin karşılığıyla çevrilmesi) referansı yanlış yapmaz; bu durumda da `model_hatasi` verilir.

## Ek sütunlar

- `matematik`: Sorgu formül, sayı ya da matematiksel işlem içeriyorsa `e`, değilse `h`. Alt grup çözümlemesi için kullanılır.
- `not`: Kararın gerekçesi; özellikle 2 ile 3, 4 ile 5 arasında kararsız kalınan satırlarda doldurulur.
- `kontrol`: İkinci etiketleyici satıra baktıysa `e`.

## Kararsız durumlar

- Referans sorgunun yarısından azını karşılıyorsa `hizalama_hatasi`, yarısı ya da fazlasını karşılıyorsa `kismi_hizalama` verilir.
- Bozuk ya da anlamsız bir Türkçe çeviri sorguyla kısmen ilgiliyse `kismi_hizalama`, hiç ilgili değilse `hizalama_hatasi` verilir.
- Bir satırda iki tür birden varsa (ör. hem matematik içerikli hem kısmi hizalama), ana tür karar sırasına göre seçilir; diğer bilgi `matematik` ya da `not` sütununa yazılır.

## Uyumun ölçülmesi

İlk etiketleme yapay zekâ ile yapılmıştır. Uyumu ölçebilmek için ikinci etiketleyici, ilk etiketlere bakmadan kendi etiketlerini ayrı bir sütuna ya da kopyaya yazmalıdır. Ham uyum ve Cohen'in kappa katsayısı (kitap, 3.9) bu bağımsız etiketler üzerinden hesaplanır. Uyuşmazlıklar tartışılıp ortak karara varıldıktan sonraki etiketler ayrı raporlanır; tartışma sonrası etiketler üzerinden “tam uyum” denmez (kitap, 3.7.2).
