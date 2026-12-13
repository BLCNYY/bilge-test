#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────────────
# Apple Silicon'da GPU'nun kullanabileceği "wired" (sabitlenmiş) bellek sınırını yükseltir.
#
# Neden? macOS, birleşik belleğin yalnızca bir kısmını GPU'ya ayırır. Bu makinede (24 GB)
# MLX'in raporladığı önerilen çalışma alanı ≈ 19.07 GB. 27B modeller 4-bit'te ~16–17 GB ağırlık
# + KV cache + aktivasyon ister; uzun prompt'larda bu sınır aşılırsa model çok yavaşlar
# (swap) ya da süreç "Insufficient Memory" ile düşer.
#
# Önerilen değer: 20480 MB (20 GB). macOS ve diğer uygulamalara ~4 GB bırakır.
#   • Daha güvenli: 19456. Kayıt sırasında tarayıcı/OBS açık olacaksa bunu kullan.
#   • 21504 üstüne çıkma: sistem donabilir.
#
# Bu ayar KALICI DEĞİLDİR; yeniden başlatınca 0'a (varsayılan) döner.
# Geri almak için:  sudo sysctl iogpu.wired_limit_mb=0
#
# Kullanım:  ./scripts/raise_gpu_limit.sh            (20480)
#            ./scripts/raise_gpu_limit.sh 19456
# Not: sudo şifreni ister. Bu script'i sen çalıştırmalısın; otomasyon çalıştırmaz.
# ─────────────────────────────────────────────────────────────────────────────
set -euo pipefail
LIMIT="${1:-20480}"
TOTAL_MB=$(( $(sysctl -n hw.memsize) / 1024 / 1024 ))
if (( LIMIT > TOTAL_MB - 2048 )); then
  echo "✖ $LIMIT MB çok yüksek (toplam RAM $TOTAL_MB MB). En az 2 GB sisteme bırak."; exit 1
fi
echo "Şu anki değer: $(sysctl -n iogpu.wired_limit_mb) MB  →  yeni: $LIMIT MB"
sudo sysctl iogpu.wired_limit_mb="$LIMIT"
echo "✔ Tamam. Geri almak için: sudo sysctl iogpu.wired_limit_mb=0"
