# Energy benchmark

Measures how much energy EasyOCR and Pix2Text use to read one image, on an Apple Silicon Mac.

## Run

```bash
.venv/bin/python benchmarks/ocr_eval/energy.py --manifest data/pilot/manifest.csv \
    --types printed screen handwritten --out benchmarks/results/energy_pilot.json
.venv/bin/python benchmarks/ocr_eval/plots.py
```

It asks for your password once, because macOS's `powermetrics` needs sudo. Plug in the charger, close
other apps and leave the Mac alone. The 90 photos take about 20 minutes.

## Method

For each tool, 3 times: warm the tool up, measure idle power for 20 seconds, then measure power while the
tool reads every image. Energy per image is the energy used above idle, divided by the number of images.
Only the chip is measured (CPU, GPU and Neural Engine), not the screen.

## Results

90 photos (30 printed, 30 screen, 30 handwritten) on an M5 Pro MacBook
([energy_pilot.json](../results/energy_pilot.json)):

| Tool | Energy per photo (median of 3 rounds) | Time per photo |
|---|---|---|
| EasyOCR | 37.7 J | 3.3 s |
| Pix2Text | 8.1 J | 0.23 s |

Energy depends on the machine, so compare the tools, not the numbers across machines.
