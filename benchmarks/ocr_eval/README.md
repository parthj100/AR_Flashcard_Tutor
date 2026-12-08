# Energy benchmark

Measures how much energy EasyOCR and Pix2Text use to read one image, on an Apple silicon Mac.
Accuracy is scored separately: see [benchmarks/README.md](../README.md).

| File | What it does |
|---|---|
| `energy.py` | Runs both tools on every image in a manifest while `powermetrics` records chip power |
| `plots.py` | Draws `benchmarks/figures/energy_pilot.png` from the results |
| `fake_powermetrics.py` | A stand-in power meter for the tests (no password needed) |
| `test_energy.py` | Tests |

## Run

```bash
.venv/bin/python benchmarks/ocr_eval/energy.py --manifest data/pilot/manifest.csv \
    --types printed screen handwritten --out benchmarks/results/energy_pilot.json
.venv/bin/python benchmarks/ocr_eval/plots.py
```

It asks for your password once (`powermetrics` needs sudo). Plug in the charger, close other apps
and leave the Mac alone. The 90 photos took about 20 minutes on an M5 Pro.

Tests:

```bash
.venv/bin/python -m unittest discover -s benchmarks/ocr_eval -p "test_*.py"
```

## Method

For each tool, in each of 3 rounds:

1. Load and warm up the tool (not measured).
2. Measure idle power for 20 s.
3. Measure power while the tool reads every image, and subtract the idle power.
4. Divide by the number of images.

Rounds alternate which tool goes first. Power is the chip only (CPU + GPU + Neural Engine), not the
screen or the rest of the Mac. Both tools run on the CPU, except that on a Mac, Pix2Text's text
finder runs through Apple's CoreML. Forcing it onto the CPU changed its speed by about 1%.

## Results

90 photos (30 printed, 30 screen, 30 handwritten) on an M5 Pro MacBook, in
[`energy_pilot.json`](../results/energy_pilot.json):

| Tool | Energy per photo (median, range of 3 rounds) | Time per photo |
|---|---|---|
| EasyOCR | 37.7 J (37.3–40.4) | 3.3 s |
| Pix2Text | 8.1 J (8.0–8.4) | 0.23 s |

An earlier run on the old photos, on an M2 MacBook Air, showed the same gap: 70 J against 14 J.
Energy depends on the machine, so compare tools, not machines.
