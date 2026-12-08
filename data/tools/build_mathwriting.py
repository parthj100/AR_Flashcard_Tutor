"""
Build the MathWriting handwriting test: real handwritten math expressions,
written by many people, drawn as images so the OCR tools can read them.

MathWriting [Gervais et al., 2024] stores each expression as pen strokes
(InkML) with its LaTeX label. We use the human-written TEST split only.

Download once (3.1 GB; only the test split is kept, about 100 MB):

  mkdir -p data/mathwriting/raw
  curl -L https://storage.googleapis.com/mathwriting_data/mathwriting-2024.tgz \\
      | tar -xzf - -C data/mathwriting/raw 'mathwriting-2024/test/*'

data/mathwriting/raw/ is git-ignored: the strokes are not redistributed.

Which expressions
-----------------
From the test split, human-written ink only, we leave out:
  - matrices and arrays (\\begin{...}): they cannot be written as one line
  - expressions with nothing the critical-error scorer checks (no number,
    sign, operator, fraction or power). On those, a tool could only fail by
    adding something, so they would make both tools look better.
Then --n expressions are drawn with a fixed seed (2026).

The reference is the dataset's normalized LaTeX label converted with
OCR/latex_plain.py, the same converter used on Pix2Text's output, so neither
tool gains or loses points for notation alone.

Drawing
-------
Strokes are drawn black on white, scaled so the ink is 256 px tall (or
narrower if it would be wider than 2048 px), with a 5 px pen and a 32 px
margin. This is clean digital ink, not a photo of paper.

Writes, in --out (default data/mathwriting):
  images/<sample_id>.png
  manifest.csv      condition "mathwriting", one row per image
  references.csv    problem_id, reference
  problems.jsonl    id, source, the original and normalized labels
  selection.json    how the sample was drawn, and how many were left out

Run:
  .venv/bin/python data/tools/build_mathwriting.py --n 300

After a change to OCR/latex_plain.py, redo only the references (same sample, no strokes needed):
  .venv/bin/python data/tools/build_mathwriting.py --refs-only
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import random
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "OCR"), str(ROOT / "benchmarks")]

from latex_plain import latex_to_plain  # noqa: E402
from scoring import quantity_tokens  # noqa: E402

SEED = 2026
INK_HEIGHT, MAX_WIDTH, PEN, MARGIN = 256, 2048, 5, 32

_ANN = re.compile(r'<annotation type="([^"]+)">(.*?)</annotation>', re.S)
_TRACE = re.compile(r"<trace(?:\s[^>]*)?>(.*?)</trace>", re.S)  # not <traceFormat>


def read_inkml(path: Path) -> tuple[dict[str, str], list[list[tuple[float, float]]]]:
    text = path.read_text("utf-8")
    ann = {k: html.unescape(v).strip() for k, v in _ANN.findall(text)}
    strokes = []
    for body in _TRACE.findall(text):
        pts = []
        for p in body.split(","):
            xy = p.split()
            if len(xy) >= 2:
                pts.append((float(xy[0]), float(xy[1])))
        if pts:
            strokes.append(pts)
    return ann, strokes


def draw(strokes: list[list[tuple[float, float]]]) -> Image.Image:
    xs = [x for s in strokes for x, _ in s]
    ys = [y for s in strokes for _, y in s]
    x0, y0 = min(xs), min(ys)
    w, h = max(max(xs) - x0, 1.0), max(max(ys) - y0, 1.0)
    k = min(INK_HEIGHT / h, MAX_WIDTH / w)
    im = Image.new("RGB", (round(w * k) + 2 * MARGIN, round(h * k) + 2 * MARGIN), "white")
    d = ImageDraw.Draw(im)
    r = PEN / 2
    for s in strokes:
        pts = [((x - x0) * k + MARGIN, (y - y0) * k + MARGIN) for x, y in s]
        if len(pts) > 1:
            d.line(pts, fill="black", width=PEN, joint="curve")
        for px, py in (pts[0], pts[-1]):  # round pen ends (and single dots)
            d.ellipse((px - r, py - r, px + r, py + r), fill="black")
    return im


def usable(label: str, reference: str) -> str | None:
    """Why an expression is left out, or None if it is kept."""
    if "\\begin" in label:
        return "matrix or array"
    if not quantity_tokens(reference):
        return "nothing the scorer checks"
    return None


def _ellipsis(ref: str) -> str:
    return re.sub(r"·( ?·){2,}", "...", ref)


def write_references(out: Path, refs: list[dict]) -> None:
    with (out / "references.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["problem_id", "reference"])
        w.writeheader()
        w.writerows(refs)


def refs_only(out: Path) -> int:
    """Redo references.csv from the labels in problems.jsonl, keeping the same sample.

    For when OCR/latex_plain.py changes: the references must go through the same
    converter as Pix2Text's output. Needs no strokes, and does not redraw the sample.
    """
    problems = [json.loads(l) for l in (out / "problems.jsonl").read_text("utf-8").splitlines() if l]
    with (out / "references.csv").open(newline="", encoding="utf-8") as fh:
        old = {r["problem_id"]: r["reference"] for r in csv.DictReader(fh)}
    refs = [{"problem_id": p["id"], "reference": _ellipsis(latex_to_plain(p["normalized_label"]))}
            for p in problems]
    write_references(out, refs)
    changed = [r["problem_id"] for r in refs if old.get(r["problem_id"]) != r["reference"]]
    print(f"Rewrote {out / 'references.csv'}: {len(changed)} of {len(refs)} references changed.")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Build the MathWriting handwriting test.")
    ap.add_argument("--raw", type=Path, default=ROOT / "data" / "mathwriting" / "raw" / "mathwriting-2024" / "test")
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "mathwriting")
    ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--refs-only", action="store_true",
                    help="only redo references.csv from problems.jsonl (after a converter change)")
    args = ap.parse_args(argv)
    if args.refs_only:
        return refs_only(args.out)

    files = sorted(args.raw.glob("*.inkml"))
    if not files:
        sys.exit(f"error: no .inkml files in {args.raw} (see the download step at the top of this file)")

    kept, left_out = [], {}
    for f in files:
        ann, strokes = read_inkml(f)
        if ann.get("inkCreationMethod") != "human" or not strokes:
            left_out["not human ink"] = left_out.get("not human ink", 0) + 1
            continue
        label = ann.get("normalizedLabel") or ann["label"]
        ref = latex_to_plain(label)
        why = usable(label, ref)
        if why:
            left_out[why] = left_out.get(why, 0) + 1
            continue
        # \cdot\cdot\cdot is an ellipsis, written "..." (REFERENCE_STYLE.md). Fixed after the check
        # above so the seeded sample is the one the published results were run on.
        ref = _ellipsis(ref)
        kept.append((ann.get("sampleId", f.stem), f, ann, label, ref, strokes))

    if len(kept) < args.n:
        sys.exit(f"error: only {len(kept)} usable expressions, asked for {args.n}")
    sample = sorted(random.Random(SEED).sample(kept, args.n), key=lambda k: k[0])

    img_dir = args.out / "images"
    img_dir.mkdir(parents=True, exist_ok=True)
    for old in img_dir.glob("*.png"):
        old.unlink()
    manifest, refs, problems = [], [], []
    for sid, _f, ann, label, ref, strokes in sample:
        pid = f"mw-{sid}"
        draw(strokes).save(img_dir / f"{sid}.png")
        manifest.append({"image_id": f"{pid}_mathwriting", "problem_id": pid, "shot": "",
                         "condition": "mathwriting", "split": "dev", "path": f"images/{sid}.png",
                         "device": "", "lighting": "", "angle": "", "writer": "", "notes": ""})
        refs.append({"problem_id": pid, "reference": ref})
        problems.append({"id": pid, "source": "MathWriting", "split": "test", "sample_id": sid,
                         "label": ann.get("label", ""), "normalized_label": label})

    with (args.out / "manifest.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(manifest[0]))
        w.writeheader()
        w.writerows(manifest)
    write_references(args.out, refs)
    (args.out / "problems.jsonl").write_text(
        "".join(json.dumps(p, ensure_ascii=False) + "\n" for p in problems), encoding="utf-8")
    (args.out / "selection.json").write_text(json.dumps({
        "dataset": "MathWriting 2024, test split", "seed": SEED, "n": args.n,
        "test_files": len(files), "usable": len(kept), "left_out": left_out,
        "drawing": {"ink_height_px": INK_HEIGHT, "max_width_px": MAX_WIDTH, "pen_px": PEN, "margin_px": MARGIN},
    }, indent=2) + "\n", encoding="utf-8")
    print(f"{args.n} of {len(kept)} usable expressions ({len(files)} test files; left out: {left_out}) -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
