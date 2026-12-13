#!/usr/bin/env python
"""BİLGEM testlerini yerel MLX ile, aynı sıra ve ayarlarla, kesintiye dayanıklı çalıştır.

HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 uv run --offline --no-sync --extra eval \
    scripts/run_bilgem.py --model Bilge-9B-base --run-dir results/runs/deney

Her model ayrı bir süreçte çalıştırılır. Aynı komut tamamlanmış parçaları doğrular
ve atlar. Her satır için yalnızca özetler ve sayısal puanlar saklanır.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import re
import subprocess
import tempfile
import time
from datetime import datetime
from functools import partial
from importlib.metadata import version
from pathlib import Path

import common
from run_lm_eval import evaluate, load_eval_model

MODELS = ("Bilge-9B-base", "gemma-2-9b", "Qwen3-8B-Base")
GSM = "bilgem_gsm8k_tr"
SIZES = {"bilgem_arc_tr": 1172, "bilgem_hellaswag_tr": 1554, "bilgem_piqa_tr": 1838, GSM: 1319}
KEYS = ("acc_norm,none", "acc,none")
GSM_KEYS = ("exact_match,flexible-extract", "exact_match,strict-match")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, obj):
    path.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False, encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, allow_nan=False)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


def check_power():
    if platform.system() != "Darwin":
        return
    info = subprocess.check_output(["pmset", "-g", "batt"], text=True)
    battery = re.search(r"(\d+)%", info)
    if "Battery Power" in info and (not battery or int(battery[1]) <= 35):
        raise SystemExit("Pil düşük. Tamamlanan parçalar korunuyor. Şarjda aynı komutla sürdürün.")


def project_samples(samples):
    # GSM8K için aynı kayıt iki filtreden geçer. Her iki puanı tek satırda tut.
    items = {}
    for s in samples:
        index = int(s["doc_id"])
        hashes = {k: s[k] for k in ("doc_hash", "prompt_hash", "target_hash")}
        item = items.setdefault(index, {"index": index, **hashes})
        if any(item[k] != v for k, v in hashes.items()):
            raise ValueError("Filtreler arasında belge, istem veya hedef farkı")
        for metric in s["metrics"]:
            key = f"{metric},{s['filter']}"
            if key in item or s[metric] not in (0, 1):
                raise ValueError(f"Geçersiz sonuç {index}, {key}")
            item[key] = int(s[metric])
        if s["filter"] == "strict-match":
            item["marker_found"] = s["filtered_resps"][0] != "[invalid]"
        if s["filter"] == "flexible-extract":
            item["number_found"] = s["filtered_resps"][0] != "[invalid]"
    return [items[i] for i in sorted(items)]


def check_part(part, meta, indices):
    if part["meta"] != meta or [x["index"] for x in part["items"]] != indices:
        raise ValueError("Kayıt ve deney ayarları uyuşmuyor. Farklı koşu klasörü kullanın.")
    if part["results"]["sample_len"] != len(indices):
        raise ValueError("Eksik sonuç")
    for key in GSM_KEYS if meta["task"] == GSM else KEYS:
        scores = [x[key] for x in part["items"]]
        if not set(scores) <= {0, 1} or not math.isclose(sum(scores) / len(indices), part["results"][key]):
            raise ValueError(f"Puan toplamı uyuşmuyor {key}")


def run(args):
    from lm_eval.tasks import TaskManager
    import mlx.core as mx

    model = common.select_models(common.load_config(), names=[args.model], groups=["base_9b"])[0]
    path = Path(common.resolve_mlx_path(model))
    tasks = common.ROOT / "eval_tasks"
    settings = {
        "model": model, "config_hash": sha(path / "config.json"),
        "tokenizer_hash": sha(path / "tokenizer.json"), "seed": 42, "batch_size": 4,
        "versions": {p: version(p) for p in ("lm-eval", "mlx-lm", "mlx", "datasets", "transformers")},
        "utils_hash": sha(tasks / "bilgem_utils.py"),
        "eval_hash": sha(common.ROOT / "scripts" / "run_lm_eval.py"),
    }
    lm = tm = None
    for task in args.tasks:
        end = min(SIZES[task], args.limit or SIZES[task])
        width = 32 if task == GSM else 128
        meta = {**settings, "task": task, "task_hash": sha(tasks / (task + ".yaml"))}
        if task == GSM and args.early_stop:
            from bilgem_generation import generate_until

            meta["stop_hash"] = sha(common.ROOT / "scripts" / "bilgem_generation.py")
        for start in range(args.start, end, width):
            stop = min(start + width, end)
            ids = list(range(start, stop))
            out = args.run_dir / args.model / task / f"{start:04d}-{stop:04d}.json"
            if out.exists():
                check_part(json.loads(out.read_text()), meta, ids)
                print(f"✓ {out} doğrulandı", flush=True)
                continue
            check_power()
            if lm is None:
                lm = load_eval_model(model)
                tm = TaskManager(include_path=str(tasks))
            if task == GSM and args.early_stop:
                lm.generate_until = partial(generate_until, lm)
            print(f"▶ {datetime.now().isoformat(timespec='seconds')} {args.model} {task} [{start}, {stop})", flush=True)
            t0 = time.perf_counter()
            mx.reset_peak_memory()
            result = evaluate(lm, tm, [task], samples={task: ids})
            seconds = time.perf_counter() - t0
            part = {"meta": meta, "seconds": seconds, "peak_gb": mx.get_peak_memory() / 1e9,
                    "results": result["results"][task], "items": project_samples(result["samples"][task])}
            check_part(part, meta, ids)
            save(out, part)
            print(f"✓ {datetime.now().isoformat(timespec='seconds')} {out} {seconds:.2f} s ({seconds/len(ids):.3f} s/soru)", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", choices=MODELS, required=True)
    parser.add_argument("--tasks", nargs="+", choices=SIZES, default=list(SIZES))
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--early-stop", action="store_true",
                        help="GSM8K durdurma dizilerini üretim sırasında da denetle")
    parser.add_argument("--start", type=int, default=0, help="İlk kayıt, sıfır tabanlı")
    parser.add_argument("--limit", type=int, help="Bitiş indisi, hariç. Varsayılan her bölümün tamamı.")
    args = parser.parse_args()
    if args.start < 0 or any(args.start >= min(SIZES[t], args.limit if args.limit is not None else SIZES[t]) for t in args.tasks):
        parser.error("Geçersiz aralık")
    run(args)
