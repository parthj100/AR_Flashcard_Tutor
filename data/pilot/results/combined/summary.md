# Combined benchmark: same problems, every image type

30 problems, 133 images. Unless a table says otherwise, each cell is the share of images read with no critical errors.

## All 30 problems

| Images | easyocr | easyocr+order | pix2text |
|---|---|---|---|
| Typeset, sharp | 18/30 (60%) | 18/30 (60%) | 26/30 (87%) |
| Typeset, blurred | 10/30 (33%) | 11/30 (37%) | 26/30 (87%) |
| Photo of screen | 18/30 (60%) | 19/30 (63%) | 22/30 (73%) |
| Photo of print | 15/30 (50%) | 15/30 (50%) | 19/30 (63%) |

## Only the 13 problems that have a handwritten photo

10 of these are math-symbol problems, so they are harder than the full set. Compare handwriting with this table, not the one above.

| Images | easyocr | easyocr+order | pix2text |
|---|---|---|---|
| Typeset, sharp | 3/13 (23%) | 3/13 (23%) | 10/13 (77%) |
| Typeset, blurred | 1/13 (8%) | 1/13 (8%) | 9/13 (69%) |
| Photo of screen | 2/13 (15%) | 2/13 (15%) | 9/13 (69%) |
| Photo of print | 3/13 (23%) | 3/13 (23%) | 5/13 (38%) |
| Photo of handwriting | 0/13 (0%) | 0/13 (0%) | 0/13 (0%) |

## Word problems only

| Images | easyocr | easyocr+order | pix2text |
|---|---|---|---|
| Typeset, sharp | 18/20 (90%) | 18/20 (90%) | 19/20 (95%) |
| Typeset, blurred | 10/20 (50%) | 11/20 (55%) | 20/20 (100%) |
| Photo of screen | 18/20 (90%) | 19/20 (95%) | 16/20 (80%) |
| Photo of print | 15/20 (75%) | 15/20 (75%) | 14/20 (70%) |

## Math-symbol problems only

| Images | easyocr | easyocr+order | pix2text |
|---|---|---|---|
| Typeset, sharp | 0/10 (0%) | 0/10 (0%) | 7/10 (70%) |
| Typeset, blurred | 0/10 (0%) | 0/10 (0%) | 6/10 (60%) |
| Photo of screen | 0/10 (0%) | 0/10 (0%) | 6/10 (60%) |
| Photo of print | 0/10 (0%) | 0/10 (0%) | 5/10 (50%) |

## Critical errors by type, all images

| Type | easyocr | easyocr+order | pix2text |
|---|---|---|---|
| number | 86 | 76 | 58 |
| decimal | 1 | 1 | 0 |
| sign operator | 106 | 99 | 42 |
| fraction exponent | 88 | 86 | 28 |
| unit currency | 45 | 43 | 10 |

## Character error rate

| Images | easyocr | easyocr+order | pix2text |
|---|---|---|---|
| Typeset, sharp | 5.9% | 3.6% | 1.4% |
| Typeset, blurred | 8.4% | 3.9% | 1.5% |
| Photo of screen | 7.1% | 5.5% | 1.8% |
| Photo of print | 8.1% | 6.1% | 4.4% |

Same 13 problems as the handwritten photos:

| Images | easyocr | easyocr+order | pix2text |
|---|---|---|---|
| Typeset, sharp | 15.2% | 12.2% | 5.3% |
| Typeset, blurred | 15.6% | 11.3% | 6.0% |
| Photo of screen | 16.7% | 14.4% | 6.3% |
| Photo of print | 16.3% | 13.2% | 13.9% |
| Photo of handwriting | 53.9% | 32.0% | 60.3% |

## Same problem: sharp typeset image against photo

Counts problems by whether each version was read with no critical errors.

| Photo | Tool | Problems | Both fine | Only typeset fine | Only photo fine | Neither |
|---|---|---|---|---|---|---|
| Photo of screen | easyocr | 30 | 16 | 2 | 2 | 10 |
| Photo of screen | easyocr+order | 30 | 17 | 1 | 2 | 10 |
| Photo of screen | pix2text | 30 | 22 | 4 | 0 | 4 |
| Photo of print | easyocr | 30 | 14 | 4 | 1 | 11 |
| Photo of print | easyocr+order | 30 | 14 | 4 | 1 | 11 |
| Photo of print | pix2text | 30 | 18 | 8 | 1 | 3 |
| Photo of handwriting | easyocr | 13 | 0 | 3 | 0 | 10 |
| Photo of handwriting | easyocr+order | 13 | 0 | 3 | 0 | 10 |
| Photo of handwriting | pix2text | 13 | 0 | 10 | 0 | 3 |
