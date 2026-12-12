# MathWriting handwriting test

300 handwritten math expressions from the MathWriting test set, written by many people. The images are
drawn from the original pen strokes. We use them as a separate handwriting test; see
[benchmarks/README.md](../../benchmarks/README.md#mathwriting-handwriting-test).

| File | What it is |
|---|---|
| `images/` | One image per expression |
| `references.csv` | The correct text, converted from the dataset's LaTeX |
| `manifest.csv` | One row per image |
| `problems.jsonl`, `selection.json` | Where each expression came from, and how the sample was drawn |
| `results/combined/` | Both tools' readings, scored |
| `raw/` | The downloaded data (not in the repo) |

Rebuild with [build_mathwriting.py](../tools/build_mathwriting.py).

## License

The images and references are adapted from **MathWriting** by P. Gervais, A. Fadeeva and A. Maksai
(Google), under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). We drew a sample of
the test set as images and converted the labels from LaTeX to plain text. This folder is shared under the
same license, for non-commercial use only. The rest of the repository is not.

> P. Gervais, A. Fadeeva, and A. Maksai, "MathWriting: A dataset for handwritten mathematical expression
> recognition," arXiv:2404.10690, 2024.
