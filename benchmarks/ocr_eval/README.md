# Energy test

This measures how much energy each tool uses per photo. It only works on a Mac with an Apple chip.

```bash
.venv/bin/python benchmarks/ocr_eval/energy.py --manifest data/pilot/manifest.csv \
    --types printed screen handwritten --out benchmarks/results/energy_pilot.json
.venv/bin/python benchmarks/ocr_eval/plots.py
```

It asks for your password because `powermetrics` needs sudo. Plug in the charger, close other apps and
don't use the Mac while it runs. It takes about 20 minutes.

The script measures the idle power first, then the power while a tool reads all 90 photos, and subtracts
the idle power. It does this three times for each tool. It only counts the chip, not the screen.

Results on an M5 Pro MacBook (median of three rounds):

| Tool | Energy per photo | Time per photo |
|---|---|---|
| EasyOCR | 37.7 J | 3.3 s |
| Pix2Text | 8.1 J | 0.23 s |

Other computers will give different numbers.
