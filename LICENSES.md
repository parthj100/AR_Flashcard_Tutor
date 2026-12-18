# Licenses

What our project uses and the license for each. None of the datasets has a No-Derivatives term, so we were
allowed to typeset, photograph and copy out the problems.

## Datasets

| Dataset | What we used | License |
|---|---|---|
| [GSM8K](https://github.com/openai/grade-school-math) | 20 word problems | MIT |
| [MATH](https://github.com/hendrycks/math) | 10 problems with math symbols | MIT |
| [MathWriting](https://arxiv.org/abs/2404.10690) | 300 handwritten expressions, drawn as images | CC BY-NC-SA 4.0 |
| Our images and photos | The 30 problems as typeset images and photos | Our own work |

- The GSM8K and MATH copyright notices are in [data/pilot/LICENSE.txt](data/pilot/LICENSE.txt).
- MathWriting can only be used non-commercially, and anything made from it has to keep the same license.
  This covers everything in [data/mathwriting](data/mathwriting/README.md).

## OCR tools and model

| What | Used for | License |
|---|---|---|
| [EasyOCR](https://github.com/JaidedAI/EasyOCR) 1.7.2 | Reading the images | Apache 2.0 |
| [Pix2Text](https://github.com/breezedeus/Pix2Text) 1.1.7 | Reading the images | MIT |
| Pix2Text's formula models ([mfd-1.5](https://huggingface.co/breezedeus/pix2text-mfd-1.5), [mfr-1.5](https://huggingface.co/breezedeus/pix2text-mfr-1.5)) | Finding and reading formulas | MIT |
| [CnOCR](https://github.com/breezedeus/CnOCR) and [CnSTD](https://github.com/breezedeus/CnSTD) | Finding and reading text inside Pix2Text | Apache 2.0 |
| [Ultralytics](https://github.com/ultralytics/ultralytics) | Runs Pix2Text's formula finder | AGPL-3.0 |
| [Phi-4-mini](https://huggingface.co/microsoft/Phi-4-mini-instruct) | Solving the problems | MIT |

Ultralytics is the strict one. Running it on our own computers for research is fine. If we ever gave the app
to other people or hosted it online, AGPL-3.0 would mean sharing the app's full source code under the same
license.

## Other software

| What | Used for | License |
|---|---|---|
| [Ollama](https://github.com/ollama/ollama) | Running Phi-4-mini | MIT |
| [KaTeX](https://github.com/KaTeX/KaTeX) | Showing math in the app and the typeset images | MIT |
| PyTorch | Running EasyOCR | BSD-3-Clause and other permissive licenses |
| ONNX Runtime | Running Pix2Text | MIT |
| FastAPI | The OCR service | MIT |
| Uvicorn | The OCR service | BSD-3-Clause |
