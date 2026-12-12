// Keeps track of whether the OCR service and Ollama are up, and shows it in the
// top bar. Pages listen for the "lens:status" event.

import { ENGINES, ENGINE_ORDER, STUDY_MODEL } from './config.js';
import { ocrHealth, ollamaModels } from './services.js';
import { esc } from './ui.js';

export const status = {
  ocr: { state: 'checking', engines: {} },   // engines: { pix2text: 'ready' | 'loading' | 'missing' }
  llm: { state: 'checking', models: [] },
};

let timer = null;

export function startStatus() {
  const tick = async () => {
    await Promise.all([checkOcr(), checkLlm()]);
    render();
    window.dispatchEvent(new CustomEvent('lens:status'));
    const settling = status.ocr.state !== 'ready' || Object.values(status.ocr.engines).includes('loading');
    timer = setTimeout(tick, settling ? 4000 : 15000);
  };
  clearTimeout(timer);
  tick();
}

async function checkOcr() {
  try {
    const h = await ocrHealth();
    const engines = {};
    for (const e of ENGINE_ORDER) {
      const m = h.models?.[e];
      engines[e] = !m ? 'missing' : m.loaded ? 'ready' : 'loading';
    }
    status.ocr = { state: 'ready', engines };
  } catch {
    status.ocr = { state: 'offline', engines: {} };
  }
}

async function checkLlm() {
  try {
    status.llm = { state: 'ready', models: await ollamaModels() };
  } catch {
    status.llm = { state: 'offline', models: [] };
  }
}

export const engineState = (e) => status.ocr.engines[e] || (status.ocr.state === 'offline' ? 'offline' : 'checking');
const hasModel = (name) => status.llm.models.some((m) => m === name || m.split(':')[0] === name.split(':')[0]);

function pill(state, label, title) {
  return `<span class="pill ${state}" title="${esc(title)}"><span class="dot" aria-hidden="true"></span>${esc(label)}</span>`;
}

function render() {
  const el = document.getElementById('status');
  if (!el) return;
  let ocr;
  if (status.ocr.state === 'offline') {
    ocr = pill('bad', 'OCR offline', 'Start it with: .venv/bin/python OCR/ocr_serve.py');
  } else {
    const parts = ENGINE_ORDER.map((e) => {
      const s = status.ocr.engines[e];
      return `${ENGINES[e].label}${s === 'loading' ? ' loading…' : s === 'missing' ? ' not installed' : ''}`;
    });
    const states = Object.values(status.ocr.engines);
    const state = states.every((s) => s === 'ready') ? 'good' : states.includes('ready') ? 'warn' : 'bad';
    ocr = pill(state, parts.join(' · '), 'OCR service on port 8766');
  }
  let llm;
  if (status.llm.state === 'offline') {
    llm = pill('bad', 'LLM offline', "Start it with: OLLAMA_ORIGINS='*' ollama serve");
  } else if (hasModel(STUDY_MODEL)) {
    llm = pill('good', STUDY_MODEL, 'Ollama on port 11434');
  } else if (status.llm.models.length) {
    llm = pill('warn', `${status.llm.models[0].split(':')[0]} (no ${STUDY_MODEL})`, `Run: ollama pull ${STUDY_MODEL}`);
  } else {
    llm = pill('bad', `No model · pull ${STUDY_MODEL}`, `Run: ollama pull ${STUDY_MODEL}`);
  }
  el.innerHTML = ocr + llm;
}
