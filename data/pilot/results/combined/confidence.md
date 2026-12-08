# Can OCR confidence flag a bad reading?

A reading is bad if the scorer found a critical error in it. See `benchmarks/confidence_check.py`.

## How well confidence separates bad from good readings (AUC, 95% interval)

0.5 is a coin toss, 1.0 is perfect.

| Tool | Images | Bad readings | Lowest confidence | Average confidence |
|---|---|---|---|---|
| easyocr+order | All images | 85/150 | 0.84 (0.76–0.92) | 0.79 (0.68–0.88) |
| easyocr+order | Without handwriting | 55/120 | 0.77 (0.63–0.88) | 0.69 (0.53–0.82) |
| pix2text+order | All images | 48/150 | 0.86 (0.76–0.95) | 0.90 (0.85–0.95) |
| pix2text+order | Without handwriting | 19/120 | 0.68 (0.47–0.87) | 0.75 (0.62–0.85) |

## Flag a reading when its lowest confidence is under a cut-off (all images)

The cut-offs are picked on these same readings, so on new photos they would do a bit worse.

| Tool | Catch at least | Cut-off | Bad readings flagged | Good readings flagged too |
|---|---|---|---|---|
| easyocr+order | 50% | 0.25 | 43/85 | 1/65 (2%) |
| easyocr+order | 80% | 0.58 | 68/85 | 20/65 (31%) |
| easyocr+order | 90% | 0.65 | 77/85 | 31/65 (48%) |
| pix2text+order | 50% | 0.64 | 24/48 | 0/102 (0%) |
| pix2text+order | 80% | 0.92 | 39/48 | 23/102 (23%) |
| pix2text+order | 90% | 0.97 | 44/48 | 60/102 (59%) |

