# Combined benchmark: same problems, every image type

30 problems, 150 images. Unless a table says otherwise, each cell is the share of images read with no critical errors.

## All 30 problems

| Images | easyocr | easyocr+order | pix2text | pix2text+order |
|---|---|---|---|---|
| Typeset, sharp | 18/30 (60%) | 18/30 (60%) | 27/30 (90%) | 27/30 (90%) |
| Typeset, blurred | 10/30 (33%) | 11/30 (37%) | 26/30 (87%) | 26/30 (87%) |
| Photo of screen | 18/30 (60%) | 19/30 (63%) | 23/30 (77%) | 24/30 (80%) |
| Photo of print | 17/30 (57%) | 17/30 (57%) | 24/30 (80%) | 24/30 (80%) |
| Photo of handwriting | 0/30 (0%) | 0/30 (0%) | 1/30 (3%) | 1/30 (3%) |

## Word problems only

| Images | easyocr | easyocr+order | pix2text | pix2text+order |
|---|---|---|---|---|
| Typeset, sharp | 18/20 (90%) | 18/20 (90%) | 19/20 (95%) | 19/20 (95%) |
| Typeset, blurred | 10/20 (50%) | 11/20 (55%) | 20/20 (100%) | 20/20 (100%) |
| Photo of screen | 18/20 (90%) | 19/20 (95%) | 16/20 (80%) | 16/20 (80%) |
| Photo of print | 17/20 (85%) | 17/20 (85%) | 17/20 (85%) | 17/20 (85%) |
| Photo of handwriting | 0/20 (0%) | 0/20 (0%) | 0/20 (0%) | 0/20 (0%) |

## Math-symbol problems only

| Images | easyocr | easyocr+order | pix2text | pix2text+order |
|---|---|---|---|---|
| Typeset, sharp | 0/10 (0%) | 0/10 (0%) | 8/10 (80%) | 8/10 (80%) |
| Typeset, blurred | 0/10 (0%) | 0/10 (0%) | 6/10 (60%) | 6/10 (60%) |
| Photo of screen | 0/10 (0%) | 0/10 (0%) | 7/10 (70%) | 8/10 (80%) |
| Photo of print | 0/10 (0%) | 0/10 (0%) | 7/10 (70%) | 7/10 (70%) |
| Photo of handwriting | 0/10 (0%) | 0/10 (0%) | 1/10 (10%) | 1/10 (10%) |

## Critical errors by type, all images

| Type | easyocr | easyocr+order | pix2text | pix2text+order |
|---|---|---|---|---|
| number | 141 | 128 | 85 | 75 |
| decimal | 0 | 0 | 1 | 1 |
| sign operator | 122 | 115 | 47 | 30 |
| fraction exponent | 94 | 94 | 40 | 33 |
| unit currency | 57 | 55 | 29 | 30 |

## Character error rate

| Images | easyocr | easyocr+order | pix2text | pix2text+order |
|---|---|---|---|---|
| Typeset, sharp | 5.9% | 3.6% | 1.3% | 1.2% |
| Typeset, blurred | 8.4% | 3.9% | 1.3% | 1.0% |
| Photo of screen | 7.1% | 5.5% | 1.7% | 1.3% |
| Photo of print | 5.7% | 3.5% | 1.8% | 2.2% |
| Photo of handwriting | 60.3% | 35.7% | 59.9% | 59.0% |

## Same problem: sharp typeset image against photo

Counts problems by whether each version was read with no critical errors.

| Photo | Tool | Problems | Both fine | Only typeset fine | Only photo fine | Neither |
|---|---|---|---|---|---|---|
| Photo of screen | easyocr | 30 | 16 | 2 | 2 | 10 |
| Photo of screen | easyocr+order | 30 | 17 | 1 | 2 | 10 |
| Photo of screen | pix2text | 30 | 23 | 4 | 0 | 3 |
| Photo of screen | pix2text+order | 30 | 23 | 4 | 1 | 2 |
| Photo of print | easyocr | 30 | 15 | 3 | 2 | 10 |
| Photo of print | easyocr+order | 30 | 15 | 3 | 2 | 10 |
| Photo of print | pix2text | 30 | 24 | 3 | 0 | 3 |
| Photo of print | pix2text+order | 30 | 24 | 3 | 0 | 3 |
| Photo of handwriting | easyocr | 30 | 0 | 18 | 0 | 12 |
| Photo of handwriting | easyocr+order | 30 | 0 | 18 | 0 | 12 |
| Photo of handwriting | pix2text | 30 | 1 | 26 | 0 | 3 |
| Photo of handwriting | pix2text+order | 30 | 1 | 26 | 0 | 3 |
