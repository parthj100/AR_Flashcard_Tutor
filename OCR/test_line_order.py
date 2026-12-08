"""
Tests for OCR/line_order.py.

Run from the repo root:
  python3 -m unittest discover -s OCR -p "test_*.py" -v
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from line_order import reading_order, reorder_segments  # noqa: E402


def box(text, x1, y1, x2, y2):
    return {"text": text, "bbox": {"x1": x1, "y1": y1, "x2": x2, "y2": y2}}


def text(items):
    return " ".join(i["text"] for i in reading_order(items))


class TestReadingOrder(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(reading_order([]), [])

    def test_already_ordered(self):
        items = [box("a", 0, 0, 50, 20), box("b", 60, 0, 100, 20), box("c", 0, 30, 50, 50)]
        self.assertEqual(text(items), "a b c")

    def test_word_sitting_lower_stays_in_its_line(self):
        # Pilot case: "buy" sat a few pixels low and came out last.
        items = [
            box("James decides to", 0, 0, 200, 30),
            box("birthday candles", 260, 2, 460, 32),
            box("for his 2 sons.", 0, 40, 200, 70),
            box("buy", 205, 8, 255, 38),
        ]
        self.assertEqual(text(items), "James decides to buy birthday candles for his 2 sons.")

    def test_slanted_line(self):
        # Each word a little lower than the one before, as in a tilted photo.
        items = [box(w, i * 100, i * 6, i * 100 + 90, i * 6 + 30) for i, w in enumerate("a b c d".split())]
        items += [box(w, i * 100, 60 + i * 6, i * 100 + 90, 90 + i * 6) for i, w in enumerate("e f g h".split())]
        self.assertEqual(text(list(reversed(items))), "a b c d e f g h")

    def test_tall_box_does_not_merge_two_lines(self):
        items = [
            box("x =", 0, 0, 60, 30),
            box("(tall fraction)", 70, -10, 200, 45),
            box("next line", 0, 50, 150, 80),
        ]
        self.assertEqual(text(items), "x = (tall fraction) next line")

    def test_objects_with_bbox_attribute(self):
        class Line:
            def __init__(self, t, b):
                self.text, self.bbox = t, b
        items = [Line("b", {"x1": 60, "y1": 0, "x2": 100, "y2": 20}),
                 Line("a", {"x1": 0, "y1": 1, "x2": 50, "y2": 21})]
        self.assertEqual([i.text for i in reading_order(items)], ["a", "b"])



def seg(kind, t, x1, y1, x2, y2):
    return {"type": kind, "text": t, "bbox": {"x1": x1, "y1": y1, "x2": x2, "y2": y2}, "confidence": 0.9}


def p2t_line(*segs):
    return {"text": "", "confidence": 0.9, "bbox": {}, "kind": "mixed", "segments": list(segs)}


class TestReorderSegments(unittest.TestCase):
    def test_pieces_on_the_wrong_line_are_regrouped(self):
        # Pilot case (math-alg-0480, screen): Pix2Text put the second line's pieces first,
        # in the same line as the end of the first line.
        lines = [
            p2t_line(seg("text", "the value of", 86, 770, 400, 848),
                     seg("math", "( p-1 ) ( q-1 ) ?", 410, 765, 760, 845),
                     seg("math", "p > 1", 760, 640, 900, 705),
                     seg("text", "so that", 910, 640, 1100, 705),
                     seg("math", r"\frac{1}{p}+\frac{1}{q}=1", 1110, 582, 1600, 720),
                     seg("text", "what is", 1610, 640, 1971, 705)),
            p2t_line(seg("text", "Given two real numbers", 117, 632, 746, 714)),
        ]
        out = reorder_segments(lines)
        self.assertEqual([ln["text"] for ln in out], [
            r"Given two real numbers $p > 1$ so that $\frac{1}{p}+\frac{1}{q}=1$ what is",
            "the value of $( p-1 ) ( q-1 ) ?$",
        ])
        self.assertEqual(out[0]["bbox"], {"x1": 117, "y1": 582, "x2": 1971, "y2": 720})
        self.assertEqual(out[1]["kind"], "mixed")

    def test_readings_without_piece_boxes_are_ordered_by_line(self):
        lines = [{"text": "second", "bbox": {"x1": 0, "y1": 50, "x2": 90, "y2": 80},
                  "segments": [{"type": "text", "text": "second"}]},
                 {"text": "first", "bbox": {"x1": 0, "y1": 0, "x2": 90, "y2": 30},
                  "segments": [{"type": "text", "text": "first"}]}]
        self.assertEqual([ln["text"] for ln in reorder_segments(lines)], ["first", "second"])

    def test_empty(self):
        self.assertEqual(reorder_segments([]), [])


if __name__ == "__main__":
    unittest.main()
