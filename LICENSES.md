# Licenses

Every dataset, model and library this project used or cited, the version we tested, and the license it
comes under. First checked November 11, 2026; updated December 9, 2026 for the final runs.

**Short version.** Nothing we use has a No-Derivatives (ND) term, so photographing, retyping and blurring
problems is allowed. Two things limit us:

- **MathWriting** data is non-commercial and share-alike (CC BY-NC-SA 4.0).
- **Ultralytics**, which Pix2Text loads, is AGPL-3.0 (see [The AGPL-3.0 issue](#the-agpl-30-issue)).

A course project is non-commercial, so both are fine for this work.

How each license was checked:

| Mark | Meaning |
|---|---|
| Repo | The LICENSE file or license section in the official repository |
| Card | The license field on the official Hugging Face page |
| Site | The official download page |
| Paper | The license statement in the authors' paper |
| pip | The installed package's metadata |

Reference numbers point to [`RELATED_WORK.md`](RELATED_WORK.md).

## 1. Used in our results

### Data

| Dataset | What we took | Data license | Code license | Checked |
|---|---|---|---|---|
| **GSM8K** [1] | 20 word problems from the test split | MIT, (c) 2021 OpenAI | MIT (same repo) | Repo ([LICENSE](https://github.com/openai/grade-school-math/blob/master/LICENSE)), card |
| **MATH** [2] | 10 problems from the test split, downloaded from the `EleutherAI/hendrycks_math` copy | MIT, (c) 2021 Dan Hendrycks | MIT (same repo) | Repo ([LICENSE](https://github.com/hendrycks/math/blob/main/LICENSE)); the Hugging Face copy's card also says MIT |
| **MathWriting** [4] | 300 handwritten expressions from the test split, drawn as images in [`data/mathwriting/`](data/mathwriting/) | **CC BY-NC-SA 4.0**, (c) Google LLC | **Apache-2.0** (the example notebook `mathwriting_code_examples.ipynb` and other code in google-research) | Repo ([README "Licenses"](https://github.com/google-research/google-research/tree/master/mathwriting), [LICENSE](https://github.com/google-research/google-research/blob/master/LICENSE)), paper |
| **Our photos and renders** | 150 images of the 30 problems: typeset sharp and blurred, and photos of a screen, a printout and handwriting | Our own work | — | — |

**MathWriting: data and code are licensed separately.** Its README says: "The data is licensed by Google
LLC under the Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International license" and "The
code in this repository is released under the Apache 2 license." We use only the **data**. We wrote our
own code to draw the pen strokes as images ([`build_mathwriting.py`](data/tools/build_mathwriting.py)) and
did not copy the example notebook. So the CC BY-NC-SA terms apply to the images in `data/mathwriting/`,
and the Apache-2.0 terms would apply only if we reused Google's code.

What CC BY-NC-SA means for us:

- **NC:** non-commercial use only. A course project qualifies.
- **SA:** anything we share that is made from MathWriting (our 300 images) must carry the same license and
  credit Google. [`data/mathwriting/README.md`](data/mathwriting/README.md) says this, and those images are
  kept apart from the GSM8K/MATH images, which have their own notice in
  [`data/pilot/LICENSES.md`](data/pilot/LICENSES.md).

### Models and software, at the versions tested

All results were made with these versions (Python 3.12; see [`OCR/requirements.txt`](OCR/requirements.txt)).

| Component | Version tested | Role | License | Checked |
|---|---|---|---|---|
| **EasyOCR** | 1.7.2 | OCR tool A | Apache-2.0 | pip, repo |
| EasyOCR weights | `craft_mlt_25k`, `english_g2` (ship with 1.7.2) | Text detection and recognition | Ship with EasyOCR; not separately licensed | — |
| **Pix2Text** | 1.1.7 | OCR tool B (math-aware) | MIT | pip, repo |
| Pix2Text formula detector | `pix2text-mfd-1.5` | Finds formulas in the image | MIT | Card |
| Pix2Text formula recognizer | `pix2text-mfr-1.5` | Formula → LaTeX | MIT | Card |
| CnOCR / CnSTD | 2.3.3 / 1.2.8 | Pix2Text's text reader and detector | Apache-2.0 | pip |
| PP-OCRv3 English weights | via CnOCR/CnSTD | Text detection and recognition | Apache-2.0 | Card |
| RapidOCR | 3.9.2 | Used by CnSTD | Apache-2.0 | pip |
| **Ultralytics** | 8.4.210 | Loaded by Pix2Text's formula detector | **AGPL-3.0** ⚠️ | pip, [license page](https://ultralytics.com/license) |
| **Phi-4-mini** | `phi4-mini`, Ollama build `78fad5d182a7` | Solves each problem in the answer test | MIT | Card |
| Ollama | 0.40.16 | Runs Phi-4-mini locally | MIT | Repo |
| PyTorch | 2.15.0 | Runs EasyOCR and Pix2Text | BSD-3-Clause, with Apache-2.0 and MIT parts (no copyleft) | pip |
| ONNX Runtime | 1.31.1 | Runs Pix2Text's models | MIT | pip |
| FastAPI / Uvicorn | 0.162.4 / 0.54.0 | The OCR service | MIT / BSD-3-Clause | pip |
| KaTeX | (bundled in `sheets.html`) | Typesets the problems for printing and the screen | MIT | Repo |
| NumPy / Pillow / Matplotlib | 2.5.4 / 13.0.0 / 3.11.2 | Images, statistics, charts | BSD-3-Clause (some bundled parts 0BSD, MIT, Zlib, CC0) / MIT-CMU / Matplotlib license (PSF-based) | pip |

### The AGPL-3.0 issue

Ultralytics says AGPL-3.0 covers its code *and* models trained with it, and that running such models
through other code forms a combined work under AGPL. Pix2Text's own weights are labeled MIT, so the two
claims conflict. What it means for us:

- Running it for research on our own machines is allowed. Ultralytics lists non-profit and research use
  as not needing a commercial license.
- If we **distribute** the app or **serve it to other users over a network** (for example a hosted Lens),
  AGPL requires releasing that app's full source under AGPL. Our repo is already public, so this is
  manageable, but it rules out a closed-source or commercial Lens without an Ultralytics license.

## 2. Cited, not used in our results

| Dataset | Why we cite it | License | Checked |
|---|---|---|---|
| **PRM800K** [8] | Step-by-step human labels on solutions to MATH problems; cited as related work on checking math solutions | MIT, (c) 2023 OpenAI (covers the repo and the label data in it; the repo is archived, read-only since May 29, 2026) | Repo ([LICENSE](https://github.com/openai/prm800k/blob/main/LICENSE)) |
| **CROHME** 2013–2019 [5] | Handwritten single expressions | CC BY-NC-SA 3.0 | Site ([TC-11](https://tc11.cvc.uab.es/datasets/ICFHR-CROHME-2016_1/gt_1_1)) |
| **UniMER-1M / UniMER-Test** [6] | Printed and handwritten expression images | Apache-2.0 on the card (the HME100K part is *not* covered) | Card |
| **HME100K** [3] | Camera photos of handwritten expressions | **Not confirmed.** No official license found; a third-party mirror's CC BY 4.0 label doesn't bind the original. Not used for that reason | — |
| **Aida Calculus** (Kaggle) | Synthetic handwritten calculus expressions | Not named in what we found | — |
| **GSM8K-V** [7] | GSM8K as visual scenes; related work only | MIT (code repo) | Repo |

[8] H. Lightman *et al.*, "Let's verify step by step," arXiv:2305.20050, 2023.
Repository: <https://github.com/openai/prm800k>.

## 3. Still open

1. **Our repo has no LICENSE file.** MIT would match most of our dependencies.
2. **Our photos:** choose a license (CC BY 4.0 suggested) before publishing them as a dataset, and
   get the writer's consent if the handwriting is not a team member's.
