// Two hand-drawn SVG charts for the Results page. Series colours come from CSS
// (--s-easyocr, --s-pix2text); text always uses the text colours.

import { ENGINES } from './config.js';
import { esc, showTip, hideTip } from './ui.js';
import { pct, fmtP } from './stats.js';

const SERIES = ['easyocr', 'pix2text'];
function measure(text, size = 11) {
  // Close enough for placing a short label; Inter averages ~0.56em per character.
  return text.length * size * 0.56;
}

// --- Rate per image type: dot with its 95% interval, one row per type -----------------

export function rateChart(el, rows) {
  const width = Math.max(560, el.clientWidth);
  const labelW = Math.min(210, width * 0.3);
  const pW = 96;
  const x0 = labelW;
  const x1 = width - pW - 12;
  const top = 30;
  const rowH = 58;
  const groupGap = 34;
  const sx = (v) => x0 + v * (x1 - x0);

  let y = top;
  const placed = rows.map((r, i) => {
    if (r.group && (i === 0 || rows[i - 1].group !== r.group)) y += groupGap;
    const mid = y + rowH / 2;
    y += rowH;
    return { ...r, mid, groupStart: r.group && (i === 0 || rows[i - 1].group !== r.group) };
  });
  const height = y + 8;

  let s = '';
  // Gridlines and ticks.
  for (const t of [0, 0.25, 0.5, 0.75, 1]) {
    s += `<line class="grid" x1="${sx(t)}" x2="${sx(t)}" y1="${top - 4}" y2="${height - 8}" />`;
    s += `<text class="tick" x="${sx(t)}" y="${top - 12}" text-anchor="middle">${t * 100}%</text>`;
  }
  s += `<text class="tick head" x="${x1 + 30}" y="${top - 12}">Paired p</text>`;

  placed.forEach((r, i) => {
    if (r.groupStart) {
      s += `<text class="group-label" x="0" y="${r.mid - rowH / 2 - 12}">${esc(r.group)}</text>`;
      s += `<line class="rule strong" x1="0" x2="${width}" y1="${r.mid - rowH / 2 - 4}" y2="${r.mid - rowH / 2 - 4}" />`;
    }
    s += `<text class="row-label" x="0" y="${r.mid - 3}">${esc(r.label)}</text>`;
    s += `<text class="row-sub" x="0" y="${r.mid + 13}">${esc(r.sub)}</text>`;
    SERIES.forEach((e) => {
      const v = r.values[e];
      const yy = r.mid + (e === 'easyocr' ? -8 : 8);
      s += `<line class="ci s-${e}" x1="${sx(v.lo)}" x2="${sx(v.hi)}" y1="${yy}" y2="${yy}" />`;
      s += `<circle class="dot s-${e}" cx="${sx(v.rate)}" cy="${yy}" r="5" />`;
      // Name the series on the first row, beside its interval.
      if (i === 0) {
        const name = ENGINES[e].label;
        const right = sx(v.hi) + 8;
        const fitsRight = right + measure(name) < x1;
        s += `<text class="direct" x="${fitsRight ? right : sx(v.lo) - 8}" y="${yy + 4}" text-anchor="${fitsRight ? 'start' : 'end'}">${name}</text>`;
      }
      s += `<rect class="hit" data-row="${i}" data-e="${e}" x="${x0 - 6}" y="${yy - 8}" width="${x1 - x0 + 12}" height="16" />`;
    });
    s += `<text class="pval ${r.p < 0.05 ? 'sig' : ''}" x="${x1 + 30}" y="${r.mid + 4}">${fmtP(r.p)}</text>`;
    if (i < placed.length - 1 && !placed[i + 1].groupStart) {
      s += `<line class="rule" x1="0" x2="${width}" y1="${r.mid + rowH / 2}" y2="${r.mid + rowH / 2}" />`;
    }
  });

  el.innerHTML = `<svg class="chart-svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img"
    aria-label="Share of images read with no critical errors, EasyOCR and Pix2Text, by image type. The table view has every value.">${s}</svg>`;

  bindHover(el, (hit) => {
    const r = placed[Number(hit.dataset.row)];
    const e = hit.dataset.e;
    const v = r.values[e];
    return `<div class="tip-head"><span class="swatch s-${e}"></span>${ENGINES[e].label} · ${esc(r.label)}</div>
      <div><strong>${v.k} of ${v.n}</strong> read with no critical errors</div>
      <div class="muted">${pct(v.rate)} (95% interval ${pct(v.lo)}–${pct(v.hi)})</div>`;
  });
}

// --- Critical errors by type: paired horizontal bars ----------------------------------

export function typeChart(el, rows) {
  const width = Math.max(520, el.clientWidth);
  const labelW = Math.min(180, width * 0.28);
  const x0 = labelW;
  const x1 = width - 48;
  const bar = 12;
  const gap = 2;
  const rowH = bar * 2 + gap + 22;
  const top = 8;
  const max = Math.max(1, ...rows.flatMap((r) => SERIES.map((e) => r.values[e])));
  const step = niceStep(max);
  const domain = Math.ceil(max / step) * step;
  const sx = (v) => x0 + (v / domain) * (x1 - x0);
  const height = top + rows.length * rowH + 22;

  let s = '';
  for (let t = 0; t <= domain + 1e-9; t += step) {
    s += `<line class="grid" x1="${sx(t)}" x2="${sx(t)}" y1="${top}" y2="${height - 22}" />`;
    s += `<text class="tick" x="${sx(t)}" y="${height - 6}" text-anchor="middle">${t.toLocaleString()}</text>`;
  }
  rows.forEach((r, i) => {
    const yTop = top + i * rowH + 11;
    s += `<text class="row-label" x="0" y="${yTop + bar + 5}">${esc(r.label)}</text>`;
    SERIES.forEach((e, j) => {
      const v = r.values[e];
      const y = yTop + j * (bar + gap);
      const w = sx(v) - x0;
      if (w > 0) s += `<path class="bar s-${e}" d="${barPath(x0, y, w, bar, 4)}" />`;
      s += `<text class="bar-val" x="${x0 + w + 6}" y="${y + bar - 2}">${v}</text>`;
      s += `<rect class="hit" data-row="${i}" data-e="${e}" x="${x0}" y="${y - 1}" width="${x1 - x0}" height="${bar + 2}" />`;
    });
  });
  s += `<line class="axis" x1="${x0}" x2="${x0}" y1="${top}" y2="${height - 22}" />`;

  el.innerHTML = `<svg class="chart-svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img"
    aria-label="Critical errors by type for EasyOCR and Pix2Text.">${s}</svg>`;

  bindHover(el, (hit) => {
    const r = rows[Number(hit.dataset.row)];
    const e = hit.dataset.e;
    return `<div class="tip-head"><span class="swatch s-${e}"></span>${ENGINES[e].label}</div>
      <div><strong>${r.values[e]}</strong> ${esc(r.label.toLowerCase())} error${r.values[e] === 1 ? '' : 's'}</div>`;
  });
}

// A bar square at the baseline and rounded at its data end.
function barPath(x, y, w, h, r) {
  const rr = Math.min(r, w, h / 2);
  return `M${x},${y}H${x + w - rr}Q${x + w},${y} ${x + w},${y + rr}V${y + h - rr}Q${x + w},${y + h} ${x + w - rr},${y + h}H${x}Z`;
}

function niceStep(max) {
  const raw = max / 4;
  const mag = 10 ** Math.floor(Math.log10(raw));
  const n = raw / mag;
  return (n <= 1 ? 1 : n <= 2 ? 2 : n <= 5 ? 5 : 10) * mag;
}

function bindHover(el, html) {
  el.onmousemove = (ev) => {
    const hit = ev.target.closest?.('.hit');
    el.querySelectorAll('.hot').forEach((n) => n.classList.remove('hot'));
    if (!hit) { hideTip(); return; }
    const row = hit.dataset.row;
    const e = hit.dataset.e;
    el.querySelectorAll(`.hit[data-row="${row}"][data-e="${e}"]`).forEach((n) => n.classList.add('hot'));
    showTip(html(hit), ev.clientX, ev.clientY);
  };
  el.onmouseleave = () => {
    hideTip();
    el.querySelectorAll('.hot').forEach((n) => n.classList.remove('hot'));
  };
}
