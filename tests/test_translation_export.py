"""Exercise a shuffled, synthetic blind review and verify the public/private boundary."""
from __future__ import annotations

import csv
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_blind_review as build  # noqa: E402
import export_translation_scores as export  # noqa: E402
import join_blind_scores as join  # noqa: E402
import translation_scores as scores  # noqa: E402


class ReviewExport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        out = Path(temp.name)
        cls.sources = {}
        inputs, key = [], []
        for direction in scores.DIRECTIONS:
            prompt_set = "translation_" + direction
            prompts = ROOT / "prompts" / f"{prompt_set}.jsonl"
            for row in map(json.loads, prompts.read_text(encoding="utf-8").splitlines()):
                answers = []
                for m, model in enumerate(scores.MODELS):
                    code = f"private-code-{len(key):03d}"
                    text = f"example-{row['id']}-{m}"
                    answers.append({"code": code, "text": text})
                    key.append((code, model, "translate_27b", "test-run"))
                    cls.sources["test-run", prompt_set, row["id"], model] = row["source"], text
                inputs.append({"kind": "Çeviri", "direction": prompt_set, "prompt": row["source"],
                               "answers": answers})
        build.write_pages(inputs, key, out)
        cls.pages = sorted(out.glob("puanlama-*.html"))
        cls.joined = out / "private" / "joined.csv"
        assert len(cls.pages) == 4
        score_files = []
        for i, page in enumerate(cls.pages, 1):
            data = export.read_page(page)
            assert (data["slug"], data["reviewer"]) == (f"p{i}", f"P{i}")
            score_path = out / "private" / f"ratings-{i}.csv"
            with score_path.open("w", encoding="utf-8-sig", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["puanlayici", "soru_no", join.CODE, *join.CRITERIA])
                for position, q in enumerate(data["questions"], 1):
                    for answer in q["answers"]:
                        writer.writerow([data["reviewer"], position, answer["code"], i, 5, 3])
            score_files.append(str(score_path))
        # Input file order is deliberately different from P1–P4.
        argv = ["join", *reversed(score_files), str(out / "private" / "bilge-model-anahtari.csv")]
        with cls.joined.open("w", encoding="utf-8", newline="") as joined, \
                patch.object(sys, "argv", argv), patch.object(sys, "stdout", joined), \
                patch.object(sys, "stderr", io.StringIO()):
            join.main()

    def test_no_private_fields_and_correct_rater_order(self):
        with patch.object(export, "source_answers", return_value=self.sources):
            text = export.export(self.joined, self.pages)
        data = scores.parse_scores(text)
        for i in range(4):
            self.assertTrue((data[:, :, i, 0] == i + 1).all())
        for field in ("private-code", "test-run", "example-", "soru_no", "puanlayici", "yanit_kodu"):
            self.assertNotIn(field, text)

    def test_reject_missing_or_repeated_review_and_wrong_generation(self):
        with patch.object(export, "source_answers", return_value=self.sources):
            with self.assertRaises(ValueError):
                export.export(self.joined, self.pages[:-1])
            with self.assertRaises(ValueError):
                export.export(self.joined, [self.pages[0], *self.pages[:3]])
        with patch.object(export, "source_answers", return_value={}):
            with self.assertRaises(ValueError):
                export.export(self.joined, self.pages)

    def test_reject_wrong_display_number_or_response_code(self):
        text = self.joined.read_text(encoding="utf-8")
        other = self.joined.with_name("altered.csv")
        for damaged in (text.replace(",1,private-code-", ",2,private-code-", 1),
                        text.replace("private-code-", "foreign-", 1),
                        "\n".join(text.splitlines()[:-1])):
            other.write_text(damaged, encoding="utf-8")
            with patch.object(export, "source_answers", return_value=self.sources), self.assertRaises(ValueError):
                export.export(other, self.pages)


if __name__ == "__main__":
    unittest.main()
