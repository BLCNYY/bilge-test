# An independent evaluation of three Bilge models on Turkish language tasks

**[Read the paper in English](yazi/makale_en.md)** · [Türkçe makale](yazi/makale_tr.md) · [Bilge responses](results/reference/20261211-142509-release-9b1o9tiz/README.md)

**[Built with Bilge — https://bilge.gov.tr/license](https://bilge.gov.tr/license)**

## English summary

We evaluated three Bilge models on an Apple M5 MacBook Pro with 24 GB of unified memory. This study is independent of TÜBİTAK.

**Language benchmarks.** We scored 5,883 items per base model across four Turkish BİLGEM benchmarks. With equal weight per task, Qwen3-8B-Base averaged 60.75%, Bilge-9B-base 59.19% and gemma-2-9b 59.05%. [TÜBİTAK’s table](https://bilge.gov.tr/acik-modellerimiz/) orders these three models differently, with Bilge first, followed by Gemma and Qwen. Qwen’s GSM8K-TR score was 66.34% in that table and 74.68% in our run. This difference contributed to the change in order. We do not know the full evaluation settings behind the published table, so we cannot explain why the scores differ.

**Document retrieval.** Bilge-embedding-1B ranked a relevant document first for 48 of 50 queries. Before Bilge’s release, we revised six queries after seeing preliminary results from other models. Excluding those queries gave 42 hits in 44 searches.

**Translation.** Four non-expert raters scored 90 translations without seeing model names. For Turkish to English, Bilge trailed Gemma 3 on task adherence (4.40 vs. 4.72 out of 5). The paired 95% interval for that difference stayed below zero when we excluded the author. Agreement was low. With 15 sentences per direction, the [overall scores](yazi/makale_en.md#36-blind-translation-ratings) do not establish a reliable ranking.

[Per-item benchmark scores](results/reference/bilgem-20261212-scores.csv) · [Translation ratings](results/reference/translation-20261213-scores.csv) · [Bilge 9B MLX weights, 8-bit](https://huggingface.co/BLCNYY/BLCNYY-Bilge-9B-base-MLX-8bit) · [Bilge 27B translation MLX weights, 4-bit](https://huggingface.co/BLCNYY/BLCNYY-Bilge-gemma3-27B-translate-MLX-4bit)

## Bilge modellerinin Türkçe görevlerde bağımsız değerlendirmesi

TÜBİTAK BİLGEM’in [yayımladığı üç modeli](https://huggingface.co/BILGEM-AI) açık ağırlıklı alternatifleriyle tek bir MacBook Pro’da karşılaştırdık. Dil testlerinde doğruluğu, belge erişiminde sıralamayı, üretim ve çeviride hız ile bellek kullanımını ölçtük. Dört kişi, iki yöndeki çevirileri model adlarını görmeden puanladı. Bu değerlendirme TÜBİTAK’tan bağımsızdır ve kurum tarafından onaylanmamıştır.

[Deney kaydı](results/reference/bilgem-20261212.md) · [Dil testi puanları](results/reference/bilgem-20261212-scores.csv) · [Kör çeviri sonuçları](results/reference/translation-20261213.md)

| Görev | Bilge | Karşılaştırma modelleri |
|---|---|---|
| Temel dil modeli | [Bilge-9B-base](https://huggingface.co/BILGEM-AI/Bilge-9B-base) | gemma-2-9b, Qwen3-8B-Base |
| İngilizce ve Türkçe arasında çeviri | [Bilge-gemma3-27b-translate](https://huggingface.co/BILGEM-AI/Bilge-gemma3-27b-translate) | TranslateGemma 27B, Gemma 3 27B IT |
| Türkçe belge erişimi | [Bilge-embedding-1B](https://huggingface.co/BILGEM-AI/Bilge-embedding-1B) | multilingual-e5-large, jina-embeddings-v3, F2LLM-v2-4B |

13 Aralık 2026 itibarıyla BİLGEM’in Hugging Face hesabında Bilge-1B-base ve Bilge-gemma3-27B-it ağırlıkları bulunamadı. Yapılandırmada bu iki model için ayrılan girdiler etkin değildir. Qwen3.5-9B-Base, önceki Malhajar karşılaştırmasında ve hız ölçümlerinde yer aldı.

## BİLGEM’in Türkçe testleri

Üç temel modelin her biri dört bölümdeki 5.883 kaydın tamamını gördü. Toplam 17.649 model ve soru eşleşmesini her iki kuralla puanladık. Aşağıdaki değerler doğruluk yüzdeleridir. Parantezler kayıt sayılarını gösterir. Ortalama, dört görevin aritmetik ortalamasıdır.

| Model | ARC (1.172) | HellaSwag (1.554) | PIQA (1.838) | GSM8K (1.319) | Ortalama |
|---|---:|---:|---:|---:|---:|
| Bilge-9B-base | 45,39 | 66,73 | 72,69 | 51,93 | 59,19 |
| gemma-2-9b | 44,03 | 66,60 | 69,31 | 56,25 | 59,05 |
| Qwen3-8B-Base | 44,45 | 59,65 | 64,20 | 74,68 | 60,75 |

Bilge, iki puanlama yönteminde de HellaSwag ve PIQA’da Qwen’den, PIQA’da Gemma’dan daha yüksek doğruluk elde etti. GSM8K’de iki model de Bilge’den daha fazla soruyu doğru yanıtladı. Bu farkların her birinde iki yöntemin %95 aralıkları da sıfırı dışladı. ARC’de Bilge ile iki rakibi arasındaki farklar her iki yöntemle de pozitifti. Birincil yöntemde iki aralık da sıfırı içerdi. HellaSwag’da Bilge ile Gemma arasındaki küçük fark yönteme göre yön değiştirdi.

GSM8K’de birincil ölçütle Qwen 985, Bilge 685 soruyu doğru yanıtladı. Dört görev ortalamasında Bilge’nin puanından Qwen’in puanını çıkardığımızda fark birincil yöntemde −1,56, alternatif yöntemde −1,63 yüzde puandı. Her iki aralık da sıfırın altında kaldı. Bilge ile Gemma arasındaki ortalama farklar +0,14 ve +0,24 puandı. İki aralık da sıfırı içerdi. [Tüm model çiftleri ve %95 aralıkları](results/reference/bilgem-20261212.md#eşleştirilmiş-farklar)

TÜBİTAK’ın [karşılaştırma tablosunda](https://bilge.gov.tr/acik-modellerimiz/) dört görev ortalamasına göre sıralama Bilge, Gemma, Qwen iken bizim ölçümümüzde Qwen, Bilge, Gemma oldu. Bu değişime katkıda bulunan başlıca farklardan biri Qwen’in GSM8K-TR puanında görüldü. Yayımlanan tabloda %66,34 olan puanı kendi koşumuzda %74,68 olarak ölçtük. Üç modeli BİLGEM’in yayımladığı aynı veri kümelerinde kendi protokolümüzle değerlendirdik. Kurumun tam istemleri, örnek seçimi, puanlama kuralları ve ağırlık hassasiyeti bilinmediği için iki ölçümü doğrudan karşılaştıramıyor ve farkın nedenini belirleyemiyoruz.

- ARC, HellaSwag ve PIQA’da çözümlü örnek sunmadık. Birincil puanlama, seçeneğin toplam koşullu log olasılığını karakter sayısına böler (`acc_norm`). Alternatif yöntem toplamı doğrudan kullanır (`acc`).
- GSM8K-TR’de eğitim bölümünün ilk beş Türkçe örneğini verdik. Üretimi en fazla 384 yeni tokenla sınırladık. Birincil puanlama son sayıyı, alternatif puanlama son `####` işaretli sayıyı `gold_answer` ile karşılaştırır. Sayı bulunamazsa yanıt yanlış sayılır.
- Her iki yöntemde de aynı kayıtlar ve model çıktıları puanlandı. İstem bazında eşleştirilmiş 20.000 bootstrap tekrarıyla %95 aralıklar hesaplandı. Aynı isteme sahip satırlar birlikte örneklendi. Bu aralıklar soru bileşimine duyarlılığı gösterir. Çoklu karşılaştırma düzeltmesi uygulanmadı.
- [Veri sürümleri ve ilk teknik inceleme](results/reference/bilgem-lm-eval-20261211.md) 11 Aralık’taki ön denemeyi belgeler. Ana ölçümde [GSM8K görevinin 2.0 sürümünü](eval_tasks/bilgem_gsm8k_tr.yaml) kullandık.

[İlk 960 soruluk karşılaştırma](results/reference/bilgem-20261212-960.md) ve [ilk puan dosyası](results/reference/bilgem-20261212-960-scores.csv) ayrı tutuldu. İlk örneklem dosya sırasına göre seçildi. Bu kayıtların tüm puanları tam koşudakilerle eşleşti. İlk ölçümde Bilge, Gemma ve Qwen’in dört görev ortalamaları sırasıyla %63,74, %61,30 ve %60,12 idi. Tam kümede en yüksek ortalama Qwen’e geçti. PIQA’da Bilge ile Gemma arasındaki fark ilk 256 soruda puanlama yöntemiyle yön değiştiriyordu. 1.838 sorunun tamamı değerlendirildiğinde farklar +3,37 ve +2,18 yüzde puan oldu.

## Diğer ölçümler

### Belge erişimi

178 Türkçe belge ve 50 sorgu kullandık. Sorguların 28’inde birden fazla ilgili belge var. İlk 50 belgeye konu, kurum veya sözcük bakımından benzer 128 belge ekledik. `label_note` alanı ilgililik kararını açıklar. Modele sorgu sırasında yalnızca sorgu metnini verdik. [Belge koleksiyonunu](embedding/corpus/) ve [sorgu etiketlerini](embedding/queries.jsonl) 5 Aralık’ta [SHA-256 ile kaydettik](embedding/FROZEN.md).

**Sorgu seçimi.** Rakip modellerin ilk sonuçlarını gördükten sonra `q03`, `q04`, `q24`, `q33`, `q37` ve `q45` sorgularını değiştirdik. O sırada Bilge henüz yayımlanmamıştı. Bu seçimin etkisini incelemek için aynı sıralamaları altı sorguyu dışarıda bırakarak da değerlendirdik.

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

Bilge ilk sıraya 50 sorgunun 48’inde, alt kümedeki 44 sorgunun 42’sinde ilgili belge getirdi. İlk beşteki ilgili belge kapsamı, 50 sorguda Bilge ve F2LLM için aynıydı. Altı sorgu çıkarıldığında en yüksek Recall@5 değeri multilingual-e5-large modelinde ölçüldü. [Ön inceleme ve sorgu geçmişi](results/reference/20261205-154510-emb-trz7sxqa/embedding-analysis.md)

### Yerel hız ve bellek

Temel modellere 30 Türkçe istem verdik. Üç çeviri modeli için İngilizceden Türkçeye 15, Türkçeden İngilizceye 15 cümle kullandık. Süre ve hız sütunları 30 girdinin aritmetik ortalamalarıdır. Bellek sütunu MLX’in kaydettiği tepe değeri gösterir. Çıktı uzunluğu ve tokenlaştırma modelden modele değiştiği için token hızı tek başına aynı miktarda metni işleme süresini göstermez.

| Görev | Model | İlk token (sn) | Token/sn | Tepe (GB) | Sınıra ulaşan |
|---|---|---:|---:|---:|---:|
| Üretim | Bilge-9B-base | 0,416 | 14,17 | 9,86 | 3/30 |
| Üretim | gemma-2-9b | 0,813 | 10,78 | 10,43 | 2/30 |
| Üretim | Qwen3-8B-Base | 0,640 | 13,19 | 9,06 | 1/30 |
| Üretim | Qwen3.5-9B-Base | 0,602 | 13,07 | 10,12 | 0/30 |
| Çeviri | Bilge-gemma3-27b-translate | 0,521 | 8,08 | 15,40 | 0/30 |
| Çeviri | translategemma-27b-it | 0,794 | 7,12 | 15,48 | 0/30 |
| Çeviri | gemma-3-27b-it | 0,750 | 7,08 | 16,21 | 0/30 |

Çevirilerin 90’ı da 400 token sınırından önce tamamlandı. Aşağıdaki değerlendirmede bu 90 yanıt kullanıldı.

[11 Aralık yanıtları](results/reference/20261211-142509-release-9b1o9tiz/README.md) kör puanlamada kullanılan 30 Bilge çevirisini ve ayrı hız ölçümündeki 30 Bilge-9B-base yanıtını içerir. Temel model yanıtlarına kör puan verilmedi. Çevirileri [Bilge kayıtlarında](results/reference/20261211-142509-release-9b1o9tiz/generation.jsonl) ve [5 Aralık rakip kayıtlarında](results/reference/20261205-163452-release-d4ijujvm/generation.jsonl) `model` ve `prompt_id` alanlarıyla bulabilirsiniz.

### Kör çeviri puanları

Çeviri alanında uzman olmayan dört kişi (P1–P4), üç modelin yanıtlarını 1–5 arasında puanladı. EN→TR İngilizceden Türkçeye, TR→EN Türkçeden İngilizceye çeviriyi gösterir. Her yönde 15 kaynak cümle vardı. Model adları ve referans çeviriler gizliydi. 360 kayıtta 1.074 sayısal puan ve 6 “Değerlendiremiyorum” (`NA`) seçimi vardı. Her ölçütte geçerli puanları ortaladık. Genel puanda üç ölçüte eşit ağırlık verdik.

| Yön | Model | Doğruluk | Akıcılık | Soruya uyum | Genel |
|---|---|---:|---:|---:|---:|
| EN→TR | Bilge | 4,53 | 4,47 | 4,48 | 4,49 |
| EN→TR | Gemma 3 | 4,60 | 4,28 | 4,55 | 4,48 |
| EN→TR | TranslateGemma | 4,48 | 4,38 | 4,48 | 4,45 |
| TR→EN | Bilge | 4,30 | 4,56 | 4,40 | 4,42 |
| TR→EN | Gemma 3 | 4,60 | 4,44 | 4,72 | 4,59 |
| TR→EN | TranslateGemma | 4,31 | 4,22 | 4,29 | 4,27 |
| İki yön | Bilge | 4,42 | 4,51 | 4,44 | 4,46 |
| İki yön | Gemma 3 | 4,60 | 4,36 | 4,63 | 4,53 |
| İki yön | TranslateGemma | 4,39 | 4,31 | 4,39 | 4,36 |

İngilizceden Türkçeye en yüksek ve en düşük genel ortalama arasındaki fark 0,044 puandı. Türkçeden İngilizceye çevirilerde Bilge, Gemma 3’ün doğrulukta 0,300, soruya uyumda 0,317 puan gerisinde kaldı. Bu iki farktan yalnızca soruya uyum farkının %95 aralığı sıfırın altında kaldı (−0,567 … −0,050). Bilge’nin akıcılık ortalaması iki yönde de her iki rakibininkinden yüksekti. Bu farkların aralıkları sıfırı içerdi.

Üç modelin iki yöndeki 90 yanıtı üzerinden hesaplanan sıralı Krippendorff α doğrulukta 0,032, akıcılıkta 0,130, soruya uyumda 0,024’tü. Makale yazarının (P1) puanları çıkarılınca genel ortalamaların sırası değişmedi. Türkçeden İngilizceye çevirilerde soruya uyum farkı −0,333 puan oldu (−0,644 … −0,044). Bilge ile her iki rakibi arasındaki genel puan farklarının aralıkları, P1 dâhil edildiğinde de çıkarıldığında da her iki yönde sıfırı içerdi. Az sayıda cümle ve düşük uyum nedeniyle bu sonuçlar güvenilir bir model sıralaması kurmaya yetmiyor.

[Ölçütler, eşleştirilmiş farklar ve %95 aralıklar](results/reference/translation-20261213.md) · [P1–P4 puanları](results/reference/translation-20261213-scores.csv) · [Sayısal özet](results/reference/translation-20261213-summary.json)

### Önceki Türkçe testler

Malhajar’ın v0.2 sürümlerinde görev başına ilk 150 kaydı kullandık. GSM8K’de hedef kayıt dışındaki test kayıtlarından beş örnek seçildi. Bu ölçümler farklı veri sürümleri ve ayıklama kuralları kullanır. Sonuçları BİLGEM testlerinden ayrı raporluyoruz.

[5 ve 11 Aralık toplu ölçümleri](results/reference/bilge-20261205-11-metrics.json) · [5 Aralık rakip ölçümleri](results/reference/lm-eval-20261205.md)

## Puanları modelleri yüklemeden denetleme

### Dil testleri

[CSV](results/reference/bilgem-20261212-scores.csv) her görev ve kayıt için bir satır içerir. `index` dosyadaki sıfır tabanlı kayıt numarasıdır. `prompt_group` aynı görevdeki özdeş istemlerin ilk kayıt numarasıdır. Model adını izleyen `primary` ve `alternative` alanlarında 1 doğru, 0 yanlış demektir. Harici veri kümelerinin soru, seçenek, çözüm ve yanıt metinleri CSV’de yer almaz.

Aşağıdaki komutları depo kökünde çalıştırın. Denetim yalnızca NumPy, PyYAML ve depodaki Python kodunu kullanır.

```bash
uv run --no-project --python 3.12.16 --with numpy==2.5.5 --with PyYAML==6.0.4 python scripts/bilgem_scores.py
uv run --no-project --python 3.12.16 --with numpy==2.5.5 --with PyYAML==6.0.4 python scripts/bilgem_scores.py --prefix results/reference/bilgem-20261212-960
```

[Doğrulama betiği](scripts/bilgem_scores.py) satır sırasını, kapsamı ve puanların 0 veya 1 olduğunu denetler. Her iki yöntemin doğru yanıt sayılarını, birincil yöntemin ortalamalarını ve eşleştirilmiş aralıklarını [kayıtlı özetle](results/reference/bilgem-20261212-summary.json) karşılaştırır. Her iki yöntemin farklarını ve aralıklarını almak için `--json` ekleyin. NumPy ve PyYAML kurulu bir ortamda `python -m unittest discover -s tests` komutu her iki dil testi kaydını ve kör çeviri puanlarını sınar. Soru metinleri ve model çıktıları olmadan yeniden hesaplanabilen değerler, kaydedilmiş puanlara dayanır. Bir yanıtın doğru puanlanıp puanlanmadığını bağımsız sınamak için çıkarımın yeniden yapılması gerekir.

### Çeviri

[Çeviri denetimi](scripts/translation_scores.py) yalnızca NumPy ve [P1–P4 puan dosyasını](results/reference/translation-20261213-scores.csv) kullanarak hesapları tekrarlar ve [kayıtlı özetle](results/reference/translation-20261213-summary.json) karşılaştırır. Tüm sonuçları görmek için komuta `--json` ekleyin.

```bash
uv run --no-project --python 3.12.16 --with numpy==2.5.5 python scripts/translation_scores.py
```

Her yönde 15 kaynak cümleyi yerine koyarak 20.000 kez örnekledik (tohum 20261213). Aynı cümlenin üç çevirisini ve tüm puanlarını birlikte tuttuk. %95 bootstrap aralıkları puanlayıcılar sabitken cümle seçimine duyarlılığı gösterir. Çoklu karşılaştırma düzeltmesi uygulanmadı.

## Aynı deneyleri çalıştırma

### Ortam ve ağırlıklar

MacBook Pro, Apple M5, 24 GB birleşik bellek, macOS 27.3, Python 3.12.16 ve uv 0.12.19. MLX 0.32.5, mlx-lm 0.32.2, lm-eval 0.4.13, datasets 5.2.0, Sentence Transformers 6.3.0 ve PyTorch 2.15.0 kullanıldı. Temel dil modelleri 8 bit, çeviri modelleri 4 bit MLX ağırlıklarıyla çalıştı. Kodlayıcılar MPS üzerinde FP16 kullandı.

```bash
uv sync --locked --python 3.12.16 --extra eval
uv run --no-sync hf auth login
uv run --no-sync scripts/download_models.py --models Bilge-9B-base gemma-2-9b Qwen3-8B-Base --dry-run
```

Kullandığımız [Bilge-9B-base (MLX, 8 bit)](https://huggingface.co/BLCNYY/BLCNYY-Bilge-9B-base-MLX-8bit) ve [Bilge-gemma3-27B-translate (MLX, 4 bit)](https://huggingface.co/BLCNYY/BLCNYY-Bilge-gemma3-27B-translate-MLX-4bit) ağırlıkları Hugging Face’te bulunuyor. İki modelin toplam beş `.safetensors` dosyasının SHA-256 değerleri yerel dosyalarla eşleşti. [Doğrulanan sürümler](PUBLICATION_REVIEW.md#11-aralık-yanıtları-ve-ağırlıkları)

Hugging Face erişim koşullarını ilgili model sayfalarından kontrol edin. İndirme listesindeki kaynakları ve disk gereksinimini inceledikten sonra son komutu `--dry-run` olmadan çalıştırabilirsiniz. [Model kataloğu](config/models.yaml) yerel dönüşüm ile hazır MLX ağırlıklarını ayırt eder. [Deney kaydı](results/reference/bilgem-20261212.md) kullanılan ağırlıkların SHA-256 değerlerini içerir.

### Dört dil testi

Üç modelin görevleri ve tohumları sabittir. Toplu üretim boyutu 4, sıcaklık 0 ve tohum 42’dir. GSM8K’de `--early-stop` görevde tanımlı durdurma dizilerini üretim sırasında da denetler. Tam deneyde kullanılan ayarları korumak için bu seçeneği her modelde etkinleştirin.

```bash
set -e
run="results/runs/$(date +%Y%m%d-%H%M%S)-bilgem"
for m in Bilge-9B-base gemma-2-9b Qwen3-8B-Base; do
  caffeinate -i uv run --no-sync --extra eval scripts/run_bilgem.py \
    --model "$m" --run-dir "$run" --early-stop
done
cp results/reference/bilgem-20261212-selection.json "$run/bilgem-selection.json"
uv run --no-sync --extra eval scripts/summarize_bilgem.py \
  --run-dir "$run" --selection "$run/bilgem-selection.json" --output "$run/bilgem-summary.json"
uv run --no-sync scripts/bilgem_scores.py --run-dir "$run" --prefix "$run/bilgem"
```

İlk çalıştırma, [görev dosyalarında](eval_tasks/) sabitlenmiş veri sürümlerini Hugging Face’ten alır. Bütün modeller ve veri dosyaları yerelde hazırsa `HF_HUB_OFFLINE=1` ve `HF_DATASETS_OFFLINE=1` ile çevrimdışı çalıştırılabilir. Modelleri sırayla çalıştırın. Koşu kesilirse `run` değişkenini mevcut çıktı dizinine ayarlayın ve döngüden başlayarak aynı komutları çalıştırın. Çoktan seçmeli testlerde en fazla 128, GSM8K’de 32 kayıttan oluşan parçalar kaydedilir. Çalıştırıcı tamamlanmış parçaları doğrulayıp atlar. Ayarlar uyuşmazsa eski kayıtları korumak için yeni bir çıktı dizini kullanın. Mac pildeyken şarj %35’e veya altına düşerse yeni parça başlamaz.

### Üretim, çeviri ve belge erişimi

İlgili modelleri `uv run --no-sync scripts/download_models.py --groups base_9b translate_27b embedding --dry-run` ile inceleyin. Bu üç grubu çalıştırmadan önce gerekli ağırlıkları indirin. Aşağıdaki komutlar dil testlerinden ayrı bir çıktı dizini oluşturur. Belge erişimi için `embedding_rankings.jsonl` dosyası ilk 10 sonucu ve ilgili her belgenin sırasını içerir. [İstemler](prompts/), [belge koleksiyonu](embedding/) ve [sorgu etiketleri](embedding/queries.jsonl) depodadır.

```bash
shasum -a 256 -c embedding/FROZEN.sha256
run="results/runs/$(date +%Y%m%d-%H%M%S)-local"
uv run --no-sync scripts/run_generation.py --groups base_9b translate_27b --run-dir "$run"
uv run --no-sync scripts/run_embedding.py --device mps --batch-size 8 --run-dir "$run"
```

### Yeni bir kör çeviri değerlendirmesi

Yazıdaki çevirilerle yeni bir kör değerlendirme başlatmak için önce `run=results/reference/20261211-142509-release-9b1o9tiz` atamasını yapın. Bu durumda modelleri indirmeniz gerekmez. Kendi ürettiğiniz çevirileri kullanacaksanız bir önceki adımdaki `run` değerini koruyun.

Aşağıdaki komut seçtiğiniz Bilge çevirilerini 5 Aralık rakip sonuçlarıyla eşleştirir. Her çalıştırmada dört çevrimdışı puanlama sayfası (P1–P4) ve yeni bir özel anahtar oluşturulur. Her kişiye ayrı sayfa verin. Bu analizdeki yazar hariç hesabını tekrarlamak için P1 sayfası yazara ayrılır.

```bash
uv run --no-sync scripts/build_blind_review.py --groups translate_27b \
  --run-dir "$run" --baseline-run results/reference/20261205-163452-release-d4ijujvm
```

`review` değişkenine betiğin yazdırdığı klasörü atayın. O paketin dört CSV’sini `private/puanlar/` içine koyun. [Birleştirme betiğinin](scripts/join_blind_scores.py) çıktısı özeldir. [Dışa aktarma betiği](scripts/export_translation_scores.py) kişiye göre değişen sıraları her sayfadan kontrol eder, yanıtları kaynak koşularla eşleştirir ve izin verilen yedi sütunu yazar. Yeni bir koşunun sonuçlarını mevcut kayıtların üzerine yazmadan hesaplamak için aşağıdaki komutları aynı oturumda çalıştırın.

```bash
set -e
: "${review:?Puanlama klasörünü belirtin}"
out=$(mktemp -d "$review/private/analysis-XXXXXXXX")
uv run --no-sync scripts/join_blind_scores.py \
  "$review"/private/puanlar/puanlar-p{1,2,3,4}.csv "$review/private/bilge-model-anahtari.csv" \
  --summary "$out/ozet.md" > "$out/birlesik.csv"
uv run --no-sync scripts/export_translation_scores.py \
  "$out/birlesik.csv" "$review"/puanlama-p{1,2,3,4}.html > "$out/translation-scores.csv"
uv run --no-sync scripts/translation_scores.py --prefix "$out/translation" --write-summary
```

Kişisel CSV’ler, puanlama sayfaları, birleştirilmiş özel dosya ve anahtar sürüm kontrolü dışında kalır.

## Veri kaynakları ve lisanslar

Olgusal kontrol için kullanılan başlıca kaynaklar [AFAD 1999 ve Düzce raporu](https://deprem.afad.gov.tr/assets/pdf/G%C3%B6lyaka%20%28-D%C3%9CZCE-%29%20Mw%205.9%20Depremi%20%20Raporu_170123.pdf),
[AFAD 2023 arazi raporu](https://deprem.afad.gov.tr/assets/pdf/Arazi_Onrapor_28022023_surum1_revize.pdf),
[TCMB açıklamaları](https://www.tcmb.gov.tr/wps/wcm/connect/tr/tcmb%2Btr/main%2Bmenu/banka%2Bhakkinda/sikca%2Bsorulan%2Bsorular),
[KVKK başvuru rehberi](https://www.kvkk.gov.tr/Icerik/2062/Basvuru-Hakki),
[Ticaret Bakanlığı tüketici rehberi](https://tuketici.ticaret.gov.tr/yayinlar/tuketici-bilgi-rehberi/mesafeli-sozlesmeler-hakkinda-bilgilendirme),
[TÜRKPATENT Sinop mantısı sicili](https://ci.turkpatent.gov.tr/files/legacy/GeographicalSigns/16a6ba4c-73d5-4179-a21f-d469403169e5.pdf)
ve [Diyarbakır burma kadayıfı sicilidir](https://ci.turkpatent.gov.tr/files/legacy/GeographicalSigns/9bc781b3-4220-41ef-af67-8378f6ccb58e.pdf).
Sağlık paragrafları için [NIDDK insülin direnci rehberi](https://www.niddk.nih.gov/health-information/diabetes/overview/what-is-diabetes/prediabetes-Insulin-resistance),
[CDC uyku rehberi](https://www.cdc.gov/sleep/about/), [NIH D vitamini bilgi notu](https://ods.od.nih.gov/factsheets/VitaminD-HealthProfessional/)
ve [DSÖ'nün topluluk bağışıklığı açıklaması](https://www.who.int/news-room/questions-and-answers/item/herd-immunity-lockdowns-and-COVID-19) kullanıldı.

Kod [MIT](LICENSE), özgün istemler ve belge erişim verileri [CC BY 4.0](DATA_LICENSE) kapsamındadır. Üçüncü taraf veri kümeleri, model ağırlıkları ve model çıktıları kendi koşullarına tabidir. [Yayın incelemesi](PUBLICATION_REVIEW.md) veri kaynaklarını ve paylaşım kapsamını açıklar. Harici test dosyaları kaynak depolarında kalır. `results/reference/` denetlenebilir sonuçları, `results/runs/` yerel çalışma kayıtlarını içerir.
