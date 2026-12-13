"""Recompute the blind translation results from the public numeric scores alone."""
from __future__ import annotations

import argparse
import csv
from hashlib import sha256
from io import StringIO
from itertools import combinations, product
import json
from pathlib import Path

import numpy as np

PREFIX = Path("results/reference/translation-20261213")
MODELS = ("Bilge-gemma3-27B-translate", "gemma-3-27b-it", "translategemma-27b-it")
DIRECTIONS = ("en_tr", "tr_en")
ITEMS = 15
RATERS = ("P1", "P2", "P3", "P4")  # P1 is the author.
CRITERIA = ("accuracy", "fluency", "adherence")
METRICS = (*CRITERIA, "overall")
HEADER = ("direction", "prompt_id", "model", "rater", *CRITERIA)
SEED, DRAWS = 20261213, 20_000


def keys():
    for direction, number, model, rater in product(DIRECTIONS, range(1, ITEMS + 1), MODELS, RATERS):
        yield direction, f"{direction}_{number:02d}", model, rater


def parse_scores(text):
    """Enforce the complete design and reject free text, blanks and unexpected columns."""
    reader = csv.reader(StringIO(text), strict=True)
    if next(reader, None) != list(HEADER):
        raise ValueError("Unexpected translation score header")
    rows = []
    for index, key in enumerate(keys(), 2):
        row = next(reader, [])
        if len(row) != len(HEADER) or tuple(row[:4]) != key:
            raise ValueError(f"Missing, duplicate or out-of-order rating at line {index}")
        if not set(row[4:]) <= {"1", "2", "3", "4", "5", "NA"}:
            raise ValueError(f"Invalid rating at line {index}")
        rows.append([np.nan if v == "NA" else int(v) for v in row[4:]])
    if next(reader, None) is not None:
        raise ValueError("Extra rating rows")
    return np.array(rows, dtype=float).reshape(-1, len(MODELS), len(RATERS), len(CRITERIA))


def bootstrap_weights():
    """Row zero is the original sample. Subsequent rows count draws of each source item."""
    rng = np.random.default_rng(SEED)
    weights = {}
    for direction in DIRECTIONS:
        indices = rng.integers(ITEMS, size=(DRAWS, ITEMS))
        counts = np.zeros((DRAWS + 1, ITEMS), dtype=float)
        counts[0] = 1
        np.add.at(counts[1:], (np.arange(DRAWS)[:, None], indices), 1)
        weights[direction] = counts
    # Keep exactly 15 items per direction, even in the pooled estimates.
    weights["both"] = np.hstack(list(weights.values()))
    return weights


def average_scores(data, weights):
    """Per-criterion mean over valid ratings, then equal weight for each criterion."""
    def weighted_sum(a):
        per_item = a.sum(axis=2).reshape(len(data), -1)
        return (weights @ per_item).reshape(len(weights), len(MODELS), len(CRITERIA))

    n = weighted_sum(np.isfinite(data))
    if np.any(n == 0):
        raise ValueError("A model has no valid scores for a criterion in a sample")
    means = weighted_sum(np.nan_to_num(data)) / n
    return np.concatenate((means, means.mean(axis=2, keepdims=True)), axis=2)


def ordinal_alpha(scores, weights):
    """Krippendorff's ordinal alpha, recomputing ordinal distances in every draw.

    Each source x model is a separate unit. Keep one triangle of the coincidence
    matrix. The common factor of two cancels between observed and expected terms.
    """
    counts = (scores[..., None] == np.arange(1, 6)).sum(axis=2)  # item, model, category
    sizes = counts.sum(axis=-1)
    counts[sizes < 2] = 0
    margins = weights @ counts.sum(axis=1)
    i, j = np.triu_indices(5, 1)
    pair_counts = counts[..., i] * counts[..., j] / np.maximum(sizes - 1, 1)[..., None]
    observed = weights @ pair_counts.sum(axis=1)
    mid = np.cumsum(margins, axis=1) - margins / 2
    distances = (mid[:, i] - mid[:, j]) ** 2
    numerator = (observed * distances).sum(axis=1) * (margins.sum(axis=1) - 1)
    denominator = (margins[:, i] * margins[:, j] * distances).sum(axis=1)
    ratio = np.divide(numerator, denominator, out=np.full(len(weights), np.nan), where=denominator > 0)
    return 1 - ratio, int((sizes >= 2).sum())


def estimate(values):
    draws = values[1:]
    draws = draws[np.isfinite(draws)]
    result = {
        "estimate": round(float(values[0]), 10) if np.isfinite(values[0]) else None,
        "ci95": np.quantile(draws, [0.025, 0.975]).round(10).tolist() if draws.size else None,
    }
    if draws.size != len(values) - 1:
        result["defined_draws"] = int(draws.size)
    return result


def summarize(data, weights):
    samples = average_scores(data, weights)
    models, pairs = {}, {}
    for m, model in enumerate(MODELS):
        models[model] = {k: estimate(samples[:, m, j]) for j, k in enumerate(METRICS)}
        for j, criterion in enumerate(CRITERIA):
            models[model][criterion]["n"] = int(np.isfinite(data[:, m, :, j]).sum())
    for a, b in combinations(range(len(MODELS)), 2):
        differences = samples[:, a] - samples[:, b]
        pairs[f"{MODELS[a]} - {MODELS[b]}"] = {
            k: estimate(differences[:, j]) for j, k in enumerate(METRICS)
        }

    def agreement(subset):
        results = {}
        for j, criterion in enumerate(CRITERIA):
            alpha, units = ordinal_alpha(subset[..., j], weights)
            results[criterion] = {"answers": units, **estimate(alpha)}
        return results

    return {
        "items": len(data),
        "valid": int(np.isfinite(data).sum()),
        "na": int(np.isnan(data).sum()),
        "counts_1_to_5": [int((data == i).sum()) for i in range(1, 6)],
        "models": models,
        "paired_differences": pairs,
        "ordinal_alpha": agreement(data),
        "ordinal_alpha_by_model": {
            model: agreement(data[:, i:i + 1]) for i, model in enumerate(MODELS)
        },
    }


def compute(text):
    data = parse_scores(text)
    weights = bootstrap_weights()
    result = {
        "scores_sha256": sha256(text.encode()).hexdigest(),
        "bootstrap": {"seed": SEED, "draws": DRAWS, "unit": "prompt_id", "strata": list(DIRECTIONS),
                      "fixed_panel": True, "quantiles": [0.025, 0.975]},
        "author": RATERS[0],
        "model_order": list(MODELS),
        "full_panel": {},
        "without_author": {},
        "leave_one_out_overall": {},
    }
    for scope, subset in (("en_tr", data[:ITEMS]), ("tr_en", data[ITEMS:]), ("both", data)):
        result["full_panel"][scope] = summarize(subset, weights[scope])
        result["without_author"][scope] = summarize(subset[:, :, 1:], weights[scope])
        # Check how sensitive the descriptive ordering is to the rest of the panel.
        result["leave_one_out_overall"][scope] = {
            omitted: average_scores(np.delete(subset, i, axis=2), weights[scope][:1])[0, :, -1].round(10).tolist()
            for i, omitted in enumerate(RATERS)
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prefix", type=Path, default=PREFIX)
    parser.add_argument("--write-summary", action="store_true", help="Create a new summary without overwriting")
    parser.add_argument("--json", action="store_true", help="Print the full recomputed report")
    args = parser.parse_args()
    try:
        text = Path(f"{args.prefix}-scores.csv").read_text(encoding="utf-8")
        result = compute(text)
        target = Path(f"{args.prefix}-summary.json")
        report = json.dumps(result, indent=2, allow_nan=False)
        if args.write_summary:
            with target.open("x", encoding="utf-8") as f:
                f.write(report + "\n")
        elif json.loads(target.read_text(encoding="utf-8")) != result:
            raise ValueError("Recomputed results or score file hash differ from the recorded summary")
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))
    if args.json:
        print(report)
    else:
        for panel in ("full_panel", "without_author"):
            for scope, group in result[panel].items():
                means = [round(m["overall"]["estimate"], 3) for m in group["models"].values()]
                print(panel, scope, "valid:", group["valid"], "NA:", group["na"], dict(zip(MODELS, means)))


if __name__ == "__main__":
    main()
