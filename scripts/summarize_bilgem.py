#!/usr/bin/env python
"""BİLGEM koşusunda bütünlük denetimi, eşleştirilmiş karşılaştırma ve özet."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from run_bilgem import GSM, GSM_KEYS, KEYS, MODELS, SIZES, check_part, save

N_BOOT = 20_000
SEED = 20261212
LABELS = ("ARC-Challenge-TR", "HellaSwag-TR", "PIQA-TR", "GSM8K-TR")
PAIRS = ((0, 1), (0, 2), (1, 2))


def read_parts(root, name, task, indices):
    items = {}
    expected = None
    wanted = set(indices)
    for path in sorted((root / name / task).glob("*.json")):
        data = json.loads(path.read_text())
        meta = data["meta"]
        start, stop = map(int, path.stem.split("-"))
        if not 0 <= start < stop <= SIZES[task]:
            raise ValueError(f"Geçersiz kayıt aralığı: {path}")
        if wanted.isdisjoint(range(start, stop)):
            continue
        if meta["task"] != task or meta["model"]["name"] != name:
            raise ValueError(f"Yanlış model veya görev: {path}")
        expected = expected or meta
        check_part(data, expected, list(range(start, stop)))
        for r in data["items"]:
            i = r["index"]
            if i in items:
                raise ValueError(f"Yinelenen kayıt: {name}, {task}, {i}")
            if i in wanted:
                items[i] = r
    if wanted != items.keys():
        raise ValueError(f"{name} {task} için {len(wanted)} kayıt bekleniyordu, {len(items)} var.")
    settings = {k: v for k, v in expected.items() if k not in ("model", "config_hash", "tokenizer_hash")}
    return [items[i] for i in indices], settings


def get_matrix(root, task, indices):
    rows = []
    identity = None
    for model in MODELS:
        items, settings = read_parts(root, model, task, indices)
        inputs = [(r["index"], r["doc_hash"], r["prompt_hash"], r["target_hash"]) for r in items]
        if not all(len(x) == 64 for row in inputs for x in row[1:]):
            raise ValueError("Geçersiz sağlama toplamı")
        if identity is None:
            identity = (settings, inputs)
        elif identity != (settings, inputs):
            raise ValueError(f"{task} için kayıtlar, istemler, hedefler veya ayarlar farklı")
        rows.append(items)
    scores = {k: np.array([[r[k] for r in col] for col in rows], dtype=int).T
              for k in (GSM_KEYS if task == GSM else KEYS)}
    digest = hashlib.sha256(json.dumps(inputs).encode()).hexdigest()
    return rows, scores, digest


def bootstrap(scores, prompts, rng):
    """Aynı isteme ait kayıtlar ve üç modelin sonuçları her çekilişte birlikte kalır."""
    _, group = np.unique(prompts, return_inverse=True)
    n = group.max() + 1
    totals = np.zeros((n, scores.shape[1] + 1), dtype=int)
    np.add.at(totals[:, :-1], group, scores)
    totals[:, -1] = np.bincount(group)
    # Aynı katkıyı yapan kümeleri grupla. Her çekiliş n kümenin iadeli örneklemidir.
    patterns, counts = np.unique(totals, axis=0, return_counts=True)
    sampled = rng.multinomial(n, counts / n, size=N_BOOT) @ patterns
    return 100 * sampled[:, :-1] / sampled[:, -1:]


def differences(values, draws):
    return {
        f"{MODELS[i]} - {MODELS[j]}": {
            "delta_pp": float(values[i] - values[j]),
            "ci95_pp": np.quantile(draws[:, i] - draws[:, j], [0.025, 0.975]).tolist(),
        }
        for i, j in PAIRS
    }


def summarize(root, selection):
    rng = np.random.default_rng(SEED)
    scores, samples = [], []
    result = {"models": list(MODELS), "tasks": {}, "bootstrap": {"seed": SEED, "draws": N_BOOT}}
    for task in SIZES:
        spans = selection[task]
        indices = [i for start, stop in spans for i in range(start, stop)]
        if not indices or indices != sorted(set(indices)) or indices[0] < 0 or indices[-1] >= SIZES[task]:
            raise ValueError(f"Geçersiz seçim: {task}")
        if any(start >= stop for start, stop in spans):
            raise ValueError(f"Boş aralık: {task}")
        rows, matrix, digest = get_matrix(root, task, indices)
        prompts = [x["prompt_hash"] for x in rows[0]]
        key = GSM_KEYS[0] if task == GSM else KEYS[0]
        x = matrix[key]
        points = 100 * x.mean(axis=0)
        draws = bootstrap(x, prompts, rng)
        scores.append(points)
        samples.append(draws)
        pairs = differences(points, draws)
        for (i, j), pair in zip(PAIRS, pairs.values(), strict=True):
            pair["only_first"] = int((x[:, i] > x[:, j]).sum())
            pair["only_second"] = int((x[:, j] > x[:, i]).sum())
        detail = {
            "n": len(indices), "ranges": spans, "unique_prompts": len(set(prompts)), "input_sha256": digest,
            "metric": key, "correct": {k: v.sum(axis=0).tolist() for k, v in matrix.items()},
            "percent": points.tolist(), "pairs": pairs,
        }
        if task == GSM:
            for field in ("marker_found", "number_found"):
                detail[field] = [sum(int(r[field]) for r in col) for col in rows]
        result["tasks"][task] = detail
    mean = np.mean(scores, axis=0)
    result["macro_percent"] = mean.tolist()
    result["macro_pairs"] = differences(mean, np.mean(samples, axis=0))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--selection", type=Path,
                        help='İsteğe bağlı JSON. Her görev için [başlangıç, bitiş) aralıkları listesi')
    parser.add_argument("--output", type=Path, help="Yalnızca doğrulama başarılı olursa yazılacak JSON")
    args = parser.parse_args()
    selection = {t: [[0, n]] for t, n in SIZES.items()}
    if args.selection:
        selection = json.loads(args.selection.read_text())
        if set(selection) != set(SIZES):
            parser.error("Dört görev için de seçim gerekli")
    result = summarize(args.run_dir, selection)
    if args.output:
        save(args.output, result)
    headers = [f"{k} ({v['n']})" for k, v in zip(LABELS, result["tasks"].values(), strict=True)]
    print("| Model |", " | ".join(headers), "| Ortalama |")
    print("|---|---:|---:|---:|---:|---:|")
    for i, model in enumerate(MODELS):
        cells = [data["percent"][i] for data in result["tasks"].values()] + [result["macro_percent"][i]]
        print(f"| {model} |", " | ".join(f"{c:.2f}" for c in cells), "|")


if __name__ == "__main__":
    main()
