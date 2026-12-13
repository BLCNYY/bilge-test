# Yayın incelemesi

14 Aralık 2026 · İlk inceleme 5 Aralık’ta yapıldı. BİLGEM veri kümeleri ve model atfı 11 Aralık’ta, soru bazında sayısal puanların kapsamı 12 Aralık’ta, kör çeviri değerlendirmesi 13 Aralık’ta eklendi. 14 Aralık’ta Bilge yanıtları ve kullanılan MLX ağırlıkları doğrulandı.

## Harici veri kümeleri

Görev YAML dosyaları veri kümelerine Hugging Face üzerinden bağlanır. Veri arşivleri depoya dahil edilmez.
Malhajar ARC-TR ve GSM8K-TR için lisans doğrulanamadı. Malhajar ölçümleri toplu olarak raporlanır.
BİLGEM’in dört dil testi için toplu sonuçlara ek olarak her kaydın iki kuralla hesaplanmış
ikili puanları tutulur. Harici sorular, seçenekler, yanıt anahtarları, çözümler ve çeviri
referansları kaynak veri kümelerinde kalır.

`bilgem-20261212*-scores.csv` dosyalarının satırları görev adı, sıfır tabanlı satır numarası,
aynı istemi kullanan kayıtlar için grup numarası ve üç modelin 0/1 puanlarından oluşur.
[Dışa aktarma ve doğrulama betiği](scripts/bilgem_scores.py) yalnızca bu sütunları yazar.
Bu dosyalarda model çıktısı, serbest metin, kişisel bilgi veya insan değerlendirmesi yoktur.
Kör değerlendirme anahtarı, puanlayıcı dosyaları ve birleştirilmiş özel kayıtlar sürüm kontrolü dışında kalır.

| Veri kümesi | Kartta belirtilen lisans | Kaynak |
|---|---|---|
| `malhajar/arc-tr-v0.2` | Doğrulanamadı. Kartta ve makinece okunabilen lisans alanında bir lisans yok. | [Veri kartı](https://huggingface.co/datasets/malhajar/arc-tr-v0.2) |
| `malhajar/hellaswag_tr-v0.2` | Apache 2.0. Kartın lisans bölümünde açıkça belirtiliyor. | [Veri kartı](https://huggingface.co/datasets/malhajar/hellaswag_tr-v0.2#licensing-information) |
| `malhajar/gsm8k_tr-v0.2` | Doğrulanamadı. Kartta ve makinece okunabilen lisans alanında bir lisans yok. | [Veri kartı](https://huggingface.co/datasets/malhajar/gsm8k_tr-v0.2) |
| `BILGEM-AI/ARC-Challenge-TR` | Lisans beyanı bulunamadı. | [İncelenen sürüm](https://huggingface.co/datasets/BILGEM-AI/ARC-Challenge-TR/tree/caec016d14e7f826a07803306a09f1ea58ceb43e) |
| `BILGEM-AI/Hellaswag-TR` | Lisans beyanı bulunamadı. | [İncelenen sürüm](https://huggingface.co/datasets/BILGEM-AI/Hellaswag-TR/tree/fded69e820b56bad5765d3dbc42cada5226a2a8a) |
| `BILGEM-AI/PIQA-TR` | Lisans beyanı bulunamadı. | [İncelenen sürüm](https://huggingface.co/datasets/BILGEM-AI/PIQA-TR/tree/25db9688ee48e572de2331aab42912351fb0eb40) |
| `BILGEM-AI/EA-MT-Benchmark-1375` | BİLGEM kartında lisans beyanı bulunamadı. Sapienza, kaynak kümesi için CC BY-SA 4.0 belirtiyor. | [BİLGEM kartı](https://huggingface.co/datasets/BILGEM-AI/EA-MT-Benchmark-1375/blob/25112e239af7173deb13e4e42e6c6750c016a402/README.md) · [Kaynak kart](https://huggingface.co/datasets/sapienzanlp/ea-mt-benchmark#license) |
| `BILGEM-AI/tr-gsm8k-translated` | Kart üstbilgisinde `license: mit` var. Kartın lisans metni bölümünde yalnızca `...` yer alıyor. | [Veri kartı](https://huggingface.co/datasets/BILGEM-AI/tr-gsm8k-translated/blob/5d316a31833d36bbece7f4c44088230883835838/README.md) |

Bilge-9B-base için `bilge-community-1.0` Bölüm I, Madde 2’deki atıf README’nin başındadır.
README ayrıca değerlendirmenin bağımsızlığını ve TÜBİTAK onayının bulunmadığını belirtir.
[Bilge lisansı](https://bilge.gov.tr/license)

## Kör çeviri puanlarının paylaşım kapsamı

[360 satırlık puan dosyası](results/reference/translation-20261213-scores.csv) yalnızca yön, kaynak cümle kimliği, model, P1–P4 kodu ve üç ölçüt puanını içerir. `NA` puanlayıcının ilgili ölçütü değerlendiremediğini gösterir. [Sayısal özet](results/reference/translation-20261213-summary.json) ile [sonuç tabloları](results/reference/translation-20261213.md) aynı dosyadan hesaplandı. [Dışa aktarma betiği](scripts/export_translation_scores.py) model anahtarındaki yanıt kodlarını, kişisel bilgileri, gösterim sırasını ve serbest metinleri dışarıda bırakır.

Makalenin başında yazar adı, yöntem bölümünde de yazarın P1 olduğu belirtilir. P1’in puanları bu nedenle yazarla ilişkilendirilebilir. Diğer katılımcılar yalnızca P2–P4 kodlarıyla gösterilir. Ham CSV’ler, HTML sayfaları, anahtar ve özel birleşik dosya yalnızca yerel koşu dizininde kalır.

**Git geçmişi.** Sayfa üreticisinin önceki sürümlerinde gerçek adlar vardı. Güncel dosyalarda P1–P4 kodlarına geçilmesi eski sürümleri değiştirmez. Mevcut geçmişi erişime açmak eski adları görünür kılar. Paylaşım için geçmişi içermeyen, denetlenmiş dosya kümesi kullanılabilir.

## 11 Aralık yanıtları ve ağırlıkları

[11 Aralık kaydı](results/reference/20261211-142509-release-9b1o9tiz/generation.jsonl), 30 Türkçe üretim istemine verilen Bilge-9B-base yanıtlarıyla iki yöndeki 30 Bilge çevirisini içerir. Yalnızca çeviriler kör değerlendirmeye girdi. [Okuma sayfası](results/reference/20261211-142509-release-9b1o9tiz/README.md) metinleri kayıttan gösterir. [Koşu süreleri](results/reference/20261211-142509-release-9b1o9tiz/generation_timing.json) iki modelin toplam sürelerini ayrı verir. Her iki veri dosyası özgün koşu dosyalarıyla bayt düzeyinde eşleşti. Kayıtlarda kişiye özel soru sırası, yanıt kodu veya özel model anahtarı yoktur. `prompt_id` depodaki istemin herkese açık kimliğidir.

Aşağıdaki Hugging Face sürümlerindeki beş ağırlık dosyasının SHA-256 değerleri, deneyde kullanılan yerel `.safetensors` dosyalarıyla eşleşti. Ağırlıklar yayın paketine eklenmedi.

| Model | MLX | Doğrulanan sürüm | Dosya sayısı |
|---|---|---|---:|
| [Bilge-9B-base](https://huggingface.co/BLCNYY/BLCNYY-Bilge-9B-base-MLX-8bit) | 8 bit | [`f98c5254818b`](https://huggingface.co/BLCNYY/BLCNYY-Bilge-9B-base-MLX-8bit/tree/f98c5254818b3fa9cb2cf7a10b5faca48f3deed9) | 2 |
| [Bilge-gemma3-27B-translate](https://huggingface.co/BLCNYY/BLCNYY-Bilge-gemma3-27B-translate-MLX-4bit) | 4 bit | [`ba4169cfcea6`](https://huggingface.co/BLCNYY/BLCNYY-Bilge-gemma3-27B-translate-MLX-4bit/tree/ba4169cfcea66d26573645ccc4ea7cc5c8df3e0a) | 3 |

## Değerlendirme yanıtlarının paylaşımı

Bu inceleme `generation.jsonl` içindeki bağımsız değerlendirme yanıtlarıyla sınırlıdır.
Üçüncü taraf metni içeren bir yanıtın yeniden paylaşım hakkı ayrıca doğrulanmalıdır.

- **Gemma 2, Gemma 3 ve TranslateGemma.** Google, §3.3’te oluşturulan çıktılarda hak iddia etmediğini açıkça
  belirtir. Şartlar değerlendirme yanıtının paylaşımına engel koymaz. Kullanım politikası ve üçüncü taraf hakları
  geçerlidir. [Gemma Kullanım Şartları](https://gemma.ai/resources/terms/#33-generated-output)
- **Llama 3.2 3B.** §1(b)(i) model materyallerinin dağıtımını ve çıktılar kullanılarak geliştirilen modelleri
  düzenler. Bağımsız benchmark yanıtı paylaşımını yasaklayan bir hüküm bulunmadı. Bu paylaşıma özel açık bir
  lisans izni doğrulanamadı. [Llama 3.2 lisansı](https://huggingface.co/meta-llama/Llama-3.2-3B/blob/main/LICENSE.txt)
  [Kabul edilebilir kullanım politikası](https://www.llama.com/llama3_2/use-policy)
- **Qwen.** Kullanılan dört Qwen modelinde Apache 2.0 doğrulandı. Lisans model ve türevlerinin dağıtımını düzenler.
  Bağımsız değerlendirme yanıtı paylaşımını kısıtlayan veya çıktılara ayrıca lisans veren bir hüküm yok.
  [Qwen3.5-2B-Base](https://huggingface.co/Qwen/Qwen3.5-2B-Base)
  [Qwen3.5-9B-Base](https://huggingface.co/Qwen/Qwen3.5-9B-Base)
  [Qwen3-8B-Base](https://huggingface.co/Qwen/Qwen3-8B-Base)
  [Qwen3.5-27B lisansı](https://huggingface.co/Qwen/Qwen3.5-27B/blob/main/LICENSE)
  [Apache 2.0 metni](https://www.apache.org/licenses/LICENSE-2.0)

## Corpus metin karşılaştırması

178 paragraf README’de listelenen 11 kaynağın çıkarılan metniyle karşılaştırıldı. HTML metni ve PDF metin
katmanı kullanıldı. CDC ve NIH ODS sayfaları için doğrudan istek 403 verdi ve karşılaştırmada resmi sayfaların
indekslenmiş metni kullanıldı. Unicode, harf büyüklüğü ve noktalama normalleştirildikten sonra aynı sırada en az
sekiz ardışık kelime arandı. NIDDK insülin direnci rehberi dahil **eşleşme bulunmadı**.

Şüpheli paragraf listesi boş. Listelenmeyen kaynaklar, görsellerdeki metin ve çeviri benzerliği
doğrulanamadı. Dondurulan corpus, sorgular ve etiketlerin SHA-256 kontrolü geçti.

## 5 Aralık referans koşuları

Yerel koşular `results/runs/` altında durur. 5 Aralık’ta onaylanan 10 dosya aynı koşu adlarıyla
[`results/reference/`](results/reference/) altına kopyalandı. Ham loglar, kişisel dosya yolları
ve üretilen HTML/CSV kopyaları bu seçkinin dışında tutuldu.

| Koşu | Kopyalanan dosyalar |
|---|---|
| `20261205-163452-release-d4ijujvm` | `generation.jsonl`, `generation_timing.json`, `embedding.json`, `embedding_rankings.jsonl`, `release_timing.json` |
| `20261205-173750-it27b-1024` | `generation.jsonl`, `generation_timing.json` |
| `20261205-154510-emb-trz7sxqa` | `embedding-analysis.md`, `embedding.json`, `embedding_rankings.jsonl` |

Kopyalar özgün dosyaların SHA-256 değerleriyle eşleşti. Dosya yolu, yerel kullanıcı adı,
e-posta ve anahtar kalıbı taramasında eşleşme bulunmadı.
