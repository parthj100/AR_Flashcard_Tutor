# Lens web app

Two pages:

- **Scan:** take, upload or pick a photo of a math problem. EasyOCR, Pix2Text or both read it. Lines the
  tool is unsure of are flagged so you can fix them, then phi4-mini solves the problem.
- **Results:** the study's findings and all 150 images, each with both tools' readings next to the
  correct text.

It is plain HTML, CSS and JavaScript, with nothing to install or build.

## Run it

From the repo root, each in its own terminal:

```bash
python3 -m http.server 5500 --bind 127.0.0.1
.venv/bin/python OCR/ocr_serve.py
OLLAMA_ORIGINS='*' ollama serve
```

Open <http://127.0.0.1:5500/web/>. The Results page only needs the first command. Start the server from
the repo root, not from `web/`, because the Results page reads the files in `data/`.

## How it follows the study

- **Same settings.** OCR keeps every word (confidence threshold 0), and phi4-mini gets the same prompt,
  temperature and seed as `benchmarks/answer_test.py`.
- **Flags.** A line is flagged when its confidence is under 0.92 for Pix2Text or 0.58 for EasyOCR. These
  cut-offs caught 80% of bad readings in `confidence.md`.
- **Live numbers.** The Results page works out its numbers from the result files in `data/`, with the
  same methods as the benchmark scripts. Rerun the benchmarks and the page updates.

## Files

| File | What it does |
|---|---|
| `index.html` | Page shell and top bar |
| `css/app.css` | Styles (Inter for all text, and the Spring prototype's colours) |
| `js/main.js` | Switches between `#/scan` and `#/results` |
| `js/config.js` | Service addresses, flag cut-offs, the study's prompt |
| `js/scan.js` | Scan page |
| `js/results.js`, `js/charts.js` | Results page and its two charts |
| `js/data.js` | Loads and joins the result files |
| `js/stats.js`, `js/answer.js`, `js/diff.js` | Intervals and tests, answer matching, word diff |
| `js/services.js`, `js/status.js` | OCR and Ollama clients, the status pills |
