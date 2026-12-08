"""
Tests for benchmarks/uncertainty.py.

Run from the repo root:
  python3 -m unittest discover -s benchmarks -p "test_*.py" -v
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from uncertainty import (  # noqa: E402
    TOOLS, bootstrap, energy_per_correct, index, mcnemar_exact, newcombe_paired, paired, summary, wilson,
)


def row(pid, cond, tool, free, edits=0, chars=100, source="gsm8k"):
    return {"image": f"{cond}/{pid}", "problem_id": pid, "condition": cond, "tool": tool, "source": source,
            "critical_free": free, "critical_errors": 1 - free, "cer_edits": edits, "ref_chars": chars,
            "crit_number": 1 - free, "crit_decimal": 0, "crit_sign_operator": 0,
            "crit_fraction_exponent": 0, "crit_unit_currency": 0}


class TestWilson(unittest.TestCase):
    # Reference values from Newcombe (1998), Table I / statsmodels proportion_confint(method="wilson").
    def test_half(self):
        lo, hi = wilson(5, 10)
        self.assertAlmostEqual(lo, 0.2366, places=4)
        self.assertAlmostEqual(hi, 0.7634, places=4)

    def test_zero_stays_in_range(self):
        lo, hi = wilson(0, 13)
        self.assertEqual(lo, 0.0)
        self.assertAlmostEqual(hi, 0.2281, places=4)

    def test_all(self):
        lo, hi = wilson(30, 30)
        self.assertAlmostEqual(lo, 0.8865, places=4)
        self.assertEqual(hi, 1.0)

    def test_contains_estimate(self):
        for k in range(31):
            lo, hi = wilson(k, 30)
            self.assertLessEqual(lo, k / 30)
            self.assertGreaterEqual(hi, k / 30)


class TestMcNemar(unittest.TestCase):
    def test_no_discordant_pairs(self):
        self.assertEqual(mcnemar_exact(0, 0), 1.0)

    def test_balanced(self):
        self.assertEqual(mcnemar_exact(4, 4), 1.0)

    def test_known_value(self):
        # 8 vs 1: 2 * (1 + 9) / 512 = 0.0390625
        self.assertAlmostEqual(mcnemar_exact(8, 1), 0.0390625)
        self.assertAlmostEqual(mcnemar_exact(1, 8), 0.0390625)

    def test_one_sided_extreme(self):
        self.assertAlmostEqual(mcnemar_exact(6, 0), 2 / 64)


class TestNewcombePaired(unittest.TestCase):
    # Cells are (both fine, only first, only second, neither).
    def test_ratesci_example(self):
        # ratesci R package, paired_contrasts vignette: Fagerland et al. (2014) airway data, MOVER-NW.
        lo, hi = newcombe_paired(1, 1, 7, 12)
        self.assertAlmostEqual(lo, -0.5069, places=4)
        self.assertAlmostEqual(hi, -0.0256, places=4)

    def test_camis_example(self):
        # PHUSE CAMIS "CI for paired proportions" (SAS page), MOVER-W example.
        lo, hi = newcombe_paired(20, 15, 6, 5)
        self.assertAlmostEqual(lo, 0.002602, places=6)
        self.assertAlmostEqual(hi, 0.369943, places=6)

    def test_contains_estimate_and_symmetry(self):
        lo, hi = newcombe_paired(20, 4, 0, 6)
        self.assertTrue(lo <= 4 / 30 <= hi)
        lo2, hi2 = newcombe_paired(20, 0, 4, 6)
        self.assertAlmostEqual(lo, -hi2)
        self.assertAlmostEqual(hi, -lo2)


class TestBootstrap(unittest.TestCase):
    def test_constant_stat(self):
        self.assertEqual(bootstrap(range(10), lambda s: 3.0, reps=200), (3.0, 3.0))

    def test_repeatable(self):
        f = lambda s: sum(s) / len(s)  # noqa: E731
        self.assertEqual(bootstrap(range(30), f, reps=500), bootstrap(range(30), f, reps=500))

    def test_interval_covers_mean(self):
        lo, hi = bootstrap(range(30), lambda s: sum(s) / len(s), reps=2000)
        self.assertLess(lo, 14.5)
        self.assertGreater(hi, 14.5)

    def test_skips_empty_resamples(self):
        lo, hi = bootstrap(range(5), lambda s: None if 0 in s else 1.0, reps=200)
        self.assertEqual((lo, hi), (1.0, 1.0))


class TestPaired(unittest.TestCase):
    def setUp(self):
        a = [row(f"p{i}", "printed", "a", 1) for i in range(10)]
        b = [row(f"p{i}", "printed", "b", int(i < 4)) for i in range(10)]
        self.cells = index(a + b)

    def test_counts_and_difference(self):
        got = paired(self.cells[("a", "printed")], self.cells[("b", "printed")])
        self.assertEqual((got["n"], got["only_a"], got["only_b"]), (10, 6, 0))
        self.assertAlmostEqual(got["diff"], 0.6)
        self.assertAlmostEqual(got["p"], 2 / 64)
        lo, hi = got["ci"]
        self.assertTrue(0 < lo <= 0.6 <= hi <= 1)

    def test_only_shared_problems(self):
        extra = index([row("p0", "printed", "a", 1), row("p1", "printed", "a", 0), row("p1", "printed", "b", 1)])
        got = paired(extra[("a", "printed")], extra[("b", "printed")])
        self.assertEqual((got["n"], got["only_a"], got["only_b"]), (1, 0, 1))

    def test_duplicate_image_rejected(self):
        with self.assertRaises(ValueError):
            index([row("p0", "printed", "a", 1), row("p0", "printed", "a", 0)])


class TestEnergy(unittest.TestCase):
    def test_energy_per_correct(self):
        rows = []
        for i in range(20):
            for c in ("screen", "printed"):
                rows.append(row(f"p{i}", c, "slow", int(i < 10)))   # 50% critical-free
                rows.append(row(f"p{i}", c, "fast", 1))             # 100%
        energy = {"runs": {"slow": [{"joules_per_image": 10.0}] * 3, "fast": [{"joules_per_image": 2.0}] * 3}}
        text = "\n".join(energy_per_correct(index(rows), energy, {"slow": "slow", "fast": "fast"},
                                            conditions=("screen", "printed")))
        self.assertIn("| slow | slow | 10.0 J (10.0–10.0) | 50% | 20 J", text)
        self.assertIn("| fast | fast | 2.0 J (2.0–2.0) | 100% | 2 J (2–2)", text)
        self.assertIn("10.0× the energy", text)


class TestSummary(unittest.TestCase):
    def test_runs_on_small_set(self):
        rows = []
        for i in range(6):
            src = "math" if i < 2 else "gsm8k"
            for c in ("rendered", "rendered_blur", "screen", "printed"):
                for t in TOOLS:
                    rows.append(row(f"p{i}", c, t, int(t.startswith("pix2text") or i % 2), edits=i, source=src))
            for t in TOOLS:
                if i < 3:
                    rows.append(row(f"p{i}", "handwritten", t, 0, edits=50, source=src))
        text = summary(rows)
        self.assertIn("6/6 (100%, 61%–100%)", text)           # pix2text, Wilson for 6/6
        self.assertIn("the 3 problems with a handwritten photo", text)
        self.assertIn("McNemar p", text)

    def test_mathwriting_only(self):
        rows = [row(f"m{i}", "mathwriting", t, int(t.startswith("pix2text")), source="mathwriting")
                for i in range(5) for t in TOOLS]
        text = summary(rows)
        self.assertTrue(text.startswith("# MathWriting handwriting test with uncertainty"))
        self.assertIn("| MathWriting handwriting | 0/5 (0%, 0%–43%) | 0/5 (0%, 0%–43%) | 5/5 (100%, 57%–100%) "
                      "| 5/5 (100%, 57%–100%) |", text)
        self.assertIn("pix2text+order vs easyocr+order, MathWriting handwriting", text)
        self.assertIn("pix2text vs easyocr, MathWriting handwriting", text)
        self.assertNotIn("Word problems", text)
        self.assertNotIn("Typeset against photo", text)


if __name__ == "__main__":
    unittest.main()
