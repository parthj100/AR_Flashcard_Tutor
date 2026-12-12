// Small shared helpers: escaping, OCR text markup, icons, tooltip.

export const esc = (s) =>
  String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

export const $ = (sel, root = document) => root.querySelector(sel);
export const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

// Numbers and math symbols are where critical errors happen, so they are marked
// for the reader to check.
const CRITICAL = /(\d+(?:[.,]\d+)*|[+\-−–×÷*/=<>≤≥^√%$π])/g;

function markCritical(raw) {
  const text = String(raw ?? '');
  let out = '';
  let last = 0;
  for (const m of text.matchAll(CRITICAL)) {
    out += esc(text.slice(last, m.index)) + `<span class="crit">${esc(m[0])}</span>`;
    last = m.index + m[0].length;
  }
  return out + esc(text.slice(last));
}

// Pix2Text wraps formulas in $...$. Draw them with KaTeX when it has loaded.
// The pattern follows TeX: no space just inside the dollars, and no digit right
// after the closing one, so "$3 and $5" stays text.
const INLINE_MATH = /\$(?=\S)([^$]*?\S)\$(?!\d)/g;

export function renderOcrLine(raw, { latex = false } = {}) {
  const text = String(raw ?? '');
  if (!latex) return markCritical(text);
  let out = '';
  let last = 0;
  for (const m of text.matchAll(INLINE_MATH)) {
    out += markCritical(text.slice(last, m.index)) + renderTex(m[1]);
    last = m.index + m[0].length;
  }
  return out + markCritical(text.slice(last));
}

// A model reply: \( \), \[ \] and $$ $$ math drawn with KaTeX, the rest as text.
// Single $ is left alone because replies use it for dollars.
const REPLY_MATH = /\\\(([\s\S]+?)\\\)|\\\[([\s\S]+?)\\\]|\$\$([\s\S]+?)\$\$/g;

export function renderReply(raw) {
  const text = String(raw ?? '');
  if (!window.katex) return esc(text);
  let out = '';
  let last = 0;
  for (const m of text.matchAll(REPLY_MATH)) {
    const tex = m[1] ?? m[2] ?? m[3];
    out += esc(text.slice(last, m.index)) + katexOr(tex, m[1] === undefined, m[0]);
    last = m.index + m[0].length;
  }
  return out + esc(text.slice(last));
}

// A final answer such as "\(\frac{3}{4}\)" or "\boxed{12}", drawn when it is LaTeX.
export function renderAnswer(raw) {
  let s = String(raw ?? '').trim();
  const outer = s.match(/^\\\(([\s\S]*)\\\)$/) || s.match(/^\\\[([\s\S]*)\\\]$/) || s.match(/^\$\$?([\s\S]*?)\$\$?$/);
  if (outer) s = outer[1].trim();
  if (!window.katex || !/[\\^_{}]/.test(s)) return esc(outer ? s : raw);
  return katexOr(s, false, raw);
}

function katexOr(tex, display, raw) {
  try {
    return window.katex.renderToString(tex, { throwOnError: false, displayMode: display });
  } catch {
    return esc(raw);
  }
}

function renderTex(tex) {
  if (window.katex) {
    try {
      return `<span class="tex" title="${esc(tex)}">${window.katex.renderToString(tex, { throwOnError: false })}</span>`;
    } catch { /* fall through to raw LaTeX */ }
  }
  return `<code class="tex-raw">${esc(tex)}</code>`;
}

// --- Icons (inline SVG, 16px, stroke follows currentColor) -----------------
const svg = (body, size = 16) =>
  `<svg class="ico" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${body}</svg>`;

export const icon = {
  check: (s) => svg('<path d="M20 6 9 17l-5-5"/>', s),
  x: (s) => svg('<path d="M18 6 6 18M6 6l12 12"/>', s),
  alert: (s) => svg('<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/>', s),
  upload: (s) => svg('<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m17 8-5-5-5 5M12 3v12"/>', s),
  camera: (s) => svg('<path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/>', s),
  image: (s) => svg('<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="m21 15-5-5L5 21"/>', s),
  close: (s) => svg('<path d="M18 6 6 18M6 6l12 12"/>', s),
  left: (s) => svg('<path d="m15 18-6-6 6-6"/>', s),
  right: (s) => svg('<path d="m9 18 6-6-6-6"/>', s),
  refresh: (s) => svg('<path d="M21 12a9 9 0 1 1-3-6.7L21 8"/><path d="M21 3v5h-5"/>', s),
  stop: (s) => svg('<rect x="6" y="6" width="12" height="12" rx="2"/>', s),
  table: (s) => svg('<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 10h18M9 4v16"/>', s),
  chart: (s) => svg('<path d="M3 3v18h18"/><circle cx="9" cy="13" r="2"/><circle cx="15" cy="8" r="2"/>', s),
};

// Good / bad outcome, always icon + words so it never relies on colour.
export function outcome(ok, okText, badText) {
  return ok
    ? `<span class="outcome good">${icon.check(14)}<span>${esc(okText)}</span></span>`
    : `<span class="outcome bad">${icon.x(14)}<span>${esc(badText)}</span></span>`;
}

// --- Tooltip ----------------------------------------------------------------
const tip = () => document.getElementById('tooltip');

export function showTip(html, x, y) {
  const t = tip();
  t.innerHTML = html;
  t.hidden = false;
  const pad = 14;
  const r = t.getBoundingClientRect();
  let left = x + pad;
  let top = y + pad;
  if (left + r.width > window.innerWidth - 8) left = x - r.width - pad;
  if (top + r.height > window.innerHeight - 8) top = y - r.height - pad;
  t.style.left = `${Math.max(8, left)}px`;
  t.style.top = `${Math.max(8, top)}px`;
}

export function hideTip() {
  tip().hidden = true;
}

// Seconds as "0.18 s" or "5.7 s".
export const fmtSeconds = (s) => `${s < 1 ? s.toFixed(2) : s.toFixed(1)} s`;
