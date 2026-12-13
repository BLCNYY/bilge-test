#!/usr/bin/env python3
"""Kör puan CSV'lerini özel anahtarla eşler. Birleşik CSV stdout'a yazılır."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from itertools import combinations
from statistics import mean
import sys
from pathlib import Path

CODE = "yanit_kodu"
KEY_FIELDS = ("model", "grup", "kaynak_kosu")
CRITERIA = {"dogruluk": "Doğruluk", "turkce_akicilik": "Akıcılık", "talimata_uyum": "Soruya uyum"}


def read_rows(path, required):
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames or []
        if len(columns) != len(set(columns)) or not set(required).issubset(columns):
            raise ValueError(f"{path.name}: Beklenen CSV sütunları: {', '.join(required)}")
        rows = list(reader)
    if any(None in row or None in row.values() for row in rows):
        raise ValueError(f"{path.name}: Başlık ile uyuşmayan CSV satırı var.")
    return columns, rows


def score_value(value):
    if value.strip().upper() in ("", "NA"):
        return None
    if value.strip() in ("1", "2", "3", "4", "5"):
        return int(value)
    raise ValueError("Puan, 1–5 arasında bir tam sayı veya NA olmalı.")


def ordinal_alpha(values_by_answer):
    paired = [values for values in values_by_answer.values() if len(values) >= 2]
    margins = Counter(value for values in paired for value in values)
    total = sum(margins.values())
    if len(margins) < 2:
        return None, len(paired)

    def distance(a, b):
        low, high = sorted((a, b))
        return (sum(margins[i] for i in range(low, high + 1)) - (margins[a] + margins[b]) / 2) ** 2

    # Count unordered pairs on both sides; their common factor of two cancels.
    observed = sum(sum(distance(a, b) for a, b in combinations(values, 2)) / (len(values) - 1)
                   for values in paired)
    expected = sum(margins[a] * margins[b] * distance(a, b) for a, b in combinations(margins, 2)) / (total - 1)
    return 1 - observed / expected, len(paired)


def summary(rows):
    by_model = defaultdict(lambda: defaultdict(list))
    by_criterion = defaultdict(lambda: defaultdict(list))
    for row in rows:
        model_scores = by_model[row["model"]]
        for criterion in CRITERIA:
            value = score_value(row[criterion])
            if value is not None:
                model_scores[criterion].append(value)
                by_criterion[criterion][row[CODE]].append(value)

    labels = " | ".join(CRITERIA.values())
    lines = ["# Kör puanlama sonuçları", "",
             f"{len({row['puanlayici'] for row in rows})} puanlayıcı, {len(rows)} yanıt kaydı.", "",
             "Genel puan, puanı olan ölçüt ortalamalarının ortalamasıdır. Parantezde geçerli puan sayısı yer alır.",
             "Değerlendiremiyorum (NA) değerleri hesaplamalara katılmaz.", "",
             f"| Model | Genel | {labels} |", "|---|---:|---:|---:|---:|"]
    for model, scores in sorted(by_model.items()):
        averages = {key: mean(values) for key, values in scores.items() if values}
        overall = f"{mean(averages.values()):.3f}" if averages else "—"
        cells = [f"{averages[key]:.3f} ({len(scores[key])})" if key in averages else "— (0)" for key in CRITERIA]
        lines.append(f"| {model} | {overall} | " + " | ".join(cells) + " |")

    lines += ["", "## Puanlayıcılar arası uyum", "",
              "Sıralı Krippendorff α, aynı yanıt koduna en az iki geçerli puan veren kayıtları kullanır.",
              "Beklenen uyuşmazlık sıfırsa veya eşleşen puan yoksa α hesaplanamaz.", "",
              "| Ölçüt | α | En az iki puanı olan yanıt |", "|---|---:|---:|"]
    for criterion, label in CRITERIA.items():
        alpha, count = ordinal_alpha(by_criterion[criterion])
        value = f"{alpha:.3f}" if alpha is not None else "—"
        lines.append(f"| {label} | {value} | {count} |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scores", type=Path, nargs="+", help="Puanlayıcılardan gelen CSV dosyaları")
    parser.add_argument("key", type=Path, help="Yalnızca oturumu düzenleyende kalan model anahtarı")
    parser.add_argument("--summary", type=Path, help="Ortalama ve uyum raporu. Varsayılan çıktı stderr.")
    args = parser.parse_args()
    try:
        _, key_rows = read_rows(args.key, (CODE, *KEY_FIELDS))
        by_code = {}
        for row in key_rows:
            code = row[CODE]
            if not code or code in by_code or any(not row[field] for field in KEY_FIELDS):
                raise ValueError("Anahtarda boş veya yinelenen bir eşleme var.")
            by_code[code] = {field: row[field] for field in KEY_FIELDS}

        columns, rows, reviewers = None, [], set()
        for path in args.scores:
            fields, scores = read_rows(path, (CODE, "puanlayici", *CRITERIA))
            if set(KEY_FIELDS).intersection(fields) or (columns is not None and fields != columns):
                raise ValueError("Puan CSV başlıkları birbiriyle uyuşmuyor.")
            columns = fields
            names = {row["puanlayici"].strip() for row in scores}
            if len(names) != 1 or "" in names or reviewers.intersection(names):
                raise ValueError("Her CSV bir farklı puanlayıcıya ait ve dolu olmalı.")
            reviewers.update(names)
            codes = {row[CODE] for row in scores}
            if len(codes) != len(scores):
                raise ValueError("Bir puanlayıcı aynı yanıta birden çok kayıt gönderdi.")
            missing = codes - by_code.keys()
            if missing:
                raise ValueError(f"Puan CSV'sindeki {len(missing)} kod bu anahtarda bulunamadı.")
            rows.extend(row | by_code[row[CODE]] for row in scores)

        report = summary(rows)
        if args.summary:
            with args.summary.open("x", encoding="utf-8") as output:
                output.write(report)
        else:
            sys.stderr.write(report)
    except (OSError, UnicodeError, ValueError, csv.Error) as error:
        parser.error(str(error))

    writer = csv.DictWriter(sys.stdout, [*columns, *KEY_FIELDS])
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
