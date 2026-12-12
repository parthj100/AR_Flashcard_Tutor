// Loads the study's saved results straight from data/, so the Results page
// always shows what the benchmark scripts last wrote.
//
//   data/pilot/results/combined/scored.csv      every reading, scored
//   data/pilot/results/combined/readings.jsonl  every reading's boxes and confidences
//   data/pilot/results/combined/answers.jsonl   phi4-mini's answer to every reading
//   data/pilot/results/combined/summary_ci.md   energy figures (measured separately)
//   data/mathwriting/results/combined/scored.csv

import { DATA_ROOT, ENGINES, ENGINE_ORDER } from './config.js';
import { sameAnswer } from './answer.js';
import { auc } from './stats.js';

const PILOT = `${DATA_ROOT}pilot/`;
const COMBINED = `${PILOT}results/combined/`;
const TOOL_TO_ENGINE = Object.fromEntries(ENGINE_ORDER.map((e) => [ENGINES[e].tool, e]));

export function photoUrl(image) {
  const ext = image.startsWith('rendered') ? 'png' : 'jpg';
  return `${PILOT}photos/${image}.${ext}`;
}

// --- Parsing ----------------------------------------------------------------

function parseCSV(text) {
  const rows = [];
  let row = [];
  let field = '';
  let quoted = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) {
      if (c === '"') {
        if (text[i + 1] === '"') { field += '"'; i++; } else quoted = false;
      } else field += c;
    } else if (c === '"') quoted = true;
    else if (c === ',') { row.push(field); field = ''; }
    else if (c === '\n') { row.push(field); rows.push(row); row = []; field = ''; }
    else if (c !== '\r') field += c;
  }
  if (field !== '' || row.length) { row.push(field); rows.push(row); }
  const [head, ...body] = rows;
  return body
    .filter((r) => r.length > 1 || r[0] !== '')
    .map((r) => Object.fromEntries(head.map((h, j) => [h, r[j] ?? ''])));
}

const parseJSONL = (text) => text.split('\n').filter((l) => l.trim()).map((l) => JSON.parse(l));

async function fetchText(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url.replace(DATA_ROOT, 'data/')}: HTTP ${r.status}`);
  return r.text();
}

// --- Problems (also used by the Scan page's study photos) ---------------------

let problemsCache;
export function loadProblems() {
  problemsCache ??= fetchText(`${PILOT}problems.jsonl`)
    .then(parseJSONL)
    .catch((e) => { problemsCache = null; throw e; });
  return problemsCache;
}

// --- The whole study ----------------------------------------------------------

let studyCache;
export function loadStudy() {
  studyCache ??= build().catch((e) => { studyCache = null; throw e; });
  return studyCache;
}

async function build() {
  const [scored, readings, answers, summaryMd, mwScored] = await Promise.all([
    fetchText(`${COMBINED}scored.csv`).then(parseCSV),
    fetchText(`${COMBINED}readings.jsonl`).then(parseJSONL),
    fetchText(`${COMBINED}answers.jsonl`).then(parseJSONL).catch(() => []),
    fetchText(`${COMBINED}summary_ci.md`).catch(() => ''),
    fetchText(`${DATA_ROOT}mathwriting/results/combined/scored.csv`).then(parseCSV).catch(() => []),
  ]);

  // phi4-mini's two answers to each problem's own text, and its answer to each reading.
  const baseline = {};
  const answerByKey = {};
  for (const a of answers) {
    if (a.condition === 'text') (baseline[a.problem_id] ??= []).push(a.answer);
    else answerByKey[a.key] = a;
  }

  // Boxes and the lowest box confidence for each reading.
  const readingByKey = {};
  for (const rd of readings) {
    const boxes = rd.lines.flatMap((ln) => (ln.segments?.length ? ln.segments : [ln]));
    readingByKey[`${rd.photo_id}|${rd.model}`] = {
      lines: rd.lines,
      size: rd.image_size,
      lowest: boxes.length ? Math.min(...boxes.map((b) => b.confidence)) : 0,
    };
  }

  // One entry per image, with both tools' readings.
  const byImage = new Map();
  for (const r of scored) {
    const engine = TOOL_TO_ENGINE[r.tool];
    if (!engine) continue;
    let img = byImage.get(r.image);
    if (!img) {
      img = {
        key: r.image,
        problemId: r.problem_id,
        condition: r.condition,
        set: r.source === 'gsm8k' ? 'word' : 'symbol',
        source: r.source === 'gsm8k' ? 'GSM8K' : 'MATH',
        reference: r.reference,
        url: photoUrl(r.image),
        tools: {},
      };
      byImage.set(r.image, img);
    }
    const rd = readingByKey[`${r.image}|${engine}`];
    const ans = answerByKey[`${r.image}|${r.tool}`];
    const base = baseline[r.problem_id] || [];
    img.tools[engine] = {
      free: r.critical_free === '1',
      errors: Number(r.critical_errors),
      byType: {
        number: Number(r.crit_number),
        decimal: Number(r.crit_decimal),
        sign_operator: Number(r.crit_sign_operator),
        fraction_exponent: Number(r.crit_fraction_exponent),
        unit_currency: Number(r.crit_unit_currency),
      },
      detail: parseDetail(r.critical_detail),
      cer: Number(r.cer),
      seconds: Number(r.seconds),
      text: r.ocr_text,
      lines: rd?.lines || [],
      size: rd?.size || null,
      lowest: rd?.lowest ?? null,
      answer: ans ? ans.answer : null,
      changed: ans ? !base.some((b) => sameAnswer(b, ans.answer)) : null,
    };
  }
  const images = [...byImage.values()].filter((i) => i.tools.easyocr && i.tools.pix2text);

  // MathWriting: pairs of (EasyOCR fine, Pix2Text fine) per image.
  const mw = new Map();
  for (const r of mwScored) {
    const engine = TOOL_TO_ENGINE[r.tool];
    if (!engine) continue;
    (mw.get(r.image) || mw.set(r.image, {}).get(r.image))[engine] = r.critical_free === '1';
  }
  const mathwriting = [...mw.values()].filter((p) => 'easyocr' in p && 'pix2text' in p);

  return {
    images,
    baseline,
    mathwriting,
    answerTest: answerTest(images),
    confidence: confidence(images),
    energy: parseEnergy(summaryMd),
  };
}

function parseDetail(s) {
  return String(s || '')
    .split('; ')
    .filter(Boolean)
    .map((part) => {
      const m = part.match(/^(\w+):\s*(.*)$/);
      return m ? { type: m[1], text: m[2] } : { type: '', text: part };
    });
}

// How often phi4-mini's answer changed, with and without a critical error.
function answerTest(images) {
  const out = { withError: { changed: 0, n: 0 }, without: { changed: 0, n: 0 } };
  for (const img of images) {
    for (const t of Object.values(img.tools)) {
      if (t.changed === null) continue;
      const cell = t.free ? out.without : out.withError;
      cell.n += 1;
      if (t.changed) cell.changed += 1;
    }
  }
  return out.withError.n ? out : null;
}

// How well each tool's lowest confidence separates bad readings from good ones.
function confidence(images) {
  const out = {};
  for (const e of ENGINE_ORDER) {
    const items = images
      .map((img) => img.tools[e])
      .filter((t) => t.lowest !== null)
      .map((t) => ({ score: t.lowest, bad: !t.free }));
    out[e] = auc(items);
  }
  return out;
}

// Energy is measured by benchmarks/ocr_eval, not saved per image, so it is read
// from the report.
function parseEnergy(md) {
  const ratio = md.match(/easyocr uses ([\d.]+)× the energy of pix2text per correct reading \(95% CI ([\d.]+)–([\d.]+)×\)/);
  const perImage = (name) => md.match(new RegExp(`\\|\\s*${name}\\s*\\|\\s*${name}\\+order\\s*\\|\\s*([\\d.]+) J`))?.[1];
  if (!ratio) return null;
  return {
    ratio: Number(ratio[1]),
    lo: Number(ratio[2]),
    hi: Number(ratio[3]),
    easyocrJ: Number(perImage('easyocr')),
    pix2textJ: Number(perImage('pix2text')),
  };
}
