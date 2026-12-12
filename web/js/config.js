// Where the services run, and the settings the study used.

export const OCR_URL = 'http://127.0.0.1:8766';      // OCR/ocr_serve.py
export const OLLAMA_URL = 'http://localhost:11434';  // ollama serve
export const STUDY_MODEL = 'phi4-mini';              // the model in benchmarks/answer_test.py

// The study's data, served from the repo root (see web/README.md).
export const DATA_ROOT = new URL('../../data/', import.meta.url).href;

// A line is flagged when its confidence is under the tool's cut-off. These are the
// cut-offs that caught 80% of each tool's bad readings in benchmarks/confidence_check.py
// (data/pilot/results/combined/confidence.md). They were picked on the study's own
// images, so on new photos they catch a bit less.
export const ENGINES = {
  pix2text: { label: 'Pix2Text', tool: 'pix2text+order', flagBelow: 0.9202, cutLabel: '0.92' },
  easyocr:  { label: 'EasyOCR',  tool: 'easyocr+order',  flagBelow: 0.5819, cutLabel: '0.58' },
};
export const ENGINE_ORDER = ['pix2text', 'easyocr'];

// Same prompt and options as benchmarks/answer_test.py, so an answer here can be
// compared with the study's answers.
export const PROMPT = (text) =>
  'Solve this math problem. Show brief working, then give the final answer ' +
  `on its own last line as: ANSWER: <answer>\n\nProblem: ${text}`;
export const SOLVE_OPTIONS = { temperature: 0, seed: 2026, num_predict: 1024 };

// The five image types of the pilot, in the order the reports use.
export const CONDITIONS = [
  { id: 'rendered',      label: 'Typeset, sharp' },
  { id: 'rendered_blur', label: 'Typeset, blurred' },
  { id: 'screen',        label: 'Photo of screen' },
  { id: 'printed',       label: 'Photo of print' },
  { id: 'handwritten',   label: 'Photo of handwriting' },
];
export const conditionLabel = (id) => CONDITIONS.find((c) => c.id === id)?.label ?? id;

export const ERROR_TYPES = [
  { id: 'number',            label: 'Number' },
  { id: 'sign_operator',     label: 'Sign or operator' },
  { id: 'fraction_exponent', label: 'Fraction or exponent' },
  { id: 'unit_currency',     label: 'Unit or currency' },
  { id: 'decimal',           label: 'Decimal point' },
];
export const errorTypeLabel = (id) => ERROR_TYPES.find((t) => t.id === id)?.label ?? id;
