# Photo pilot: running and scoring

This page covers the photo pilot, then the combined benchmark. For energy, see
[`ocr_eval/README.md`](ocr_eval/README.md).

With the OCR service running, [`benchmarks/run_ocr.py`](run_ocr.py) sends every photo in a
manifest to one OCR tool, one at a time like the app, and writes its transcripts.
[`benchmarks/score_ocr.py`](score_ocr.py) then compares them with the checked reference
transcripts and reports CER, WER and critical errors by rubric category (number, decimal, sign or
operator, fraction or exponent, unit or currency).

```bash
python3 benchmarks/run_ocr.py --manifest manifest.csv --model easyocr --out ocr_easyocr.csv
python3 benchmarks/run_ocr.py --manifest manifest.csv --model pix2text --out ocr_pix2text.csv
python3 benchmarks/score_ocr.py --refs references.csv --preds ocr_easyocr.csv ocr_pix2text.csv
```

- `manifest.csv`: `image_id, problem_id, condition, path` (path relative to the manifest), plus optional
  `split` and metadata columns (device, lighting, angle, writer), which are carried through.
- `references.csv`: `problem_id, reference`, written in the style of
  [`benchmarks/REFERENCE_STYLE.md`](REFERENCE_STYLE.md). Pix2Text's LaTeX is converted to the
  same style before scoring, and its original output is kept in the `raw_output` column.

The runner sends a confidence threshold of 0, so neither model drops the words it is unsure of, and it
reports the model-loading warm-up separately. Each output row records the model, version, time per image
and any error.

- `ocr_*.csv` (the runner's output, or your own): `image_id, problem_id, model, condition, hypothesis`, where condition is
  `printed`, `handwritten`, `screen`, `synthetic`, `rendered` or `rendered_blur`. Optional: `split` (`dev`/`test`), `energy_j`,
  `latency_ms`, plus any metadata columns (device, lighting, angle, writer), which are carried through.

Rows with `split=test` are skipped unless you pass `--include-test`, so the held-out set stays untouched
until the final run. Synthetic images are always reported separately from real photos. When `energy_j`
is present, the summary includes joules per image and joules per critical-free transcript. Each image's
row lists its critical errors (for example `number: '12' -> '512'`) so they can be checked against hand labels.

**Reading order.** EasyOCR sometimes puts a word in the wrong place, and Pix2Text sometimes puts a whole
line in the wrong place. The OCR service fixes the order for both ([`OCR/line_order.py`](../OCR/line_order.py)).
Results call these `easyocr+order` and `pix2text+order`. The original order is kept in `raw_output`. Set
`LENS_OCR_ORDER=0` to turn this off.

**Energy.** On an Apple Silicon Mac, add `--energy` to `run_ocr.py` to record joules per image. Type
`sudo -v` in the same terminal first and close other apps:

```bash
sudo -v
.venv/bin/python benchmarks/run_ocr.py --manifest manifest.csv --model pix2text --out ocr_pix2text.csv --energy
```

It reads the chip's power (CPU + GPU + neural engine) from macOS's `powermetrics`, measures idle power
for 10 seconds, and writes `energy_j` (joules above idle) for each image. How the number is made and
what it leaves out are at the top of [`benchmarks/power.py`](power.py).

**Checking the scorer against people.** The critical-error rules are documented at the top of
[`benchmarks/scoring.py`](scoring.py). They are an automatic first pass.
[`benchmarks/label_agreement.py`](label_agreement.py) makes blank labeling sheets for two
people from a sample of transcripts, then reports how often they and the scorer agree (percent
agreement and Cohen's kappa):

```bash
.venv/bin/python benchmarks/label_agreement.py make --refs references.csv --preds ocr_easyocr.csv ocr_pix2text.csv --out-dir labels
.venv/bin/python benchmarks/label_agreement.py score --dir labels --names "Name A" "Name B"
```

**Result (Dec 7).** We each labeled the same 40 transcripts on our own (sheet A: Parthkumar Joshi, sheet B: Alexis Juarez Gomez)
([`data/pilot/labels/agreement.md`](../data/pilot/labels/agreement.md)). The scorer agreed with each of us on
38 of 40 (95%, kappa 0.89). We agreed with each other on all 40. Both misses were Pix2Text readings that the
scorer wrongly marked as errors:

- item 13: a cube root written as `\root3 \of{x}` was turned into the word `root3ofx`;
- item 39: the second line of the problem came out first.

Both are fixed ([`OCR/latex_plain.py`](../OCR/latex_plain.py) and `pix2text+order`). The 95% is from before the
fixes. The MathWriting references use the same converter, so they were rebuilt with
`build_mathwriting.py --refs-only` (76 of 300 changed). Some labeled readings come from the old photos; that
is fine, since the labels check the scorer, not the photos.

Tests:

```bash
.venv/bin/python -m unittest discover -s benchmarks -p "test_*.py"
.venv/bin/python -m unittest discover -s benchmarks/ocr_eval -p "test_*.py"
.venv/bin/python -m unittest discover -s OCR -p "test_*.py"
```

# Combined benchmark: typeset images and photos of the same problems

Compares clean images, blurred images and real photos of the same 30 problems, so the image is what
changes. From the repo root:

```bash
.venv/bin/python data/tools/render_typeset.py
.venv/bin/python benchmarks/read_images.py          # about 15 minutes
.venv/bin/python benchmarks/compare_conditions.py
.venv/bin/python benchmarks/uncertainty.py --energy benchmarks/results/energy_pilot.json   # 95% intervals, paired tests
```

For energy, see [`ocr_eval/README.md`](ocr_eval/README.md). The results are in
[`data/pilot/results/combined/summary.md`](../data/pilot/results/combined/summary.md).

## Uncertainty

[`uncertainty.py`](uncertainty.py) adds a 95% interval to every number in the combined benchmark and a
paired test to every comparison, and writes
[`summary_ci.md`](../data/pilot/results/combined/summary_ci.md) and `figures/critical_free_ci.png`.

| Result | Method |
|---|---|
| Critical-free rate (k of n) | Wilson score interval |
| Difference between two models, or typeset vs photo, on the same problems | Newcombe (1998) method 10 interval; exact McNemar test |
| Character error rate, error counts by type | Bootstrap over problems (10,000 resamples, seed 2026) |
| Energy per correct reading (`--energy energy_pilot.json`) | Bootstrap over problems, with a random measurement round each time |

The bootstrap resamples **problems**, not images: the same problem appears as up to five images, and
those readings are not independent. p-values are not corrected for multiple comparisons. With 30
problems the intervals are wide (about ±17 points at 50%), so overlapping bars do not mean "no
difference": use the paired tests, which compare the two sides on the same problems.

Critical errors are counted by [`scoring.py`](scoring.py), which now has both scoring rules:

- Numbers and symbols are compared **in order**, so scrambled text is caught.
- A 0 or 1 inside a word is a **spelling slip** ("t0" for "to"), not a wrong number, if fixing it gives a
  word from the correct text.

Read the numbers with care:

- The printed and handwritten photos were retaken in December ([`data/pilot/README.md`](../data/pilot/README.md#importing)).
  The old printed photos had text showing through, and the old handwritten set had only 13 problems.
- Energy (`energy_pilot.json`) was measured on the 90 December photos, 3 rounds, on an M5 Pro MacBook.
  Energy depends on the machine, so compare tools, not machines.
- The printed sheets use the same fonts as the typeset images, but not the same line breaks.

## Does a critical error change the answer?

The app hands the OCR text to phi4-mini. [`answer_test.py`](answer_test.py) asks it to solve each problem
from the problem text and from each reading, and checks whether the answer changed. It needs Ollama
running with phi4-mini.

```bash
.venv/bin/python benchmarks/answer_test.py
```

With a critical error the answer changed 84% of the time; without one, 13%. Those 13% often come from
small differences the scorer ignores, such as a period read as a colon, which were enough to change
this model's answer. Results: [`answers.md`](../data/pilot/results/combined/answers.md).

## Can confidence flag a bad reading?

[`confidence_check.py`](confidence_check.py) checks whether a tool's own confidence is lower when its
reading has a critical error. No model needed.

```bash
.venv/bin/python benchmarks/confidence_check.py
```

It works well with handwriting included (AUC 0.84 to 0.86), less well without it (0.68 to 0.77).
Results: [`confidence.md`](../data/pilot/results/combined/confidence.md).

# MathWriting handwriting test

Our own handwritten photos come from one writer. [MathWriting](https://arxiv.org/abs/2404.10690)
adds 300 handwritten expressions by many people, from its test split, as a separate test. They are single
expressions, not full problems, and are drawn from pen strokes, so they are clean digital ink rather than
photos of paper. Report them in their own table, not mixed with the photos. How the sample is drawn and what
is left out is at the top of [`build_mathwriting.py`](../data/tools/build_mathwriting.py).

```bash
.venv/bin/python data/tools/build_mathwriting.py --n 300     # after the download step in that file
.venv/bin/python benchmarks/read_images.py --manifest data/mathwriting/manifest.csv \
    --out data/mathwriting/results/combined/readings.jsonl
.venv/bin/python benchmarks/compare_conditions.py --kit data/mathwriting
.venv/bin/python benchmarks/uncertainty.py --scored data/mathwriting/results/combined/scored.csv
```

The results are in [`data/mathwriting/results/combined/summary.md`](../data/mathwriting/results/combined/summary.md),
with 95% intervals and paired tests in [`summary_ci.md`](../data/mathwriting/results/combined/summary_ci.md).
