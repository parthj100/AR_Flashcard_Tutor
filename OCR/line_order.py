"""
Put OCR text boxes into reading order: top line first, left to right.

EasyOCR returns boxes roughly top to bottom, but a word that sits a little
lower or higher than its neighbours (common in photos taken at an angle and
in handwriting) can come out after the rest of its line. In the pilot this
showed up as words moved to the end of the sentence:

  "James decides to birthday candles ... on candles? buy"

The fix does not change what was read, only the order:
  1. Go through boxes from top to bottom.
  2. A box joins an existing line when its vertical middle falls inside that
     line's band, or when it overlaps the band by at least half its own
     height. Otherwise it starts a new line.
  3. Lines are ordered top to bottom, boxes inside a line left to right.

A box is a dict with x1, y1, x2, y2 (pixels), as returned by the services.

Pix2Text groups its pieces (text and formulas) into lines itself, and can get
that wrong too. In the pilot it put the second line of a problem first:

  "the value of (p - 1)(q - 1)? p > 1 and q > 1 so that ... Given two real numbers"

reorder_segments() applies the same steps to Pix2Text's pieces, each of which
has its own box, and builds the lines again.
"""

from __future__ import annotations

from typing import Sequence, TypeVar

T = TypeVar("T")


def _box(item) -> dict:
    return item["bbox"] if isinstance(item, dict) else item.bbox


def reading_order(items: Sequence[T], min_overlap: float = 0.5) -> list[T]:
    """Return items sorted into reading order. Items carry a bbox (dict key or attribute)."""
    return [it for line in group_lines(items, min_overlap) for it in line]


def reorder_segments(lines: list[dict], min_overlap: float = 0.5) -> list[dict]:
    """Pix2Text lines rebuilt in reading order from their pieces.

    Each line has "segments" ({type, text, bbox, confidence}); the pieces are
    grouped into lines again, top to bottom and left to right. Readings saved
    before pieces had their own box fall back to ordering whole lines.
    """
    segs = [s for ln in lines for s in ln.get("segments") or []]
    if not segs or any("bbox" not in s for s in segs) or any(not ln.get("segments") for ln in lines):
        return reading_order(lines, min_overlap)
    out = []
    for group in group_lines(segs, min_overlap):
        boxes = [s["bbox"] for s in group]
        kinds = {s["type"] for s in group}
        out.append({
            "text": " ".join(f"${s['text']}$" if s["type"] == "math" else s["text"] for s in group),
            "confidence": min(s.get("confidence", 0.0) for s in group),
            "bbox": {"x1": min(b["x1"] for b in boxes), "y1": min(b["y1"] for b in boxes),
                     "x2": max(b["x2"] for b in boxes), "y2": max(b["y2"] for b in boxes)},
            "kind": kinds.pop() if len(kinds) == 1 else "mixed",
            "segments": group,
        })
    return out


def group_lines(items: Sequence[T], min_overlap: float = 0.5) -> list[list[T]]:
    """Items grouped into lines: lines top to bottom, items in a line left to right."""
    lines: list[dict] = []  # each: {"top", "bottom", "items"}
    for it in sorted(items, key=lambda it: (_box(it)["y1"] + _box(it)["y2"]) / 2):
        b = _box(it)
        mid = (b["y1"] + b["y2"]) / 2
        height = max(b["y2"] - b["y1"], 1e-6)
        best, best_overlap = None, 0.0
        for ln in lines:
            overlap = (min(b["y2"], ln["bottom"]) - max(b["y1"], ln["top"])) / height
            inside = ln["top"] <= mid <= ln["bottom"]
            if (inside or overlap >= min_overlap) and overlap > best_overlap:
                best, best_overlap = ln, overlap
        if best is None:
            lines.append({"top": b["y1"], "bottom": b["y2"], "items": [it]})
        else:
            best["items"].append(it)
            # The band follows the average of its boxes, so one tall box
            # (a fraction, a root sign) does not swallow the next line.
            n = len(best["items"])
            best["top"] += (b["y1"] - best["top"]) / n
            best["bottom"] += (b["y2"] - best["bottom"]) / n
    lines.sort(key=lambda ln: (ln["top"] + ln["bottom"]) / 2)
    return [sorted(ln["items"], key=lambda it: _box(it)["x1"]) for ln in lines]
