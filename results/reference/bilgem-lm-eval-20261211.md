# BİLGEM’in Türkçe kıyaslama kümeleri · 11 Aralık 2026

> **İlk teknik inceleme.** Bu dosyadaki sıfır örnekli GSM8K denemesi 11 Aralık’taki
> ön çalışmaya aittir. Sonraki [960 soruluk ölçümde](bilgem-20261212-960.md)
> ve [5.883 kaydın tamamını kapsayan üç modelli koşuda](bilgem-20261212.md)
> [GSM8K görevinin 2.0 sürümünü](../../eval_tasks/bilgem_gsm8k_tr.yaml) ve eğitim
> bölümünün ilk beş örneğini kullandık. Kurumun deney ayarları tam olarak
> bilinmediğinden yerel puanlarla kurumsal puanlar doğrudan karşılaştırılamaz.

## Veri dosyaları ve bölümler

Sayılar `BILGEM-AI` hesabındaki aşağıdaki sürümlerin dosyalarından sayıldı. Dört lm-eval görevi
model başına toplam **5.883 soru** içerir. EA-MT ayrı bir çeviri değerlendirmesidir.

| Küme | Yayımlanan dosya ve bölüm | Değerlendirme alanları | Kaynak |
|---|---|---|---|
| ARC-Challenge-TR | `ARC-Challenge-TR.json`, 1.172 kayıtlık JSON dizisi. HF varsayılan adı `train`. Yerel görev bölümü `test`. | `id`, İngilizce `question` ve `choices`, Türkçe `question translated` ve `choices translated.{label,text}`, ortak `answerKey`, çeviri üstverisi. 3–5 seçenek var. Harfli ve rakamlı anahtarlar yayımlanan etiket listesinden eşlenir. | [BİLGEM dosyası](https://huggingface.co/datasets/BILGEM-AI/ARC-Challenge-TR/tree/caec016d14e7f826a07803306a09f1ea58ceb43e) |
| Hellaswag-TR | `HellaSwag-TR.json`, 1.554 kayıtlık JSON dizisi. HF adı `train`, her kaydın kendi `split` değeri `validation`. | `id`, `question` (Türkçe bağlam), dört `choices[].{label,text}`, `answer`, `answer_text`, görev, dil, kaynak ve bağlam üstverisi. 1.554 anahtarın seçtiği metin `answer_text` ile eşleşti. | [BİLGEM dosyası](https://huggingface.co/datasets/BILGEM-AI/Hellaswag-TR/tree/fded69e820b56bad5765d3dbc42cada5226a2a8a) |
| PIQA-TR | `data/train.jsonl` 150, `data/validation.jsonl` 1.838 kayıt. `PIQA-TR.json` aynı iki bölümü aynı sırayla içeriyor. Görev yalnızca doğrulama JSONL’sini kullanır. | İngilizce `goal`, `sol1`, `sol2` ve Türkçe `goal_tr`, `sol1_tr`, `sol2_tr`. `label` 0 ise birinci, 1 ise ikinci seçenek doğru. | [BİLGEM dosyaları](https://huggingface.co/datasets/BILGEM-AI/PIQA-TR/tree/25db9688ee48e572de2331aab42912351fb0eb40) |
| tr-gsm8k-translated | `train_translated.json` 7.473, `test_translated.json` 1.319 kayıt. İki dosyada da satırlar üst nesnenin `data` dizisinde. Görev test dosyasını kullanır. | İngilizce ve Türkçe soru/çözüm çiftleri, `gold_answer` ve çeviri üstverisi. Kart yalnızca Türkçe sorunun gösterilmesini ve özgün İngilizce çözümden alınan `gold_answer` ile puanlanmasını ister. | [BİLGEM veri kartı](https://huggingface.co/datasets/BILGEM-AI/tr-gsm8k-translated/blob/5d316a31833d36bbece7f4c44088230883835838/README.md) · [Özgün GSM8K çalışması, Cobbe vd.](https://arxiv.org/abs/2110.14168) |
| EA-MT-Benchmark-1375 | `tr_TR.jsonl`, 1.375 benzersiz kayıt, HF varsayılan adı `train`. Tek yön **EN→TR**. | `id`, `entity_types`, İngilizce `source`, Türkçe `targets[].translation` ve `targets[].mention`. Kayıt başına 1–4 referans, toplam 2.478 referans. | [BİLGEM veri kartı](https://huggingface.co/datasets/BILGEM-AI/EA-MT-Benchmark-1375/blob/25112e239af7173deb13e4e42e6c6750c016a402/README.md) |

ARC’deki 1.172 kimliğin tamamı, İngilizce soru, seçenek ve cevap anahtarlarıyla birlikte AllenAI
`ARC-Challenge/test` bölümüne karşılık geliyor. EA-MT’de beyan edilen dört alanın tamamı,
Sapienza’nın 4.473 satırlık Türkçe test bölümündeki aynı kimlikli 1.375 kayıtla eşleşti.
[AllenAI test bölümü](https://huggingface.co/datasets/allenai/ai2_arc/tree/210d026faf9955653af8916fad021475a3f00453/ARC-Challenge)
· [Sapienza Türkçe test dosyası](https://huggingface.co/datasets/sapienzanlp/ea-mt-benchmark/blob/a488551214441ee5da1f7a13caddf39874ef67ad/data/test/tr_TR.jsonl)

## BİLGEM’in 9B sonuçları

| Model | Genel ortalama | ARC-Challenge-TR | GSM8K-TR | HellaSwag-TR | PIQA-TR |
|---|---:|---:|---:|---:|---:|
| Bilge-9B-base | 59,29 | 54,35 | 51,48 | 58,40 | 72,91 |
| gemma-2-9b | 58,91 | 57,00 | 51,02 | 58,04 | 69,59 |
| Qwen3-8B-Base | 58,45 | 52,90 | 66,34 | 50,51 | 64,04 |
| glm-4-9b-hf | 56,63 | 49,57 | 56,56 | 54,27 | 66,10 |

Site ve 9B model kartı aynı değerleri veriyor. Genel ortalama sütunu, gösterilen dört görev
puanının eşit ağırlıklı aritmetik ortalamasıyla iki ondalık basamakta uyumlu.
[Kurumun kıyaslama tablosu](https://bilge.gov.tr/acik-modellerimiz/) · [Bilge-9B-base model kartı](https://huggingface.co/BILGEM-AI/Bilge-9B-base#benchmark-results)

| Aranan resmî ayar | Bulgular |
|---|---|
| Few-shot sayısı ve gösterim kaynağı | Dört görev için bulunamadı. |
| İstem ve seçenek biçimi | Göreve özgü tam istemler, seçeneklerin modele nasıl verildiği ve GSM8K çözüm yönergesi bulunamadı. 9B kartı genel kullanımda sohbet şablonsuz metin tamamlama tarif ediyor. |
| Puanlama | ARC, HellaSwag ve PIQA için `acc` / `acc_norm` seçimi bulunamadı. GSM8K için resmî tablonun eşleşme, sayı normalizasyonu ve cevap ayıklama kuralı bulunamadı. |
| Araç ve koşu | Dört temel model görevi için değerlendirme yazılımı/sürümü, görev dosyaları, örnek seçimi, tohumlar, nicemleme ve üretim ayarları bulunamadı. |
| GSM8K kaynağı | `tr-gsm8k-translated` resmî hesabın yayımladığı bir Türkçe GSM8K sürümü. 9B tablosundaki GSM8K-TR skorunu bu repo ve revizyona bağlayan açık beyan bulunamadı. |

ARC, HellaSwag ve PIQA sürümlerinde README bulunmuyor. GSM8K kartındaki model ve sıcaklık
bilgileri veri çevirisinin nasıl yapıldığını anlatıyor. Erişilebilen diğer iki model kartı
çeviri ve embedding için ayrı değerlendirmeler belgeliyor.
[BİLGEM veri kümeleri](https://huggingface.co/datasets?author=BILGEM-AI) · [9B kartı](https://huggingface.co/BILGEM-AI/Bilge-9B-base)
· [Çeviri kartı](https://huggingface.co/BILGEM-AI/Bilge-gemma3-27b-translate) · [Embedding kartı](https://huggingface.co/BILGEM-AI/Bilge-embedding-1B)

**HellaSwag için yeniden üretim sınırı.** Bu 1.554 kaydın her birine eşit ağırlık ve tek doğru/yanlış
verildiğinde puan `100 × doğru / 1554` olur. Bilge’nin 58,40 puanına en yakın mümkün değer
58,43, GLM’nin 54,27 puanına en yakın değer 54,25’tir. Her iki uyuşmazlığın nedeni bulunamadı.

## 11 Aralık ön denemesinin lm-eval ayarları

Görevler açık bir yerel tercih olarak **0-shot** kullanır. MLX çalıştırıcı temel modelleri sohbet
şablonsuz çalıştırır. Batch boyutu 4, sıcaklık 0, dört tohum da 42’dir. İlk üç görev her seçenek
metninin koşullu log-olasılığını hesaplar. `acc` en yüksek toplamı, `acc_norm` seçenek metninin
karakter sayısına bölünmüş en yüksek değeri seçer.

| Görev | Modele verilen metin | Metrik |
|---|---|---|
| `bilgem_arc_tr` | Türkçe soru, `Soru: …` ve sonraki satırda `Cevap:`. Devamlar Türkçe seçenek metinleri. | `acc`, `acc_norm` |
| `bilgem_hellaswag_tr` | Dosyadaki Türkçe `question` bağlamı, ardından aday sonlardan biri. | `acc`, `acc_norm` |
| `bilgem_piqa_tr` | `Soru: …` içinde `goal_tr`, sonraki satırda `Cevap:`. Devamlar iki Türkçe çözüm. | `acc`, `acc_norm` |
| `bilgem_gsm8k_tr` | Son satırda `####` ve sayısal sonucu isteyen yönerge, Türkçe soru ve `Cevap:`. Üretim sınırı 384 token. | `gold_answer` ile `exact_match`. `strict-match` son `####` işaretli sayıyı, `flexible-extract` son sayıyı alır. |

GSM8K testindeki tüm altın yanıtlar tam sayı, 14’ü virgüllü binlik gösterimindedir. Yerel
puanlayıcı `2.125`, `2,125` ve `2125` yazımlarını aynı tam sayı sayar. İşareti korur,
sıfır kesirli yanıtları kabul eder. Örneğin `1,50` ile `150` farklıdır. Özet Markdown tablosu
çoktan seçmelilerde `acc_norm`, GSM8K’de esnek eşleşmeyi gösterir. JSONL her iki ölçümü de içerir.
[Görev tanımları](../../eval_tasks/) · [MLX çalıştırıcı](../../scripts/run_lm_eval.py)

## Beş örnekle doğrulama

MacBook Pro M5, 24 GiB, macOS 27.3 üzerinde `gemma-3-1b-pt` (MLX 8-bit) ve
`--limit 5` ile çalıştırıcı çıkış kodu 0 verdi. İlk çevrimiçi kontrol 30,16 saniye,
son görev tanımlarıyla çevrimdışı tekrar **18,15 saniye** sürdü. İki koşuda da sayılar aynıydı.

| Görev | Doğru / 5 |
|---|---|
| ARC | `acc` 2/5, `acc_norm` 4/5 |
| HellaSwag | `acc` 3/5, `acc_norm` 2/5 |
| PIQA | `acc` 4/5, `acc_norm` 5/5 |
| GSM8K | `exact_match` katı 0/5, esnek 0/5 |

Çevrimdışı denemede her görev için `sample_len: 5` kaydedildi. Gemma’nın önceden indirilmiş
`001ed31ab4d9f868abd3345e30ce0b4702ed0194` sürümü okundu. Yeni veri önbelleği repo
dışında, geçici bir `HF_HOME` altındaydı. Her görevin tüm istemleri ve hedefleri ayrıca CPU’da
kaynak kayıtlarla karşılaştırıldı. GSM8K’nin iki ayıklama yönteminde 20 sentetik kontrol geçti.

## EA-MT için betik önerisi

Kurumun **EN→TR M-ETA** tablosunda Bilge çeviri modeli **604/1.375 = %43,93** aldı.
Aynı kartın WMT18 genel çeviri sütununda **COMET-DA 0,901840** yazıyor. EA-MT için BLEU veya
chrF kullanımı, BİLGEM’in puanlayıcı sürümü ve kıyaslamadaki tam istem/çözümleme ayarları bulunamadı.
Karttaki sohbet şablonu ve 256 tokenlık deterministik üretim örneği genel kullanım bölümünde yer alıyor.
[BİLGEM çeviri sonuçları](https://huggingface.co/BILGEM-AI/Bilge-gemma3-27b-translate#benchmark-results)
· [Kurumun çeviri tabloları](https://bilge.gov.tr/acik-modellerimiz/)

Önerilen `scripts/run_eamt.py` sabitlenmiş `tr_TR.jsonl` dosyasını HF’ten alır. Üretim
aşamasında modele yalnızca İngilizce `source` ve hedef dil yönergesi verilir. Puanlama aşaması
`id` ve `prediction` alanları taşıyan bir JSONL kabul eder. Tam 1.375 benzersiz kimliği
referanslarla eşleştirir ve eksik, yinelenen veya bilinmeyen kimlikleri bildirir.
Sapienza’nın M-ETA hesabında, tahminin `casefold()` metninde aynı kaydın
`targets[].mention` değerlerinden herhangi biri `casefold()` sonrası alt dize olarak geçerse
o kayda bir doğru yazılır. Özet `doğru / toplam`, yüzde, veri revizyonu ve model/istem ayarlarını
içerir. Bu işlem için çeviri veya puanlama koşusu yapılmadı.
[Sapienza M-ETA puanlayıcısı](https://github.com/SapienzaNLP/ea-mt-eval/blob/dd555588113a8a3cb494a1014339848322176d2d/notebooks/entity_eval.ipynb)

## 11 Aralık’taki süre tahmini

Aşağıdaki tahmin yedi veya sekiz model içeren ilk plana aittir.
12 Aralık’ta tamamlanan [üç modelli ölçümün süreleri](bilgem-20261212.md#koşu-denetimi)
ayrı kaydedilmiştir.

Bu M5 ve 24 GiB bellekte dört görevin tüm örnekleri için altı yapılandırılmış temel rakip ile
Bilge-9B-base yaklaşık **16,5–22,5 saat**, Bilge-1B-base de eklendiğinde sekiz model yaklaşık
**17–24 saat** sürer. Sekiz modelde görev başına 150 örnek seçilirse tahmin **1 sa 55 dk – 2 sa 40 dk**.
Süre dört temel model görevini kapsar. GLM resmî tablodadır, yerel model kataloğunda yer almıyor.

Hesap, 5 Aralık’taki altı rakibin ölçülen MLX hızlarını kullanır. Önceki koşularda GSM8K soru
başına ortalama 293–384 token üretti. Yeni sıfır örnekli istem ortalama yaklaşık 93 Gemma tokenıdır.
Seçenek puanlama süresini soru sayısıyla ölçekledik. İki seçenekli PIQA için dört seçenekli
sorunun süresinin yarısını ve tamamını iki senaryo olarak aldık. Bilge hızları için kendi
boyut sınıflarındaki en hızlı ve en yavaş rakipler kullanıldı. İndirme, dönüşüm ve EA-MT
süreleri bu hesaba dahil edilmedi.
[Ölçülen rakip süreleri](lm-eval-20261205.md)
