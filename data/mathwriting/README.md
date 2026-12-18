# MathWriting test

300 handwritten math expressions from the MathWriting test set, written by many different people. We drew
them as images from the original pen strokes.

- `images/`: the images
- `references.csv`: the correct text
- `manifest.csv`: a list of every image
- `problems.jsonl`, `selection.json`: which expressions we picked and how
- `results/combined/`: the results

`data/tools/build_mathwriting.py` rebuilds the images.

## License

MathWriting is by P. Gervais, A. Fadeeva and A. Maksai (Google),
[arXiv:2404.10690](https://arxiv.org/abs/2404.10690), under
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). We drew a sample of it as images and
converted the LaTeX labels to plain text. This folder is under the same license, so it can only be used
non-commercially.
