#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────────────
# Yayın günü tek komut: Bilge repo adlarını config'e yazar, modelleri indirir
# (gerekirse MLX'e dönüştürür) ve tüm testleri sırayla çalıştırıp rapor üretir.
#
#   ./scripts/release_day.sh --1b "$BILGE_1B_REPO" --9b "$BILGE_9B_REPO" \
#       --it "$BILGE_IT_REPO" --translate "$BILGE_TRANSLATE_REPO" --embed "$BILGE_EMBED_REPO"
#
# Seçenekler:
#   --1b/--9b/--it/--translate/--embed <repo>   Yayımlanan repo adlarını ver. TBD girdileri atlanır.
#   --only-bilge     Sadece Bilge modellerini çalıştır.
#   --baseline-run <dir>   Rakip sonuçları. --only-bilge ile kullanılır, ilk kaynak önceliklidir, tekrarlanabilir.
#   --skip-download  İndirme/dönüştürme adımını atla.
#   --lm-eval        Sonunda lm-eval Türkçe alt kümesini de çalıştır (uzun sürer).
#   --lm-eval-limit N    lm-eval'i görev başına N örnekle çalıştır (varsayılan 100).
#   --limit N        Hızlı prova: her setten ilk N prompt.
#   --dry-run        Geçici config ile Bilge indirme listesini göster.
# ─────────────────────────────────────────────────────────────────────────────
set -euo pipefail
cd "$(dirname "$0")/.."

UPD_ARGS=(); BASELINE_RUNS=(); ONLY_BILGE=0; SKIP_DL=0; LMEVAL=0; LMEVAL_LIMIT=100; LIMIT=""; DRY=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --1b|--9b|--it|--translate|--embed)
      [[ ${2:-} == */* && $2 != --* ]] || { echo "$1 için tam Hugging Face repo adını verin." >&2; exit 2; }
      UPD_ARGS+=("$1" "$2"); shift 2 ;;
    --only-bilge) ONLY_BILGE=1; shift ;;
    --baseline-run)
      [[ -n ${2:-} && $2 != --* ]] || { echo "--baseline-run için bir koşu dizini verin." >&2; exit 2; }
      BASELINE_RUNS+=("$2"); shift 2 ;;
    --skip-download) SKIP_DL=1; shift ;;
    --lm-eval) LMEVAL=1; shift ;;
    --lm-eval-limit)
      [[ ${2:-} =~ ^[1-9][0-9]*$ ]] || { echo "--lm-eval-limit pozitif bir tam sayı olmalı." >&2; exit 2; }
      LMEVAL=1; LMEVAL_LIMIT=$2; shift 2 ;;
    --limit)
      [[ ${2:-} =~ ^[1-9][0-9]*$ ]] || { echo "--limit pozitif bir tam sayı olmalı." >&2; exit 2; }
      LIMIT="--limit $2"; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    -h|--help) sed -n 2,17p "$0"; exit 0 ;;
    *) echo "Bilinmeyen argüman: $1"; exit 1 ;;
  esac
done

if [[ ${#BASELINE_RUNS[@]} -gt 0 ]]; then
  [[ $ONLY_BILGE == 1 && $DRY == 0 ]] || { echo "--baseline-run için --only-bilge ile bir test koşusu başlatın." >&2; exit 2; }
  for baseline in "${BASELINE_RUNS[@]}"; do
    [[ -s "$baseline/generation.jsonl" || -s "$baseline/embedding.json" ]] || {
      echo "Referans koşusunda sonuç bulunamadı: $baseline" >&2
      exit 2
    }
  done
fi

say() { printf "\n\033[1;31m━━━ %s ━━━\033[0m\n" "$*"; }
BILGE_FLAG=""; [[ $ONLY_BILGE == 1 ]] && BILGE_FLAG="--bilge-only"
CONFIG="config/models.yaml"
DRY_DIR=""
OLLAMA_PID=""
cleanup() {
  if [[ -n $OLLAMA_PID ]]; then kill "$OLLAMA_PID" 2>/dev/null || true; fi
  if [[ -n $DRY_DIR ]]; then
    echo "Geçici config temizleniyor: $DRY_DIR"
    rm -- "$CONFIG"
    rmdir -- "$DRY_DIR"
  fi
}
trap cleanup EXIT

say "0/5 Ortam kontrolü"
command -v uv >/dev/null || { echo "uv yok: brew install uv"; exit 1; }
if [[ $DRY == 0 ]]; then uv sync --locked --inexact -q; fi
df -h . | tail -1 | awk '{print "Boş disk: "$4}'
GPU_LIMIT=$(sysctl -n iogpu.wired_limit_mb 2>/dev/null || echo 0)
echo "iogpu.wired_limit_mb = ${GPU_LIMIT} (0 = varsayılan ≈ 19 GB; 27B için scripts/raise_gpu_limit.sh önerilir)"
HF_HUB_DISABLE_UPDATE_CHECK=1 uv run --no-sync hf auth whoami >/dev/null 2>&1 && echo "HF girişi: var" || echo "HF girişi: yok (gated repo'lar için: uv run hf auth login)"

if [[ ${#UPD_ARGS[@]} -gt 0 ]]; then
  say "1/5 Config güncelleniyor"
  if [[ $DRY == 1 ]]; then
    DRY_DIR=$(mktemp -d "${TMPDIR:-/tmp}/bilge-config.XXXXXX")
    CONFIG="$DRY_DIR/models.yaml"
    cp config/models.yaml "$CONFIG"
  else
    BACKUP=$(mktemp "config/models.yaml.bak.$(date +%Y%m%d-%H%M%S).XXXXXX")
    cp -p "$CONFIG" "$BACKUP"
    echo "Config yedeği: $BACKUP"
  fi
  uv run --no-sync scripts/update_config.py --config "$CONFIG" "${UPD_ARGS[@]}"
else
  say "1/5 Repo verilmedi, config olduğu gibi kullanılıyor"
fi

say "2/5 İndirme / MLX dönüştürme"
if [[ $DRY == 1 ]]; then
  uv run --no-sync scripts/download_models.py --config "$CONFIG" --dry-run --bilge-only
  exit
fi

RUN_DIR=$(uv run --no-sync python -c 'import sys; sys.path.insert(0, "scripts"); import common; print(common.new_run_dir("release"))')
echo "Koşu klasörü: $RUN_DIR"

if uv run --no-sync python -c 'import sys; sys.path.insert(0, "scripts"); import common; sys.exit(not any(m.get("backend") == "ollama" for m in common.select_models(common.load_config(sys.argv[1]), bilge_only=sys.argv[2] == "1")))' "$CONFIG" "$ONLY_BILGE"; then
  if ! curl -fsS http://127.0.0.1:11434/api/version >/dev/null 2>&1 && command -v ollama >/dev/null; then
    ollama serve >"$RUN_DIR/ollama.log" 2>&1 &
    OLLAMA_PID=$!
    for ((check=0; check<20; check++)); do
      curl -fsS http://127.0.0.1:11434/api/version >/dev/null 2>&1 && break
      sleep 0.5
    done
  fi
fi

if [[ $SKIP_DL == 0 ]]; then
  ./scripts/download_watchdog.sh --config "$CONFIG" --bilge-only 2>&1 | tee "$RUN_DIR/download.log" || echo "⚠ Bazı indirmeler tamamlanamadı. Hazır modellerle devam ediliyor."
else
  echo "İndirme atlandı."
fi

say "3/5 Üretim testleri (Türkçe genel + çeviri)"
uv run --no-sync scripts/run_generation.py --config "$CONFIG" --run-dir "$RUN_DIR" $BILGE_FLAG $LIMIT || echo "⚠ run_generation hata verdi, devam"

say "4/5 Embedding testleri"
if shasum -a 256 -c --quiet embedding/FROZEN.sha256 &&
    diff -q <(awk '$2 ~ /^embedding\/corpus\// {print $2}' embedding/FROZEN.sha256) \
            <(printf '%s\n' embedding/corpus/*.txt | LC_ALL=C sort) >/dev/null; then
  echo "Dondurulan embedding setinin SHA-256 kontrolü geçti."
else
  echo "⚠ Embedding seti dondurma kaydıyla eşleşmiyor. Koşu devam ediyor." >&2
fi
EMBED_STARTED=$SECONDS
HF_HUB_OFFLINE=1 uv run --no-sync scripts/run_embedding.py --config "$CONFIG" --run-dir "$RUN_DIR" $BILGE_FLAG || echo "⚠ run_embedding hata verdi, devam"
printf '{"embedding_s": %d}\n' "$((SECONDS - EMBED_STARTED))" > "$RUN_DIR/release_timing.json"

if [[ $LMEVAL == 1 ]]; then
  say "4b/5 lm-eval Türkçe alt küme (her görevden $LMEVAL_LIMIT örnek)"
  uv run --locked --extra eval scripts/run_lm_eval.py --config "$CONFIG" --run-dir "$RUN_DIR" --limit "$LMEVAL_LIMIT" $BILGE_FLAG || echo "⚠ lm-eval hata verdi, devam"
fi

say "5/5 Rapor"
REPORT_ARGS=(--config "$CONFIG" --run-dir "$RUN_DIR")
if [[ ${#BASELINE_RUNS[@]} -gt 0 ]]; then
  REPORT_ARGS+=(--baseline-run "${BASELINE_RUNS[@]}")
fi
uv run --no-sync scripts/compare_report.py "${REPORT_ARGS[@]}"
echo
echo "🎬 Rapor: $RUN_DIR/report.html   (open \"$RUN_DIR/report.html\")"
echo "🎬 Demo : uv run scripts/side_by_side_demo.py Bilge-1B-base gemma-3-1b-pt --prompt-id deyim_01"
