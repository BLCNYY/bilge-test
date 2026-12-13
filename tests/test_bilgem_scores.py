"""Offline checks for the public, text-free BİLGEM score files."""
from __future__ import annotations

import csv
import io
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import bilgem_scores as scores  # noqa: E402


def read_bundle(stem):
    ref = ROOT / "results" / "reference"
    text = (ref / f"{stem}-scores.csv").read_text(encoding="utf-8")
    selection = json.loads((ref / f"{stem}-selection.json").read_text(encoding="utf-8"))
    summary = json.loads((ref / f"{stem}-summary.json").read_text(encoding="utf-8"))
    return text, selection, summary


class ScoreChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text, cls.selection, cls.summary = read_bundle("bilgem-20261212-960")
        cls.lines = cls.text.splitlines()

    def test_initial_scores(self):
        result = scores.verify(self.text, self.selection, self.summary)
        for name, expected in (("primary", [63.74, 61.30, 60.12]),
                               ("alternative", [57.62, 55.57, 55.53])):
            actual = result[name]["macro_percent"]
            self.assertEqual([round(x, 2) for x in actual], expected)
        self.assertEqual(sum(t["n"] for t in result["primary"]["tasks"].values()), 960)

    def test_sensitivity_in_first_measurement(self):
        result = scores.verify(self.text, self.selection, self.summary)
        gemma = "Bilge-9B-base - gemma-2-9b"
        qwen = "Bilge-9B-base - Qwen3-8B-Base"
        for rule in ("primary", "alternative"):
            for t in ("bilgem_hellaswag_tr", "bilgem_piqa_tr"):
                self.assertGreater(result[rule]["tasks"][t]["pairs"][qwen]["ci95_pp"][0], 0)
        self.assertEqual(result["primary"]["tasks"]["bilgem_piqa_tr"]["pairs"][gemma]["delta_pp"], 6.25)
        self.assertLess(result["alternative"]["tasks"]["bilgem_piqa_tr"]["pairs"][gemma]["delta_pp"], 0)

    def test_numeric_fields_only(self):
        table = csv.reader(io.StringIO(self.text))
        self.assertEqual(next(table), scores.HEADER)
        for row in table:
            self.assertIn(row[0], scores.SIZES)
            self.assertEqual(len(row), 9)
            self.assertTrue(row[1].isdecimal() and row[2].isdecimal())
            self.assertTrue(set(row[3:]) <= {"0", "1"})

    def test_reject_incomplete_or_misordered_rows(self):
        h, a, b, *remaining = self.lines
        for lines in ([h, b, a, *remaining], [h, a, a, *remaining], self.lines[:-1], self.lines + [a]):
            with self.assertRaises(ValueError):
                scores.parse_scores("\n".join(lines), self.selection)

    def test_reject_unexpected_columns_and_values(self):
        for column, value in ((0, "unrecognized"), (1, "-1"), (2, "5"), (3, "2"), (4, "text")):
            parts = self.lines[1].split(",")
            parts[column] = value
            with self.assertRaises(ValueError):
                scores.parse_scores(self.text.replace(self.lines[1], ",".join(parts), 1), self.selection)
        with self.assertRaises(ValueError):
            scores.parse_scores(self.text.replace("index,", "index,text,", 1), self.selection)

    def test_reject_changed_score_for_either_rule(self):
        for column in (3, 4):
            parts = self.lines[1].split(",")
            parts[column] = str(1 - int(parts[column]))
            text = self.text.replace(self.lines[1], ",".join(parts), 1)
            with self.assertRaises(ValueError):
                scores.verify(text, self.selection, self.summary)

    def test_reject_changed_prompt_grouping(self):
        row = self.lines[2].split(",")
        row[2] = "0"
        changed = self.text.replace(self.lines[2], ",".join(row), 1)
        with self.assertRaises(ValueError):
            scores.verify(changed, self.selection, self.summary)


class FullScoreChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text, cls.selection, cls.summary = read_bundle("bilgem-20261212")
        cls.result = scores.verify(cls.text, cls.selection, cls.summary)

    def test_complete_splits_include_every_archived_score(self):
        initial, _, _ = read_bundle("bilgem-20261212-960")
        self.assertEqual(self.selection, {t: [[0, n]] for t, n in scores.SIZES.items()})
        self.assertEqual(len(self.text.splitlines()), 1 + 5883)
        self.assertTrue(set(initial.splitlines()).issubset(self.text.splitlines()))
        tasks = self.result["primary"]["tasks"].values()
        self.assertEqual([x["unique_prompts"] for x in tasks], [1171, 1545, 1809, 1319])

    def test_four_task_means(self):
        for rule, expected in (("primary", [59.19, 59.05, 60.75]),
                               ("alternative", [56.61, 56.37, 58.24])):
            self.assertEqual([round(x, 2) for x in self.result[rule]["macro_percent"]], expected)

    def test_full_paired_intervals(self):
        gemma = "Bilge-9B-base - gemma-2-9b"
        qwen = "Bilge-9B-base - Qwen3-8B-Base"
        for rule, data in self.result.items():
            with self.subTest(rule=rule):
                tasks = data["tasks"]
                for pair in (gemma, qwen):
                    self.assertGreater(tasks["bilgem_piqa_tr"]["pairs"][pair]["ci95_pp"][0], 0)
                    self.assertLess(tasks[scores.GSM]["pairs"][pair]["ci95_pp"][1], 0)
                hellaswag = tasks["bilgem_hellaswag_tr"]["pairs"]
                self.assertGreater(hellaswag[qwen]["ci95_pp"][0], 0)
                self.assertEqual(hellaswag[gemma]["delta_pp"] > 0, rule == "primary")
                self.assertLess(data["macro_pairs"][qwen]["ci95_pp"][1], 0)
                lower, upper = data["macro_pairs"][gemma]["ci95_pp"]
                self.assertLess(lower, 0)
                self.assertGreater(upper, 0)

    def test_gsm_scoring_changes_even_when_totals_agree(self):
        _, matrix = scores.parse_scores(self.text, self.selection)[scores.GSM]
        changed = (matrix[:, :, 0] != matrix[:, :, 1]).sum(axis=0)
        self.assertEqual(changed.tolist(), [3, 2, 2])
        self.assertEqual(matrix.sum(axis=0).tolist(), [[685, 684], [742, 740], [985, 985]])


if __name__ == "__main__":
    unittest.main()
