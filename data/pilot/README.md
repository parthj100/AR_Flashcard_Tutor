# Pilot data: 30 problems

The 30 math problems we tested, every image of them, and the results.

- 20 word problems from GSM8K and 10 math-symbol problems from MATH (fractions, powers, roots, π,
  inequalities). Both datasets are MIT licensed; see [LICENSES.md](LICENSES.md).
- Each problem appears as five images: typeset (sharp and blurred), and photos of a screen, a printed
  page and handwriting. That makes 150 images.

## Files

| File | What it is |
|---|---|
| `problems.jsonl` | The 30 problems |
| `references.csv` | The correct text of each problem. OCR is scored against this |
| `sheets.pdf` | One problem per page, for the printed and handwritten photos |
| `screen.html` | Shows one problem at a time, for the screen photos |
| `manifest.csv` | One row per image |
| `photos/` | All images, one folder per kind: `rendered/`, `rendered_blur/`, `screen/`, `printed/`, `handwritten/` |
| `labels/` | Our hand labels, used to check the scorer |
| `results/combined/` | Every reading, scored, and the summary tables |
| `synthetic/` | Degraded images from the first pilot, not used in the main results |

## How the images were made

- **Typeset:** drawn from the problem text by `data/tools/render_typeset.py`, sharp and blurred.
- **Screen:** each problem shown full screen with `screen.html` and photographed with a phone.
- **Printed and handwritten:** each page of `sheets.pdf` has the printed problem and a handwritten copy
  below it, all written by Parth. Each page was photographed once (iPhone 16 Pro, room light, from above).
  `data/tools/split_sheet_photos.py` cut each photo into a printed image and a handwritten image, and cut
  off the problem ID so OCR never reads it.
- All photos had their location and other metadata removed.
- We checked every handwritten copy: no number or symbol was copied wrong.

## Rebuilding

- The problem set: run `data/tools/select_pilot.py`, then `data/tools/build_kit.py`. The seed is fixed,
  so you get the same 30 problems.
- New photos: see the top of `data/tools/import_photos.py` or `data/tools/split_sheet_photos.py`.
- Running and scoring the OCR tools: see [benchmarks/README.md](../../benchmarks/README.md).
