"""Tests for confidence_check.py's scores, AUC and cut-offs."""

import unittest

from confidence_check import auc, average, boxes, cutoff, lowest

EASY = {"lines": [{"text": "James buys", "confidence": 0.9}, {"text": "63", "confidence": 0.2}]}
P2T = {"lines": [{"text": "x", "confidence": 0.5, "segments": [
    {"type": "text", "text": "If", "confidence": 0.99}, {"type": "math", "text": "x=6", "confidence": 0.4}]}]}


class TestScores(unittest.TestCase):
    def test_pieces_are_used_when_there_are_any(self):
        self.assertEqual(len(boxes(P2T)), 2)
        self.assertEqual(lowest(P2T), 0.4)

    def test_average_is_weighted_by_text_length(self):
        self.assertAlmostEqual(average(EASY), (0.9 * 10 + 0.2 * 2) / 12)

    def test_empty_reading_scores_zero(self):
        self.assertEqual(lowest({"lines": []}), 0.0)


class TestAuc(unittest.TestCase):
    def test_perfect_chance_and_ties(self):
        self.assertEqual(auc([(0.1, True), (0.2, True), (0.8, False), (0.9, False)]), 1.0)
        self.assertEqual(auc([(0.9, True), (0.1, False)]), 0.0)
        self.assertEqual(auc([(0.5, True), (0.5, False)]), 0.5)
        self.assertIsNone(auc([(0.5, True)]))

    def test_cutoff_catches_the_share_asked_for(self):
        items = [(0.1, True), (0.3, True), (0.6, True), (0.2, False), (0.7, False), (0.9, False)]
        cut, bad_flagged, bad, good_flagged, good = cutoff(items, 0.6)  # 2 of 3 bad readings
        self.assertEqual((bad_flagged, bad, good_flagged, good), (2, 3, 1, 3))
        self.assertGreater(cut, 0.3)
        self.assertLess(cut, 0.6)


if __name__ == "__main__":
    unittest.main()
