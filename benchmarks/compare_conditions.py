"""
Score the combined benchmark: the same problems typeset, photographed and
handwritten, read by the same tools.

Critical errors are counted by benchmarks/scoring.py: numbers and symbols are
compared in order, and "t0" for "to" is a spelling slip, not a wrong number.

Each tool is reported twice: as it comes, and put into reading order
(OCR/line_order.py): EasyOCR's word boxes, and Pix2Text's pieces, which it
sometimes groups into the wrong lines. The reordering is applied to the saved
boxes, so it needs no extra OCR run. (Pix2Text readings saved before its
pieces had their own box can only be reordered line by line.)

Reads   <kit>/results/combined/readings.jsonl   (from read_images.py)
Writes, in the same folder:
  scored.csv   one row per image and tool
  summary.md   the tables

Run:
  .venv/bin/python benchmarks/read_images.py
  .venv/bin/python benchmarks/compare_conditions.py

The MathWriting handwriting test is scored the same way, from its own kit:
  .venv/bin/python benchmarks/compare_conditions.py --kit data/mathwriting
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / "OCR")]

from latex_plain import latex_to_plain  # noqa: E402
from line_order import reading_order, reorder_segments  # noqa: E402
from scoring import CATEGORIES, score  # noqa: E402

CONDITIONS = ("rendered", "rendered_blur", "screen", "printed", "handwritten", "mathwriting")
LABEL = {"rendered": "Typeset, sharp", "rendered_blur": "Typeset, blurred", "screen": "Photo of screen",
         "printed": "Photo of print", "handwritten": "Photo of handwriting",
         "mathwriting": "MathWriting handwriting"}
TOOLS = ("easyocr", "easyocr+order", "pix2text", "pix2text+order")


def plain_text(lines: list[dict]) -> str:
    """One string to score; formulas are converted, plain text is left alone."""
    out = []
    for ln in lines:
        segs = ln.get("segments")
        out.append(" ".join(latex_to_plain(x["text"]) if x["type"] == "math" else x["text"] for x in segs)
                   if segs else ln["text"])
    return "\n".join(out)


def variants(reading: dict) -> list[tuple[str, list[dict]]]:
    """(tool, lines) for one saved reading, as it comes and in reading order."""
    out = [(reading["model"], reading["lines"])]
    if reading["model"] == "easyocr":
        out.append(("easyocr+order", reading_order(reading["lines"])))
    elif reading["model"] == "pix2text":
        out.append(("pix2text+order", reorder_segments(reading["lines"])))
    return out


def load_sources(path: Path) -> dict[str, str]:
    """problem_id -> "math", "gsm8k" or "mathwriting", from problems.jsonl."""
    rows = [json.loads(l) for l in path.read_text("utf-8").splitlines() if l]
    kind = {"MATH": "math", "MathWriting": "mathwriting"}
    return {r["id"]: kind.get(r["source"], "gsm8k") for r in rows}


def score_all(readings, sources, refs) -> list[dict]:
    rows = []
    for rd in readings:
        pid = rd["problem_id"]
        for tool, lines in variants(rd):
            text = plain_text(lines)
            got = score(refs[pid], text)
            rows.append({
                "image": rd["photo_id"], "problem_id": pid, "condition": rd["photo_type"],
                "source": sources[pid], "tool": tool, "seconds": rd["seconds"],
                "cer": round(got.cer, 4), "cer_edits": got.cer_edits, "ref_chars": got.ref_chars,
                "critical_errors": got.critical_count, "critical_free": int(got.critical_free),
                **{f"crit_{c}": n for c, n in got.category_counts().items()},
                "critical_detail": "; ".join(e.describe() for e in got.errors),
                "reference": refs[pid], "ocr_text": text,
            })
    return rows


def pick(rows, tool, condition, ids=None, source=None):
    return [r for r in rows if r["tool"] == tool and r["condition"] == condition
            and (ids is None or r["problem_id"] in ids) and (source is None or r["source"] == source)]


def share(sel) -> str:
    n = sum(r["critical_free"] for r in sel)
    return f"{n}/{len(sel)} ({n / len(sel):.0%})" if sel else "-"


def cer(sel) -> str:
    n = sum(r["ref_chars"] for r in sel)
    return f"{sum(r['cer_edits'] for r in sel) / n:.1%}" if n else "-"


def table(head, body) -> list[str]:
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head),
            *("| " + " | ".join(r) + " |" for r in body), ""]


def by_condition(rows, cell, conditions, **kw) -> list[str]:
    return table(["Images", *TOOLS],
                 [[LABEL[c], *(cell(pick(rows, t, c, **kw)) for t in TOOLS)] for c in conditions])


def summary(rows) -> str:
    conds = [c for c in CONDITIONS if any(r["condition"] == c for r in rows)]
    all_ids = {r["problem_id"] for r in rows}
    hand = {r["problem_id"] for r in rows if r["condition"] == "handwritten"}
    complete = [c for c in conds if {r["problem_id"] for r in rows if r["condition"] == c} == all_ids]
    partial = bool(hand) and hand != all_ids

    title = ("MathWriting handwriting test" if conds == ["mathwriting"]
             else "Combined benchmark: same problems, every image type")
    out = [f"# {title}", "",
           f"{len(all_ids)} problems, {len({r['image'] for r in rows})} images. Unless a table says otherwise, "
           "each cell is the share of images read with no critical errors.", "",
           f"## All {len(all_ids)} problems", ""]
    out += by_condition(rows, share, complete)
    if partial:
        n_math = len({r["problem_id"] for r in rows if r["problem_id"] in hand and r["source"] == "math"})
        out += [f"## Only the {len(hand)} problems that have a handwritten photo", "",
                f"{n_math} of these are math-symbol problems, so they are harder than the full set. "
                "Compare handwriting with this table, not the one above.", ""]
        out += by_condition(rows, share, conds, ids=hand)
    for source, label in (("gsm8k", "Word problems"), ("math", "Math-symbol problems")):
        if len({r["source"] for r in rows}) > 1 and any(r["source"] == source for r in rows):
            out += [f"## {label} only", ""] + by_condition(rows, share, complete, source=source)

    out += ["## Critical errors by type, all images", ""]
    out += table(["Type", *TOOLS], [[c.replace("_", " "), *(str(sum(r[f"crit_{c}"] for r in rows if r["tool"] == t))
                                                           for t in TOOLS)] for c in CATEGORIES])
    out += ["## Character error rate", ""] + by_condition(rows, cer, complete)
    if partial:
        out += [f"Same {len(hand)} problems as the handwritten photos:", ""] + by_condition(rows, cer, conds, ids=hand)

    body = []
    for c in ("screen", "printed", "handwritten"):
        for t in TOOLS:
            clean = {r["problem_id"]: r["critical_free"] for r in pick(rows, t, "rendered")}
            photo = {r["problem_id"]: r["critical_free"] for r in pick(rows, t, c)}
            ids = clean.keys() & photo.keys()
            if ids:
                n = lambda x, y: str(sum(clean[i] == x and photo[i] == y for i in ids))  # noqa: E731
                body.append([LABEL[c], t, str(len(ids)), n(1, 1), n(1, 0), n(0, 1), n(0, 0)])
    if body:
        out += ["## Same problem: sharp typeset image against photo", "",
                "Counts problems by whether each version was read with no critical errors.", ""]
        out += table(["Photo", "Tool", "Problems", "Both fine", "Only typeset fine", "Only photo fine", "Neither"],
                     body)
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Score the combined benchmark.")
    ap.add_argument("--kit", type=Path, default=ROOT / "data" / "pilot")
    args = ap.parse_args(argv)
    folder = args.kit / "results" / "combined"

    sources = load_sources(args.kit / "problems.jsonl")
    with (args.kit / "references.csv").open(newline="", encoding="utf-8-sig") as f:
        refs = {r["problem_id"]: r["reference"] for r in csv.DictReader(f)}
    readings = [json.loads(l) for l in (folder / "readings.jsonl").read_text("utf-8").splitlines() if l]
    rows = score_all(readings, sources, refs)

    with (folder / "scored.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    text = summary(rows)
    (folder / "summary.md").write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
