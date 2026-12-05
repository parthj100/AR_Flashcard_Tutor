# MathWriting handwriting test with uncertainty

300 problems, 300 images. Every value has a 95% interval:
Wilson for critical-free rates, Newcombe (method 10) for paired differences, bootstrap over problems (10,000 resamples) for CER and error counts. Paired comparisons use the exact McNemar test.
p-values are not corrected for multiple comparisons.

## Critical-free rate, all 300 problems

Each cell: critical-free / images (rate, 95% interval).

| Images | easyocr | easyocr+order | pix2text |
|---|---|---|---|
| MathWriting handwriting | 7/300 (2%, 1%–5%) | 7/300 (2%, 1%–5%) | 142/300 (47%, 42%–53%) |

## Character error rate (95% bootstrap interval)

| Images | easyocr | easyocr+order | pix2text |
|---|---|---|---|
| MathWriting handwriting | 81.0% (79.7%–82.3%) | 79.7% (78.4%–81.0%) | 29.8% (26.6%–33.1%) |

## Pix2Text against EasyOCR, same images

Positive difference = Pix2Text read more problems with no critical errors.

| Comparison | Problems | Only first fine | Only second fine | Difference in critical-free rate (95% CI) | McNemar p |
|---|---|---|---|---|---|
| pix2text vs easyocr, MathWriting handwriting | 300 | 137 | 2 | +45 pts (+39 to +51) | < 0.001 |
| pix2text vs easyocr+order, MathWriting handwriting | 300 | 137 | 2 | +45 pts (+39 to +51) | < 0.001 |

## Critical errors by type, all images (95% bootstrap interval)

| Type | easyocr | easyocr+order | pix2text |
|---|---|---|---|
| number | 295 (266–325) | 293 (264–323) | 119 (95–144) |
| decimal | 1 (0–3) | 1 (0–3) | 2 (0–5) |
| sign operator | 332 (302–363) | 329 (299–359) | 84 (65–104) |
| fraction exponent | 513 (447–582) | 513 (447–583) | 113 (87–140) |
| unit currency | 27 (17–37) | 26 (17–36) | 10 (4–16) |

