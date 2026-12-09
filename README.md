# Lens

Lens is a study app. A student takes a photo of a math problem, OCR reads the text, and a local
language model works from that text.

**Our question this semester:** how well can OCR read a math problem from a photo?

We compare two OCR tools on the same images: **EasyOCR** (general) and **Pix2Text** (built for math).
Our main measure is **critical errors**: misreads that change the math, such as a wrong number, decimal
point, sign, fraction, power or unit.

## What's new in this branch

- **Both tools in one service.** The app can switch between EasyOCR and Pix2Text.
- **Combined benchmark.** The same 30 problems as typeset images (30 sharp, 30 blurred) and as 90 real
  photos (30 printed, 30 on a screen, 30 handwritten).
- **Automatic scoring.** Counts critical errors by type.
- **Reading order.** Fixes the order of words and lines for both tools.
- **Energy.** Energy per image for both tools. See [benchmarks/ocr_eval/](benchmarks/ocr_eval/).
- **Hand labels.** We each labeled 40 transcripts (Parthkumar Joshi sheet A, Alexis Juarez Gomez sheet B). The scorer agreed with us on 38 of 40 (kappa 0.89).
  See [benchmarks/README.md](benchmarks/README.md#photo-pilot-running-and-scoring).
- **Licenses and related work.** See [LICENSES.md](LICENSES.md) and [RELATED_WORK.md](RELATED_WORK.md).

## Results so far

Images read with no critical errors, out of the number of images tested. The range is the 95% interval. A p under 0.05 means the gap is
unlikely to be chance.

| Images | EasyOCR | Pix2Text | p |
|---|---|---|---|
| Typeset, sharp | 18/30 = 60% (42–75%) | 27/30 = 90% (74–97%) | 0.004 |
| Typeset, blurred | 11/30 = 37% (22–54%) | 26/30 = 87% (70–95%) | < 0.001 |
| Photo of screen | 19/30 = 63% (46–78%) | 24/30 = 80% (63–90%) | 0.267 |
| Photo of print | 17/30 = 57% (39–73%) | 24/30 = 80% (63–90%) | 0.065 |
| Photo of handwriting | 0/30 = 0% (0–11%) | 1/30 = 3% (1–17%) | 1.000 |
| MathWriting handwriting, many writers | 7/300 = 2% (1–5%) | 142/300 = 47% (42–53%) | < 0.001 |

- Both tools use the reading-order fix.
- The printed and handwritten photos were retaken in December. See [data/pilot/README.md](data/pilot/README.md#importing).
- Neither tool can read our handwriting (one writer). Most pages have at least one misread number.
- EasyOCR used 6.4 times the energy of Pix2Text per correct reading (95% CI 4.8–9.1×). Per photo it was
  38 J against 8 J, measured on all 90 photos on an M5 Pro MacBook.
- A critical error usually changes phi4-mini's answer: 112 of 133 readings (84%, 77–89%), against 21 of
  167 (13%, 8–18%) without one. See [answers.md](data/pilot/results/combined/answers.md).
- Each tool's own confidence is lower on bad readings (AUC 0.84 EasyOCR, 0.86 Pix2Text, 150 readings each), but less
  clearly without handwriting. See [confidence.md](data/pilot/results/combined/confidence.md).
- All numbers: [summary_ci.md](data/pilot/results/combined/summary_ci.md).

## Run the app

You need Python 3.12 and [Ollama](https://ollama.com/).

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r OCR/requirements.txt
ollama pull phi4-mini
```

Then run each of these in its own terminal and open <http://localhost:5500>:

```bash
OLLAMA_ORIGINS='*' ollama serve
.venv/bin/python OCR/ocr_serve.py
python3 -m http.server 5500 --directory prototype
```

Help: [prototype/SETUP.md](prototype/SETUP.md)

## Run the benchmarks

- **Accuracy:** [benchmarks/README.md](benchmarks/README.md)
- **Energy:** [benchmarks/ocr_eval/README.md](benchmarks/ocr_eval/README.md)
- **Answer test and confidence check:** [benchmarks/README.md](benchmarks/README.md#does-a-critical-error-change-the-answer)

## Run the tests

```bash
.venv/bin/python -m unittest discover -s benchmarks -p "test_*.py"
.venv/bin/python -m unittest discover -s benchmarks/ocr_eval -p "test_*.py"
.venv/bin/python -m unittest discover -s OCR -p "test_*.py"
.venv/bin/python -m unittest discover -s data/tools -p "test_*.py"
```

## What's in each folder

| Folder | What it is |
|---|---|
| [prototype/](prototype/) | The web app |
| [OCR/](OCR/) | The OCR service |
| [benchmarks/](benchmarks/) | Scripts that run and score the OCR tools |
| [data/pilot/](data/pilot/) | Problems, images, photos and results |
| [data/mathwriting/](data/mathwriting/) | MathWriting handwriting test (CC BY-NC-SA 4.0) |
| [Research Updates/](Research%20Updates/) | Progress reports |
| [archive/](archive/) | Spring 2026 work (YOLO, CLIP) |

[ALGORITHMS.md](ALGORITHMS.md) and [CARDS.md](CARDS.md) are also from Spring 2026.

## References

- JaidedAI. *EasyOCR*. [GitHub](https://github.com/JaidedAI/EasyOCR)
- Breezedeus. *Pix2Text*. [GitHub](https://github.com/breezedeus/Pix2Text)
- Microsoft. *Phi-4-mini*. [Hugging Face](https://huggingface.co/microsoft/Phi-4-mini-instruct)
- Ollama. *Local LLM runtime*. [ollama.com](https://ollama.com/)
- Cobbe, K., et al. (2021). *Training Verifiers to Solve Math Word Problems* (GSM8K). arXiv:2110.14168.
- Hendrycks, D., et al. (2021). *Measuring Mathematical Problem Solving With the MATH Dataset*. arXiv:2103.03874.
