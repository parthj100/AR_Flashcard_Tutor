# Benchmarks

Scripts that run EasyOCR and Pix2Text on our images and score what they read. For energy, see
[ocr_eval/README.md](ocr_eval/README.md).

## Main benchmark

The same 30 problems as five kinds of image: typeset (sharp and blurred), and photos of a screen, a
printed page and handwriting. Run from the repo root:

```bash
.venv/bin/python data/tools/render_typeset.py       # make the typeset images
.venv/bin/python benchmarks/read_images.py          # read every image with both tools (about 15 minutes)
.venv/bin/python benchmarks/compare_conditions.py   # score the readings
.venv/bin/python benchmarks/uncertainty.py --energy benchmarks/results/energy_pilot.json   # add 95% intervals and p-values
```

Results: [summary_ci.md](../data/pilot/results/combined/summary_ci.md).

### How scoring works

- Each reading is compared with the correct text in `data/pilot/references.csv`, written in the style of
  [REFERENCE_STYLE.md](REFERENCE_STYLE.md).
- [scoring.py](scoring.py) counts critical errors of five types: number, decimal point, sign or operator,
  fraction or exponent, and unit or currency. It also reports the character error rate (CER).
- Both tools' words are put in reading order first ([OCR/line_order.py](../OCR/line_order.py)). The
  results call these `easyocr+order` and `pix2text+order`.

### Statistics

- Each rate has a 95% Wilson interval.
- Two tools on the same problems are compared with an exact McNemar test.
- CER and error counts have a bootstrap interval over problems (10,000 resamples).
- With 30 problems the intervals are wide (about ±17 points), so compare the tools with the paired
  p-values. The p-values are not corrected for multiple comparisons.

## Checking the scorer by hand

We each labeled the same 40 readings by hand. The scorer agreed with each of us on 38 of 40 (kappa 0.89),
and we agreed with each other on all 40. Both misses are now fixed. Details:
[agreement.md](../data/pilot/labels/agreement.md). The labeling sheets are made and scored with
[label_agreement.py](label_agreement.py).

## Does a critical error change the answer?

[answer_test.py](answer_test.py) asks phi4-mini to solve each problem from the correct text and from each
OCR reading, then checks whether the answer changed. It needs Ollama running with phi4-mini.

```bash
.venv/bin/python benchmarks/answer_test.py
```

With a critical error the answer changed 84% of the time; without one, 13%. Results:
[answers.md](../data/pilot/results/combined/answers.md).

## Can confidence flag a bad reading?

[confidence_check.py](confidence_check.py) checks whether a tool's confidence is lower when its reading
has a critical error. No model needed.

```bash
.venv/bin/python benchmarks/confidence_check.py
```

It works well with handwriting included (AUC 0.84 to 0.86) and less well without it (0.68 to 0.77).
Results: [confidence.md](../data/pilot/results/combined/confidence.md).

## MathWriting handwriting test

Our handwritten photos are from one writer. [MathWriting](https://arxiv.org/abs/2404.10690) adds 300
handwritten expressions by many people. They are single expressions drawn from pen strokes, not photos
of paper, so we report them separately.

```bash
.venv/bin/python data/tools/build_mathwriting.py --n 300     # after the download step in that file
.venv/bin/python benchmarks/read_images.py --manifest data/mathwriting/manifest.csv \
    --out data/mathwriting/results/combined/readings.jsonl
.venv/bin/python benchmarks/compare_conditions.py --kit data/mathwriting
.venv/bin/python benchmarks/uncertainty.py --scored data/mathwriting/results/combined/scored.csv
```

Results: [summary_ci.md](../data/mathwriting/results/combined/summary_ci.md).

## First pilot scripts

[run_ocr.py](run_ocr.py) and [score_ocr.py](score_ocr.py) are our first version. They read photos
through the OCR service, one tool at a time, and score them. The main benchmark above replaced them. How
to run them is at the top of each file.
