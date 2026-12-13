# Dondurulan Türkçe embedding seti

5 Aralık 2026. 178 doküman, 50 sorgu ve 28 çoklu etiket. İlk 50 paragraf korundu. Yeni paragrafların 85'inde dil düzeltildi. Sorgu metinleri ve ilgili doküman etiketleri önceki ölçümle birebir eşleşti.

## Yineleme geçmişi

**Evet.** İlk sonuçlardan sonra iki tur değişiklik yapıldı. İlk 170 dokümanlık koşudan sonra q03, Van Gölü’nü belirlemeyen genel balık göçü belgesinin de makul görünebildiği belirsizliği gidermek için; q04 ise yapay ifadeyi düzeltmek için yeniden yazıldı. İkinci turda sağlık kapsamı eklenirken q24, q33, q37 ve q45 değiştirildi. Bu dördünü seçerken önceki sonuçlar biliniyordu. Bu nedenle önceki model çıktılarından bağımsız bir test seti olarak değerlendirilmemeli.

Bu turda dil düzenlemesi dışında ölçüme dayalı değişiklik yapılmadı. Anlam denetiminden önce başlayan ara ölçüm durduruldu. Rapor son metinlerle tamamlanan tek koşuyu kullanıyor.

| Sorgu | Durum |
|---|---|
| `q03` | Sonuçlar görülerek değiştirildi |
| `q04` | Sonuçlar görülerek değiştirildi |
| `q24` | Sonuçlar görülerek değiştirildi |
| `q33` | Sonuçlar görülerek değiştirildi |
| `q37` | Sonuçlar görülerek değiştirildi |
| `q45` | Sonuçlar görülerek değiştirildi |

## Son ölçüm

| Model | Recall@5 | MRR | Hit@1 | nDCG@10 |
|---|---:|---:|---:|---:|
| multilingual-e5-large | 0,9667 | 0,9267 | 0,8600 | 0,9260 |
| jina-embeddings-v3 | 0,9467 | 0,9100 | 0,8200 | 0,9122 |
| F2LLM-v2-4B | 0,9700 | 0,8923 | 0,8200 | 0,9020 |

## SHA-256 ve dondurma

- Corpus (sıralı `corpus.sha256` manifestinin SHA-256 değeri) `4436208ec7dfd312422e84ae253a25bd11a220070c2ee7571d9f86b1dc856d77`
- `embedding/queries.jsonl` (ham dosya) `4cc2e36d5120efd92de864252b6ad8c13404b861c5f0b0a655edffbc41faa1e1`

Corpus manifestinde proje köküne göre alfabetik sıralanmış yollar bulunur. Her UTF-8 satırında dosya SHA-256 değeri, iki boşluk ve yol vardır. Satırlar LF ile biter. Proje kökünden `shasum -a 256 -c results/runs/20261205-154510-emb-trz7sxqa/corpus.sha256` komutu tüm paragrafları kontrol eder.

Bilge yayımlanana kadar sonuçlara bakarak paragraf, sorgu veya doğru doküman etiketi güncellenmeyecek.

Kalıcı kayıt [embedding/FROZEN.sha256](../../../embedding/FROZEN.sha256) ve [embedding/FROZEN.md](../../../embedding/FROZEN.md) dosyalarındadır.
