"""Draw the report's figures from the result files in the project repository.

Run from the report folder, with a Python that has matplotlib and Pillow:
  python make_figures.py
"""
import csv
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / "data" / "pilot"
OUT = HERE / "figures"
COLOR = {"easyocr+order": "#2a78d6", "pix2text+order": "#eb6834"}
NAME = {"easyocr+order": "EasyOCR", "pix2text+order": "Pix2Text"}
CONDS = ["rendered", "rendered_blur", "screen", "printed", "handwritten"]
CLAB = ["Typeset,\nsharp", "Typeset,\nblurred", "Photo of\nscreen", "Photo of\nprint", "Photo of\nhandwr."]
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e1e0d9"
plt.rcParams.update({"font.family": "Helvetica", "font.size": 8, "text.color": INK,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.edgecolor": "#c3c2b7", "pdf.fonttype": 42})

rows = [r for r in csv.DictReader((PILOT / "results/combined/scored.csv").open(encoding="utf-8"))
        if r["tool"] in COLOR]


def wilson(k, n, z=1.959964):
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0, c - h), min(1, c + h)


def clean(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    ax.set_axisbelow(True)


def accuracy():
    fig, axes = plt.subplots(1, 3, figsize=(6.9, 2.35), sharey=True)
    for ax, (title, src) in zip(axes, [("All problems (30)", None), ("Word problems (20)", "gsm8k"),
                                       ("Math-symbol problems (10)", "math")]):
        for j, t in enumerate(COLOR):
            for i, c in enumerate(CONDS):
                sel = [r for r in rows if r["tool"] == t and r["condition"] == c and src in (None, r["source"])]
                k, n = sum(int(r["critical_free"]) for r in sel), len(sel)
                lo, hi = wilson(k, n)
                x, p = i + (j - .5) * .42, k / n
                ax.bar(x, 100 * p, .38, color=COLOR[t], label=NAME[t] if i == 0 else None)
                ax.plot([x, x], [100 * lo, 100 * hi], color=INK2, lw=.9)
                ax.text(x, 100 * hi + 2, f"{100 * p:.0f}", ha="center", fontsize=6)
        ax.set_title(title, fontsize=8, pad=8)
        ax.set_xticks(range(5), CLAB, fontsize=5.6)
        ax.set_ylim(0, 112)
        ax.set_yticks(range(0, 101, 20))
        ax.grid(axis="y", color=GRID, lw=.6)
        clean(ax)
    axes[0].set_ylabel("Read with no critical error (%)")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=2, frameon=False,
               bbox_to_anchor=(.5, 1.08), fontsize=8)
    fig.tight_layout(w_pad=1)
    fig.savefig(OUT / "accuracy.pdf", bbox_inches="tight")


def cer_bins():
    bins = [(-1, 0, "0"), (0, .02, "0–2"), (.02, .05, "2–5"), (.05, .10, "5–10"), (.10, .30, "10–30"), (.30, 9, "over 30")]
    fig, ax = plt.subplots(figsize=(3.25, 2.1))
    for i, (lo, hi, lab) in enumerate(bins):
        sel = [r for r in rows if lo < float(r["cer"]) <= hi]
        k, n = sum(r["critical_free"] == "0" for r in sel), len(sel)
        print("CER bin", lab, k, n)
        ax.bar(i, 100 * k / n, .62, color="#2a78d6")
        ax.text(i, 100 * k / n + 2, f"{k}/{n}", ha="center", fontsize=7)
    ax.set_xticks(range(len(bins)), [b[2] for b in bins])
    ax.set_xlabel("Character error rate of the reading (%)")
    ax.set_ylabel("Has a critical error (%)")
    ax.set_ylim(0, 112)
    ax.set_yticks(range(0, 101, 20))
    ax.grid(axis="y", color=GRID, lw=.6)
    clean(ax)
    fig.tight_layout()
    fig.savefig(OUT / "cer_bins.pdf", bbox_inches="tight")


def confidence():
    low = {}
    for line in (PILOT / "results/combined/readings.jsonl").read_text("utf-8").splitlines():
        d = json.loads(line)
        boxes = [s for ln in d["lines"] for s in (ln.get("segments") or [ln])]
        low[d["photo_id"], d["model"] + "+order"] = min((b["confidence"] for b in boxes), default=0)
    import random
    rnd = random.Random(1)
    fig, ax = plt.subplots(figsize=(3.25, 2.0))
    ticks = []
    for i, t in enumerate(COLOR):
        for j, bad in enumerate((False, True)):
            y = 3 - (2 * i + j) - (.35 if i else 0)
            xs = [low[r["image"], t] for r in rows if r["tool"] == t and (r["critical_free"] == "0") == bad]
            ax.scatter(xs, [y + rnd.uniform(-.26, .26) for _ in xs], s=9, color=COLOR[t], alpha=.6, linewidths=0)
            ticks.append((y, f"{NAME[t]}, {'critical error' if bad else 'no critical error'} ({len(xs)})"))
        cut = {"easyocr+order": .5819, "pix2text+order": .9202}[t]
        ax.plot([cut, cut], [y - .45, y + 1.45], color=INK, lw=.9, ls="--")
    ax.set_yticks([a for a, _ in ticks], [b for _, b in ticks], fontsize=6.5)
    ax.set_xlabel("Lowest confidence in the reading")
    ax.set_xlim(-.02, 1.03)
    ax.grid(axis="x", color=GRID, lw=.6)
    clean(ax)
    fig.tight_layout()
    fig.savefig(OUT / "confidence.pdf", bbox_inches="tight")


def examples():
    pid = "gsm-0426"
    parts = [("rendered", f"{pid}.png", (.08, .33, .92, .67), "(a) Typeset, sharp"),
             ("rendered_blur", f"{pid}.png", (.08, .33, .92, .67), "(b) Typeset, blurred"),
             ("screen", f"{pid}_screen.jpg", (.02, .34, 1, .63), "(c) Photo of screen"),
             ("printed", f"{pid}_printed.jpg", (.05, 0, .95, 1), "(d) Photo of print"),
             ("handwritten", f"{pid}_handwritten.jpg", (.05, 0, .96, 1), "(e) Photo of handwriting")]
    fig = plt.figure(figsize=(6.9, 2.75))
    gs = fig.add_gridspec(2, 6, hspace=.22, wspace=.12)
    spots = [gs[0, 0:2], gs[0, 2:4], gs[0, 4:6], gs[1, 0:3], gs[1, 3:6]]
    for (cond, f, box, lab), spot in zip(parts, spots):
        im = Image.open(PILOT / "photos" / cond / f).convert("RGB")
        w, h = im.size
        im = im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
        im.thumbnail((1300, 1300))
        ax = fig.add_subplot(spot)
        ax.imshow(im)
        ax.set_xticks([]), ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color("#c3c2b7")
        ax.set_xlabel(lab, fontsize=8, color=INK)
    fig.savefig(OUT / "examples.pdf", bbox_inches="tight", dpi=300)


accuracy(); cer_bins(); confidence(); examples()
