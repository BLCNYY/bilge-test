#!/usr/bin/env python3
"""Build one self-contained page per reviewer and a separate local answer key."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime
import json
import os
import random
import re
import secrets
import tempfile
from collections import defaultdict
from pathlib import Path

import common
from compare_report import load, merge_baselines

REVIEWERS = tuple((f"p{i}", f"P{i}") for i in range(1, 5))
GROUPS = {"it_27b": ("Sohbet", ("turkish_general",)),
          "translate_27b": ("Çeviri", ("translation_en_tr", "translation_tr_en"))}
BASELINES = [
    common.RESULTS / "reference" / "20261205-173750-it27b-1024",
    common.RESULTS / "reference" / "20261205-163452-release-d4ijujvm",
]
TEMPLATE = Path(__file__).with_name("blind_review.html")
VENDOR = TEMPLATE.parent / "vendor" / "blind_review"


def prepare(run_dir, baselines, rivals_only):
    generation = [] if rivals_only else [
        row for row in load(run_dir)[0] if row.get("is_bilge") and row["group"] in GROUPS
    ]
    if not rivals_only and {row["group"] for row in generation} != GROUPS.keys():
        raise ValueError("Bilge koşusunda seçilen tüm grupların sonuçları gerekli.")
    _, sources = merge_baselines(run_dir, generation, [], baselines)
    by_model = defaultdict(dict)
    for row in generation:
        group, model = row["group"], row["model"]
        if group not in GROUPS:
            continue
        if row.get("error") or not (row.get("response") or "").strip():
            raise ValueError(f"{group} / {model}: eksik ya da hatalı yanıt.")
        key = (row["prompt_set"], row["prompt_id"])
        if key in by_model[group, model]:
            raise ValueError(f"{group} / {model}: yinelenen soru {key[1]}.")
        by_model[group, model][key] = row

    identifiers = {"Bilge", "Qwen", "Gemma", "Llama", "TranslateGemma", "mlx-community"}
    for _, model in by_model:
        identifiers.add(model)
    for model in common.load_config()["models"]:
        identifiers.update(model[field] for field in ("path", "source_repo") if model.get(field) not in (None, "TBD"))
    names = "|".join(re.escape(name) for name in sorted(identifiers, key=lambda name: (-len(name), name)))
    pattern = re.compile(rf"(?<!\w)(?:{names})(?!\w)", re.IGNORECASE)

    def anonymize(value):
        return pattern.sub("[ad gizlendi]", value) if value else value

    questions, answer_key = [], []
    for group, (title, sets) in GROUPS.items():
        prompts = {(set_name, row["id"]): row for set_name in sets for row in common.load_prompt_set(set_name)}
        models = [(model, rows) for (g, model), rows in by_model.items() if g == group]
        if len(prompts) != 30 or len(models) < 2 or any(rows.keys() != prompts.keys() for _, rows in models):
            raise ValueError(f"{group}: her model için aynı 30 soru gerekli.")
        for key, prompt in prompts.items():
            text = prompt.get("prompt", prompt.get("source"))
            answers = []
            for model, rows in models:
                row = rows[key]
                if row["prompt"] != text:
                    raise ValueError(f"{group} / {model}: soru metni uyuşmuyor ({key[1]}).")
                code = secrets.token_hex(12)
                answers.append({"code": code, "text": anonymize(row["response"].strip())})
                answer_key.append((code, model, group, sources[group, model].name))
            question = {"kind": title, "direction": key[0] if group == "translate_27b" else "",
                        "prompt": anonymize(text), "answers": answers}
            if group == "it_27b" and prompt.get("expected"):
                question["expected"] = anonymize(prompt["expected"])
            questions.append(question)
    return questions, answer_key


def load_template():
    template = TEMPLATE.read_text(encoding="utf-8")
    return (template
            .replace("/*__REVIEW_VENDOR_CSS__*/", (VENDOR / "katex.inline.css").read_text(encoding="utf-8"))
            .replace("/*__REVIEW_VENDOR_JS__*/", (VENDOR / "renderer.bundle.js").read_text(encoding="utf-8"))
            .replace("__REVIEW_NOTICES__", (VENDOR / "THIRD_PARTY_NOTICES.txt").read_text(encoding="utf-8")))


def write_pages(questions, answer_key, out):
    template = load_template()
    rng = random.SystemRandom()
    for slug, reviewer in REVIEWERS:
        order = list(range(len(questions)))
        rng.shuffle(order)
        payload = []
        for index in order:
            item = questions[index]
            answers = item["answers"].copy()
            rng.shuffle(answers)
            payload.append({**item, "answers": answers})
        data = json.dumps({"reviewer": reviewer, "slug": slug, "storageKey": "review:" + secrets.token_hex(16),
                           "questions": payload}, ensure_ascii=False).replace("<", "\\u003c")
        if any(model.casefold() in data.casefold() for model in {row[1] for row in answer_key}):
            raise ValueError("Anonim veride bir model adı bulundu.")
        (out / f"puanlama-{slug}.html").write_text(template.replace("__REVIEW_DATA__", data), encoding="utf-8")

    private = out / "private"
    private.mkdir(mode=0o700)
    key = private / "bilge-model-anahtari.csv"
    fd = os.open(key, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["yanit_kodu", "model", "grup", "kaynak_kosu"])
        writer.writerows(sorted(answer_key))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, default=common.RESULTS / "latest")
    parser.add_argument("--baseline-run", type=Path, nargs="+", default=BASELINES)
    parser.add_argument("--rivals-only", action="store_true", help="Rakiplerle prova yap")
    parser.add_argument("--groups", nargs="+", choices=sorted(GROUPS), help="Yalnızca bu grupları puanlat (ör. translate_27b)")
    args = parser.parse_args()
    if args.groups:
        for group in list(GROUPS):
            if group not in args.groups:
                del GROUPS[group]
    try:
        questions, answer_key = prepare(args.run_dir.resolve(), [p.resolve() for p in args.baseline_run], args.rivals_only)
        root = common.RESULTS / "runs"
        root.mkdir(parents=True, exist_ok=True)
        prefix = datetime.now().strftime("%Y%m%d-%H%M%S-blind-review-")
        out = Path(tempfile.mkdtemp(prefix=prefix, dir=root))
        write_pages(questions, answer_key, out)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"{out}\n{len(REVIEWERS)} HTML, {len(questions)} soru, {len(answer_key)} anonim yanıt.")


if __name__ == "__main__":
    main()
