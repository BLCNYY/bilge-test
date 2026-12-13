# Kör çeviri değerlendirmesi

13 Aralık 2026 · [English article](../../yazi/makale_en.md) · [Türkçe makale](../../yazi/makale_tr.md) · [Puanlar](translation-20261213-scores.csv) · [Sayısal özet](translation-20261213-summary.json)

Dört puanlayıcıdan hiçbiri çeviri alanında uzman değildi. P1 çalışmanın yazarıdır. Her biri 15 [İngilizce](../../prompts/translation_en_tr.jsonl) ve 15 [Türkçe](../../prompts/translation_tr_en.jsonl) kaynak cümlenin her birine verilen üç yanıtı model adlarını ve referans çevirileri görmeden puanladı. Soru sırası ve her sorudaki yanıt sırası kişiye göre rastgele belirlendi. Model kısaltmalarının koşu kayıtlarındaki karşılıkları aşağıdadır.

| Kısa ad | Model | Kaynak koşu |
|---|---|---|
| Bilge | `Bilge-gemma3-27B-translate` | `20261211-142509-release-9b1o9tiz` |
| Gemma 3 | `gemma-3-27b-it` | `20261205-163452-release-d4ijujvm` |
| TranslateGemma | `translategemma-27b-it` | `20261205-163452-release-d4ijujvm` |

Koşudaki `Bilge-gemma3-27B-translate` etiketi, [Bilge-gemma3-27b-translate](https://huggingface.co/BILGEM-AI/Bilge-gemma3-27b-translate) modelinin [yerel yapılandırmadaki](../../config/models.yaml) adıdır.

[Okuma sayfası](20261211-142509-release-9b1o9tiz/README.md) Bilge’nin 30 çevirisini kaynak cümlelerle yan yana gösterir. Puanlanan 90 çeviriye ulaşmak için [11 Aralık Bilge kayıtları](20261211-142509-release-9b1o9tiz/generation.jsonl) ve [5 Aralık rakip kayıtları](20261205-163452-release-d4ijujvm/generation.jsonl) içinden `group` değeri `translate_27b` olan satırları seçin. `prompt_id` ve `model` sütunları bu satırları puan dosyasıyla eşleştirir. `response` alanı modelin ürettiği çeviriyi, `expected` alanı puanlayıcılara gösterilmeyen referansı içerir.

## Kapsam ve eşleştirme

[Birleştirme betiği](../../scripts/join_blind_scores.py) her kişinin CSV dosyasındaki rastgele yanıt kodlarını özel anahtarla eşleştirdi. [Dışa aktarma betiği](../../scripts/export_translation_scores.py), kodları her kişinin sayfasındaki yanıtlarla ve özgün üretim kayıtlarıyla doğruladı. Bir kişideki `soru_no` yalnızca o sayfadaki sırayı gösterir. Ortak cümle kimliği, kaynak metin ile çeviri yönünden elde edildi. 30 cümle ile üç modelin oluşturduğu 90 eşleşmenin her biri için dört kayıt vardı. İki model aynı metni ürettiğinde de yanıtlar ayrı ayrı puanlandı. Kişisel dosyalar, özel anahtar, rastgele kodlar ve gösterim sıraları paylaşılmadı.

[Puan dosyası](translation-20261213-scores.csv) 360 satırdır. `direction` kaynak ve hedef dili, `prompt_id` kaynak cümleyi, `model` yanıtı üreten modeli, `rater` P1–P4 kodunu gösterir. `accuracy` doğruluk, `fluency` hedef dilde akıcılık ve `adherence` soruya uyum puanıdır. Özgün formdaki `turkce_akicilik` sütunu, TR→EN için İngilizce akıcılığı içerir. Ölçek 1–5’tir. `NA` “Değerlendiremiyorum” demektir.

| Yön | Cümle | Yanıt | Kayıt | 1 | 2 | 3 | 4 | 5 | Geçerli | NA |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EN→TR | 15 | 45 | 180 | 4 | 15 | 34 | 155 | 332 | 540 | 0 |
| TR→EN | 15 | 45 | 180 | 7 | 22 | 36 | 140 | 329 | 534 | 6 |
| İki yön | 30 | 90 | 360 | 11 | 37 | 70 | 295 | 661 | 1.074 | 6 |

`tr_en_09` için bir kişi üç modelin akıcılığında, `tr_en_12` için aynı kişi TranslateGemma’nın üç ölçütünde `NA` seçti. Diğer puanları koruduk. Her ölçütte geçerli puanları topladık ve o ölçütün geçerli puan sayısına böldük. Genel puanda bu üç ortalamaya eşit ağırlık verdik. İki yönün birleşik hesabında 30 cümlenin geçerli puanlarını ölçüt bazında bir araya getirdik. Eksik puanlara değer atamadık.

## Belirsizlik

Her tekrarda her yöndeki 15 kaynak cümleden yerine koyarak 15 seçim yaptık. Aynı cümle bir tekrarda birden çok kez seçilebildi. Cümlenin üç yanıtı ve bütün puanları aynı çekilişte birlikte yer aldı. İki yönlü sonuçlarda her yönden 15 cümle korundu. Aynı 20.000 çekilişte ortalamaları, model çiftlerinin farklarını ve α katsayılarını yeniden hesapladık (NumPy `default_rng`, tohum 20261213). Köşeli ayraçlar dağılımın 0,025 ve 0,975 kantillerini gösterir. Tablolar üç ondalık basamağa yuvarlanmıştır. Farklar ve aralıklar yuvarlama öncesindeki değerlerden hesaplanmıştır.

Aralıklar puanlayıcılar sabitken cümle bileşimine duyarlılığı gösterir. Örneklem küçük, puanlayıcı uyumu düşüktür. Çoklu karşılaştırma düzeltmesi uygulanmadı. Bilge’nin her iki rakibiyle genel puan farkının aralığı her iki yönde de sıfırı içerir. Bu bulgu modellerin eşdeğer olduğunu göstermez.

## Dört puanlayıcı (P1–P4)

Geçerli puan sayıları doğruluk, akıcılık ve soruya uyum sırasındadır.

| Yön | Model | Geçerli puanlar | Doğruluk | Akıcılık | Soruya uyum | Genel |
|---|---|---:|---:|---:|---:|---:|
| EN→TR | Bilge | 60 / 60 / 60 | 4,533 [4,333 … 4,717] | 4,467 [4,267 … 4,650] | 4,483 [4,333 … 4,633] | 4,494 [4,339 … 4,633] |
| EN→TR | Gemma 3 | 60 / 60 / 60 | 4,600 [4,383 … 4,767] | 4,283 [4,050 … 4,500] | 4,550 [4,300 … 4,750] | 4,478 [4,267 … 4,650] |
| EN→TR | TranslateGemma | 60 / 60 / 60 | 4,483 [4,250 … 4,700] | 4,383 [4,083 … 4,617] | 4,483 [4,217 … 4,733] | 4,450 [4,217 … 4,644] |
| TR→EN | Bilge | 60 / 59 / 60 | 4,300 [4,033 … 4,550] | 4,559 [4,328 … 4,780] | 4,400 [4,200 … 4,583] | 4,420 [4,239 … 4,606] |
| TR→EN | Gemma 3 | 60 / 59 / 60 | 4,600 [4,433 … 4,750] | 4,441 [4,183 … 4,678] | 4,717 [4,533 … 4,850] | 4,586 [4,417 … 4,731] |
| TR→EN | TranslateGemma | 59 / 58 / 59 | 4,305 [4,071 … 4,517] | 4,224 [3,930 … 4,500] | 4,288 [4,036 … 4,533] | 4,272 [4,063 … 4,473] |
| İki yön | Bilge | 120 / 119 / 120 | 4,417 [4,250 … 4,575] | 4,513 [4,358 … 4,661] | 4,442 [4,325 … 4,558] | 4,457 [4,339 … 4,574] |
| İki yön | Gemma 3 | 120 / 119 / 120 | 4,600 [4,475 … 4,708] | 4,361 [4,186 … 4,525] | 4,633 [4,483 … 4,758] | 4,532 [4,398 … 4,648] |
| İki yön | TranslateGemma | 119 / 118 / 119 | 4,395 [4,231 … 4,550] | 4,305 [4,100 … 4,492] | 4,387 [4,208 … 4,567] | 4,362 [4,209 … 4,507] |

### Eşleştirilmiş farklar

İlk modelin puanından ikinci modelin puanı çıkarılmıştır. Birim 1–5 ölçeğinde puandır.

| Yön | Fark | Doğruluk | Akıcılık | Soruya uyum | Genel |
|---|---|---:|---:|---:|---:|
| EN→TR | Bilge − Gemma 3 | −0,067 [−0,350 … 0,233] | +0,183 [−0,133 … 0,500] | −0,067 [−0,250 … 0,150] | +0,017 [−0,189 … 0,244] |
| EN→TR | Bilge − TranslateGemma | +0,050 [−0,283 … 0,367] | +0,083 [−0,200 … 0,367] | 0,000 [−0,317 … 0,317] | +0,044 [−0,200 … 0,283] |
| EN→TR | Gemma 3 − TranslateGemma | +0,117 [−0,217 … 0,400] | −0,100 [−0,433 … 0,250] | +0,067 [−0,333 … 0,433] | +0,028 [−0,300 … 0,328] |
| TR→EN | Bilge − Gemma 3 | −0,300 [−0,667 … 0,083] | +0,119 [−0,237 … 0,492] | −0,317 [−0,567 … −0,050] | −0,166 [−0,452 … 0,141] |
| TR→EN | Bilge − TranslateGemma | −0,005 [−0,373 … 0,344] | +0,335 [−0,034 … 0,745] | +0,112 [−0,250 … 0,461] | +0,147 [−0,169 … 0,485] |
| TR→EN | Gemma 3 − TranslateGemma | +0,295 [0,033 … 0,561] | +0,217 [−0,133 … 0,558] | +0,429 [0,075 … 0,749] | +0,313 [0,028 … 0,570] |
| İki yön | Bilge − Gemma 3 | −0,183 [−0,417 … 0,050] | +0,151 [−0,084 … 0,392] | −0,192 [−0,350 … −0,025] | −0,075 [−0,253 … 0,112] |
| İki yön | Bilge − TranslateGemma | +0,022 [−0,225 … 0,262] | +0,208 [−0,025 … 0,449] | +0,055 [−0,185 … 0,288] | +0,095 [−0,107 … 0,299] |
| İki yön | Gemma 3 − TranslateGemma | +0,205 [−0,008 … 0,398] | +0,056 [−0,188 … 0,299] | +0,247 [−0,018 … 0,492] | +0,169 [−0,047 … 0,365] |

## Yazar hariç (P2–P4)

Aynı cümleler ve bootstrap çekilişleriyle 810 geçerli puan üzerinden hesaplandı.

| Yön | Model | Geçerli puanlar | Doğruluk | Akıcılık | Soruya uyum | Genel |
|---|---|---:|---:|---:|---:|---:|
| EN→TR | Bilge | 45 / 45 / 45 | 4,511 [4,289 … 4,689] | 4,489 [4,289 … 4,667] | 4,533 [4,378 … 4,667] | 4,511 [4,341 … 4,644] |
| EN→TR | Gemma 3 | 45 / 45 / 45 | 4,578 [4,400 … 4,733] | 4,289 [4,022 … 4,556] | 4,489 [4,244 … 4,711] | 4,452 [4,244 … 4,622] |
| EN→TR | TranslateGemma | 45 / 45 / 45 | 4,444 [4,200 … 4,667] | 4,356 [4,089 … 4,600] | 4,422 [4,133 … 4,689] | 4,407 [4,178 … 4,615] |
| TR→EN | Bilge | 45 / 45 / 45 | 4,333 [4,044 … 4,600] | 4,533 [4,289 … 4,756] | 4,378 [4,133 … 4,600] | 4,415 [4,215 … 4,607] |
| TR→EN | Gemma 3 | 45 / 45 / 45 | 4,644 [4,511 … 4,778] | 4,489 [4,289 … 4,667] | 4,711 [4,578 … 4,844] | 4,615 [4,504 … 4,726] |
| TR→EN | TranslateGemma | 45 / 45 / 45 | 4,222 [4,000 … 4,444] | 4,200 [3,889 … 4,489] | 4,200 [3,956 … 4,467] | 4,207 [3,978 … 4,422] |
| İki yön | Bilge | 90 / 90 / 90 | 4,422 [4,244 … 4,589] | 4,511 [4,356 … 4,656] | 4,456 [4,311 … 4,589] | 4,463 [4,333 … 4,581] |
| İki yön | Gemma 3 | 90 / 90 / 90 | 4,611 [4,500 … 4,711] | 4,389 [4,222 … 4,544] | 4,600 [4,456 … 4,733] | 4,533 [4,419 … 4,633] |
| İki yön | TranslateGemma | 90 / 90 / 90 | 4,333 [4,167 … 4,489] | 4,278 [4,067 … 4,467] | 4,311 [4,122 … 4,500] | 4,307 [4,148 … 4,459] |

### Yazar hariç eşleştirilmiş farklar

| Yön | Fark | Doğruluk | Akıcılık | Soruya uyum | Genel |
|---|---|---:|---:|---:|---:|
| EN→TR | Bilge − Gemma 3 | −0,067 [−0,333 … 0,200] | +0,200 [−0,156 … 0,556] | +0,044 [−0,133 … 0,244] | +0,059 [−0,133 … 0,281] |
| EN→TR | Bilge − TranslateGemma | +0,067 [−0,267 … 0,400] | +0,133 [−0,178 … 0,444] | +0,111 [−0,222 … 0,444] | +0,104 [−0,170 … 0,370] |
| EN→TR | Gemma 3 − TranslateGemma | +0,133 [−0,200 … 0,444] | −0,067 [−0,444 … 0,356] | +0,067 [−0,333 … 0,422] | +0,044 [−0,296 … 0,370] |
| TR→EN | Bilge − Gemma 3 | −0,311 [−0,667 … 0,022] | +0,044 [−0,244 … 0,333] | −0,333 [−0,644 … −0,044] | −0,200 [−0,452 … 0,059] |
| TR→EN | Bilge − TranslateGemma | +0,111 [−0,289 … 0,467] | +0,333 [−0,089 … 0,800] | +0,178 [−0,222 … 0,556] | +0,207 [−0,148 … 0,578] |
| TR→EN | Gemma 3 − TranslateGemma | +0,422 [0,178 … 0,667] | +0,289 [−0,022 … 0,622] | +0,511 [0,178 … 0,822] | +0,407 [0,170 … 0,644] |
| İki yön | Bilge − Gemma 3 | −0,189 [−0,411 … 0,033] | +0,122 [−0,111 … 0,356] | −0,144 [−0,322 … 0,033] | −0,070 [−0,233 … 0,100] |
| İki yön | Bilge − TranslateGemma | +0,089 [−0,178 … 0,333] | +0,233 [−0,033 … 0,511] | +0,144 [−0,122 … 0,400] | +0,156 [−0,070 … 0,378] |
| İki yön | Gemma 3 − TranslateGemma | +0,278 [0,067 … 0,478] | +0,111 [−0,133 … 0,367] | +0,289 [0,033 … 0,522] | +0,226 [0,019 … 0,426] |

## Puanlayıcılar arası uyum

[Sıralı Krippendorff α](https://repository.upenn.edu/items/034a6030-c584-4d14-9d3d-7b7e8d16df20) için birim `prompt_id` ve `model` çiftidir. Üç modelden gelen 45 yanıtı her yön için, 90 yanıtı da birleşik hesap için kullandık. Her ölçüt ve örneklemde kategori uzaklıklarını o örneklemin puan dağılımından hesapladık. 1 tam uyumu, 0 rastlantıyla beklenen düzeyi, negatif değerler beklenenden fazla uyuşmazlığı gösterir.

| Puanlayıcılar | Yön | Doğruluk | Akıcılık | Soruya uyum |
|---|---|---:|---:|---:|
| P1–P4 | EN→TR | 0,057 [−0,064 … 0,178] | 0,085 [−0,024 … 0,169] | 0,046 [−0,065 … 0,138] |
| P1–P4 | TR→EN | 0,010 [−0,093 … 0,126] | 0,178 [0,009 … 0,340] | 0,008 [−0,112 … 0,149] |
| P1–P4 | İki yön | 0,032 [−0,047 … 0,115] | 0,130 [0,032 … 0,223] | 0,024 [−0,057 … 0,109] |
| P2–P4 | EN→TR | −0,052 [−0,183 … 0,081] | 0,006 [−0,133 … 0,139] | −0,080 [−0,177 … 0,005] |
| P2–P4 | TR→EN | −0,132 [−0,256 … 0,011] | 0,079 [−0,109 … 0,262] | −0,064 [−0,182 … 0,075] |
| P2–P4 | İki yön | −0,098 [−0,190 … −0,001] | 0,040 [−0,078 … 0,153] | −0,075 [−0,151 … 0,006] |

### Model bazında uyum

Aşağıdaki katsayılar her model için ayrı hesaplandı. Her yönde yalnızca 15, iki yönde toplam 30 yanıt vardır. Bu küçük gruplardaki α değerleri aynı yanıta verilen puanların ne kadar uyuştuğunu gösterir. Model kalitesini ölçmez. Her satırda sıralı α ve %95 aralığı yer alır.

**Dört puanlayıcı (P1–P4)**

| Yön | Model | Doğruluk | Akıcılık | Soruya uyum |
|---|---|---:|---:|---:|
| EN→TR | Bilge | 0,040 [−0,225 … 0,272] | −0,001 [−0,149 … 0,120] | −0,097 [−0,215 … 0,033] |
| EN→TR | Gemma 3 | 0,010 [−0,229 … 0,181] | 0,135 [−0,101 … 0,354] | 0,053 [−0,192 … 0,210] |
| EN→TR | TranslateGemma | 0,131 [−0,069 … 0,303] | 0,107 [−0,143 … 0,345] | 0,204 [−0,006 … 0,390] |
| TR→EN | Bilge | 0,125 [−0,091 … 0,326] | 0,171 [−0,040 … 0,342] | −0,074 [−0,253 … 0,150] |
| TR→EN | Gemma 3 | −0,098 [−0,224 … 0,026] | 0,125 [−0,059 … 0,277] | 0,032 [−0,182 … 0,244] |
| TR→EN | TranslateGemma | −0,066 [−0,200 … 0,075] | 0,194 [−0,067 … 0,412] | −0,012 [−0,211 … 0,173] |
| İki yön | Bilge | 0,094 [−0,066 … 0,239] | 0,076 [−0,047 … 0,183] | −0,093 [−0,210 … 0,047] |
| İki yön | Gemma 3 | −0,054 [−0,180 … 0,070] | 0,139 [−0,019 … 0,292] | 0,046 [−0,126 … 0,187] |
| İki yön | TranslateGemma | 0,023 [−0,099 … 0,139] | 0,154 [−0,036 … 0,322] | 0,091 [−0,049 … 0,223] |

**Yazar hariç (P2–P4)**

| Yön | Model | Doğruluk | Akıcılık | Soruya uyum |
|---|---|---:|---:|---:|
| EN→TR | Bilge | −0,002 [−0,370 … 0,318] | −0,145 [−0,315 … 0,014] | −0,283 [−0,421 … −0,140] |
| EN→TR | Gemma 3 | −0,133 [−0,328 … 0,050] | 0,184 [−0,105 … 0,427] | −0,018 [−0,279 … 0,241] |
| EN→TR | TranslateGemma | 0,003 [−0,224 … 0,195] | −0,024 [−0,290 … 0,244] | 0,090 [−0,152 … 0,294] |
| TR→EN | Bilge | −0,012 [−0,281 … 0,268] | 0,110 [−0,175 … 0,402] | −0,109 [−0,363 … 0,168] |
| TR→EN | Gemma 3 | −0,139 [−0,332 … 0,059] | −0,073 [−0,273 … 0,105] | −0,014 [−0,232 … 0,185] |
| TR→EN | TranslateGemma | −0,256 [−0,381 … −0,105] | 0,157 [−0,171 … 0,390] | −0,125 [−0,367 … 0,100] |
| İki yön | Bilge | −0,017 [−0,238 … 0,196] | −0,030 [−0,189 … 0,126] | −0,199 [−0,356 … −0,020] |
| İki yön | Gemma 3 | −0,147 [−0,288 … −0,011] | 0,067 [−0,127 … 0,250] | −0,012 [−0,202 … 0,182] |
| İki yön | TranslateGemma | −0,148 [−0,281 … −0,018] | 0,067 [−0,152 … 0,261] | −0,022 [−0,190 … 0,132] |

## Puanlayıcıların tek tek çıkarılması

Aşağıdaki her satır kalan üç kişinin genel ortalamalarını gösterir. Yazarın çıkarılması her iki yöndeki ve birleşik ortalamaların sırasını korudu. Başka bir katılımcı çıkarıldığında birleşik sıralama değişti. EN→TR için dört alt grubun sonuçlarında üç farklı model en yüksek ortalamayı aldı.

| Yön | Dışarıda kalan | Bilge | Gemma 3 | TranslateGemma |
|---|---|---:|---:|---:|
| EN→TR | P1 | 4,511 | 4,452 | 4,407 |
| EN→TR | P2 | 4,585 | 4,533 | 4,622 |
| EN→TR | P3 | 4,452 | 4,570 | 4,459 |
| EN→TR | P4 | 4,430 | 4,356 | 4,311 |
| TR→EN | P1 | 4,415 | 4,615 | 4,207 |
| TR→EN | P2 | 4,583 | 4,589 | 4,579 |
| TR→EN | P3 | 4,389 | 4,626 | 4,214 |
| TR→EN | P4 | 4,293 | 4,514 | 4,092 |
| İki yön | P1 | 4,463 | 4,533 | 4,307 |
| İki yön | P2 | 4,584 | 4,561 | 4,601 |
| İki yön | P3 | 4,420 | 4,598 | 4,338 |
| İki yön | P4 | 4,361 | 4,434 | 4,203 |

## Aynı çeviriye verilen puanların kontrolü

Sonradan yaptığımız kontrolde dört cümlede iki modelin sayfada gösterilen yanıt metinleri birebir aynıydı. Aşağıdaki sayılar, aynı puanlayıcının aynı ölçütte iki yanıta da aynı puanı verdiği durumları gösterir. Her hücrede dört karşılaştırma vardır.

| Cümle | Aynı metni üreten modeller | Doğruluk | Akıcılık | Soruya uyum |
|---|---|---:|---:|---:|
| `en_tr_02` | Bilge ve Gemma 3 | 2/4 | 3/4 | 3/4 |
| `tr_en_03` | Bilge ve TranslateGemma | 3/4 | 2/4 | 3/4 |
| `tr_en_06` | Bilge ve TranslateGemma | 2/4 | 3/4 | 2/4 |
| `tr_en_07` | Gemma 3 ve TranslateGemma | 3/4 | 3/4 | 3/4 |

Toplam 48 karşılaştırmada 32 puan çifti aynı, 16’sı farklıydı. Bu dört metin, kişi içi tutarlılık hakkında sınırlı bilgi verir. Ana analizde tüm model yanıtları korundu. Tablodaki eşleşme sayıları, belirtilen cümle ve model çiftlerinin `rater` kodu ile eşleştirilmesiyle puan dosyasından hesaplanabilir. Metinlerin özdeşliği, yukarıdaki üretim kayıtlarının `response` alanları karşılaştırılarak doğrulanabilir.

## Yeniden hesaplama

Depo kökünde [denetim betiğini](../../scripts/translation_scores.py) çalıştırın. Betik sütunları, 360 benzersiz anahtarı ve puan değerlerini denetler. CSV’nin SHA-256 özeti ile bütün sonuçları kayıtlı JSON dosyasıyla karşılaştırır. JSON çıktısında `full_panel` dört kişiyi, `without_author` P2–P4’ü gösterir. `leave_one_out_overall` dizilerindeki model sırası `model_order` alanındadır.

```bash
uv run --no-project --python 3.12.16 --with numpy==2.5.5 python scripts/translation_scores.py --json
```

Bu denetim için modeller, yanıt metinleri ve kişisel dosyalar gerekmez. Yanıt metinleri ile puanlar yukarıdaki açık kayıtlarda birlikte incelenebilir. Rastgele yanıt kodlarının özgün puanlama sayfalarıyla eşleştirilmesini doğrulamak için özel kayıtlar gerekir.

[Built with Bilge — https://bilge.gov.tr/license](https://bilge.gov.tr/license)
