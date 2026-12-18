# Benchmarks

These scripts run EasyOCR and Pix2Text on our images and score the results. Run them from the repo root.

## Main test

```bash
.venv/bin/python data/tools/render_typeset.py
.venv/bin/python benchmarks/read_images.py
.venv/bin/python benchmarks/compare_conditions.py
.venv/bin/python benchmarks/uncertainty.py --energy benchmarks/results/energy_pilot.json
```

The first script makes the typeset images. The second reads every image with both tools, which takes about
15 minutes. The last two score the readings and add the 95% intervals and p-values. The results go in
[summary_ci.md](../data/pilot/results/combined/summary_ci.md).

A critical error is a wrong number, decimal point, sign, fraction, exponent or unit. The rules are in
`scoring.py`. We also report the character error rate (CER). In the results, `+order` means the words were
put in reading order before scoring.

We used Wilson intervals for the percentages and McNemar's test to compare the tools. With only 30
problems the intervals are wide. We did not correct the p-values for running many tests.

## Checking the scorer

We each labeled the same 40 readings by hand (sheet A is Parth, sheet B is Alexis). The scorer matched each
of us on 38 of 40, and we matched each other on all 40. See [agreement.md](../data/pilot/labels/agreement.md).

## Does an error change the answer?

```bash
.venv/bin/python benchmarks/answer_test.py
```

This gives each reading to phi4-mini and checks if the answer changes. Ollama has to be running. Results
are in [answers.md](../data/pilot/results/combined/answers.md).

## Can confidence catch bad readings?

```bash
.venv/bin/python benchmarks/confidence_check.py
```

This checks if a tool is less confident when it makes a critical error. Results are in
[confidence.md](../data/pilot/results/combined/confidence.md).

## MathWriting

Our handwriting photos are all from one person, so we also tested 300 expressions from MathWriting, which
has many writers. They are drawn from pen strokes and are not photos. To rebuild the images, see the top
of `data/tools/build_mathwriting.py`.

```bash
.venv/bin/python benchmarks/read_images.py --manifest data/mathwriting/manifest.csv \
    --out data/mathwriting/results/combined/readings.jsonl
.venv/bin/python benchmarks/compare_conditions.py --kit data/mathwriting
.venv/bin/python benchmarks/uncertainty.py --scored data/mathwriting/results/combined/scored.csv
```

Results are in [summary_ci.md](../data/mathwriting/results/combined/summary_ci.md).

## Other files

- [ocr_eval](ocr_eval/README.md) measures energy.
- [REFERENCE_STYLE.md](REFERENCE_STYLE.md) is how we typed the correct text for each problem.
- `run_ocr.py` and `score_ocr.py` are from our first test in November.
