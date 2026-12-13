# Üç Bilge modelinin Türkçe dil görevlerinde bağımsız değerlendirmesi

**Ömer Balkan**

Aralık 2026

## Kısaca

*Teknik ayrıntılara ihtiyaç duymayanlar için kısa özet. Kanıtlar ve sınırlılıklar aşağıdaki bölümlerde.*

TÜBİTAK, Aralık 2026’da Bilge adlı üç açık yapay zekâ modeli yayımladı. Bu modelleri bir dizüstü bilgisayarda, benzer boyutta veya benzer amaçlı, tanınmış açık modellerle karşılaştırdık.

- **Sohbet botu mu?** Hayır. Yayımlanan üç model metin tamamlıyor, çeviri yapıyor ve belge arıyor.
- **Dil ve sağduyu:** Bilge 9B, iki sağduyu testinde Google’ın ve Alibaba’nın benzer boyuttaki modelleri kadar iyi veya daha iyi sonuç verdi.
- **Matematik:** En zayıf yanı buydu. 1.319 problemin %52’sini Bilge, %56’sını Google’ın Gemma’sı, %75’ini Alibaba’nın Qwen’i çözdü.
- **Çeviri:** Net bir kazanan çıkmadı. Dört kişi, çevirileri hangi modelin yazdığını bilmeden puanladı. Üç modelin de ortalaması 5 üzerinden 4’ün üzerindeydi, ancak puanlayıcılar sık sık farklı düşündü.
- **Arama:** En güçlü sonucu buydu. Bilge, 50 Türkçe aramanın 48’inde ilk sıraya ilgili bir belge getirdi. En yakın model bunu 43 aramada başardı. Test küçüktü.
- **Dizüstü bilgisayarda çalışır mı?** Evet. Sıkıştırılmış sürümler 24 GB bellekli bir MacBook Pro’da çalıştı. 9B modeli yaklaşık 10 GB, çeviri modeli yaklaşık 15 GB bellek kullandı.
- **Sonuçlarımız TÜBİTAK’ınkilerle uyuşuyor mu?** Kısmen. TÜBİTAK’ın tablosunda bu üç model arasında en yüksek ortalama Bilge’nin. Bizim testlerimizde matematikteki üstünlüğü nedeniyle Qwen birinci oldu. TÜBİTAK’ın test ayarlarını tam olarak bilmediğimiz için farkın nedenini açıklayamıyoruz.

**Özetle:** Bilge, kendi boyutundaki açık modellerle rekabet edebiliyor. Türkçe aramada öne çıktı, matematikte geride kaldı.

## Özet

TÜBİTAK BİLGEM’in yayımladığı üç modeli bir MacBook Pro’da (Apple M5, 24 GB birleşik bellek) açık ağırlıklı alternatifleriyle karşılaştırdık. Dört Türkçe testte temel model başına 5.883 kaydı puanladık. Her göreve eşit ağırlık verdiğimizde doğruluk ortalaması Qwen3-8B-Base için %60,75, Bilge-9B-base için %59,19 ve gemma-2-9b için %59,05 oldu. Bilge, her iki puanlama yöntemiyle HellaSwag ve PIQA’da Qwen’den daha yüksek doğruluk elde etti. GSM8K-TR’de ise birincil ölçüte göre Qwen’in 22,74, Gemma’nın 4,32 yüzde puan gerisinde kaldı.

Dört görev ortalamasına göre bu üç modelin sırası TÜBİTAK’ın tablosunda Bilge, Gemma, Qwen iken bizim değerlendirmemizde Qwen, Bilge, Gemma oldu. Bu değişimde Qwen’in GSM8K-TR sonucu önemli bir paya sahipti. TÜBİTAK’ın tablosunda %66,34 olan bu puanı kendi koşumuzda %74,68 olarak ölçtük. TÜBİTAK’ın kullandığı deney ayarlarının tamamını bilmediğimiz için puanların neden farklı çıktığını belirleyemiyoruz.

Belge erişiminde Bilge-embedding-1B, 50 sorgunun 48’inde ilk sıraya ilgili bir belge getirdi. İlk beş sonuç, sorgu başına ilgili belgelerin ortalama %97’sini kapsadı.

Çeviri alanında uzman olmayan dört kişi, üç modelin 30 kaynak cümle için ürettiği 90 çeviriyi model adlarını görmeden puanladı. İngilizceden Türkçeye genel ortalamalar 5 üzerinden 4,45 ile 4,49 arasındaydı. Türkçeden İngilizceye çevirilerde Bilge’nin soruya uyum ortalaması 4,40, Gemma 3’ünki 4,72 oldu. Yazarın puanları çıkarıldığında da bu farkın %95 bootstrap aralığı sıfırın altında kaldı. Puanlayıcılar arası uyum düşüktü. Her iki yönde de Bilge ile rakipleri arasındaki genel puan farklarının aralıkları sıfırı içerdi.

## 1. Kapsam

Temel modellerin Türkçe sorulardaki doğruluğunu, Türkçe ile İngilizce arasındaki çevirilere verilen puanları, aramada ilgili belgelerin sırasını ve yerel çalıştırma için gereken süre ile belleği inceledik. Çalışma TÜBİTAK’tan bağımsızdır. TÜBİTAK bu değerlendirmeyi onaylamamıştır.

13 Aralık 2026 itibarıyla [BİLGEM’in resmî Hugging Face hesabında](https://huggingface.co/BILGEM-AI) üç Bilge modelinin ağırlıkları listeleniyordu. Bilge-1B-base ve Bilge-gemma3-27B-it ağırlıkları bu hesapta bulunamadığı için bu iki model kapsam dışındadır. Gemma 3’ün talimat izleyen sürümünü yalnızca çeviri karşılaştırmasına aldık.

| Görev | Bilge modeli | Karşılaştırma modelleri |
|---|---|---|
| Temel dil modeli | Bilge-9B-base | gemma-2-9b, Qwen3-8B-Base, Qwen3.5-9B-Base (yalnızca önceki testler ve hız ölçümü) |
| İki yönlü çeviri | Bilge-gemma3-27b-translate | translategemma-27b-it, gemma-3-27b-it |
| Belge erişimi | Bilge-embedding-1B | multilingual-e5-large, jina-embeddings-v3, F2LLM-v2-4B |

[Bilge-9B-base](https://huggingface.co/BILGEM-AI/Bilge-9B-base), Qwen3 mimarisinde Türkçe, İngilizce, matematik ve kod verileriyle sıfırdan eğitilmiş bir temel modeldir. [Çeviri modeli](https://huggingface.co/BILGEM-AI/Bilge-gemma3-27b-translate), Gemma 3 27B’nin iki dilli verilerle sürdürülen ön eğitimi ve ardından yapılan ince ayarla geliştirilmiştir. [Bilge-embedding-1B](https://huggingface.co/BILGEM-AI/Bilge-embedding-1B), Bilge 1B’nin bir ara sürümünden türetilen ve karşılaştırmalı öğrenmeyle eğitilen çift yönlü bir kodlayıcıdır. Model kartı 1,3 milyar parametre ve 2.048 boyutlu bir çıktı bildirir. Temel model ile kodlayıcı Bilge Community 1.0, çeviri modeli Gemma lisansı altında yayımlandı.

## 2. Yöntem

### 2.1. BİLGEM’in Türkçe testleri

BİLGEM’in dört Türkçe testinde üç temel modeli aynı sorular ve istemlerle değerlendirdik. İstemleri ve yanıt anahtarlarını kayıt bazında SHA-256 özetleriyle karşılaştırdık. Aşağıdaki bağlantılar kullanılan BILGEM-AI sürümlerine gider.

| Veri kümesi | Yerel bölüm | Mevcut kayıt | Puanlanan kayıt | Görev |
|---|---|---:|---:|---|
| [ARC-Challenge-TR](https://huggingface.co/datasets/BILGEM-AI/ARC-Challenge-TR/tree/caec016d14e7f826a07803306a09f1ea58ceb43e) | test | 1.172 | 1.172 | Bir fen sorusunun doğru yanıtını seçenekler arasından bulma |
| [HellaSwag-TR](https://huggingface.co/datasets/BILGEM-AI/Hellaswag-TR/tree/fded69e820b56bad5765d3dbc42cada5226a2a8a) | validation | 1.554 | 1.554 | Türkçe metnin devamını dört seçenek arasından belirleme |
| [PIQA-TR](https://huggingface.co/datasets/BILGEM-AI/PIQA-TR/tree/25db9688ee48e572de2331aab42912351fb0eb40) | validation | 1.838 | 1.838 | Gündelik bir fiziksel hedefe yönelik iki çözümden birini seçme |
| [GSM8K-TR](https://huggingface.co/datasets/BILGEM-AI/GSM8K-TR/tree/5d316a31833d36bbece7f4c44088230883835838) | test | 1.319 | 1.319 | Çok adımlı aritmetik sorusuna sayısal yanıt üretme |

ARC ve HellaSwag için bölüm adlarını yerel görev tanımlarından aldık. Her iki veri kümesinde de tek bir dosya kullandık. GSM8K-TR için görev dosyasında kullanılan `tr-gsm8k-translated` adı, aynı sürümün yukarıdaki adresine yönlendirir.

Dört testin belirtilen bölümlerindeki 5.883 kaydın tamamını puanladık. ARC’de 1.171, HellaSwag’da 1.545, PIQA’da 1.809 ve GSM8K’de 1.319 farklı istem vardı. Yinelenen istemlerde her kaydı kendi seçenekleri ve yanıt anahtarıyla değerlendirdik. [HellaSwag-TR veri kartına](https://huggingface.co/datasets/BILGEM-AI/Hellaswag-TR) göre bağlamlar Türkçe kaynaklardan derlenmiştir. Tam dosyada 474 yönerge metni ve 1.080 soru-cevap metni vardır. Görevlerin özgün çalışmaları [Clark vd.](https://arxiv.org/abs/1803.05457), [Zellers vd.](https://aclanthology.org/P19-1472/), [Bisk vd.](https://arxiv.org/abs/1911.11641) ve [Cobbe vd.](https://arxiv.org/abs/2110.14168) tarafından yayımlanmıştır.

**Çoktan seçmeli görevler.** Örnek çözüm vermedik. ARC ve PIQA’da Türkçe soruyu `Soru: …` ve bir sonraki satırda `Cevap:` biçiminde, HellaSwag’da bağlamı dosyadaki biçimiyle kullandık. Her seçeneği oluşturan tokenların bağlama ve önceki tokenlara koşullu log olasılıklarını topladık. Birincil ölçüt olan `acc_norm` için toplamı seçenek metninin karakter sayısına böldük. En yüksek değere sahip seçeneği modelin yanıtı kabul ettik. Ham doğrulukta (`acc`) doğrudan toplamları kullandık. Eşitlikte ilk seçenek seçilir.

**GSM8K.** İlk denemede örneksiz istemle yanıt biçimi sorunları görüldüğü için eğitim bölümünün ilk beş Türkçe soru ve çözümünü her isteme ekledik. Bu örnekler test sorularıyla örtüşmedi. Hedef sorunun yalnızca Türkçe metnini verdik ve son satırda `####` ile sayısal sonuç istedik. Her adımda olasılığı en yüksek tokenı seçtik. Üretimi en fazla 384 yeni tokenla sınırladık. Her yanıtı karşılaşılan ilk durdurma dizisinde kestik. Gereksiz üretimi azaltmak için her sekiz token üretildiğinde metni bu diziler açısından denetledik. Model başına dört soruluk kontrolde standart yöntemle döndürülen 12 metnin tamamının SHA-256 özeti ve puanı eşleşti.

Birincil ölçüt, yanıttaki son sayının `gold_answer` alanındaki tam sayıyla eşleşmesidir. Katı ölçüt `####` ile işaretlenmiş son sayıyı kullanır. Sayı bulunamayan yanıtları yanlış saydık. Puanlama betiği sayının işaretini korur, binlik ayırıcılarını ve kesir kısmı sıfır olan gösterimleri standartlaştırır. Esnek ölçüt, sonuç açıkça belirtilmediğinde ara işlemdeki bir sayıyı da kabul edebilir.

### 2.2. Önceki Türkçe testler

Önceki karşılaştırmada Malhajar’ın [ARC-TR](https://huggingface.co/datasets/malhajar/arc-tr-v0.2), [HellaSwag-TR](https://huggingface.co/datasets/malhajar/hellaswag_tr-v0.2) ve [GSM8K-TR](https://huggingface.co/datasets/malhajar/gsm8k_tr-v0.2) veri kümelerinin v0.2 sürümlerini kullandık. Her kümenin ilk 150 kaydını değerlendirdik. Bu koşuda Qwen3.5-9B-Base de yer aldı. İlk iki görevde örnek vermedik. GSM8K’de hedef kayıt dışındaki test kayıtlarından beş örnek seçtik. Veri sürümleri, örnek seçimi ve sayısal yanıtı ayıklama kuralları farklı olduğundan iki karşılaştırmayı ayrı raporluyoruz.

### 2.3. Belge erişimi

Belge erişimi için 178 Türkçe belge ve 50 sorgu kullandık. Sorgular ve ilgililik etiketleri ayrı bir dosyada tutuldu. Bu 179 dosyanın SHA-256 özetlerinin tümü 5 Aralık’ta dondurulan kayıtla eşleşti. Sorguların 28’inde birden çok ilgili belge vardı. Her modelin sorgu ve belge için önerdiği istemleri kullandık. Vektörleri birim uzunluğa getirip iç çarpımlarına göre tüm belgeleri sıraladık.

Recall@5, her sorguda ilgili belgelerin ilk beşte bulunan payının sorgular üzerindeki ortalamasıdır. MRR ilk ilgili belgenin sıra numarasının tersini ortalar. Hit@1 ilk belgesi ilgili olan sorguların payıdır. nDCG@10 ilk on sıradaki ilgili belgelere, sıraları yükseldikçe daha fazla ağırlık verir ve sonucu ideal sıralamaya göre ölçekler.

Bilge henüz yayımlanmamışken rakip modellerin ilk sonuçlarını inceledik ve altı sorgu (`q03`, `q04`, `q24`, `q33`, `q37`, `q45`) üzerinde değişiklik yaptık. Bu seçimin etkisini incelemek için altı sorguyu dışarıda bırakıp kalan 44 sorgunun sonuçlarını aynı sıralamalardan hesapladık.

### 2.4. Donanım ve çalışma süresi

Tüm modelleri aynı MacBook Pro’da (Apple M5, 24 GB birleşik bellek, macOS 27.3) çalıştırdık. Temel modeller 8 bit, çeviri modelleri 4 bit MLX ağırlıklarıyla çalıştı. MLX 0.32.5, mlx-lm 0.32.2 ve lm-evaluation-harness 0.4.13 kullandık. Modeller ayrı süreçlerde çalıştı. Temel modellerde sohbet şablonu kullanmadık. BİLGEM dil testlerinde rastgele sayı üreticilerinin başlangıç değeri 42, sıcaklık 0 ve toplu üretim boyutu 4 idi. Gemma 2 için toplu işlemlerde dikkat maskesinin boyutlarını modelin gruplanmış sorgu yapısına uyarladık.

Bu koşularda kullandığımız nicemlenmiş Bilge ağırlıklarına Hugging Face’teki [Bilge-9B-base (MLX, 8 bit)](https://huggingface.co/BLCNYY/BLCNYY-Bilge-9B-base-MLX-8bit) ve [Bilge-gemma3-27B-translate (MLX, 4 bit)](https://huggingface.co/BLCNYY/BLCNYY-Bilge-gemma3-27B-translate-MLX-4bit) sayfalarından erişilebilir.

Hız ölçümü için tüm temel modellere aynı 30 Türkçe istemi verdik. Her istemin başına dört örnek ekledik. İstemler dil bilgisi, deyimler, kültür, yazma, matematik ve mantık gibi alanları kapsar. Çeviri kümesi [İngilizceden Türkçeye](../prompts/translation_en_tr.jsonl) 15 ve [Türkçeden İngilizceye](../prompts/translation_tr_en.jsonl) 15 farklı cümleden oluşur. Cümlelerde deyimler, gündelik ifadeler, kültürel göndermeler ve kurum adları yer alır. Bilge ve TranslateGemma için modele özgü çeviri şablonlarını, Gemma 3 için sohbet şablonuyla bir çeviri yönergesini kullandık. Her iki ölçümde de yanıt başına en fazla 400 token ürettik.

Erişim modelleri Sentence Transformers 6.3.0 ve PyTorch 2.15.0 ile Apple GPU’sunda (MPS, FP16) sekizli gruplar hâlinde çalıştı. İki belgeyle yapılan ısınma turundan sonra belge ve sorgu kodlama sürelerini ayrı ölçtük.

### 2.5. Belirsizlik

Dört görevdeki doğruluk yüzdelerinin aritmetik ortalamasını aldık. Her göreve eşit ağırlık verdik. Aynı kayıtları iki kuralla puanladık. İlk üç görevde seçenek uzunluğuna göre düzeltme ile GSM8K’de esnek eşleşme birincil yöntemi oluşturdu. Alternatif yöntemde ham doğruluk ve katı eşleşme kullandık. Modeller arasındaki farklar için her görevde aynı isteme ait satırları ve üç modelin karşılık gelen puanlarını birlikte yeniden örnekledik. Yerine koyarak örnekleme işlemini 20.000 kez yineledik (tohum 20261212). Her tekrarda dört görevin ortalamasını yeniden hesapladık. Fark dağılımının 0,025 ve 0,975 kantillerini %95 aralığın sınırları olarak kullandık. Bu aralıklar, gözlenen soruların bileşimine duyarlılığı betimler. İstem veya model sürümü değişikliğinden doğan belirsizliği kapsamaz. Birden çok karşılaştırma için düzeltme uygulamadık. Farkları ve ortalamaları yuvarlamadan önce hesapladık.

İki yöntemde puan farkının yönünün korunup korunmadığını inceledik. Ayrıca her iki yöntemde de %95 aralığın tamamının sıfırın aynı tarafında kaldığı karşılaştırmaları belirledik. Sıfırı içeren bir aralık, modellerin eşdeğer olduğunu göstermez.

### 2.6. Kör çeviri değerlendirmesi

Çeviri alanında uzman olmayan dört puanlayıcının (P1–P4) her biri aynı 30 kaynak cümleyi ve cümle başına üç çeviriyi gördü. P1 bu makalenin yazarıdır. Hız ölçümünde kaydedilen çevirileri kullandık. Her puanlayıcı için cümlelerin sırasını ve her cümlede üç yanıtın sırasını ayrı ayrı rastgele belirledik. Sayfalarda kaynak cümle ve çeviri yönü gösterildi. Model adları ile referans çeviriler gizliydi. Yanıt kodlarını özel model anahtarıyla eşleştirdik. Cümle kimliğini ve yönü, her sayfadaki kaynak metin ve özgün üretim kaydıyla doğruladık.

Katılımcılar her yanıtı doğruluk, hedef dilde akıcılık ve soruya uyum açısından 1 (en düşük) ile 5 (en yüksek) arasında puanladı. Form, akıcılığı değerlendirirken çevirinin hedef dilde doğal ve dil bilgisi açısından düzgün olup olmadığını sordu. “Değerlendiremiyorum” (`NA`) seçimini yalnızca ilgili ölçütün hesabından çıkardık. Her model ve ölçüt için geçerli puanların aritmetik ortalamasını aldık. İki yönü birlikte incelerken 30 cümledeki geçerli puanları bir araya getirdik. Genel puan, üç ölçüt ortalamasının eşit ağırlıklı ortalamasıdır.

Puanlayıcılar arası uyumu her ölçüt için [sıralı Krippendorff α katsayısıyla](https://repository.upenn.edu/items/034a6030-c584-4d14-9d3d-7b7e8d16df20) ölçtük. Birim, belirli bir modelin belirli bir cümleye verdiği yanıttır. Ana analizde üç modelin yanıtlarını birlikte ele aldık. [Ayrıntılı tablolarda](../results/reference/translation-20261213.md) her model için ayrı katsayılar da verdik. Her yönde 45, iki yönde toplam 90 yanıtın her birinde ölçüt başına en az üç geçerli puan vardı. α = 1 tam uyumu, α = 0 puan dağılımlarından rastlantıyla beklenen düzeyde uyumu gösterir. Negatif değerler beklenenden fazla uyuşmazlığa işaret eder.

Ortalamalar, eşleştirilmiş model farkları ve α için her yönde 15 kaynak cümleyi yerine koyarak 20.000 kez örnekledik (tohum 20261213). Her çekilişte bir cümlenin üç çevirisi ile bunlara verilen tüm puanlar birlikte kaldı. İki yönün birleşik hesabında her tekrarda her yönden 15 cümle kullandık. %95 aralıklar, tekrarların 0,025 ve 0,975 kantilleridir. Çoklu karşılaştırma düzeltmesi uygulamadık. Analizi P1’i dışarıda bırakarak yineledik. Ayrıca puanlayıcıların her birini sırayla dışarıda bırakıp genel ortalamaları yeniden hesapladık.

## 3. Bulgular

### 3.1. BİLGEM veri kümelerinde temel modeller

**Tablo 1.** Yerel doğruluk yüzdeleri. Başlıklardaki sayılar kayıt sayısını, hücrelerde parantez içindeki sayılar doğru yanıt sayısını gösterir. İlk üç görev sütununda `acc_norm`, GSM8K’de esnek eşleşme kullanıldı. Ortalama her göreve eşit ağırlık verir.

| Model | ARC-Challenge-TR (1.172) | HellaSwag-TR (1.554) | PIQA-TR (1.838) | GSM8K-TR (1.319) | Ortalama |
|---|---:|---:|---:|---:|---:|
| Bilge-9B-base | 45,39 (532) | 66,73 (1.037) | 72,69 (1.336) | 51,93 (685) | 59,19 |
| gemma-2-9b | 44,03 (516) | 66,60 (1.035) | 69,31 (1.274) | 56,25 (742) | 59,05 |
| Qwen3-8B-Base | 44,45 (521) | 59,65 (927) | 64,20 (1.180) | 74,68 (985) | 60,75 |

Üç çoktan seçmeli görevin birincil doğruluk ortalaması Bilge için %61,60, Gemma için %59,98 ve Qwen için %56,10’du. GSM8K’de Qwen, Bilge’den 300 fazla soruyu doğru yanıtladı. Bu görevdeki 22,74 yüzde puanlık fark, Bilge’nin diğer üç görevdeki farklarının toplamından büyüktü. Sonuçta Qwen’in ortalaması Bilge’den 1,56, Gemma’dan 1,70 yüzde puan daha yüksekti.

**Tablo 2.** Bilge-9B-base’in doğruluğundan rakibin doğruluğu çıkarılarak hesaplanan farklar ve eşleştirilmiş %95 bootstrap aralıkları. Birim yüzde puandır. Pozitif bir fark, Bilge’nin gözlenen doğruluk oranının daha yüksek olduğunu gösterir.

| Görev | Rakip | Birincil fark | %95 aralık | Alternatif fark | %95 aralık |
|---|---|---:|---:|---:|---:|
| ARC | Gemma | +1,37 | −1,37 … 4,18 | +3,67 | 0,85 … 6,48 |
| ARC | Qwen | +0,94 | −1,79 … 3,67 | +1,28 | −1,54 … 4,10 |
| HellaSwag | Gemma | +0,13 | −1,86 … 2,12 | −0,64 | −2,71 … 1,42 |
| HellaSwag | Qwen | +7,08 | 4,70 … 9,45 | +7,85 | 5,53 … 10,19 |
| PIQA | Gemma | +3,37 | 1,57 … 5,23 | +2,18 | 0,33 … 4,02 |
| PIQA | Qwen | +8,49 | 6,52 … 10,51 | +7,18 | 5,15 … 9,25 |
| GSM8K | Gemma | −4,32 | −7,28 … −1,29 | −4,25 | −7,28 … −1,21 |
| GSM8K | Qwen | −22,74 | −25,63 … −19,86 | −22,82 | −25,70 … −19,94 |
| Ortalama | Gemma | +0,14 | −1,08 … 1,37 | +0,24 | −0,99 … 1,48 |
| Ortalama | Qwen | −1,56 | −2,84 … −0,29 | −1,63 | −2,90 … −0,35 |

Her iki puanlama yönteminde de Bilge, HellaSwag ve PIQA’da Qwen’den, PIQA’da da Gemma’dan daha yüksek doğruluk elde etti. Bu üç karşılaştırmada her iki yöntemin de %95 aralıkları sıfırın üzerindeydi. GSM8K’de Bilge’nin her iki rakiple farkı negatifti ve bütün aralıklar sıfırın altında kaldı. Gemma da her iki yöntemle HellaSwag ve PIQA’da Qwen’den daha yüksek, GSM8K’de daha düşük doğruluk elde etti. Bu üç farkın aralıkları da sıfırı dışladı.

ARC’de iki yöntemle de en yüksek doğruluk Bilge’de, ardından Qwen ve Gemma’da ölçüldü. Birincil yöntemde üç farkın da aralığı sıfırı içerdi. Ham puanlamada yalnızca Bilge ile Gemma arasındaki farkın aralığı sıfırı dışladı. HellaSwag’da Bilge ile Gemma’yı birincil puanlamada yalnızca 2 doğru yanıt ayırdı. Fark +0,13’ten ham puanlamada −0,64 yüzde puana döndü. Her iki aralık da sıfırı içerdi.

Dört görev ortalamasında Qwen iki yöntemle de diğer iki modelden daha yüksek puan aldı. Bu farklara ait dört aralık da sıfırı dışladı. Bilge ile Gemma arasındaki ortalama farklar +0,14 ve +0,24 yüzde puandı. Her iki aralık da sıfırı içerdi. Deney kaydında üç model çiftinin de sonuçları yer almaktadır.

**Tablo 3.** Alternatif puanlamayla doğruluk yüzdeleri. Çoktan seçmeli görevlerde ham doğruluk, GSM8K’de katı eşleşme kullanıldı.

| Model | ARC-Challenge-TR | HellaSwag-TR | PIQA-TR | GSM8K-TR | Ortalama |
|---|---:|---:|---:|---:|---:|
| Bilge-9B-base | 43,77 | 59,27 | 71,55 | 51,86 | 56,61 |
| gemma-2-9b | 40,10 | 59,91 | 69,37 | 56,10 | 56,37 |
| Qwen3-8B-Base | 42,49 | 51,42 | 64,36 | 74,68 | 58,24 |

Seçenek uzunluğuna göre düzeltme kaldırıldığında en büyük değişim her üç modelde de HellaSwag’da görüldü. GSM8K’de katı eşleşmeye geçildiğinde Bilge’nin 3, Gemma’nın 2, Qwen’in 2 yanıtının puanı değişti. Qwen’de bir doğru yanıt yanlış, bir yanlış yanıt doğru sayıldığı için toplam değişmedi. Bilge, Gemma ve Qwen için sırasıyla 1.280, 1.261 ve 1.312 yanıtta `####` ile işaretlenmiş bir sayı bulundu.

### 3.2. İlk 960 sorudan tam kapsama

[İlk ölçümde](../results/reference/bilgem-20261212-960.md) ARC ve PIQA’nın ilk 256 kaydını, GSM8K’nin ilk 64 kaydını ve HellaSwag’ın iki kaynağından toplam 384 kaydı kullandık. Seçim dosya sırasına bağlıydı. Tam koşuya aynı ayarlarla devam ettik. Üç modelin ilk 960 sorudaki puanları her iki yöntemde de [arşivdeki puanlarla](../results/reference/bilgem-20261212-960-scores.csv) birebir eşleşti. İlk ölçüm tam kümenin içinde yer aldığı için bu iki sonuç bağımsız değildir.

**Tablo 4.** Birincil doğrulukta tam küme eksi ilk 960 soruluk ölçüm, yüzde puan. Pozitif değer, ek sorular dahil edildiğinde doğruluğun arttığını gösterir.

| Model | ARC | HellaSwag | PIQA | GSM8K | Ortalama |
|---|---:|---:|---:|---:|---:|
| Bilge-9B-base | +3,99 | −4,62 | −7,00 | −10,57 | −4,55 |
| gemma-2-9b | −0,11 | −4,75 | −4,12 | 0,00 | −2,25 |
| Qwen3-8B-Base | +2,66 | −2,33 | +0,92 | +1,24 | +0,62 |

İlk 960 soruda ortalamalar Bilge için %63,74, Gemma için %61,30 ve Qwen için %60,12 idi. Üç model çifti için de ortalama farklarının %95 aralıkları sıfırı içeriyordu. Tam kümede Bilge ile Qwen arasındaki birincil fark +3,61’den −1,56 yüzde puana döndü. Bilge ile Gemma arasındaki fark +2,44’ten +0,14 yüzde puana indi. Bilge’nin en büyük değişimi GSM8K’de görüldü. İlk 64 soruda %62,50 olan doğruluk 1.319 soruda %51,93’e indi. Bu görevde Bilge ile Gemma arasındaki birincil fark +6,25’ten −4,32 yüzde puana döndü.

İlk ölçümde de Bilge, HellaSwag ve PIQA’da her iki puanlama yöntemiyle Qwen’den daha yüksek doğruluk elde etmişti. PIQA’da Bilge ile Gemma arasındaki fark ilk 256 soruda uzunluğa göre düzeltmeyle +6,25, ham puanlamayla −0,78 yüzde puandı. Tam kümede bu farklar sırasıyla +3,37 ve +2,18 yüzde puan oldu. İlk örneklemde puanlama yöntemine bağlı olan yön değişimi tam kümede görülmedi.

### 3.3. Malhajar v0.2 sonuçları

**Tablo 5.** Görev başına 150 kayıt üzerinden doğruluk (%). İlk iki görev sütununda `acc_norm` kullanıldı. GSM8K’nin iki sütunu aynı yanıtların farklı biçimde puanlanmasını gösterir.

| Model | ARC-TR | HellaSwag-TR | GSM8K-TR | GSM8K-TR, katı |
|---|---:|---:|---:|---:|
| Bilge-9B-base | 42,00 | 61,33 | 65,33 | 62,67 |
| gemma-2-9b | 42,67 | 60,00 | 54,67 | 54,00 |
| Qwen3-8B-Base | 43,33 | 47,33 | 74,00 | 73,33 |
| Qwen3.5-9B-Base | 45,33 | 60,00 | 73,33 | 73,33 |

ARC’de Bilge ile Gemma arasındaki fark bir soruya (63 ve 64 doğru), HellaSwag’da iki soruya (92 ve 90 doğru) karşılık gelir. GSM8K’de esnek eşleşmeyle Bilge 98, Gemma 82 ve Qwen3-8B-Base 111 doğru yanıt verdi. Bu örneklemden genel bir model sıralaması çıkarmak güçtür.

### 3.4. Türkçe belge erişimi

**Tablo 6.** Tüm sorgular ve daha önce değiştirilen altı sorgu dışarıda bırakıldığında elde edilen sonuçlar. Her sütunda yüksek değer daha iyi erişimi gösterir.

| Sorgu | Model | Recall@5 | MRR | Hit@1 | nDCG@10 |
|---:|---|---:|---:|---:|---:|
| 50 | Bilge-embedding-1B | 0,9700 | 0,9740 | 0,9600 | 0,9472 |
| 50 | multilingual-e5-large | 0,9667 | 0,9267 | 0,8600 | 0,9260 |
| 50 | jina-embeddings-v3 | 0,9467 | 0,9100 | 0,8200 | 0,9122 |
| 50 | F2LLM-v2-4B | 0,9700 | 0,8923 | 0,8200 | 0,9020 |
| 44 | Bilge-embedding-1B | 0,9659 | 0,9705 | 0,9545 | 0,9430 |
| 44 | multilingual-e5-large | 0,9773 | 0,9280 | 0,8636 | 0,9315 |
| 44 | jina-embeddings-v3 | 0,9545 | 0,9318 | 0,8636 | 0,9296 |
| 44 | F2LLM-v2-4B | 0,9659 | 0,9117 | 0,8636 | 0,9109 |

Bilge, 50 sorgunun 48’inde ve 44 sorguluk alt kümenin 42’sinde ilk sıraya ilgili bir belge getirdi. Karşılık gelen sayılar multilingual-e5-large için 43 ve 38’dir. 43 sorguda her iki modelin de ilk sonucu ilgiliydi. Beş sorguda yalnızca Bilge’nin ilk sonucu ilgiliydi. Kalan iki sorguda her ikisinin de ilk sonucu ilgisizdi.

İlk beş belge dikkate alındığında fark daha küçüktü. Tam kümede Bilge ve F2LLM aynı Recall@5 değerini aldı. Bilge, F2LLM ve multilingual-e5-large modellerinin her biri 50 sorgunun 47’sinde ilgili belgelerin tamamını ilk beşte buldu. Altı sorgu çıkarıldığında multilingual-e5-large 0,9773, Bilge ve F2LLM 0,9659 değerine ulaştı. Tek bir belge gösteren bir sistem ile ilk beş belgeyi kullanan bir sistem için farklı ölçütler önem taşır.

### 3.5. Yerel hız ve bellek

**Tablo 7.** Model başına 30 istem için ilk tokenın üretilmesine kadar geçen sürenin ve yanıt başına üretim hızının aritmetik ortalaması. Tepe değer, MLX’in kaydettiği en yüksek bellek kullanımıdır. Model yükleme süresi ilk token süresine dâhil değildir.

| Görev | Model | İlk token (sn) | Token/sn | Tepe (GB) | Sınıra ulaşan |
|---|---|---:|---:|---:|---:|
| Üretim | Bilge-9B-base | 0,416 | 14,17 | 9,86 | 3/30 |
| Üretim | gemma-2-9b | 0,813 | 10,78 | 10,43 | 2/30 |
| Üretim | Qwen3-8B-Base | 0,640 | 13,19 | 9,06 | 1/30 |
| Üretim | Qwen3.5-9B-Base | 0,602 | 13,07 | 10,12 | 0/30 |
| Çeviri | Bilge-gemma3-27b-translate | 0,521 | 8,08 | 15,40 | 0/30 |
| Çeviri | translategemma-27b-it | 0,794 | 7,12 | 15,48 | 0/30 |
| Çeviri | gemma-3-27b-it | 0,750 | 7,08 | 16,21 | 0/30 |

120 temel model çıktısının altısı uzunluk sınırına ulaştı. 90 çevirinin tamamı sınırdan önce sona erdi. Bilge’nin çeviri hızı İngilizceden Türkçeye ortalama 8,53 token/sn, Türkçeden İngilizceye 7,62 token/sn idi. Her iki grupta da boş çıktı veya yürütme hatası yoktu. Token sayısı, metin uzunluğu ve kullanılan şablon modele göre değişir. Saniyedeki token sayısı tek başına aynı miktarda metnin ne hızla işlendiğini göstermez.

**Tablo 8.** Belge erişiminde vektör boyutu ve kodlama hızı. Sorgu başına süre, 50 sorgunun toplu kodlama süresinin 50’ye bölünmesiyle hesaplandı.

| Model | Boyut | Belge/sn | ms/sorgu |
|---|---:|---:|---:|
| Bilge-embedding-1B | 2.048 | 81,9 | 10,2 |
| multilingual-e5-large | 1.024 | 182,4 | 3,2 |
| jina-embeddings-v3 | 1.024 | 27,4 | 31,8 |
| F2LLM-v2-4B | 2.560 | 11,7 | 51,7 |

Bilge-embedding-1B saniyede 81,9, multilingual-e5-large 182,4 belge kodladı. Bilge’nin belge vektörleri, multilingual-e5-large’ın ürettiği vektörlerin iki katı boyuttaydı. Bu ölçümler, ilk sıradaki isabet oranı ile bellek ve süre gereksinimlerini birlikte değerlendirmeye olanak verir.

### 3.6. Kör çeviri puanları

Dört kişi de 90 yanıtın tamamı için kayıt gönderdi. Toplam 360 kayıttaki 1.080 puan alanının 1.074’ü sayısaldı. Altı `NA` seçiminin tümü Türkçeden İngilizceye çevirilerdeydi. Bir katılımcı, bir cümlede üç modelin de akıcılığı için, başka bir cümlede ise TranslateGemma’nın üç ölçütü için “Değerlendiremiyorum” seçeneğini işaretledi. İngilizceden Türkçeye 540, Türkçeden İngilizceye 534 geçerli puan kaldı. Geçerli puanların 956’sı (%89,0) 4 veya 5’ti.

**Tablo 9.** Dört puanlayıcının 1–5 ölçeğindeki ortalamaları ve köşeli ayraç içinde %95 bootstrap aralıkları. EN→TR İngilizceden Türkçeye, TR→EN Türkçeden İngilizceye çeviriyi gösterir. Bu bölümde Bilge, Gemma 3 ve TranslateGemma adları Tablo 7’de çeviri için kullanılan 27B modellere karşılık gelir.

| Yön | Model | Doğruluk | Akıcılık | Soruya uyum | Genel |
|---|---|---:|---:|---:|---:|
| EN→TR | Bilge | 4,53 [4,33 … 4,72] | 4,47 [4,27 … 4,65] | 4,48 [4,33 … 4,63] | 4,49 [4,34 … 4,63] |
| EN→TR | Gemma 3 | 4,60 [4,38 … 4,77] | 4,28 [4,05 … 4,50] | 4,55 [4,30 … 4,75] | 4,48 [4,27 … 4,65] |
| EN→TR | TranslateGemma | 4,48 [4,25 … 4,70] | 4,38 [4,08 … 4,62] | 4,48 [4,22 … 4,73] | 4,45 [4,22 … 4,64] |
| TR→EN | Bilge | 4,30 [4,03 … 4,55] | 4,56 [4,33 … 4,78] | 4,40 [4,20 … 4,58] | 4,42 [4,24 … 4,61] |
| TR→EN | Gemma 3 | 4,60 [4,43 … 4,75] | 4,44 [4,18 … 4,68] | 4,72 [4,53 … 4,85] | 4,59 [4,42 … 4,73] |
| TR→EN | TranslateGemma | 4,31 [4,07 … 4,52] | 4,22 [3,93 … 4,50] | 4,29 [4,04 … 4,53] | 4,27 [4,06 … 4,47] |
| İki yön | Bilge | 4,42 [4,25 … 4,58] | 4,51 [4,36 … 4,66] | 4,44 [4,32 … 4,56] | 4,46 [4,34 … 4,57] |
| İki yön | Gemma 3 | 4,60 [4,48 … 4,71] | 4,36 [4,19 … 4,52] | 4,63 [4,48 … 4,76] | 4,53 [4,40 … 4,65] |
| İki yön | TranslateGemma | 4,39 [4,23 … 4,55] | 4,31 [4,10 … 4,49] | 4,39 [4,21 … 4,57] | 4,36 [4,21 … 4,51] |

**İngilizceden Türkçeye.** En yüksek ve en düşük genel ortalama arasındaki fark 0,044 puandı. Bilge’nin doğruluk ve soruya uyum ortalamaları Gemma 3’ün biraz altında, akıcılık ortalaması ise iki rakibinin de üzerindeydi. Her üç model çiftinde de hem genel puan farkının hem de tek tek ölçüt farklarının aralıkları sıfırı içerdi.

**Türkçeden İngilizceye.** Bilge, Gemma 3’ün doğrulukta 0,300 puan gerisinde kaldı (%95 aralık −0,667 … 0,083). Soruya uyumda fark −0,317 puandı (−0,567 … −0,050). Bilge ile TranslateGemma’nın doğruluk puanları birbirine yakındı (fark −0,005, aralık −0,373 … 0,344). Bilge’nin akıcılık ortalaması her iki rakibinden de yüksekti. Her iki akıcılık farkının aralığı da sıfırı içerdi. Bu yönde Gemma 3 ile TranslateGemma arasındaki genel fark +0,313 puandı (0,028 … 0,570).

**Tablo 10.** Genel puan farkları ve eşleştirilmiş %95 aralıklar. Her satırda ilk modelin puanından ikinci modelin puanını çıkardık. P2–P4 sütununda yazarın puanları çıkarılmıştır. Farkları yuvarlamadan önce hesapladık.

| Yön | Fark | P1–P4 | P2–P4 |
|---|---|---:|---:|
| EN→TR | Bilge − Gemma 3 | +0,017 [−0,189 … 0,244] | +0,059 [−0,133 … 0,281] |
| EN→TR | Bilge − TranslateGemma | +0,044 [−0,200 … 0,283] | +0,104 [−0,170 … 0,370] |
| EN→TR | Gemma 3 − TranslateGemma | +0,028 [−0,300 … 0,328] | +0,044 [−0,296 … 0,370] |
| TR→EN | Bilge − Gemma 3 | −0,166 [−0,452 … 0,141] | −0,200 [−0,452 … 0,059] |
| TR→EN | Bilge − TranslateGemma | +0,147 [−0,169 … 0,485] | +0,207 [−0,148 … 0,578] |
| TR→EN | Gemma 3 − TranslateGemma | +0,313 [0,028 … 0,570] | +0,407 [0,170 … 0,644] |
| İki yön | Bilge − Gemma 3 | −0,075 [−0,253 … 0,112] | −0,070 [−0,233 … 0,100] |
| İki yön | Bilge − TranslateGemma | +0,095 [−0,107 … 0,299] | +0,156 [−0,070 … 0,378] |
| İki yön | Gemma 3 − TranslateGemma | +0,169 [−0,047 … 0,365] | +0,226 [0,019 … 0,426] |

**Yazarın puanlarına duyarlılık.** P1 çıkarılınca 810 geçerli puan kaldı. Genel ortalamaların sırası her yönde ve iki yön birlikte ele alındığında korundu. İki yönün birleşik ortalamaları Bilge için 4,46, Gemma 3 için 4,53 ve TranslateGemma için 4,31 oldu. Bilge ile her iki rakibi arasındaki genel puan farklarının aralıkları yine sıfırı içerdi. Dört puanlayıcıyı sırayla dışarıda bıraktığımızda, bir hesaplamada en yüksek birleşik ortalamayı alan model değişti.

Yazarın puanları bazı ölçütlerde farkın yönünü veya aralığını değiştirdi. Türkçeden İngilizceye çevirilerde Bilge ile Gemma 3 arasındaki soruya uyum farkı P1 olmadan da negatifti (−0,333 puan, %95 aralık −0,644 … −0,044). İngilizceden Türkçeye çevirilerde aynı fark −0,067’den +0,044’e döndü. Bu yönde her iki aralık da sıfırı içerdi. İki yöndeki soruya uyum puanlarını birleştirdiğimizde fark dört kişiyle −0,192 (−0,350 … −0,025), yazar hariç üç kişiyle −0,144 (−0,322 … 0,033) oldu.

**Tablo 11.** Sıralı Krippendorff α ve %95 bootstrap aralıkları. Her satır aynı yanıtlar üzerindeki puanlayıcı uyumunu gösterir.

| Puanlayıcılar | Yön | Doğruluk | Akıcılık | Soruya uyum |
|---|---|---:|---:|---:|
| P1–P4 | EN→TR | 0,057 [−0,064 … 0,178] | 0,085 [−0,024 … 0,169] | 0,046 [−0,065 … 0,138] |
| P1–P4 | TR→EN | 0,010 [−0,093 … 0,126] | 0,178 [0,009 … 0,340] | 0,008 [−0,112 … 0,149] |
| P1–P4 | İki yön | 0,032 [−0,047 … 0,115] | 0,130 [0,032 … 0,223] | 0,024 [−0,057 … 0,109] |
| P2–P4 | EN→TR | −0,052 [−0,183 … 0,081] | 0,006 [−0,133 … 0,139] | −0,080 [−0,177 … 0,005] |
| P2–P4 | TR→EN | −0,132 [−0,256 … 0,011] | 0,079 [−0,109 … 0,262] | −0,064 [−0,182 … 0,075] |
| P2–P4 | İki yön | −0,098 [−0,190 … −0,001] | 0,040 [−0,078 … 0,153] | −0,075 [−0,151 … 0,006] |

Puanlar ölçeğin üst ucunda yoğunlaşsa da puanlayıcıların aynı yanıtlara verdikleri puanlar arasındaki uyum düşüktü. İki yön birlikte değerlendirildiğinde doğruluk ve soruya uyum için α sıfıra yakındı. İki yönün birleşik hesabında en yüksek uyum akıcılıkta görüldü (α = 0,130). Yazar çıkarıldığında üç katsayı da düştü.

**Aynı metne verilen puanlar.** Sonradan yaptığımız bir kontrolde dört cümlede ikişer modelin birebir aynı çeviriyi ürettiğini gördük. Her katılımcının bu iki özdeş metne aynı ölçütte verdiği puanları karşılaştırdık. Toplam 48 karşılaştırmanın 16’sında puanlar farklıydı. Bu kontrol kişi içi tutarlılığı inceler. Ana hesaplarda her modelin yanıtını kendi puanlarıyla koruduk.

## 4. TÜBİTAK’ın raporladığı sonuçlarla ilişki

**Tablo 12.** [TÜBİTAK’ın karşılaştırma tablosundan](https://bilge.gov.tr/acik-modellerimiz/) ve [9B model kartından](https://huggingface.co/BILGEM-AI/Bilge-9B-base#benchmark-results) alınan yüzdeler. Yalnızca bu çalışmada ölçülen üç temel model gösterilmiştir.

| Model | ARC-Challenge-TR | HellaSwag-TR | PIQA-TR | GSM8K-TR | Ortalama |
|---|---:|---:|---:|---:|---:|
| Bilge-9B-base | 54,35 | 58,40 | 72,91 | 51,48 | 59,29 |
| gemma-2-9b | 57,00 | 58,04 | 69,59 | 51,02 | 58,91 |
| Qwen3-8B-Base | 52,90 | 50,51 | 64,04 | 66,34 | 58,45 |

İncelediğimiz üç modelin dört görev ortalamasına göre sıralaması TÜBİTAK’ın tablosunda **Bilge, Gemma, Qwen** (%59,29, %58,91, %58,45), bizim birincil puanlama yöntemimizle **Qwen, Bilge, Gemma** (%60,75, %59,19, %59,05) oldu. Sıralamadaki değişime en çok katkıda bulunan sonuçlardan biri Qwen’in GSM8K-TR puanıydı. Qwen’in bu görevdeki doğruluğu Tablo 12’de %66,34, Tablo 1’de %74,68’dir. Görev ağırlıkları eşit olduğundan aradaki 8,34 yüzde puanlık fark, Qwen’in ortalamasına yaklaşık 2,1 yüzde puan olarak yansıyor.

Modelleri BİLGEM’in yayımladığı aynı veri kümelerinde kendi protokolümüzle karşılaştırdık. **TÜBİTAK’ın kullandığı deney ayarlarının tamamı bilinmediği için puanların neden farklı çıktığını belirleyemiyor ve iki ölçümü doğrudan karşılaştıramıyoruz.** Bilge’nin ARC doğruluğu yerel ölçümde %45,39, kurumun tablosunda %54,35’tir. HellaSwag’da ise aynı sırayla %66,73 ve %58,40 görülür. Dört görev ortalamalarının yakınlığı (%59,19 ve %59,29), görev düzeyinde ters yönlerdeki bu farkları gizler.

Kurumun kullandığı tam istemler, örnek sayısı ve seçim yöntemi, seçenekleri puanlama ve sayısal yanıtı ayıklama kuralları ile model ağırlıklarının hassasiyeti bulunamadı. GSM8K sonucunun hangi veri sürümüne dayandığını belirleyemedik. Örneğin HellaSwag-TR’de 1.554 kayda eşit ağırlık verilip her biri doğru ya da yanlış olarak puanlandığında, iki ondalık basamağa yuvarlanan hiçbir sonuç %58,40 etmiyor. En yakın değer 908 doğru yanıtla %58,43 oluyor. Bu gözlemden kurumun hangi yöntemi kullandığını çıkaramıyoruz.

[Çeviri kartında](https://huggingface.co/BILGEM-AI/Bilge-gemma3-27b-translate#benchmark-results) İngilizceden Türkçeye WMT18 COMET-DA skoru 0,901840 ve M-ETA sonucu %43,93 (604/1.375) olarak verilmiştir. Bu ölçütleri yerel çeviri kümesinde hesaplamadık. Farklı cümleler ve 1–5 ölçeği kullandığımız için kör değerlendirme puanlarıyla bu iki sonucu doğrudan karşılaştıramayız. [Kodlayıcı kartındaki](https://huggingface.co/BILGEM-AI/Bilge-embedding-1B#evaluation) 70,44 puan, TR-TEB’in 47 veri kümesi üzerindeki ortalamasıdır. Yerel erişim deneyi, tek bir belge koleksiyonundaki sıralamayı ölçer.

## 5. Sınırlılıklar

BİLGEM karşılaştırması, dört testin seçilen bölümlerindeki kayıtların tamamını kapsar. Bu kapsam diğer Türkçe görevlere veya farklı istemlere genelleme yapmaya yetmez. HellaSwag’da üç, PIQA’da bir kayıtta birden fazla seçenek aynı metni içeriyordu. Bu kayıtları koruduk. Türkçeye çevrilen sorularda anlam kaymaları ayırt ediciliği azaltabilir. Üretim hızı için yalnızca 30 istem kullandık. Belge koleksiyonu ve etiketler tek bir araştırmacı tarafından hazırlanmıştır. Hız ölçümleri farklı tarihlerde, tek cihazda, tek geçişte yapılmıştır. Donanım yükü, nicemleme, istem biçimi ve tokenlaştırma değiştiğinde sonuçlar da değişebilir.

Çeviri değerlendirmesinde her yönde 15 farklı cümle ve uzman olmayan dört puanlayıcı vardı. İki yönde farklı metinler kullanıldığı için yön ile içerik etkisini ayıramıyoruz. Puanlama formunda doğruluk ve soruya uyum için ayrıntılı ölçüt tanımları yoktu. Sıralı puanları ortalamak, ardışık basamaklar arasındaki uzaklıkları eşit varsayar. Puanların üst uçta yoğunlaşması ve düşük uyum, küçük farkların yorumunu sınırlar. Aralıklar, puanlayıcılar sabitken cümle seçimine duyarlılığı gösterir. Başka bir grubun vereceği puanlardaki belirsizliği kapsamaz. Yazarın puanlarını çıkarmak, değerlendirme tasarımından doğabilecek yanlılığı ortadan kaldırmaz. Çok sayıda karşılaştırma yaptığımız için tekil bulguları keşif amaçlı yorumluyoruz.

## 6. Sonuç

Bilge-9B-base’in HellaSwag ve PIQA’da Qwen’e göre daha yüksek doğruluğu her iki puanlama yönteminde de korundu. GSM8K’de Bilge her iki rakibinin gerisinde kaldı. Dört göreve eşit ağırlık verildiğinde GSM8K’deki fark Qwen’in ortalamasını öne çıkardı. Bilge ile Gemma 2’nin ortalamaları birbirine yakındı. Bu ölçümler genel bir Türkçe yeterlik sıralaması kurmaya yetmez. Belge erişiminde Bilge her iki sorgu kümesinde de en yüksek ilk sıra isabet oranını aldı. İlk beşteki ilgili belge oranları birbirine daha yakındı.

Türkçeden İngilizceye çevirilerde Bilge’nin Gemma 3’e göre en belirgin eksiği soruya uyumdu. Bu fark yazarın puanları çıkarıldığında da görüldü. Bilge ile rakipleri arasındaki genel puan farklarının belirsizliği ve düşük puanlayıcı uyumu nedeniyle iki yönde de güvenilir bir çeviri kalitesi sıralaması yapamıyoruz.

## 7. Deney kayıtları

[Soru bazında puanlar](../results/reference/bilgem-20261212-scores.csv), [toplu sonuçlar](../results/reference/bilgem-20261212-summary.json) ve [kayıt aralıkları](../results/reference/bilgem-20261212-selection.json) aynı ölçüme aittir. CSV’deki `index` kaynak dosyada sıfırdan başlayan kayıt numarasıdır. `prompt_group` aynı görevde aynı istemi paylaşan kayıtların ilk numarasıdır. Her model için `primary` ve `alternative` sütunlarında 1 doğru, 0 yanlış anlamına gelir. Dosya soru, seçenek, yanıt anahtarı ve model çıktısı içermez.

[Deney kaydı](../results/reference/bilgem-20261212.md) sürümleri ve komutları belirtir. [Görev tanımları](../eval_tasks/), [çalıştırıcı](../scripts/run_bilgem.py) ve [puan denetimi](../scripts/bilgem_scores.py) aynı depodadır. [5 ve 11 Aralık ölçümleri](../results/reference/bilge-20261205-11-metrics.json) önceki dil testlerini, üretim ve çeviri sürelerini, belge erişimi sonuçlarını kapsar. [Dondurma kaydı](../embedding/FROZEN.sha256) yalnızca belge, sorgu ve etiket dosyalarını kapsar. Çalışmanın ön kaydı yoktur.

[11 Aralık yanıtları](../results/reference/20261211-142509-release-9b1o9tiz/README.md), kör değerlendirmedeki 30 Bilge çevirisini ve ayrı hız deneyindeki 30 Bilge-9B-base yanıtını içerir. Puanlayıcılar yalnızca çevirileri değerlendirdi. Çevirileri aşağıdaki puanlarla eşleştirmek için [11 Aralık Bilge kayıtları](../results/reference/20261211-142509-release-9b1o9tiz/generation.jsonl) ve [5 Aralık Gemma 3 ve TranslateGemma kayıtları](../results/reference/20261205-163452-release-d4ijujvm/generation.jsonl) içindeki `prompt_id` ve `model` alanlarını kullanabilirsiniz. Puanlayıcılar `expected` alanındaki referans çevirileri görmedi.

[Çeviri puanları](../results/reference/translation-20261213-scores.csv), [ayrıntılı tablolar](../results/reference/translation-20261213.md) ve [sayısal özet](../results/reference/translation-20261213-summary.json) her iki yön için yazarın dâhil edildiği ve dışarıda bırakıldığı analizleri kapsar. [Denetim betiği](../scripts/translation_scores.py) bu puanlardan sonuçları yeniden hesaplar. Paylaşılan dosyada P1–P4 kodları kullanılır. Kişisel dosyalar, yanıt kodları ve model anahtarı paylaşılmaz.

[Built with Bilge — https://bilge.gov.tr/license](https://bilge.gov.tr/license)
