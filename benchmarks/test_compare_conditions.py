"""Tests for the combined benchmark's scoring.

  python -m unittest discover -s benchmarks -p "test_*.py"
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare_conditions import plain_text, score_all, summary, variants  # noqa: E402
from read_images import manifest_images  # noqa: E402


def line(text, x, y, **kw):
    return {"text": text, "confidence": 0.9, "kind": "text",
            "bbox": {"x1": x, "y1": y, "x2": x + 40, "y2": y + 20}, **kw}


def reading(pid, cond, model, lines):
    return {"photo_id": f"{cond}/{pid}", "problem_id": pid, "photo_type": cond, "model": model,
            "lines": lines, "seconds": 1.0}


class CompareConditions(unittest.TestCase):
    sources = {"a": "gsm8k", "b": "math"}
    refs = {"a": "8 pens and 3 cups", "b": "Find 1/3"}

    def test_easyocr_is_also_scored_in_reading_order(self):
        rd = reading("a", "printed", "easyocr", [line("3 cups", 100, 0), line("8 pens and", 0, 0)])
        self.assertEqual([t for t, _ in variants(rd)], ["easyocr", "easyocr+order"])
        rows = {r["tool"]: r for r in score_all([rd], self.sources, self.refs)}
        self.assertEqual(rows["easyocr"]["critical_free"], 0)  # words out of order
        self.assertEqual(rows["easyocr+order"]["critical_free"], 1)

    def test_pix2text_is_also_scored_in_reading_order(self):
        def seg(t, x, y):
            return {"type": "text", "text": t, "bbox": {"x1": x, "y1": y, "x2": x + 40, "y2": y + 20}}
        # Pix2Text put the second line first: its pieces carry their own boxes.
        rd = reading("a", "screen", "pix2text", [line("3 cups", 0, 40, segments=[seg("3 cups", 0, 40)]),
                                                 line("8 pens and", 0, 0, segments=[seg("8 pens and", 0, 0)])])
        self.assertEqual([t for t, _ in variants(rd)], ["pix2text", "pix2text+order"])
        rows = {r["tool"]: r for r in score_all([rd], self.sources, self.refs)}
        self.assertEqual(rows["pix2text"]["critical_free"], 0)
        self.assertEqual(rows["pix2text+order"]["critical_free"], 1)

    def test_formulas_are_converted_and_prices_are_not(self):
        segs = [{"type": "text", "text": "Find"}, {"type": "math", "text": r"\frac{1}{3}"}]
        rd = reading("b", "rendered", "pix2text", [line(r"Find $\frac{1}{3}$", 0, 0, segments=segs)])
        row = score_all([rd], self.sources, self.refs)[0]
        self.assertEqual((row["tool"], row["critical_free"]), ("pix2text", 1))
        self.assertEqual(plain_text([line("costs $3", 0, 0)]), "costs $3")

    def test_handwriting_is_compared_on_its_own_problems(self):
        full = [reading(p, c, "pix2text", [line(self.refs[p], 0, 0)])
                for p in "ab" for c in ("rendered", "printed")]
        hand = reading("a", "handwritten", "pix2text", [line("8 pens and 5 cups", 0, 0)])
        text = summary(score_all(full + [hand], self.sources, self.refs))
        self.assertIn("## Only the 1 problems that have a handwritten photo", text)
        self.assertNotIn("handwriting", text.split("## Only the")[0])
        self.assertIn("| Photo of handwriting | pix2text | 1 | 0 | 1 | 0 | 0 |", text)

    def test_mathwriting_kit_gets_its_own_summary(self):
        sources, refs = {"m": "mathwriting"}, {"m": "x^2 + 1 = 0"}
        rows = score_all([reading("m", "mathwriting", "pix2text", [line("x^2 + 1 = 0", 0, 0)]),
                          reading("m", "mathwriting", "easyocr", [line("x2 + 1 = 0", 0, 0)])], sources, refs)
        text = summary(rows)
        self.assertTrue(text.startswith("# MathWriting handwriting test"))
        self.assertIn("| MathWriting handwriting | 0/1 (0%) | 0/1 (0%) | 1/1 (100%) | 1/1 (100%) |", text)
        self.assertNotIn("Word problems", text)
        self.assertNotIn("typeset image against photo", text)

    def test_manifest_images(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "a_printed.jpg").touch()
            (d / "a.png").touch()
            m = d / "manifest.csv"
            m.write_text("image_id,problem_id,condition,path\na_printed,a,printed,a_printed.jpg\n"
                         "a_handwritten,a,handwritten,\na_synthetic,a,synthetic,a.png\n"
                         "a_rendered,a,rendered,a.png\n", encoding="utf-8")
            self.assertEqual([r["photo_id"] for r in manifest_images(m)], ["rendered/a", "printed/a_printed"])


if __name__ == "__main__":
    unittest.main()
