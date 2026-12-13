"""Reproduce the published translation estimates without a key, model or private ratings."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import join_blind_scores as join  # noqa: E402
import translation_scores as scores  # noqa: E402


class TranslationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        prefix = ROOT / scores.PREFIX
        cls.text = Path(f"{prefix}-scores.csv").read_text(encoding="utf-8")
        cls.record = json.loads(Path(f"{prefix}-summary.json").read_text(encoding="utf-8"))
        cls.data = scores.parse_scores(cls.text)
        cls.result = scores.compute(cls.text)

    def test_reproduces_all_estimates_and_intervals(self):
        self.assertEqual(self.record, self.result)
        group = self.result["full_panel"]["both"]
        self.assertEqual(group["counts_1_to_5"], [11, 37, 70, 295, 661])
        self.assertEqual([round(r["overall"]["estimate"], 3) for r in group["models"].values()],
                         [4.457, 4.532, 4.362])
        self.assertEqual([round(a["estimate"], 3) for a in group["ordinal_alpha"].values()],
                         [0.032, 0.130, 0.024])

    def test_balanced_items_and_explicit_abstentions(self):
        self.assertEqual(self.data.shape, (30, 3, 4, 3))
        self.assertEqual(np.isnan(self.data[:15]).sum(), 0)
        self.assertEqual(np.isnan(self.data[15:]).sum(axis=(0, 2)).tolist(),
                         [[0, 1, 0], [0, 1, 0], [1, 2, 1]])
        self.assertEqual(self.result["full_panel"]["both"]["valid"], 1074)
        self.assertEqual(self.result["without_author"]["both"]["valid"], 810)
        self.assertTrue(np.isfinite(self.data[:, :, 1:]).all())

    def test_reject_incomplete_or_identifying_data(self):
        header, first, second, *tail = self.text.splitlines()
        for lines in ([header, second, first, *tail], [header, first, first, *tail],
                      [header, first, *tail], [header, first, second, *tail, first]):
            with self.assertRaises(ValueError):
                scores.parse_scores("\n".join(lines))
        for col, bad in enumerate(("tr_en", "display-order", "other", "person", "", "1.5", "6")):
            fields = first.split(",")
            fields[col] = bad
            with self.assertRaises(ValueError):
                scores.parse_scores(self.text.replace(first, ",".join(fields), 1))
        with self.assertRaises(ValueError):
            scores.parse_scores(self.text.replace(header, header + ",response_code", 1))

    def test_question_pairing_and_fixed_direction_sizes(self):
        weights = scores.bootstrap_weights()
        all_items = weights["both"]
        self.assertEqual(all_items.shape, (20001, 30))
        self.assertTrue((all_items[0] == 1).all())
        for side, block in zip(scores.DIRECTIONS, np.hsplit(all_items, 2)):
            np.testing.assert_array_equal(weights[side], block)
            self.assertTrue((block.sum(axis=1) == 15).all())
        # Explicitly duplicate the sampled source items, preserving all models and raters.
        for scope, subset in (("en_tr", self.data[:15]), ("tr_en", self.data[15:]), ("both", self.data)):
            for start, panel in enumerate(("full_panel", "without_author")):
                data = subset[:, :, start:]
                actual = scores.average_scores(data, weights[scope])
                agreement = [scores.ordinal_alpha(data[..., k], weights[scope])[0] for k in range(3)]
                for draw in (0, 1, 23, 1111):
                    copies = np.repeat(data, weights[scope][draw].astype(int), axis=0)
                    means = np.nanmean(copies, axis=(0, 2))
                    np.testing.assert_allclose(actual[draw, :, :3], means)
                    np.testing.assert_allclose(actual[draw, :, 3], means.mean(axis=1))
                    for k, column in enumerate(agreement):
                        answers = copies[..., k].reshape(-1, copies.shape[2])
                        groups = {i: row[np.isfinite(row)].astype(int).tolist() for i, row in enumerate(answers)}
                        alpha, n = join.ordinal_alpha(groups)
                        self.assertEqual(n, len(answers))
                        self.assertAlmostEqual(column[draw], alpha, places=12)
                for i, model in enumerate(scores.MODELS[1:], 1):
                    pair = self.result[panel][scope]["paired_differences"][f"{scores.MODELS[0]} - {model}"]
                    for j, metric in enumerate(scores.METRICS):
                        delta = actual[1:, 0, j] - actual[1:, i, j]
                        np.testing.assert_allclose(pair[metric]["ci95"], np.quantile(delta, [.025, .975]),
                                                   rtol=0, atol=1e-9)

    def test_agreement_by_model_against_scalar_scorer(self):
        for scope, subset in (("en_tr", self.data[:15]), ("tr_en", self.data[15:]), ("both", self.data)):
            for start, panel in enumerate(("full_panel", "without_author")):
                agreement = self.result[panel][scope]["ordinal_alpha_by_model"]
                for m, model in enumerate(scores.MODELS):
                    for k, criterion in enumerate(scores.CRITERIA):
                        values = subset[:, m, start:, k]
                        groups = {i: row[np.isfinite(row)].astype(int).tolist() for i, row in enumerate(values)}
                        alpha, units = join.ordinal_alpha(groups)
                        recorded = agreement[model][criterion]
                        self.assertEqual(units, recorded["answers"])
                        self.assertAlmostEqual(alpha, recorded["estimate"], places=9)
                        self.assertNotIn("defined_draws", recorded)

    def test_agreement_edge_cases(self):
        values = np.array([[[1, 1, 1]], [[5, 5, 5]], [[2, np.nan, np.nan]]])
        alpha, n = scores.ordinal_alpha(values, np.array([[1, 1, 1], [2, 0, 1]]))
        self.assertEqual(n, 2)
        self.assertAlmostEqual(alpha[0], 1)
        self.assertTrue(np.isnan(alpha[1]))  # single category in the pairable units
        self.assertIsNone(scores.estimate(alpha)["ci95"])

    def test_author_sensitivity(self):
        for scope in ("en_tr", "tr_en", "both"):
            def overall(panel):
                return [g["overall"]["estimate"] for g in self.result[panel][scope]["models"].values()]
            without = overall("without_author")
            self.assertEqual(without, self.result["leave_one_out_overall"][scope]["P1"])
            np.testing.assert_array_equal(np.argsort(overall("full_panel")), np.argsort(without))
        for panel in ("full_panel", "without_author"):
            for scope in ("en_tr", "tr_en", "both"):
                pairs = self.result[panel][scope]["paired_differences"]
                for model in scores.MODELS[1:]:
                    low, high = pairs[f"{scores.MODELS[0]} - {model}"]["overall"]["ci95"]
                    self.assertLess(low, 0)
                    self.assertGreater(high, 0)
            key = f"{scores.MODELS[0]} - {scores.MODELS[1]}"
            tr_en = self.result[panel]["tr_en"]["paired_differences"][key]
            self.assertLess(tr_en["adherence"]["ci95"][1], 0)
            self.assertGreater(tr_en["accuracy"]["ci95"][1], 0)


if __name__ == "__main__":
    unittest.main()
