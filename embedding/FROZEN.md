# Dondurulan embedding seti

5 Aralık 2026. Corpus 178 doküman, sorgu dosyası 50 sorgu içerir.

- Corpus manifestinin SHA-256 değeri `4436208ec7dfd312422e84ae253a25bd11a220070c2ee7571d9f86b1dc856d77`
- `embedding/queries.jsonl` SHA-256 değeri `4cc2e36d5120efd92de864252b6ad8c13404b861c5f0b0a655edffbc41faa1e1`

`FROZEN.sha256` dosyasının ilk 178 satırı corpus manifestinin birebir kopyasıdır.
Son satır sorgu ve etiket dosyasının sağlama toplamıdır. Kontrolü proje kökünde çalıştır.

```bash
shasum -a 256 -c embedding/FROZEN.sha256
```

Sonuçlar görüldükten sonra değiştirilen sorgular `q03`, `q04`, `q24`, `q33`, `q37` ve `q45`.
Rapor bunları içeren 50 sorguluk tabloyu ve bunlar hariç 44 sorgunun erişim metriklerini gösterir.
Corpus, sorgular ve ilgili doküman etiketleri dondurulmuştur.
