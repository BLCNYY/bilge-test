#!/usr/bin/env bash
# HF indiricisini izler. Argümanlar download_models.py'ye aktarılır.
set -euo pipefail
cd "$(dirname "$0")/.."
export HF_XET_HIGH_PERFORMANCE=${HF_XET_HIGH_PERFORMANCE:-1}
export HF_XET_LOG_DIR_DISABLE_CLEANUP=1
exec uv run --locked python scripts/download_watchdog.py "$@"
