# Lens

Lens is a study app. You take a photo of a math problem, OCR reads it, and a small language model running
on your laptop solves it.

For our project we tested how well OCR can read a math problem from a photo. We compared two free tools,
EasyOCR and Pix2Text, on the same images. We counted critical errors, which are mistakes that change the
math, like a wrong number or a missing minus sign.

The full write-up is in our [final paper](report/report.pdf).

By Parthkumar Joshi and Alexis Juarez Gomez.

## The app

The app runs in the browser and has two pages:

- Scan: upload a photo or take one with the camera, and pick Pix2Text, EasyOCR or both. The app shows the
  text and highlights the lines to check. You fix any mistakes, and then phi4-mini solves the problem.
- Results: charts of our results, and every photo and typeset image with what each tool read.

The OCR tools and the model run on your computer, so the photo never leaves it.

## Results

Images read with no critical errors:

| Images | EasyOCR | Pix2Text | p-value |
|---|---|---|---|
| Typeset, sharp | 18/30 (60%) | 27/30 (90%) | 0.004 |
| Typeset, blurred | 11/30 (37%) | 26/30 (87%) | < 0.001 |
| Photo of a screen | 19/30 (63%) | 24/30 (80%) | 0.267 |
| Photo of a printed page | 17/30 (57%) | 24/30 (80%) | 0.065 |
| Photo of our handwriting | 0/30 (0%) | 1/30 (3%) | 1.000 |
| MathWriting handwriting | 7/300 (2%) | 142/300 (47%) | < 0.001 |

- Pix2Text scored higher on every type of image, but the difference on our own photos is not significant.
- Neither tool could read our handwriting.
- When a reading had a critical error, phi4-mini's answer changed in 112 of 133 cases (84%). Without one it
  changed in 21 of 167 (13%).
- EasyOCR used 6.4 times as much energy as Pix2Text per correct reading.

The full tables, with 95% intervals, are here for
[our 30 problems](data/pilot/results/combined/summary_ci.md) and for
[MathWriting](data/mathwriting/results/combined/summary_ci.md).

## Running the app

You need Python 3.12 and [Ollama](https://ollama.com/).

**macOS and Linux:**

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r OCR/requirements.txt
ollama pull phi4-mini
```

**Windows (PowerShell):**

```powershell
py -3.12 -m venv .venv
.venv\Scripts\pip install -r OCR\requirements.txt
ollama pull phi4-mini
```

Start these from the repo root, each in its own terminal.

**macOS and Linux:**

```bash
OLLAMA_ORIGINS='*' ollama serve
.venv/bin/python OCR/ocr_serve.py
python3 -m http.server 5500 --bind 127.0.0.1
```

**Windows (PowerShell).** Ollama starts by itself on Windows. Quit it first (right-click its icon in the
taskbar, then Quit Ollama) so it restarts with the setting below:

```powershell
$env:OLLAMA_ORIGINS="*"; ollama serve
.venv\Scripts\python OCR\ocr_serve.py
py -m http.server 5500 --bind 127.0.0.1
```

Then open <http://127.0.0.1:5500/web/>.

On a Mac or Linux, if Ollama is already running, quit it before you run `ollama serve`. The OCR tools take a few
seconds to load, and the top of the page shows when they are ready.

## Running the tests

**macOS and Linux:**

```bash
.venv/bin/python -m unittest discover -s benchmarks -p "test_*.py"
.venv/bin/python -m unittest discover -s benchmarks/ocr_eval -p "test_*.py"
.venv/bin/python -m unittest discover -s OCR -p "test_*.py"
.venv/bin/python -m unittest discover -s data/tools -p "test_*.py"
```

**Windows (PowerShell):**

```powershell
.venv\Scripts\python -m unittest discover -s benchmarks -p "test_*.py"
.venv\Scripts\python -m unittest discover -s benchmarks\ocr_eval -p "test_*.py"
.venv\Scripts\python -m unittest discover -s OCR -p "test_*.py"
.venv\Scripts\python -m unittest discover -s data\tools -p "test_*.py"
```

The energy measurement only works on Apple Silicon Macs.

## Folders

- [web](web/): the app
- [OCR](OCR/): the service that runs EasyOCR and Pix2Text
- [benchmarks](benchmarks/): scripts that run the tools and score them
- [data](data/): the problems, images and results
- [report](report/report.pdf): our final paper
- [slides](slides/): our final presentation
- [Appendix](Appendix/): all 150 images we tested in one place, and a [PDF](Appendix/Appendix.pdf) that shows them
  by problem
- [Research Updates](Research%20Updates/): our progress reports from Fall 2026

## Sources

- [EasyOCR](https://github.com/JaidedAI/EasyOCR)
- [Pix2Text](https://github.com/breezedeus/Pix2Text)
- [Phi-4-mini](https://huggingface.co/microsoft/Phi-4-mini-instruct)
- GSM8K: Cobbe et al., 2021, [arXiv:2110.14168](https://arxiv.org/abs/2110.14168)
- MATH: Hendrycks et al., 2021, [arXiv:2103.03874](https://arxiv.org/abs/2103.03874)
- MathWriting: Gervais et al., 2024, [arXiv:2404.10690](https://arxiv.org/abs/2404.10690)

GSM8K and MATH are under the MIT license ([notice](data/pilot/LICENSE.txt)). MathWriting is under
CC BY-NC-SA 4.0, so [that folder](data/mathwriting/README.md) can only be used non-commercially. See
[LICENSES.md](LICENSES.md) for everything we used.
