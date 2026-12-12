// Clients for the two local services: the OCR service and Ollama.

import { OCR_URL, OLLAMA_URL, PROMPT, SOLVE_OPTIONS } from './config.js';

// --- OCR (OCR/ocr_serve.py) ---------------------------------------------------

export async function ocrHealth() {
  const r = await fetch(`${OCR_URL}/health`);
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  return r.json(); // { default_model, models: { easyocr: { loaded, version, ... }, ... } }
}

// conf 0 keeps every box, as the benchmarks did. Unsure boxes are flagged in the
// app rather than dropped.
export async function ocrRead(dataUrl, model) {
  const r = await fetch(`${OCR_URL}/ocr`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ image: dataUrl, model, conf: 0 }),
  });
  if (!r.ok) {
    const text = await r.text().catch(() => '');
    let detail = text;
    try { detail = JSON.parse(text).detail ?? text; } catch { /* plain text */ }
    throw new Error(`OCR service: ${String(detail).slice(0, 160) || `HTTP ${r.status}`}`);
  }
  return r.json(); // { model, inference_ms, image_size, raw_text, plain_text, lines: [...] }
}

// --- Ollama ---------------------------------------------------------------------

export async function ollamaModels() {
  const r = await fetch(`${OLLAMA_URL}/api/tags`);
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  const j = await r.json();
  return (j.models || []).map((m) => m.name);
}

// Ask the model to solve the problem, calling onText with the reply so far as it
// streams. Resolves with { reply, tokens, seconds }.
export async function solve(model, text, { onText, signal } = {}) {
  const r = await fetch(`${OLLAMA_URL}/api/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      model,
      stream: true,
      options: SOLVE_OPTIONS,
      messages: [{ role: 'user', content: PROMPT(text) }],
    }),
    signal,
  });
  if (!r.ok) {
    const body = await r.text().catch(() => '');
    throw new Error(`Ollama: ${body.slice(0, 160) || `HTTP ${r.status}`}`);
  }
  const reader = r.body.getReader();
  const decoder = new TextDecoder();
  let buffer = '';
  let reply = '';
  let final = {};
  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    let nl;
    while ((nl = buffer.indexOf('\n')) >= 0) {
      const line = buffer.slice(0, nl).trim();
      buffer = buffer.slice(nl + 1);
      if (!line) continue;
      const msg = JSON.parse(line);
      if (msg.error) throw new Error(`Ollama: ${msg.error}`);
      reply += msg.message?.content || '';
      onText?.(reply);
      if (msg.done) final = msg;
    }
  }
  return {
    reply,
    tokens: final.eval_count ?? null,
    seconds: final.total_duration ? final.total_duration / 1e9 : null,
  };
}
