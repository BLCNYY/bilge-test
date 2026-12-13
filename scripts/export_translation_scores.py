"""Validate a locally joined review and export only pseudonymous translation ratings.

Supply the four matching HTML pages in P1, P2, P3, P4 order (author first).
The private joined file is the stdout of join_blind_scores.py. Only the validated
public CSV goes to stdout. No model key, response code or display order is exported.
"""
from __future__ import annotations

import argparse
import csv
from io import StringIO
import json
from pathlib import Path
import re
import sys

from join_blind_scores import CODE, CRITERIA, KEY_FIELDS, read_rows
from translation_scores import DIRECTIONS, HEADER, ITEMS, MODELS, RATERS, keys, parse_scores

ROOT = Path(__file__).resolve().parents[1]
PAGE_RE = re.compile(r'<script id="review-data" type="application/json">(.*?)</script>', re.S)


def read_page(path):
    match = PAGE_RE.search(path.read_text(encoding="utf-8"))
    if not match:
        raise ValueError("Missing review payload")
    return json.loads(match[1])


def source_answers(runs):
    """Cross-check the private key against the exact generation shown for this study."""
    outputs = {}
    for run in runs:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", run):
            raise ValueError("Invalid run identifier")
        path = ROOT / "results" / "runs" / run / "generation.jsonl"
        if not path.exists():
            path = ROOT / "results" / "reference" / run / "generation.jsonl"
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if row["group"] != "translate_27b" or row["model"] not in MODELS:
                continue
            key = run, row["prompt_set"], row["prompt_id"], row["model"]
            if row.get("error") or not row["response"].strip() or key in outputs:
                raise ValueError("Invalid source generation")
            outputs[key] = row["prompt"], row["response"].strip()
    return outputs


def export(joined, pages):
    fields = ["puanlayici", "soru_no", CODE, *CRITERIA, *KEY_FIELDS]
    expected = tuple(keys())
    columns, rows = read_rows(joined, fields)
    by_person = {(r["puanlayici"], r[CODE]): r for r in rows}
    if columns != fields or len(rows) != len(by_person) or len(rows) != len(expected):
        raise ValueError("Expected one row per rater and answer, with the original columns")
    prompts = {}
    for direction in DIRECTIONS:
        source = ROOT / "prompts" / f"translation_{direction}.jsonl"
        for line in source.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            prompts[f"translation_{direction}", row["source"]] = row["id"]
    outputs = source_answers({row["kaynak_kosu"] for row in rows})
    code_map, ratings, people = {}, {}, set()
    for label, page in zip(RATERS, pages, strict=True):
        payload = read_page(page)
        person = payload["reviewer"]
        questions = payload["questions"]
        if not person or person in people or len(questions) != ITEMS * len(DIRECTIONS):
            raise ValueError("Expected four distinct complete reviews")
        people.add(person)
        seen = set()
        for position, q in enumerate(questions, 1):
            prompt_set = q["direction"]
            prompt_id = prompts.get((prompt_set, q["prompt"]))
            if not prompt_id or len(q["answers"]) != len(MODELS) or q.get("expected"):
                raise ValueError("Unexpected prompt or answer count")
            for answer in q["answers"]:
                code = answer["code"]
                row = by_person.get((person, code))
                if not code or code in seen or not row or row["soru_no"] != str(position):
                    raise ValueError("Rating does not match the rater's shuffled page")
                seen.add(code)
                source_key = row["kaynak_kosu"], prompt_set, prompt_id, row["model"]
                if row["grup"] != "translate_27b" or code_map.setdefault(code, source_key) != source_key:
                    raise ValueError("Inconsistent code mapping")
                if outputs.get(source_key) != (q["prompt"], answer["text"]):
                    raise ValueError("Page and source generation disagree")
                key = prompt_set.removeprefix("translation_"), prompt_id, row["model"], label
                if key in ratings:
                    raise ValueError("Duplicate rating")
                ratings[key] = [row[k] for k in CRITERIA]
    if len(code_map) != ITEMS * len(DIRECTIONS) * len(MODELS) or ratings.keys() != set(expected):
        raise ValueError("Incomplete or unmatched panel")
    buf = StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(HEADER)
    for key in expected:
        writer.writerow([*key, *ratings[key]])
    parse_scores(buf.getvalue())
    return buf.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("joined", type=Path)
    parser.add_argument("pages", nargs=len(RATERS), type=Path, help="Review pages in P1–P4 order")
    args = parser.parse_args()
    try:
        sys.stdout.write(export(args.joined, args.pages))
    except (ValueError, KeyError, TypeError, OSError, csv.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
