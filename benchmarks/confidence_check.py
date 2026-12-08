"""
Can the app tell when a reading is bad, from the OCR tool's own confidence?

Both tools give a confidence (0-1) for every box they read. For each image
this takes the lowest box confidence and the average (weighted by text
length), and asks how well each one separates readings with a critical error
from readings without one.

- AUC: the chance that a reading with a critical error has a lower score than
  one without. 0.5 is a coin toss, 1.0 is perfect. 95% interval from a
  bootstrap over problems (10,000 resamples, seed 2026).
- Flag rule: flag a reading when its lowest confidence is under a cut-off.
  The table shows the cut-off that catches a given share of the bad readings,
  and how many good readings it flags too.

Handwriting is almost always wrong and has low confidence, which makes flagging
look easy, so the AUC is also given without it.

Reads   <kit>/results/combined/readings.jsonl and scored.csv
Writes  <kit>/results/combined/confidence.md

Run:
  .venv/bin/python benchmarks/confidence_check.py
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

from uncertainty import bootstrap, table  # noqa: E402

TOOLS = {"easyocr+order": "easyocr", "pix2text+order": "pix2text"}
CATCH = (0.5, 0.8, 0.9)


def boxes(reading: dict) -> list[dict]:
    """Every box with its own confidence: Pix2Text's pieces, EasyOCR's boxes."""
    return [s for ln in reading["lines"] for s in (ln.get("segments") or [ln])]


def lowest(reading: dict) -> float:
    return min((b["confidence"] for b in boxes(reading)), default=0.0)


def average(reading: dict) -> float:
    bs = [b for b in boxes(reading) if b["text"]]
    n = sum(len(b["text"]) for b in bs)
    return sum(b["confidence"] * len(b["text"]) for b in bs) / n if n else 0.0


def auc(items: list[tuple[float, bool]]) -> float | None:
    """P(score of a bad reading < score of a good one), ties count half. items: (score, bad)."""
    bad = [s for s, b in items if b]
    good = [s for s, b in items if not b]
    if not bad or not good:
        return None
    return sum((x < y) + 0.5 * (x == y) for x in bad for y in good) / (len(bad) * len(good))


def cutoff(items: list[tuple[float, bool]], share: float) -> tuple[float, int, int, int, int]:
    """Smallest cut-off that flags at least `share` of the bad readings.

    Returns (cut-off, bad flagged, bad, good flagged, good); a reading is flagged
    when its score is below the cut-off.
    """
    bad = sorted(s for s, b in items if b)
    good = [s for s, b in items if not b]
    k = max(1, -(-len(bad) * share // 1))  # ceil
    cut = bad[int(k) - 1] + 1e-9
    return (cut, sum(s < cut for s in bad), len(bad), sum(s < cut for s in good), len(good))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Does OCR confidence flag critical errors?")
    ap.add_argument("--kit", type=Path, default=ROOT / "data" / "pilot")
    args = ap.parse_args(argv)
    folder = args.kit / "results" / "combined"
    readings = {(r["photo_id"], r["model"]): r
                for r in map(json.loads, (folder / "readings.jsonl").read_text("utf-8").splitlines())}
    with (folder / "scored.csv").open(newline="", encoding="utf-8") as fh:
        scored = [r for r in csv.DictReader(fh) if r["tool"] in TOOLS]

    def items(tool, score, keep=lambda r: True, ids=None):
        sel = [r for r in scored if r["tool"] == tool and keep(r)]
        if ids is not None:
            by = {}
            for r in sel:
                by.setdefault(r["problem_id"], []).append(r)
            sel = [r for p in ids for r in by.get(p, [])]
        return [(score(readings[(r["image"], TOOLS[tool])]), r["critical_free"] == "0") for r in sel]

    ids = sorted({r["problem_id"] for r in scored})
    groups = (("All images", lambda r: True), ("Without handwriting", lambda r: r["condition"] != "handwritten"))
    body = []
    for tool in TOOLS:
        for label, keep in groups:
            line = [tool, label, str(sum(b for _, b in items(tool, lowest, keep))) + f"/{len(items(tool, lowest, keep))}"]
            for score in (lowest, average):
                point = auc(items(tool, score, keep))
                lo, hi = bootstrap(ids, lambda s, t=tool, f=score, k=keep: auc(items(t, f, k, s)))
                line.append(f"{point:.2f} ({lo:.2f}–{hi:.2f})")
            body.append(line)

    flags = []
    for tool in TOOLS:
        for share in CATCH:
            cut, bf, bn, gf, gn = cutoff(items(tool, lowest), share)
            flags.append([tool, f"{share:.0%}", f"{cut:.2f}", f"{bf}/{bn}", f"{gf}/{gn} ({gf / gn:.0%})"])

    out = ["# Can OCR confidence flag a bad reading?", "",
           "A reading is bad if the scorer found a critical error in it. See `benchmarks/confidence_check.py`.", "",
           "## How well confidence separates bad from good readings (AUC, 95% interval)", "",
           "0.5 is a coin toss, 1.0 is perfect.", ""]
    out += table(["Tool", "Images", "Bad readings", "Lowest confidence", "Average confidence"], body)
    out += ["## Flag a reading when its lowest confidence is under a cut-off (all images)", "",
            "The cut-offs are picked on these same readings, so on new photos they would do a bit worse.", ""]
    out += table(["Tool", "Catch at least", "Cut-off", "Bad readings flagged", "Good readings flagged too"], flags)
    text = "\n".join(out)
    (folder / "confidence.md").write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
