# Does a critical error change the answer?

Model: phi4-mini (78fad5d182a7), temperature 0, seed 2026. Each answer from an OCR reading is compared
with the answer to the problem text as written. See `benchmarks/answer_test.py`.

Same text asked twice: same answer on 28/30 problems. A reading's answer counts as
unchanged if it matches either answer to the problem text.

## Answer changed, by whether the scorer found a critical error

Each cell: readings whose answer changed / readings (rate, 95% interval).

| Readings | All | Word problems | Math-symbol problems |
|---|---|---|---|
| With a critical error | 112/133 (84%, 77%–89%) | 46/63 (73%, 61%–82%) | 66/70 (94%, 86%–98%) |
| No critical error | 21/167 (13%, 8%–18%) | 11/137 (8%, 5%–14%) | 10/30 (33%, 19%–51%) |

Difference: +72 points (95% bootstrap interval over problems +61 to +81).

## Answer changed, by image type

| Images | easyocr+order | pix2text+order |
|---|---|---|
| Typeset, sharp | 12/30 (40%, 25%–58%) | 6/30 (20%, 10%–37%) |
| Typeset, blurred | 13/30 (43%, 27%–61%) | 6/30 (20%, 10%–37%) |
| Photo of screen | 11/30 (37%, 22%–54%) | 7/30 (23%, 12%–41%) |
| Photo of print | 12/30 (40%, 25%–58%) | 8/30 (27%, 14%–44%) |
| Photo of handwriting | 29/30 (97%, 83%–99%) | 29/30 (97%, 83%–99%) |

3 replies had no final answer; they count as changed.

