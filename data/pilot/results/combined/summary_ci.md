# Combined benchmark with uncertainty

30 problems, 150 images. Every value has a 95% interval:
Wilson for critical-free rates, Newcombe (method 10) for paired differences, bootstrap over problems (10,000 resamples) for CER and error counts. Paired comparisons use the exact McNemar test.
p-values are not corrected for multiple comparisons.

## Critical-free rate, all 30 problems

Each cell: critical-free / images (rate, 95% interval).

| Images | easyocr | easyocr+order | pix2text | pix2text+order |
|---|---|---|---|---|
| Typeset, sharp | 18/30 (60%, 42%–75%) | 18/30 (60%, 42%–75%) | 27/30 (90%, 74%–97%) | 27/30 (90%, 74%–97%) |
| Typeset, blurred | 10/30 (33%, 19%–51%) | 11/30 (37%, 22%–54%) | 26/30 (87%, 70%–95%) | 26/30 (87%, 70%–95%) |
| Photo of screen | 18/30 (60%, 42%–75%) | 19/30 (63%, 46%–78%) | 23/30 (77%, 59%–88%) | 24/30 (80%, 63%–90%) |
| Photo of print | 17/30 (57%, 39%–73%) | 17/30 (57%, 39%–73%) | 24/30 (80%, 63%–90%) | 24/30 (80%, 63%–90%) |
| Photo of handwriting | 0/30 (0%, 0%–11%) | 0/30 (0%, 0%–11%) | 1/30 (3%, 1%–17%) | 1/30 (3%, 1%–17%) |

## Critical-free rate, word problems only (20)

| Images | easyocr | easyocr+order | pix2text | pix2text+order |
|---|---|---|---|---|
| Typeset, sharp | 18/20 (90%, 70%–97%) | 18/20 (90%, 70%–97%) | 19/20 (95%, 76%–99%) | 19/20 (95%, 76%–99%) |
| Typeset, blurred | 10/20 (50%, 30%–70%) | 11/20 (55%, 34%–74%) | 20/20 (100%, 84%–100%) | 20/20 (100%, 84%–100%) |
| Photo of screen | 18/20 (90%, 70%–97%) | 19/20 (95%, 76%–99%) | 16/20 (80%, 58%–92%) | 16/20 (80%, 58%–92%) |
| Photo of print | 17/20 (85%, 64%–95%) | 17/20 (85%, 64%–95%) | 17/20 (85%, 64%–95%) | 17/20 (85%, 64%–95%) |
| Photo of handwriting | 0/20 (0%, 0%–16%) | 0/20 (0%, 0%–16%) | 0/20 (0%, 0%–16%) | 0/20 (0%, 0%–16%) |

## Critical-free rate, math-symbol problems only (10)

| Images | easyocr | easyocr+order | pix2text | pix2text+order |
|---|---|---|---|---|
| Typeset, sharp | 0/10 (0%, 0%–28%) | 0/10 (0%, 0%–28%) | 8/10 (80%, 49%–94%) | 8/10 (80%, 49%–94%) |
| Typeset, blurred | 0/10 (0%, 0%–28%) | 0/10 (0%, 0%–28%) | 6/10 (60%, 31%–83%) | 6/10 (60%, 31%–83%) |
| Photo of screen | 0/10 (0%, 0%–28%) | 0/10 (0%, 0%–28%) | 7/10 (70%, 40%–89%) | 8/10 (80%, 49%–94%) |
| Photo of print | 0/10 (0%, 0%–28%) | 0/10 (0%, 0%–28%) | 7/10 (70%, 40%–89%) | 7/10 (70%, 40%–89%) |
| Photo of handwriting | 0/10 (0%, 0%–28%) | 0/10 (0%, 0%–28%) | 1/10 (10%, 2%–40%) | 1/10 (10%, 2%–40%) |

## Character error rate (95% bootstrap interval)

| Images | easyocr | easyocr+order | pix2text | pix2text+order |
|---|---|---|---|---|
| Typeset, sharp | 5.9% (3.6%–9.1%) | 3.6% (1.8%–6.4%) | 1.3% (0.2%–3.5%) | 1.2% (0.2%–2.9%) |
| Typeset, blurred | 8.4% (5.8%–11.9%) | 3.9% (2.2%–6.5%) | 1.3% (0.2%–3.9%) | 1.0% (0.2%–2.7%) |
| Photo of screen | 7.1% (3.9%–11.6%) | 5.5% (2.4%–10.0%) | 1.7% (0.4%–4.3%) | 1.3% (0.3%–3.2%) |
| Photo of print | 5.7% (3.2%–9.1%) | 3.5% (1.7%–6.3%) | 1.8% (0.5%–4.4%) | 2.2% (0.5%–4.7%) |
| Photo of handwriting | 60.3% (57.1%–63.6%) | 35.7% (32.0%–39.7%) | 59.9% (51.9%–67.1%) | 59.0% (51.4%–65.9%) |

## Pix2Text against EasyOCR, same images

Positive difference = Pix2Text read more problems with no critical errors. Each tool is compared in reading order and as it comes.

| Comparison | Problems | Only first fine | Only second fine | Difference in critical-free rate (95% CI) | McNemar p |
|---|---|---|---|---|---|
| pix2text+order vs easyocr+order, Typeset, sharp | 30 | 9 | 0 | +30 pts (+12 to +47) | 0.004 |
| pix2text vs easyocr, Typeset, sharp | 30 | 9 | 0 | +30 pts (+12 to +47) | 0.004 |
| pix2text+order vs easyocr+order, Typeset, blurred | 30 | 15 | 0 | +50 pts (+28 to +65) | < 0.001 |
| pix2text vs easyocr, Typeset, blurred | 30 | 16 | 0 | +53 pts (+31 to +68) | < 0.001 |
| pix2text+order vs easyocr+order, Photo of screen | 30 | 9 | 4 | +17 pts (-6 to +38) | 0.267 |
| pix2text vs easyocr, Photo of screen | 30 | 9 | 4 | +17 pts (-7 to +38) | 0.267 |
| pix2text+order vs easyocr+order, Photo of print | 30 | 9 | 2 | +23 pts (+2 to +42) | 0.065 |
| pix2text vs easyocr, Photo of print | 30 | 9 | 2 | +23 pts (+2 to +42) | 0.065 |
| pix2text+order vs easyocr+order, Photo of handwriting | 30 | 1 | 0 | +3 pts (-8 to +17) | 1.000 |
| pix2text vs easyocr, Photo of handwriting | 30 | 1 | 0 | +3 pts (-8 to +17) | 1.000 |

## Typeset against photo, same problems and tool

Negative difference = the photo was read worse than the sharp typeset image.

| Comparison | Problems | Only first fine | Only second fine | Difference in critical-free rate (95% CI) | McNemar p |
|---|---|---|---|---|---|
| easyocr: Typeset, blurred vs Typeset, sharp | 30 | 0 | 8 | -27 pts (-41 to -9) | 0.008 |
| easyocr+order: Typeset, blurred vs Typeset, sharp | 30 | 0 | 7 | -23 pts (-38 to -7) | 0.016 |
| pix2text: Typeset, blurred vs Typeset, sharp | 30 | 1 | 2 | -3 pts (-19 to +11) | 1.000 |
| pix2text+order: Typeset, blurred vs Typeset, sharp | 30 | 1 | 2 | -3 pts (-19 to +11) | 1.000 |
| easyocr: Photo of screen vs Typeset, sharp | 30 | 2 | 2 | +0 pts (-14 to +14) | 1.000 |
| easyocr+order: Photo of screen vs Typeset, sharp | 30 | 2 | 1 | +3 pts (-9 to +16) | 1.000 |
| pix2text: Photo of screen vs Typeset, sharp | 30 | 0 | 4 | -13 pts (-29 to +1) | 0.125 |
| pix2text+order: Photo of screen vs Typeset, sharp | 30 | 1 | 4 | -10 pts (-27 to +6) | 0.375 |
| easyocr: Photo of print vs Typeset, sharp | 30 | 2 | 3 | -3 pts (-18 to +12) | 1.000 |
| easyocr+order: Photo of print vs Typeset, sharp | 30 | 2 | 3 | -3 pts (-18 to +12) | 1.000 |
| pix2text: Photo of print vs Typeset, sharp | 30 | 0 | 3 | -10 pts (-25 to +3) | 0.250 |
| pix2text+order: Photo of print vs Typeset, sharp | 30 | 0 | 3 | -10 pts (-25 to +3) | 0.250 |
| easyocr: Photo of handwriting vs Typeset, sharp | 30 | 0 | 18 | -60 pts (-75 to -39) | < 0.001 |
| easyocr+order: Photo of handwriting vs Typeset, sharp | 30 | 0 | 18 | -60 pts (-75 to -39) | < 0.001 |
| pix2text: Photo of handwriting vs Typeset, sharp | 30 | 0 | 26 | -87 pts (-94 to -66) | < 0.001 |
| pix2text+order: Photo of handwriting vs Typeset, sharp | 30 | 0 | 26 | -87 pts (-94 to -66) | < 0.001 |

## Critical errors by type, all images (95% bootstrap interval)

| Type | easyocr | easyocr+order | pix2text | pix2text+order |
|---|---|---|---|---|
| number | 141 (100–191) | 128 (92–172) | 85 (56–123) | 75 (55–97) |
| decimal | 0 (0–0) | 0 (0–0) | 1 (0–3) | 1 (0–3) |
| sign operator | 122 (60–197) | 115 (58–182) | 47 (12–99) | 30 (11–59) |
| fraction exponent | 94 (39–159) | 94 (40–159) | 40 (19–65) | 33 (17–52) |
| unit currency | 57 (37–78) | 55 (36–76) | 29 (16–43) | 30 (18–44) |

## Energy per correct reading

| Energy model | Accuracy from | Energy per image (median, range of rounds) | Critical-free | Energy per correct reading (95% CI) |
|---|---|---|---|---|
| easyocr | easyocr+order | 70.1 J (65.0–71.1) | 40% | 175 J (133–237) |
| pix2text | pix2text+order | 13.5 J (13.0–15.2) | 54% | 25 J (21–32) |

easyocr uses 7.1× the energy of pix2text per correct reading (95% CI 4.9–9.6×). Images: Photo of screen, Photo of print, Photo of handwriting. Energy per image itself is only shown with the min–max of 3 rounds: the images were measured as one batch, so there is no per-image spread.

