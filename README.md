# Lens

Lens is a study app. A student takes a photo of a math problem, OCR reads it, and a local language model
solves it.

**Our question:** how well can OCR read a math problem from a photo?

We tested two OCR tools on the same images: **EasyOCR** (general purpose) and **Pix2Text** (built for
math). We count **critical errors**: misreads that change the math, such as a wrong number, sign,
fraction, power or unit.

## Results

Share of images read with no critical errors. The range in brackets is the 95% interval. A p under 0.05
means the difference between the tools is unlikely to be chance.

| Images | EasyOCR | Pix2Text | p |
|---|---|---|---|
| Typeset, sharp (30) | 60% (42–75%) | 90% (74–97%) | 0.004 |
| Typeset, blurred (30) | 37% (22–54%) | 87% (70–95%) | < 0.001 |
| Photo of screen (30) | 63% (46–78%) | 80% (63–90%) | 0.267 |
| Photo of print (30) | 57% (39–73%) | 80% (63–90%) | 0.065 |
| Photo of handwriting (30) | 0% (0–11%) | 3% (1–17%) | 1.000 |
| MathWriting handwriting, many writers (300) | 2% (1–5%) | 47% (42–53%) | < 0.001 |

- Pix2Text did better on every image type. The gap is clear on typeset images and on MathWriting, but not
  on our photos of a screen or a printed page.
- Neither tool could read our handwriting.
- A critical error usually changed phi4-mini's answer: 84% of the time, against 13% without one.
- EasyOCR used 6.4 times as much energy as Pix2Text per correct reading (38 J against 8 J per photo).
- A tool's own confidence score is lower on bad readings (AUC 0.84 for EasyOCR, 0.86 for Pix2Text), so
  the app can flag lines for the student to check.
- Our automatic scorer agreed with our hand labels on 38 of 40 readings.

All numbers: [summary_ci.md](data/pilot/results/combined/summary_ci.md).

## Run the app

You need Python 3.12 and [Ollama](https://ollama.com/). One-time setup:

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

More help: [prototype/SETUP.md](prototype/SETUP.md). The new web app, with a Scan page and a Results page,
is in [web/](web/README.md).

## Run the benchmarks and tests

- Accuracy, answer test and confidence check: [benchmarks/README.md](benchmarks/README.md)
- Energy: [benchmarks/ocr_eval/README.md](benchmarks/ocr_eval/README.md)

```bash
.venv/bin/python -m unittest discover -s benchmarks -p "test_*.py"
.venv/bin/python -m unittest discover -s benchmarks/ocr_eval -p "test_*.py"
.venv/bin/python -m unittest discover -s OCR -p "test_*.py"
.venv/bin/python -m unittest discover -s data/tools -p "test_*.py"
```

## Folders

| Folder | What it is |
|---|---|
| [web/](web/) | The new web app (Scan and Results) |
| [prototype/](prototype/) | The Spring web app, with the OCR switch added |
| [OCR/](OCR/) | The OCR service |
| [benchmarks/](benchmarks/) | Scripts that run and score the OCR tools |
| [data/pilot/](data/pilot/) | Our 30 problems, their images and the results |
| [data/mathwriting/](data/mathwriting/) | MathWriting handwriting test (CC BY-NC-SA 4.0) |
| [Research Updates/](Research%20Updates/) | Progress reports |
| [archive/](archive/) | Spring 2026 work (YOLO, CLIP) |

Also: [LICENSES.md](LICENSES.md), [RELATED_WORK.md](RELATED_WORK.md), and from Spring 2026,
[ALGORITHMS.md](ALGORITHMS.md) and [CARDS.md](CARDS.md).

## References

- JaidedAI. *EasyOCR*. [GitHub](https://github.com/JaidedAI/EasyOCR)
- Breezedeus. *Pix2Text*. [GitHub](https://github.com/breezedeus/Pix2Text)
- Microsoft. *Phi-4-mini*. [Hugging Face](https://huggingface.co/microsoft/Phi-4-mini-instruct)
- Ollama. *Local LLM runtime*. [ollama.com](https://ollama.com/)
- Cobbe, K., et al. (2021). *Training Verifiers to Solve Math Word Problems* (GSM8K). arXiv:2110.14168.
- Hendrycks, D., et al. (2021). *Measuring Mathematical Problem Solving With the MATH Dataset*. arXiv:2103.03874.
