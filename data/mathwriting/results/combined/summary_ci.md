# MathWriting handwriting test with uncertainty

300 problems, 300 images. Every value has a 95% interval:
Wilson for critical-free rates, Newcombe (method 10) for paired differences, bootstrap over problems (10,000 resamples) for CER and error counts. Paired comparisons use the exact McNemar test.
p-values are not corrected for multiple comparisons.

## Critical-free rate, all 300 problems

Each cell: critical-free / images (rate, 95% interval).

| Images | easyocr | easyocr+order | pix2text | pix2text+order |
|---|---|---|---|---|
| MathWriting handwriting | 7/300 (2%, 1%–5%) | 7/300 (2%, 1%–5%) | 142/300 (47%, 42%–53%) | 142/300 (47%, 42%–53%) |

## Character error rate (95% bootstrap interval)

| Images | easyocr | easyocr+order | pix2text | pix2text+order |
|---|---|---|---|---|
| MathWriting handwriting | 79.7% (78.4%–80.9%) | 78.3% (77.0%–79.5%) | 27.7% (24.7%–31.1%) | 27.7% (24.7%–31.1%) |

## Pix2Text against EasyOCR, same images

Positive difference = Pix2Text read more problems with no critical errors. Each tool is compared in reading order and as it comes.

| Comparison | Problems | Only first fine | Only second fine | Difference in critical-free rate (95% CI) | McNemar p |
|---|---|---|---|---|---|
| pix2text+order vs easyocr+order, MathWriting handwriting | 300 | 137 | 2 | +45 pts (+39 to +51) | < 0.001 |
| pix2text vs easyocr, MathWriting handwriting | 300 | 137 | 2 | +45 pts (+39 to +51) | < 0.001 |

## Critical errors by type, all images (95% bootstrap interval)

| Type | easyocr | easyocr+order | pix2text | pix2text+order |
|---|---|---|---|---|
| number | 294 (265–324) | 292 (263–322) | 119 (95–144) | 119 (95–144) |
| decimal | 1 (0–3) | 1 (0–3) | 2 (0–5) | 2 (0–5) |
| sign operator | 334 (304–365) | 331 (301–361) | 84 (65–104) | 84 (65–104) |
| fraction exponent | 515 (449–585) | 515 (449–585) | 113 (87–140) | 113 (87–140) |
| unit currency | 28 (18–39) | 27 (18–37) | 10 (4–16) | 10 (4–16) |

