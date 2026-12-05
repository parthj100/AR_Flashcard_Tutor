# Combined benchmark with uncertainty

30 problems, 133 images. Every value has a 95% interval:
Wilson for critical-free rates, Newcombe (method 10) for paired differences, bootstrap over problems (10,000 resamples) for CER and error counts. Paired comparisons use the exact McNemar test.
p-values are not corrected for multiple comparisons.

## Critical-free rate, all 30 problems

Each cell: critical-free / images (rate, 95% interval).

| Images | easyocr | easyocr+order | pix2text |
|---|---|---|---|
| Typeset, sharp | 18/30 (60%, 42%–75%) | 18/30 (60%, 42%–75%) | 26/30 (87%, 70%–95%) |
| Typeset, blurred | 10/30 (33%, 19%–51%) | 11/30 (37%, 22%–54%) | 26/30 (87%, 70%–95%) |
| Photo of screen | 18/30 (60%, 42%–75%) | 19/30 (63%, 46%–78%) | 22/30 (73%, 56%–86%) |
| Photo of print | 15/30 (50%, 33%–67%) | 15/30 (50%, 33%–67%) | 19/30 (63%, 46%–78%) |

## Critical-free rate, the 13 problems with a handwritten photo

10 of these are math-symbol problems. Compare handwriting with this table.

| Images | easyocr | easyocr+order | pix2text |
|---|---|---|---|
| Typeset, sharp | 3/13 (23%, 8%–50%) | 3/13 (23%, 8%–50%) | 10/13 (77%, 50%–92%) |
| Typeset, blurred | 1/13 (8%, 1%–33%) | 1/13 (8%, 1%–33%) | 9/13 (69%, 42%–87%) |
| Photo of screen | 2/13 (15%, 4%–42%) | 2/13 (15%, 4%–42%) | 9/13 (69%, 42%–87%) |
| Photo of print | 3/13 (23%, 8%–50%) | 3/13 (23%, 8%–50%) | 5/13 (38%, 18%–64%) |
| Photo of handwriting | 0/13 (0%, 0%–23%) | 0/13 (0%, 0%–23%) | 0/13 (0%, 0%–23%) |

## Critical-free rate, word problems only (20)

| Images | easyocr | easyocr+order | pix2text |
|---|---|---|---|
| Typeset, sharp | 18/20 (90%, 70%–97%) | 18/20 (90%, 70%–97%) | 19/20 (95%, 76%–99%) |
| Typeset, blurred | 10/20 (50%, 30%–70%) | 11/20 (55%, 34%–74%) | 20/20 (100%, 84%–100%) |
| Photo of screen | 18/20 (90%, 70%–97%) | 19/20 (95%, 76%–99%) | 16/20 (80%, 58%–92%) |
| Photo of print | 15/20 (75%, 53%–89%) | 15/20 (75%, 53%–89%) | 14/20 (70%, 48%–85%) |

## Critical-free rate, math-symbol problems only (10)

| Images | easyocr | easyocr+order | pix2text |
|---|---|---|---|
| Typeset, sharp | 0/10 (0%, 0%–28%) | 0/10 (0%, 0%–28%) | 7/10 (70%, 40%–89%) |
| Typeset, blurred | 0/10 (0%, 0%–28%) | 0/10 (0%, 0%–28%) | 6/10 (60%, 31%–83%) |
| Photo of screen | 0/10 (0%, 0%–28%) | 0/10 (0%, 0%–28%) | 6/10 (60%, 31%–83%) |
| Photo of print | 0/10 (0%, 0%–28%) | 0/10 (0%, 0%–28%) | 5/10 (50%, 24%–76%) |

## Character error rate (95% bootstrap interval)

| Images | easyocr | easyocr+order | pix2text |
|---|---|---|---|
| Typeset, sharp | 5.9% (3.6%–9.1%) | 3.6% (1.8%–6.4%) | 1.4% (0.3%–3.6%) |
| Typeset, blurred | 8.4% (5.8%–11.9%) | 3.9% (2.2%–6.5%) | 1.5% (0.2%–4.2%) |
| Photo of screen | 7.1% (3.9%–11.6%) | 5.5% (2.4%–10.0%) | 1.8% (0.4%–4.5%) |
| Photo of print | 8.1% (5.0%–12.1%) | 6.1% (3.3%–9.9%) | 4.4% (2.1%–7.7%) |

Same 13 problems as the handwritten photos:

| Images | easyocr | easyocr+order | pix2text |
|---|---|---|---|
| Typeset, sharp | 15.2% (7.5%–27.6%) | 12.2% (5.1%–24.4%) | 5.3% (0.7%–14.7%) |
| Typeset, blurred | 15.6% (7.8%–28.2%) | 11.3% (4.9%–23.1%) | 6.0% (0.6%–17.7%) |
| Photo of screen | 16.7% (8.7%–30.0%) | 14.4% (6.4%–28.0%) | 6.3% (1.1%–17.1%) |
| Photo of print | 16.3% (8.3%–29.6%) | 13.2% (6.1%–25.3%) | 13.9% (5.9%–27.7%) |
| Photo of handwriting | 53.9% (48.8%–60.8%) | 32.0% (27.1%–39.9%) | 60.3% (47.9%–68.7%) |

## Pix2Text against EasyOCR, same images

Positive difference = Pix2Text read more problems with no critical errors.

| Comparison | Problems | Only first fine | Only second fine | Difference in critical-free rate (95% CI) | McNemar p |
|---|---|---|---|---|---|
| pix2text vs easyocr, Typeset, sharp | 30 | 8 | 0 | +27 pts (+9 to +43) | 0.008 |
| pix2text vs easyocr+order, Typeset, sharp | 30 | 8 | 0 | +27 pts (+9 to +43) | 0.008 |
| pix2text vs easyocr, Typeset, blurred | 30 | 16 | 0 | +53 pts (+31 to +68) | < 0.001 |
| pix2text vs easyocr+order, Typeset, blurred | 30 | 15 | 0 | +50 pts (+28 to +65) | < 0.001 |
| pix2text vs easyocr, Photo of screen | 30 | 8 | 4 | +13 pts (-10 to +35) | 0.388 |
| pix2text vs easyocr+order, Photo of screen | 30 | 7 | 4 | +10 pts (-12 to +31) | 0.549 |
| pix2text vs easyocr, Photo of print | 30 | 8 | 4 | +13 pts (-9 to +34) | 0.388 |
| pix2text vs easyocr+order, Photo of print | 30 | 8 | 4 | +13 pts (-9 to +34) | 0.388 |
| pix2text vs easyocr, Photo of handwriting | 13 | 0 | 0 | +0 pts (-23 to +23) | 1.000 |
| pix2text vs easyocr+order, Photo of handwriting | 13 | 0 | 0 | +0 pts (-23 to +23) | 1.000 |

## Typeset against photo, same problems and tool

Negative difference = the photo was read worse than the sharp typeset image.

| Comparison | Problems | Only first fine | Only second fine | Difference in critical-free rate (95% CI) | McNemar p |
|---|---|---|---|---|---|
| easyocr: Typeset, blurred vs Typeset, sharp | 30 | 0 | 8 | -27 pts (-41 to -9) | 0.008 |
| easyocr+order: Typeset, blurred vs Typeset, sharp | 30 | 0 | 7 | -23 pts (-38 to -7) | 0.016 |
| pix2text: Typeset, blurred vs Typeset, sharp | 30 | 1 | 1 | +0 pts (-14 to +14) | 1.000 |
| easyocr: Photo of screen vs Typeset, sharp | 30 | 2 | 2 | +0 pts (-14 to +14) | 1.000 |
| easyocr+order: Photo of screen vs Typeset, sharp | 30 | 2 | 1 | +3 pts (-9 to +16) | 1.000 |
| pix2text: Photo of screen vs Typeset, sharp | 30 | 0 | 4 | -13 pts (-28 to +1) | 0.125 |
| easyocr: Photo of print vs Typeset, sharp | 30 | 1 | 4 | -10 pts (-24 to +5) | 0.375 |
| easyocr+order: Photo of print vs Typeset, sharp | 30 | 1 | 4 | -10 pts (-24 to +5) | 0.375 |
| pix2text: Photo of print vs Typeset, sharp | 30 | 1 | 8 | -23 pts (-41 to -4) | 0.039 |
| easyocr: Photo of handwriting vs Typeset, sharp | 13 | 0 | 3 | -23 pts (-50 to +4) | 0.250 |
| easyocr+order: Photo of handwriting vs Typeset, sharp | 13 | 0 | 3 | -23 pts (-50 to +4) | 0.250 |
| pix2text: Photo of handwriting vs Typeset, sharp | 13 | 0 | 10 | -77 pts (-92 to -41) | 0.002 |

## Critical errors by type, all images (95% bootstrap interval)

| Type | easyocr | easyocr+order | pix2text |
|---|---|---|---|
| number | 86 (44–137) | 76 (36–125) | 58 (30–95) |
| decimal | 1 (0–3) | 1 (0–3) | 0 (0–0) |
| sign operator | 106 (44–180) | 99 (42–167) | 42 (11–95) |
| fraction exponent | 88 (32–153) | 86 (31–150) | 28 (10–51) |
| unit currency | 45 (28–65) | 43 (26–63) | 10 (4–17) |

## Energy per correct reading

| Energy model | Accuracy from | Energy per image (median, range of rounds) | Critical-free | Energy per correct reading (95% CI) |
|---|---|---|---|---|
| easyocr | easyocr+order | 70.1 J (65.0–71.1) | 47% | 151 J (108–218) |
| pix2text | pix2text | 13.5 J (13.0–15.2) | 56% | 24 J (20–32) |

easyocr uses 6.2× the energy of pix2text per correct reading (95% CI 4.4–8.3×). Images: Photo of screen, Photo of print, Photo of handwriting. Energy per image itself is only shown with the min–max of 3 rounds: the images were measured as one batch, so there is no per-image spread.

