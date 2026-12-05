# MathWriting handwriting test

300 handwritten math expressions from the test split of MathWriting, written by many people, drawn as
images from their pen strokes. A separate test of handwriting for the OCR tools; see
[`benchmarks/README.md`](../../benchmarks/README.md#mathwriting-handwriting-test).

| File | What it is |
|---|---|
| `images/` | One PNG per expression, drawn from the original strokes |
| `references.csv` | The correct text, converted from the dataset's LaTeX label |
| `problems.jsonl` | Each expression's MathWriting sample id and original labels |
| `manifest.csv` | One row per image, condition `mathwriting` |
| `selection.json` | Seed, sample size and how many expressions were left out and why |
| `results/combined/` | Both tools' readings, scored |
| `raw/` | The downloaded strokes. Git-ignored, not redistributed |

Rebuild with [`data/tools/build_mathwriting.py`](../tools/build_mathwriting.py).

## License

The images and references here are adapted from **MathWriting** by P. Gervais, A. Fadeeva and A. Maksai
(Google), licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Changes: a
sample of the test split was drawn as images, and labels were converted from LaTeX to plain text. This folder
is shared under the same license, for non-commercial use only. The rest of the repository is not.

> P. Gervais, A. Fadeeva, and A. Maksai, "MathWriting: A dataset for handwritten mathematical expression
> recognition," arXiv:2404.10690, 2024.
