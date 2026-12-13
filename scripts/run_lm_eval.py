#!/usr/bin/env python
"""(İsteğe bağlı) lm-evaluation-harness ile Türkçe benchmark alt kümesi (varsayılan her görevden 100 örnek).

lm-eval'de ARC-TR / HellaSwag-TR / GSM8K-TR hazır gelmiyor (Aralık 2026, lm-eval kontrol edildi).
Bu yüzden eval_tasks/ altında Türkçe Open LLM Leaderboard'un v0.2 veri setlerine
(malhajar/arc-tr-v0.2, malhajar/hellaswag_tr-v0.2, malhajar/gsm8k_tr-v0.2) bağlanan özel görevler var.
lm-eval'de yerleşik olan Türkçe görevler de eklenebilir: turkishmmlu, xcopa_tr, xnli_tr, belebele_tur_Latn, global_mmlu_full_tr.

  uv run --extra eval scripts/run_lm_eval.py --models Bilge-1B-base gemma-3-1b-pt
  uv run --extra eval scripts/run_lm_eval.py --groups base_1b base_9b --tasks arc_tr hellaswag_tr gsm8k_tr turkishmmlu
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

DEFAULT_TASKS = ["arc_tr", "hellaswag_tr", "gsm8k_tr"]


def fix_gemma2_batch_mask():
    from mlx_lm.models.gemma2 import Attention

    original = Attention.__call__

    def attention(layer, hidden, mask=None, cache=None):
        if layer.repeats > 1 and mask is not None and mask.ndim == 4:
            # Gemma 2's grouped-query scores have an extra head-repeat axis.
            mask = mask[:, :, None, :, :]
        return original(layer, hidden, mask, cache)

    Attention.__call__ = attention


def load_eval_model(m):
    """Günlük koşu ile parçalara ayrılmış BİLGEM koşusunda aynı MLX ayarlarını kullan."""
    from mlx_lm.evaluate import MLXLM, chat_template_fn
    from mlx_lm.sample_utils import make_sampler

    use_chat = m.get("prompt_style") != "completion"
    lm = MLXLM(common.resolve_mlx_path(m), max_tokens=None, batch_size=4, use_chat_template=use_chat,
               trust_remote_code=False, sampler=make_sampler(temp=0.0))
    if getattr(lm._model, "model_type", None) == "gemma2":
        fix_gemma2_batch_mask()
    MLXLM.apply_chat_template = chat_template_fn(**(m.get("chat_template_kwargs") or {}))
    return lm


def evaluate(lm, tm, tasks, *, limit=None, samples=None):
    import lm_eval

    return lm_eval.simple_evaluate(model=lm, tasks=tasks, task_manager=tm, limit=limit, samples=samples,
                                   apply_chat_template=lm.use_chat_template, log_samples=True,
                                   random_seed=42, numpy_random_seed=42, torch_random_seed=42, fewshot_random_seed=42)


def worker(model_name, group, tasks, limit, out_dir, cfg_path):
    from lm_eval.tasks import TaskManager

    cfg = common.load_config(cfg_path)
    m = next(x for x in cfg["models"] if x["name"] == model_name and x["group"] == group)
    lm = load_eval_model(m)
    tm = TaskManager(include_path=str(common.ROOT / "eval_tasks"))
    res = evaluate(lm, tm, tasks, limit=limit)
    out = {"model": m["name"], "group": group, "is_bilge": bool(m.get("is_bilge")), "limit": limit, "results": res["results"]}
    with open(Path(out_dir) / "lm_eval.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(out, ensure_ascii=False, default=str) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(common.CONFIG))
    ap.add_argument("--groups", nargs="*", default=["base_1b", "base_9b"])
    ap.add_argument("--models", nargs="*")
    ap.add_argument("--tasks", nargs="*", default=DEFAULT_TASKS)
    ap.add_argument("--limit", type=int, default=100)
    ap.add_argument("--run-dir")
    ap.add_argument("--bilge-only", action="store_true")
    ap.add_argument("--worker", help=argparse.SUPPRESS)
    ap.add_argument("--worker-group", help=argparse.SUPPRESS)
    a = ap.parse_args()
    run_dir = common.get_run_dir(a.run_dir, "lmeval")
    if a.worker:
        return worker(a.worker, a.worker_group, a.tasks, a.limit, run_dir, a.config)

    cfg = common.load_config(a.config)
    models = [m for m in common.select_models(cfg, None if a.models else a.groups, a.models, bilge_only=a.bilge_only)
              if m["kind"] != "embedding" and m.get("backend") == "mlx" and m.get("prompt_style") != "translategemma"]
    failed = False
    for m in models:
        print(f"▶ {m['name']}  tasks={a.tasks} limit={a.limit}", flush=True)
        r = subprocess.run([sys.executable, __file__, "--config", a.config, "--run-dir", str(run_dir), "--worker", m["name"],
                            "--worker-group", m["group"], "--limit", str(a.limit), "--tasks", *a.tasks])
        if r.returncode:
            failed = True
            print(f"   ✖ {m['name']} başarısız (exit {r.returncode})")

    # özet tablo
    p = run_dir / "lm_eval.jsonl"
    if p.exists():
        rows = [json.loads(l) for l in open(p)]
        lines = ["| Model | " + " | ".join(a.tasks) + " |", "|---|" + "---|" * len(a.tasks)]
        for r in rows:
            cells = []
            for t in a.tasks:
                d = r["results"].get(t, {})
                v = d.get("acc_norm,none", d.get("acc,none", d.get("exact_match,flexible-extract", d.get("exact_match,strict-match"))))
                cells.append(f"{v:.3f}" if isinstance(v, (int, float)) else "—")
            lines.append(f"| {r['model']}{' ⭐' if r['is_bilge'] else ''} | " + " | ".join(cells) + " |")
        (run_dir / "lm_eval.md").write_text("\n".join(lines) + "\n")
        print("\n".join(lines))
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
