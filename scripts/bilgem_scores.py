"""Export or audit paired BİLGEM scores. Reading a CSV does not load any model or dataset.

Run from the repository root. Use --prefix results/reference/bilgem-20261212-960
for the initial subset. With --run-dir, validate checkpoints against the summary
and write the CSV. Without it, recompute the metrics from the published CSV.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
from pathlib import Path

import numpy as np

from run_bilgem import GSM, GSM_KEYS, KEYS, MODELS, SIZES
from summarize_bilgem import N_BOOT, SEED, bootstrap, differences, get_matrix

DEFAULT_PREFIX = Path("results/reference/bilgem-20261212")
HEADER = ["task", "index", "prompt_group"] + [
    f"{model}.{method}" for model in MODELS for method in ("primary", "alternative")
]


def indices(selection, task):
    ids = [i for start, end in selection[task] for i in range(start, end)]
    if not ids or ids != sorted(set(ids)) or ids[0] < 0 or ids[-1] >= SIZES[task]:
        raise ValueError(f"Invalid selection for {task}")
    return ids


def export_scores(run_dir, selection, summary):
    """Allowlist only row numbers, numeric group IDs and binary outcomes."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(HEADER)
    for task in SIZES:
        ids = indices(selection, task)
        rows, scores, digest = get_matrix(run_dir, task, ids)
        if digest != summary["tasks"][task]["input_sha256"]:
            raise ValueError(f"Inputs differ from the stored summary for {task}")
        methods = GSM_KEYS if task == GSM else KEYS
        groups = {}
        for j, i in enumerate(ids):
            group = groups.setdefault(rows[0][j]["prompt_hash"], i)
            values = [int(scores[k][j, m]) for m in range(len(MODELS)) for k in methods]
            writer.writerow([task, i, group, *values])
    return buf.getvalue()


def parse_scores(text, selection):
    if set(selection) != set(SIZES):
        raise ValueError("Expected all four tasks")
    reader = csv.reader(io.StringIO(text), strict=True)
    if next(reader, None) != HEADER:
        raise ValueError("Unexpected score columns")
    data = {}
    for task in SIZES:
        groups, values = [], []
        first_rows = set()
        for i in indices(selection, task):
            row = next(reader, [])
            if len(row) != len(HEADER) or row[:2] != [task, str(i)]:
                raise ValueError(f"Missing, duplicate or misordered row at {task}/{i}")
            if row[2] == str(i):
                first_rows.add(row[2])
            if row[2] not in first_rows or not set(row[3:]) <= {"0", "1"}:
                raise ValueError(f"Invalid group or score for {task}/{i}")
            groups.append(int(row[2]))
            values.append([int(x) for x in row[3:]])
        data[task] = (groups, np.array(values).reshape(len(groups), len(MODELS), 2))
    if next(reader, None) is not None:
        raise ValueError("Extra rows after expected tasks")
    return data


def compute(data, method):
    """Rebuild all point estimates and paired intervals for one scoring rule."""
    rng = np.random.default_rng(SEED)
    tasks, points, samples = {}, [], []
    for task, (groups, matrix) in data.items():
        scores = matrix[:, :, method]
        values = scores.mean(axis=0) * 100
        draws = bootstrap(scores, groups, rng)
        pairs = differences(values, draws)
        for name, pair in pairs.items():
            i, j = (MODELS.index(m) for m in name.split(" - "))
            pair["only_first"] = int((scores[:, i] > scores[:, j]).sum())
            pair["only_second"] = int((scores[:, j] > scores[:, i]).sum())
        tasks[task] = {
            "n": len(groups),
            "unique_prompts": len(set(groups)),
            "metric": (GSM_KEYS if task == GSM else KEYS)[method],
            "correct": scores.sum(axis=0).tolist(),
            "percent": values.tolist(),
            "pairs": pairs,
        }
        points.append(values)
        samples.append(draws)
    mean = np.mean(points, axis=0)
    return {
        "tasks": tasks,
        "macro_percent": mean.tolist(),
        "macro_pairs": differences(mean, np.mean(samples, axis=0)),
    }


def verify(text, selection, summary):
    data = parse_scores(text, selection)
    if list(MODELS) != summary["models"] or summary["bootstrap"] != {"seed": SEED, "draws": N_BOOT}:
        raise ValueError("Unexpected model order or bootstrap configuration")
    result = {name: compute(data, j) for j, name in enumerate(("primary", "alternative"))}
    for t in SIZES:
        ref = summary["tasks"][t]
        if ref["ranges"] != selection[t]:
            raise ValueError(f"Selection differs from the summary for {t}")
        for method, output in result.items():
            task = output["tasks"][t]
            if task["correct"] != ref["correct"][task["metric"]]:
                raise ValueError(f"Wrong {method} counts for {t}")
        for key in ("n", "unique_prompts", "metric", "percent", "pairs"):
            if result["primary"]["tasks"][t][key] != ref[key]:
                raise ValueError(f"Wrong {key} for {t}")
    for key in ("macro_percent", "macro_pairs"):
        if result["primary"][key] != summary[key]:
            raise ValueError(f"Wrong {key}")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prefix", type=Path, default=DEFAULT_PREFIX)
    parser.add_argument("--run-dir", type=Path, help="Export a new score file from local checkpoints")
    parser.add_argument("--json", action="store_true", help="Print both sets of estimates and intervals")
    args = parser.parse_args()
    prefix = str(args.prefix)
    selection = json.loads(Path(prefix + "-selection.json").read_text(encoding="utf-8"))
    summary = json.loads(Path(prefix + "-summary.json").read_text(encoding="utf-8"))
    target = Path(prefix + "-scores.csv")
    text = (export_scores(args.run_dir, selection, summary)
            if args.run_dir else target.read_text(encoding="utf-8"))
    result = verify(text, selection, summary)
    if args.run_dir:
        if target.exists():
            if target.read_bytes() != text.encode("utf-8"):
                parser.error(f"Refusing to replace a different score file at {target}")
        else:
            with target.open("x", encoding="utf-8", newline="") as out:
                out.write(text)
    if args.json:
        print(json.dumps(result, indent=2, allow_nan=False))
        return
    n = sum(t["n"] for t in result["primary"]["tasks"].values())
    print(f"{n} items × {len(MODELS)} models verified. " + " / ".join(MODELS))
    for name, outcome in result.items():
        print(name, " / ".join(f"{v:.2f}%" for v in outcome["macro_percent"]))


if __name__ == "__main__":
    main()
