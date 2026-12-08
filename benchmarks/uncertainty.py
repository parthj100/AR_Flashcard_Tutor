"""
Add uncertainty to the combined benchmark: a 95% interval on every number and
a paired test on every comparison.

Reads   data/pilot/results/combined/scored.csv   (from compare_conditions.py)
Writes  data/pilot/results/combined/summary_ci.md
        benchmarks/figures/critical_free_ci.png

Run:
  .venv/bin/python benchmarks/uncertainty.py
  .venv/bin/python benchmarks/uncertainty.py --energy benchmarks/results/energy_pilot.json

The MathWriting handwriting test (one image per expression) works the same way;
its summary and graph go next to its own results:
  .venv/bin/python benchmarks/uncertainty.py --scored data/mathwriting/results/combined/scored.csv

What is used where
------------------
- Critical-free rate (k of n images): Wilson 95% interval. Unlike the
  textbook p ± 1.96·SE, it stays inside 0-100% and behaves at 0/13 or 30/30.
- Comparisons on the same problems (model A vs model B, typeset vs photo):
  exact McNemar test on the problems where only one side was critical-free,
  plus Newcombe's (1998, method 10) 95% interval on the difference in rates.
  The bootstrap is not used here: with few discordant problems it gives
  intervals that are too narrow.
- Character error rate and error counts: bootstrap 95% interval.
- Energy per correct reading (with --energy): bootstrap over problems for the
  critical-free rate, combined with a random measurement round each time.

Every bootstrap resamples PROBLEMS, not images. One problem appears as up to
five images (typeset, blurred, screen, print, handwriting), and those readings
are not independent: an easy problem is easy in every form. Resampling images
would make the intervals look narrower than they are.

p-values are not corrected for multiple comparisons; with this many tests,
treat a single p just under 0.05 with care.

Standard library only, apart from matplotlib for the graph.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from math import comb, sqrt
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

CONDITIONS = ("rendered", "rendered_blur", "screen", "printed", "handwritten", "mathwriting")
LABEL = {"rendered": "Typeset, sharp", "rendered_blur": "Typeset, blurred", "screen": "Photo of screen",
         "printed": "Photo of print", "handwritten": "Photo of handwriting",
         "mathwriting": "MathWriting handwriting"}
PHOTOS = ("screen", "printed", "handwritten")
TOOLS = ("easyocr", "easyocr+order", "pix2text", "pix2text+order")
CATEGORIES = ("number", "decimal", "sign_operator", "fraction_exponent", "unit_currency")

REPS = 10_000
SEED = 2026
Z = 1.959964  # 95%


# --- Statistics ------------------------------------------------------------------

def wilson(k: int, n: int, z: float = Z) -> tuple[float, float]:
    """Wilson score interval for k successes out of n."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, centre - half), min(1.0, centre + half))


def mcnemar_exact(b: int, c: int) -> float:
    """Two-sided exact McNemar p-value from the two discordant counts.

    b = pairs where only the first side succeeded, c = only the second.
    Under "no difference" each discordant pair is a fair coin flip.
    """
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def newcombe_paired(both: int, only_a: int, only_b: int, neither: int, z: float = Z) -> tuple[float, float]:
    """95% interval for p_a - p_b on paired yes/no data (Newcombe 1998, method 10).

    Built from the two Wilson intervals and the correlation between the pairs.
    Used instead of the bootstrap for paired differences: with only a few
    discordant pairs (e.g. 4 vs 0) the bootstrap interval is too narrow and
    can exclude 0 when the exact McNemar test says the difference could be chance.
    """
    n = both + only_a + only_b + neither
    if n == 0:
        return (0.0, 0.0)
    pa, pb = (both + only_a) / n, (both + only_b) / n
    la, ua = wilson(both + only_a, n, z)
    lb, ub = wilson(both + only_b, n, z)
    denom = (both + only_a) * (only_b + neither) * (both + only_b) * (only_a + neither)
    b = both * neither - only_a * only_b
    # Newcombe's corrected correlation: a small positive association (0 <= b <= n/2) counts as none
    c = b - n / 2 if b > n / 2 else (0.0 if b >= 0 else b)
    phi = c / sqrt(denom) if denom else 0.0
    diff = pa - pb
    lower = (pa - la) ** 2 - 2 * phi * (pa - la) * (ub - pb) + (ub - pb) ** 2
    upper = (ua - pa) ** 2 - 2 * phi * (ua - pa) * (pb - lb) + (pb - lb) ** 2
    return (max(-1.0, diff - sqrt(max(lower, 0.0))), min(1.0, diff + sqrt(max(upper, 0.0))))


def bootstrap(ids, stat, reps: int = REPS, seed: int = SEED) -> tuple[float, float]:
    """Percentile 95% interval of stat(resampled ids), resampling ids with replacement.

    stat gets a list of ids (repeats allowed) and returns a number, or None
    when the resample has nothing to measure; those resamples are skipped.
    """
    ids = sorted(ids)
    rng = random.Random(seed)
    vals = sorted(v for v in (stat(rng.choices(ids, k=len(ids))) for _ in range(reps)) if v is not None)
    if not vals:
        return (float("nan"), float("nan"))
    return (_quantile(vals, 0.025), _quantile(vals, 0.975))


def _quantile(sorted_vals, q):
    i = q * (len(sorted_vals) - 1)
    lo = int(i)
    hi = min(lo + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (i - lo)


# --- Data --------------------------------------------------------------------------

def load(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in ("cer_edits", "ref_chars", "critical_errors", "critical_free", *(f"crit_{c}" for c in CATEGORIES)):
            r[k] = int(r[k])
    return rows


def index(rows) -> dict:
    """(tool, condition) -> {problem_id: row}. One image per problem and condition."""
    out: dict = {}
    for r in rows:
        cell = out.setdefault((r["tool"], r["condition"]), {})
        if r["problem_id"] in cell:
            raise ValueError(f"two images for {r['problem_id']} / {r['condition']} / {r['tool']}")
        cell[r["problem_id"]] = r
    return out


# --- Cells -------------------------------------------------------------------------

def pct(x: float) -> str:
    return f"{x:.0%}"


def rate_cell(cell: dict, ids=None) -> str:
    sel = [cell[i] for i in (ids if ids is not None else cell) if i in cell]
    if not sel:
        return "-"
    k, n = sum(r["critical_free"] for r in sel), len(sel)
    lo, hi = wilson(k, n)
    return f"{k}/{n} ({pct(k / n)}, {pct(lo)}–{pct(hi)})"


def cer_of(cell: dict, ids) -> float | None:
    chars = sum(cell[i]["ref_chars"] for i in ids if i in cell)
    return sum(cell[i]["cer_edits"] for i in ids if i in cell) / chars if chars else None


def cer_cell(cell: dict, ids=None) -> str:
    ids = [i for i in (ids if ids is not None else cell) if i in cell]
    if not ids:
        return "-"
    lo, hi = bootstrap(ids, lambda s: cer_of(cell, s))
    return f"{cer_of(cell, ids):.1%} ({lo:.1%}–{hi:.1%})"


def paired(a: dict, b: dict, ids=None) -> dict:
    """Compare two cells on the problems both have: rate difference a - b, CI and McNemar p."""
    common = sorted((a.keys() & b.keys()) if ids is None else (a.keys() & b.keys() & set(ids)))
    fa = {i: a[i]["critical_free"] for i in common}
    fb = {i: b[i]["critical_free"] for i in common}
    both = sum(fa[i] and fb[i] for i in common)
    only_a = sum(fa[i] and not fb[i] for i in common)
    only_b = sum(fb[i] and not fa[i] for i in common)
    neither = len(common) - both - only_a - only_b
    return {"n": len(common), "only_a": only_a, "only_b": only_b,
            "diff": (only_a - only_b) / len(common) if common else 0.0,
            "ci": newcombe_paired(both, only_a, only_b, neither), "p": mcnemar_exact(only_a, only_b)}


def p_text(p: float) -> str:
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def paired_row(label: str, cmp: dict) -> list[str]:
    lo, hi = cmp["ci"]
    return [label, str(cmp["n"]), str(cmp["only_a"]), str(cmp["only_b"]),
            f"{cmp['diff'] * 100:+.0f} pts ({lo * 100:+.0f} to {hi * 100:+.0f})", p_text(cmp["p"])]


def table(head, body) -> list[str]:
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head),
            *("| " + " | ".join(r) + " |" for r in body), ""]


# --- Energy -------------------------------------------------------------------------

def energy_per_correct(cells: dict, energy: dict, tools: dict, conditions=PHOTOS) -> list[str]:
    """Joules per critical-free reading, with a 95% interval.

    tools maps the energy file's model name to the scored tool whose accuracy is
    used, e.g. {"easyocr": "easyocr+order"} (reading order is applied after OCR,
    so it adds no measurable energy).
    """
    rounds = {m: [r["joules_per_image"] for r in energy["runs"][m]] for m in tools}
    images = {m: [(c, i) for c in conditions for i in cells[(t, c)]] for m, t in tools.items()}
    ids = sorted({i for keys in images.values() for _, i in keys})

    def rate(m, sample):
        weight = {}
        for i in sample:
            weight[i] = weight.get(i, 0) + 1
        n = sum(weight.get(i, 0) for _, i in images[m])
        k = sum(weight.get(i, 0) * cells[(tools[m], c)][i]["critical_free"] for c, i in images[m])
        return k / n if n else None

    point = {m: median(rounds[m]) / rate(m, ids) for m in tools}
    rng = random.Random(SEED)
    draws = {m: [] for m in tools}
    ratio = []
    for _ in range(REPS):
        sample = rng.choices(ids, k=len(ids))
        one = {}
        for m in tools:
            r = rate(m, sample)
            one[m] = rng.choice(rounds[m]) / r if r else None
            if one[m] is not None:
                draws[m].append(one[m])
        a, b = list(tools)
        if one[a] is not None and one[b]:
            ratio.append(one[a] / one[b])

    body = []
    for m, t in tools.items():
        lo, hi = _quantile(sorted(draws[m]), 0.025), _quantile(sorted(draws[m]), 0.975)
        body.append([m, t, f"{median(rounds[m]):.1f} J ({min(rounds[m]):.1f}–{max(rounds[m]):.1f})",
                     pct(rate(m, ids)), f"{point[m]:.0f} J ({lo:.0f}–{hi:.0f})"])
    a, b = list(tools)
    ratio.sort()
    out = table(["Energy model", "Accuracy from", "Energy per image (median, range of rounds)",
                 "Critical-free", "Energy per correct reading (95% CI)"], body)
    out += [f"{a} uses {point[a] / point[b]:.1f}× the energy of {b} per correct reading "
            f"(95% CI {_quantile(ratio, 0.025):.1f}–{_quantile(ratio, 0.975):.1f}×). "
            f"Images: {', '.join(LABEL[c] for c in conditions)}. "
            f"Energy per image itself is only shown with the min–max of {len(rounds[a])} rounds: "
            "the images were measured as one batch, so there is no per-image spread.", ""]
    return out


# --- Report -------------------------------------------------------------------------

def summary(rows, energy: dict | None = None) -> str:
    cells = index(rows)
    all_ids = sorted({r["problem_id"] for r in rows})
    hand = sorted({r["problem_id"] for r in rows if r["condition"] == "handwritten"})
    source = {r["problem_id"]: r["source"] for r in rows}
    conds = [c for c in CONDITIONS if any(k[1] == c for k in cells)]
    complete = [c for c in conds if set(cells[(TOOLS[0], c)]) == set(all_ids)]

    def by_condition(cell_fn, conditions, ids=None):
        return table(["Images", *TOOLS],
                     [[LABEL[c], *(cell_fn(cells[(t, c)], ids) for t in TOOLS)] for c in conditions])

    title = "MathWriting handwriting test" if conds == ["mathwriting"] else "Combined benchmark"
    out = [f"# {title} with uncertainty", "",
           f"{len(all_ids)} problems, {len({r['image'] for r in rows})} images. Every value has a 95% interval:",
           "Wilson for critical-free rates, Newcombe (method 10) for paired differences, bootstrap over "
           f"problems ({REPS:,} resamples) for CER and error counts. Paired comparisons use the exact McNemar test.",
           "p-values are not corrected for multiple comparisons.", "",
           f"## Critical-free rate, all {len(all_ids)} problems", "",
           "Each cell: critical-free / images (rate, 95% interval).", ""]
    out += by_condition(rate_cell, complete)
    if hand and hand != all_ids:
        n_math = sum(source[i] == "math" for i in hand)
        out += [f"## Critical-free rate, the {len(hand)} problems with a handwritten photo", "",
                f"{n_math} of these are math-symbol problems. Compare handwriting with this table.", ""]
        out += by_condition(rate_cell, conds, hand)
    for src, label in (("gsm8k", "Word problems"), ("math", "Math-symbol problems")):
        ids = [i for i in all_ids if source[i] == src]
        if not ids or len(ids) == len(all_ids):
            continue
        out += [f"## Critical-free rate, {label.lower()} only ({len(ids)})", ""]
        out += by_condition(rate_cell, complete, ids)

    out += ["## Character error rate (95% bootstrap interval)", ""] + by_condition(cer_cell, complete)
    if hand and hand != all_ids:
        out += [f"Same {len(hand)} problems as the handwritten photos:", ""] + by_condition(cer_cell, conds, hand)

    head = ["Comparison", "Problems", "Only first fine", "Only second fine",
            "Difference in critical-free rate (95% CI)", "McNemar p"]
    out += ["## Pix2Text against EasyOCR, same images", "",
            "Positive difference = Pix2Text read more problems with no critical errors. "
            "Each tool is compared in reading order and as it comes.", ""]
    body = []
    for c in conds:
        for p2t, e in (("pix2text+order", "easyocr+order"), ("pix2text", "easyocr")):
            body.append(paired_row(f"{p2t} vs {e}, {LABEL[c]}",
                                   paired(cells[(p2t, c)], cells[(e, c)])))
    out += table(head, body)

    others = [c for c in conds if c != "rendered"] if "rendered" in conds else []
    if others:
        out += ["## Typeset against photo, same problems and tool", "",
                "Negative difference = the photo was read worse than the sharp typeset image.", ""]
        body = []
        for c in others:
            for t in TOOLS:
                body.append(paired_row(f"{t}: {LABEL[c]} vs Typeset, sharp",
                                       paired(cells[(t, c)], cells[(t, "rendered")])))
        out += table(head, body)

    out += ["## Critical errors by type, all images (95% bootstrap interval)", ""]
    body = []
    for cat in CATEGORIES:
        line = [cat.replace("_", " ")]
        for t in TOOLS:
            mine = [cells[(t, c)] for c in conds]
            total = lambda s: sum(cell[i][f"crit_{cat}"] for cell in mine for i in s if i in cell)  # noqa: E731
            lo, hi = bootstrap(all_ids, total)
            line.append(f"{total(all_ids)} ({lo:.0f}–{hi:.0f})")
        body.append(line)
    out += table(["Type", *TOOLS], body)

    if energy:
        out += ["## Energy per correct reading", ""]
        out += energy_per_correct(cells, energy, {"easyocr": "easyocr+order", "pix2text": "pix2text+order"})
    return "\n".join(out)


# --- Graph ---------------------------------------------------------------------------

def figure(rows, out: Path, tools=("easyocr+order", "pix2text+order")) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    color = {"easyocr+order": "#2a78d6", "easyocr": "#2a78d6", "pix2text": "#eb6834", "pix2text+order": "#eb6834"}
    name = {"easyocr+order": "EasyOCR (reading order)", "easyocr": "EasyOCR",
            "pix2text+order": "Pix2Text (reading order)", "pix2text": "Pix2Text"}
    surface, ink, ink2, muted, grid, axis = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"
    plt.rcParams.update({
        "font.family": ["Arial", "DejaVu Sans"], "font.size": 13,
        "figure.facecolor": surface, "axes.facecolor": surface, "savefig.facecolor": surface,
        "axes.edgecolor": axis, "axes.labelcolor": ink2, "text.color": ink,
        "xtick.color": ink2, "ytick.color": muted, "axes.spines.top": False, "axes.spines.right": False,
        "axes.spines.left": False, "axes.grid": True, "axes.grid.axis": "y", "grid.color": grid,
        "axes.axisbelow": True, "legend.frameon": False})

    cells = index(rows)
    conds = [c for c in CONDITIONS if any(k[1] == c for k in cells)]
    fig, ax = plt.subplots(figsize=(11, 6))
    fig.subplots_adjust(top=0.76, bottom=0.14, left=0.09, right=0.98)
    width = 0.38
    for j, t in enumerate(tools):
        for i, c in enumerate(conds):
            cell = cells[(t, c)]
            k, n = sum(r["critical_free"] for r in cell.values()), len(cell)
            lo, hi = wilson(k, n)
            x = i + (j - 0.5) * width
            ax.bar(x, k / n, width, color=color[t], edgecolor=surface, linewidth=2,
                   label=name[t] if i == 0 else None)
            ax.errorbar(x, k / n, yerr=[[k / n - lo], [hi - k / n]], color=ink2, capsize=5, lw=1.4)
            ax.annotate(f"{k / n:.0%}", (x, hi), xytext=(0, 4), textcoords="offset points",
                        ha="center", va="bottom", fontsize=11, color=ink)
    ax.set_xticks(range(len(conds)),
                  [LABEL[c] + (f"\n(n={len(cells[(tools[0], c)])})") for c in conds])
    ax.tick_params(axis="x", length=0, pad=6)
    ax.set_ylim(0, 1.12)
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.set_ylabel("Read with no critical error")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=len(tools), handlelength=1.1)
    h = fig.get_figheight()
    fig.text(0.04, 1 - 0.3 / h, "Images read with no critical error", fontsize=20, fontweight="bold", va="top")
    hand = cells.get((tools[0], "handwritten"), {})
    n_all = len({r["problem_id"] for r in rows})
    note = ("Lines show the 95% Wilson interval. Handwritten expressions by many writers, "
            "from the MathWriting test split." if conds == ["mathwriting"] else
            f"Lines show the 95% Wilson interval. Handwriting covers only {len(hand)} problems, "
            f"{sum(r['source'] == 'math' for r in hand.values())} of them math-symbol problems."
            if 0 < len(hand) < n_all else
            f"Lines show the 95% Wilson interval. The same {n_all} problems in every image type.")
    fig.text(0.04, 1 - 0.72 / h, note, fontsize=13, color=ink2, va="top")
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=200)
    plt.close(fig)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Add 95% intervals and paired tests to the combined benchmark.")
    ap.add_argument("--scored", type=Path, default=ROOT / "data" / "pilot" / "results" / "combined" / "scored.csv")
    ap.add_argument("--energy", type=Path, help="energy.py result for the photos (energy_pilot.json)")
    ap.add_argument("--out", type=Path, help="markdown output (default: summary_ci.md next to --scored)")
    ap.add_argument("--figure", type=Path,
                    help="graph output (default: benchmarks/figures/critical_free_ci.png for the pilot, "
                         "critical_free_ci.png next to --scored for any other kit)")
    args = ap.parse_args(argv)

    pilot = ROOT / "data" / "pilot" / "results" / "combined" / "scored.csv"
    if args.figure is None:
        args.figure = (ROOT / "benchmarks" / "figures" / "critical_free_ci.png"
                       if args.scored.resolve() == pilot.resolve() else args.scored.with_name("critical_free_ci.png"))
    rows = load(args.scored)
    energy = json.loads(args.energy.read_text("utf-8")) if args.energy else None
    text = summary(rows, energy)
    out = args.out or args.scored.with_name("summary_ci.md")
    out.write_text(text + "\n", encoding="utf-8")
    figure(rows, args.figure)
    print(text)
    print(f"\nwrote {out}\nwrote {args.figure}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
