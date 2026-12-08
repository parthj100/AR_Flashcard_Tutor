"""Tests for answer_test.py: finding and comparing final answers (no model needed)."""

import unittest
from fractions import Fraction

from answer_test import as_number, extract_answer, same_answer


class TestExtract(unittest.TestCase):
    def test_last_answer_line_wins(self):
        self.assertEqual(extract_answer("ANSWER: 3\nWait, no.\nANSWER: 18"), "18")

    def test_case_and_markdown(self):
        self.assertEqual(extract_answer("so the total is 18.\n**Answer:** $18"), "** $18")
        self.assertTrue(same_answer(extract_answer("**Answer:** $18"), "18"))

    def test_boxed_when_no_answer_line(self):
        self.assertEqual(extract_answer(r"The answer is \boxed{\frac{1}{9}}."), r"\frac{1}{9}")

    def test_nothing(self):
        self.assertEqual(extract_answer("I am not sure."), "")


class TestNumbers(unittest.TestCase):
    def test_money_and_commas(self):
        self.assertEqual(as_number("$1,000.00"), 1000)
        self.assertEqual(as_number("18 dollars"), 18)

    def test_fractions(self):
        self.assertEqual(as_number(r"\frac{1}{9}"), Fraction(1, 9))
        self.assertEqual(as_number("x = 1/3"), Fraction(1, 3))
        self.assertEqual(as_number("75%"), 75)

    def test_not_one_number(self):
        for s in ("x^2 - 10x + 41", "5 - 4i", "200π", r"\sqrt{2}", "2x", "3 and 4"):
            self.assertIsNone(as_number(s), s)


class TestSame(unittest.TestCase):
    def test_same(self):
        self.assertTrue(same_answer("18", "$18.00"))
        self.assertTrue(same_answer(r"\boxed{\frac{1}{9}}", "1/9"))
        self.assertTrue(same_answer("x^2 - 10x + 41", "x^2-10x+41"))
        self.assertTrue(same_answer("0.25", "1/4"))
        self.assertTrue(same_answer("$x^2 - 10x + 41$", "$x^{2} - 10x + 41$"))
        self.assertTrue(same_answer(r"$\frac{1}{9}$", r"$\cfrac{1} {9}$"))
        self.assertTrue(same_answer("There are no real solutions.", r"There is no real solution for \(x\)."))

    def test_different(self):
        self.assertFalse(same_answer("18", "63"))
        self.assertFalse(same_answer("x^2 - 10x + 41", "x^2 - 10x + 42"))

    def test_missing_answer_never_matches(self):
        self.assertFalse(same_answer("", ""))
        self.assertFalse(same_answer("18", ""))


if __name__ == "__main__":
    unittest.main()
