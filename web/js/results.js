// Results page: the study's headline numbers, two charts, and every image with
// both tools' readings against the correct text.

import { CONDITIONS, conditionLabel, ENGINES, ERROR_TYPES, errorTypeLabel, STUDY_MODEL } from './config.js';
import { loadStudy } from './data.js';
import { rate, mcnemar, fmtP, pct } from './stats.js';
import { rateChart, typeChart } from './charts.js';
import { wordDiff } from './diff.js';
import { esc, $, icon, outcome, fmtSeconds } from './ui.js';

const SERIES = ['easyocr', 'pix2text'];
const SETS = [['all', 'All problems'], ['word', 'Word problems'], ['symbol', 'Math-symbol problems']];
const OUTCOMES = [
  ['all', 'Any result'],
  ['both', 'Both read it'],
  ['pix2text', 'Only Pix2Text read it'],
  ['easyocr', 'Only EasyOCR read it'],
  ['neither', 'Neither read it'],
];

export function mount(root, arg) {
  const st = {
    data: null,
    pending: arg,
    set: 'all',
    view: 'chart',
    cond: 'all',
    outcome: 'all',
    q: '',
    boxes: 'pix2text',
    detail: null,
  };

  root.innerHTML = `<div class="page results-page" id="r-page">
    <p class="loading-line"><span class="spinner sm"></span>Loading the study's results…</p></div>`;
  const page = $('#r-page', root);

  let resizeTimer;
  const onResize = () => { clearTimeout(resizeTimer); resizeTimer = setTimeout(renderCharts, 120); };
  const onKey = (ev) => {
    if (!st.detail) return;
    if (ev.key === 'Escape') closeDetail();
    else if (ev.key === 'ArrowLeft') step(-1);
    else if (ev.key === 'ArrowRight') step(1);
  };
  window.addEventListener('resize', onResize);
  window.addEventListener('keydown', onKey);

  loadStudy()
    .then((data) => {
      st.data = data;
      renderPage();
      if (st.pending) openDetail(st.pending);
    })
    .catch((err) => {
      page.innerHTML = `
        <div class="offline">
          <p><strong>Could not load the study's results.</strong> ${esc(err.message)}</p>
          <p>Serve the app from the repo root so it can read <code>data/</code>:</p>
          <code>python3 -m http.server 5500 --bind 127.0.0.1</code>
          <p class="muted">Then open <a href="http://127.0.0.1:5500/web/">127.0.0.1:5500/web/</a>.</p>
        </div>`;
    });

  // --- Page ------------------------------------------------------------------------

  function renderPage() {
    const d = st.data;
    page.innerHTML = `
      <header class="page-head">
        <p class="eyebrow">Results · Fall 2026</p>
        <h1 class="display">How well can OCR read a math problem from a photo?</h1>
        <p class="lede">We read the same ${countProblems()} problems as typeset images and as photos
          (${d.images.length} images) with two OCR tools: <strong>EasyOCR</strong>, a general tool, and
          <strong>Pix2Text</strong>, built for math. A <em>critical error</em> is a misread that changes the
          math: a wrong number, decimal point, sign, fraction, power or unit.</p>
      </header>

      <section class="tiles" aria-label="Main findings">${tiles()}</section>

      <section class="section" aria-labelledby="h-rates">
        <div class="section-head">
          <div>
            <h2 id="h-rates">Read with no critical errors</h2>
            <p class="section-sub">Share of images, with its 95% interval. The p compares the two tools on the
              same images (exact McNemar test); under 0.05, the gap is unlikely to be chance.</p>
          </div>
          <div class="section-tools">
            <div class="seg" id="set-seg" aria-label="Problems"></div>
            <div class="seg" id="view-seg" aria-label="View">
              <button type="button" class="seg-btn" data-v="chart">${icon.chart(14)}Chart</button>
              <button type="button" class="seg-btn" data-v="table">${icon.table(14)}Table</button>
            </div>
          </div>
        </div>
        ${legend()}
        <div class="chart" id="chart-rates"></div>
      </section>

      <section class="section" aria-labelledby="h-types">
        <div class="section-head">
          <div>
            <h2 id="h-types">Critical errors by type</h2>
            <p class="section-sub" id="types-sub"></p>
          </div>
        </div>
        ${legend()}
        <div class="chart" id="chart-types"></div>
      </section>

      <section class="section" aria-labelledby="h-images">
        <div class="section-head">
          <div>
            <h2 id="h-images">Every image</h2>
            <p class="section-sub">Open an image to see both readings against the correct text, the critical
              errors the scorer found, and what ${STUDY_MODEL} answered.</p>
          </div>
        </div>
        <div class="filters">
          <div class="chips" id="cond-chips"></div>
          <label class="select-wrap"><span class="sr-only">Result</span><select id="outcome">${OUTCOMES.map(([v, l]) => `<option value="${v}">${l}</option>`).join('')}</select></label>
          <input type="search" id="q" class="search" placeholder="Search problem or text" aria-label="Search problems" />
          <span class="count" id="count"></span>
        </div>
        <div class="grid" id="grid"></div>
      </section>

      <footer class="page-foot">
        <p>Computed in the browser from <code>data/pilot/results/combined/</code> and
          <code>data/mathwriting/results/combined/</code>, with the study's methods: Wilson intervals,
          exact McNemar tests. Full tables: <a href="../data/pilot/results/combined/summary_ci.md">summary_ci.md</a>,
          <a href="../data/pilot/results/combined/answers.md">answers.md</a>,
          <a href="../data/pilot/results/combined/confidence.md">confidence.md</a>.</p>
      </footer>

      <div class="modal" id="modal" hidden></div>`;

    $('#set-seg', page).addEventListener('click', (ev) => {
      const b = ev.target.closest('[data-v]');
      if (!b) return;
      st.set = b.dataset.v;
      renderControls();
      renderCharts();
      renderGrid();
    });
    $('#view-seg', page).addEventListener('click', (ev) => {
      const b = ev.target.closest('[data-v]');
      if (!b) return;
      st.view = b.dataset.v;
      renderControls();
      renderCharts();
    });
    $('#cond-chips', page).addEventListener('click', (ev) => {
      const b = ev.target.closest('[data-c]');
      if (!b) return;
      st.cond = b.dataset.c;
      renderControls();
      renderGrid();
    });
    $('#outcome', page).addEventListener('change', (ev) => { st.outcome = ev.target.value; renderGrid(); });
    $('#q', page).addEventListener('input', (ev) => { st.q = ev.target.value.trim().toLowerCase(); renderGrid(); });

    renderControls();
    renderCharts();
    renderGrid();
  }

  function countProblems() {
    return new Set(st.data.images.map((i) => i.problemId)).size;
  }

  function legend() {
    return `<div class="legend">${SERIES.map((e) => `<span class="legend-item"><span class="swatch s-${e}"></span>${ENGINES[e].label}</span>`).join('')}</div>`;
  }

  function renderControls() {
    const imgs = st.data.images;
    const n = (set) => new Set(imgs.filter((i) => set === 'all' || i.set === set).map((i) => i.problemId)).size;
    $('#set-seg', page).innerHTML = SETS.map(([v, l]) =>
      `<button type="button" class="seg-btn ${st.set === v ? 'on' : ''}" data-v="${v}" aria-pressed="${st.set === v}">${l} (${n(v)})</button>`).join('');
    $('#view-seg', page).querySelectorAll('[data-v]').forEach((b) => {
      b.classList.toggle('on', b.dataset.v === st.view);
      b.setAttribute('aria-pressed', b.dataset.v === st.view);
    });
    $('#cond-chips', page).innerHTML = [['all', 'All images'], ...CONDITIONS.map((c) => [c.id, c.label])].map(([v, l]) =>
      `<button type="button" class="chip ${st.cond === v ? 'on' : ''}" data-c="${v}" aria-pressed="${st.cond === v}">${esc(l)}</button>`).join('');
  }

  // --- Tiles -------------------------------------------------------------------------

  function tiles() {
    const d = st.data;
    const out = [];
    const a = d.answerTest;
    if (a) {
      out.push(tile('A critical error changed the answer',
        pct(a.withError.changed / a.withError.n),
        `of the time (${a.withError.changed} of ${a.withError.n} readings), against ${pct(a.without.changed / a.without.n)} with no critical error. ${STUDY_MODEL}, temperature 0.`));
    }
    if (d.energy) {
      const e = d.energy;
      out.push(tile('EasyOCR used more energy per correct reading',
        `${e.ratio}×`,
        `that of Pix2Text (95% interval ${e.lo}–${e.hi}×). About ${Math.round(e.easyocrJ)} J against ${Math.round(e.pix2textJ)} J per photo, on an M5 Pro MacBook.`));
    }
    const c = d.confidence;
    if (c.pix2text !== null && c.easyocr !== null) {
      out.push(tile("A tool's own confidence flags bad readings",
        `AUC ${c.pix2text.toFixed(2)}`,
        `for Pix2Text and ${c.easyocr.toFixed(2)} for EasyOCR, using each image's lowest box confidence. 0.5 is a coin toss, 1 is perfect.`));
    }
    const hand = d.images.filter((i) => i.condition === 'handwritten');
    const mw = d.mathwriting;
    if (hand.length) {
      const ours = SERIES.map((e) => hand.filter((i) => i.tools[e].free).length);
      const note = mw.length
        ? `of ${mw.length} MathWriting expressions by many writers were read with no critical errors by Pix2Text. On our own handwriting: ${ours[0]} of ${hand.length} (EasyOCR) and ${ours[1]} of ${hand.length} (Pix2Text).`
        : `EasyOCR ${ours[0]} of ${hand.length}, Pix2Text ${ours[1]} of ${hand.length} with no critical errors.`;
      const value = mw.length ? pct(mw.filter((p) => p.pix2text).length / mw.length) : `${ours[1]} / ${hand.length}`;
      out.push(tile('Handwriting is the hard case', value, note));
    }
    return out.join('');
  }

  function tile(label, value, note) {
    return `<article class="tile"><p class="tile-label">${esc(label)}</p><p class="tile-value">${esc(value)}</p><p class="tile-note">${esc(note)}</p></article>`;
  }

  // --- Charts ----------------------------------------------------------------------------

  function setImages() {
    return st.data.images.filter((i) => st.set === 'all' || i.set === st.set);
  }

  function rateRows() {
    const imgs = setImages();
    const rows = CONDITIONS.map((c) => {
      const xs = imgs.filter((i) => i.condition === c.id);
      return pairRow(c.label, `${xs.length} images`, xs.map((i) => ({ easyocr: i.tools.easyocr.free, pix2text: i.tools.pix2text.free })));
    }).filter((r) => r.n);
    const mw = st.data.mathwriting;
    if (st.set === 'all' && mw.length) {
      rows.push({ ...pairRow('MathWriting handwriting', `${mw.length} expressions, many writers`, mw), group: 'Another dataset' });
    }
    return rows;
  }

  function pairRow(label, sub, pairs) {
    const n = pairs.length;
    const k = (e) => pairs.filter((p) => p[e]).length;
    const b = pairs.filter((p) => p.pix2text && !p.easyocr).length;
    const c = pairs.filter((p) => p.easyocr && !p.pix2text).length;
    return { label, sub, n, values: { easyocr: rate(k('easyocr'), n), pix2text: rate(k('pix2text'), n) }, b, c, p: mcnemar(b, c) };
  }

  function renderCharts() {
    if (!st.data) return;
    const ratesEl = $('#chart-rates', page);
    const rows = rateRows();
    if (st.view === 'table') {
      ratesEl.innerHTML = `
        <div class="table-wrap"><table class="data-table">
          <thead><tr><th>Images</th><th>EasyOCR</th><th>Pix2Text</th><th>Difference</th><th>Only Pix2Text</th><th>Only EasyOCR</th><th>Paired p</th></tr></thead>
          <tbody>${rows.map((r) => `<tr>
            <td>${esc(r.label)}<span class="muted"> · ${esc(r.sub)}</span></td>
            ${SERIES.map((e) => { const v = r.values[e]; return `<td class="num">${v.k}/${v.n} · ${pct(v.rate)} <span class="muted">(${pct(v.lo)}–${pct(v.hi)})</span></td>`; }).join('')}
            <td class="num">${signedPts(r.values.pix2text.rate - r.values.easyocr.rate)}</td>
            <td class="num">${r.b}</td><td class="num">${r.c}</td>
            <td class="num">${fmtP(r.p)}</td></tr>`).join('')}</tbody>
        </table></div>`;
    } else {
      rateChart(ratesEl, rows);
    }

    const imgs = setImages();
    const typeRows = ERROR_TYPES.map((t) => ({
      label: t.label,
      values: Object.fromEntries(SERIES.map((e) => [e, imgs.reduce((s, i) => s + i.tools[e].byType[t.id], 0)])),
    })).sort((a, b) => (b.values.easyocr + b.values.pix2text) - (a.values.easyocr + a.values.pix2text));
    $('#types-sub', page).textContent =
      `Every critical error the scorer found in the ${imgs.length} images${st.set === 'all' ? '' : ` of ${SETS.find(([v]) => v === st.set)[1].toLowerCase()}`}. One image can have several.`;
    typeChart($('#chart-types', page), typeRows);
  }

  const signedPts = (x) => `${x >= 0 ? '+' : '−'}${Math.abs(Math.round(x * 100))} pts`;

  // --- Grid ---------------------------------------------------------------------------------

  function filtered() {
    const order = Object.fromEntries(CONDITIONS.map((c, i) => [c.id, i]));
    return setImages()
      .filter((i) => st.cond === 'all' || i.condition === st.cond)
      .filter((i) => {
        const e = i.tools.easyocr.free;
        const p = i.tools.pix2text.free;
        switch (st.outcome) {
          case 'both': return e && p;
          case 'pix2text': return p && !e;
          case 'easyocr': return e && !p;
          case 'neither': return !e && !p;
          default: return true;
        }
      })
      .filter((i) => !st.q || i.problemId.toLowerCase().includes(st.q) || i.reference.toLowerCase().includes(st.q))
      .sort((a, b) => order[a.condition] - order[b.condition] || a.problemId.localeCompare(b.problemId));
  }

  function renderGrid() {
    const list = filtered();
    $('#count', page).textContent = `${list.length} of ${setImages().length} images`;
    $('#grid', page).innerHTML = list.length ? list.map((img) => `
      <a class="card" href="#/results/${encodeURIComponent(img.key)}">
        <div class="thumb"><img src="${img.url}" alt="" loading="lazy" /></div>
        <div class="card-body">
          <div class="card-title"><span class="mono">${esc(img.problemId)}</span><span class="muted">${esc(conditionLabel(img.condition))}</span></div>
          <ul class="card-tools">${SERIES.map((e) => {
            const t = img.tools[e];
            return `<li><span class="swatch s-${e}" aria-hidden="true"></span><span class="tool-name">${ENGINES[e].label}</span>${outcome(t.free, 'No critical errors', `${t.errors} critical error${t.errors === 1 ? '' : 's'}`)}</li>`;
          }).join('')}</ul>
        </div>
      </a>`).join('') : '<p class="muted">No image matches these filters.</p>';
  }

  // --- Detail ------------------------------------------------------------------------------

  function openDetail(key) {
    const img = st.data?.images.find((i) => i.key === key);
    if (!img) return;
    st.detail = img;
    document.body.classList.add('modal-open');
    renderDetail();
  }

  function closeDetail() {
    st.detail = null;
    document.body.classList.remove('modal-open');
    const modal = $('#modal', page);
    if (modal) { modal.hidden = true; modal.innerHTML = ''; }
    if (location.hash !== '#/results') location.hash = '#/results';
  }

  function step(delta) {
    const list = navList();
    const i = list.indexOf(st.detail);
    const next = list[(i + delta + list.length) % list.length];
    if (next) location.replace(`#/results/${encodeURIComponent(next.key)}`);
  }

  function navList() {
    const list = filtered();
    return list.includes(st.detail) ? list : st.data.images;
  }

  function renderDetail() {
    const img = st.detail;
    const modal = $('#modal', page);
    const list = navList();
    const base = st.data.baseline[img.problemId] || [];
    modal.hidden = false;
    modal.innerHTML = `
      <div class="modal-backdrop" data-close></div>
      <div class="modal-panel" role="dialog" aria-modal="true" aria-labelledby="m-title" tabindex="-1">
        <header class="modal-head">
          <div>
            <p class="eyebrow">${esc(conditionLabel(img.condition))} · ${img.set === 'word' ? 'Word problem' : 'Math-symbol problem'} from ${esc(img.source)}</p>
            <h2 id="m-title" class="mono">${esc(img.problemId)}</h2>
          </div>
          <div class="modal-nav">
            <span class="muted">${list.indexOf(img) + 1} of ${list.length}</span>
            <button type="button" class="icon-btn" data-step="-1" aria-label="Previous image">${icon.left(18)}</button>
            <button type="button" class="icon-btn" data-step="1" aria-label="Next image">${icon.right(18)}</button>
            <button type="button" class="icon-btn" data-close aria-label="Close">${icon.close(18)}</button>
          </div>
        </header>
        <div class="modal-body">
          <div class="m-photo">
            <div class="m-photo-bar">
              <span class="field-label">Boxes</span>
              <div class="seg" id="box-seg">${[['easyocr', 'EasyOCR'], ['pix2text', 'Pix2Text'], ['off', 'Off']].map(([v, l]) =>
                `<button type="button" class="seg-btn ${st.boxes === v ? 'on' : ''}" data-v="${v}" aria-pressed="${st.boxes === v}">${l}</button>`).join('')}</div>
            </div>
            <div class="m-frame"><div class="shot-frame">
              <img src="${img.url}" alt="${esc(`${conditionLabel(img.condition)} of problem ${img.problemId}`)}" />
              <svg class="boxes" id="m-boxes" preserveAspectRatio="none" aria-hidden="true"></svg>
            </div></div>
            <p class="muted small">Dashed boxes are under the tool's flag cut-off, so the app would ask the student to check them.</p>
          </div>
          <div class="m-text">
            <section class="ref-block">
              <h3>Correct text</h3>
              <p class="ref-text">${esc(img.reference)}</p>
              ${base.length ? `<p class="muted small">From this text, ${STUDY_MODEL} answered <strong>${esc(base[0] || 'nothing')}</strong>.</p>` : ''}
            </section>
            ${SERIES.map((e) => toolCard(img, e)).join('')}
          </div>
        </div>
      </div>`;

    modal.querySelectorAll('[data-close]').forEach((b) => b.addEventListener('click', closeDetail));
    modal.querySelectorAll('[data-step]').forEach((b) => b.addEventListener('click', () => step(Number(b.dataset.step))));
    $('#box-seg', modal).addEventListener('click', (ev) => {
      const b = ev.target.closest('[data-v]');
      if (!b) return;
      st.boxes = b.dataset.v;
      $('#box-seg', modal).querySelectorAll('[data-v]').forEach((x) => {
        x.classList.toggle('on', x.dataset.v === st.boxes);
        x.setAttribute('aria-pressed', x.dataset.v === st.boxes);
      });
      renderDetailBoxes();
    });
    renderDetailBoxes();
    $('.modal-panel', modal).focus?.();
  }

  function renderDetailBoxes() {
    const img = st.detail;
    const svgEl = $('#m-boxes', page);
    if (!img || !svgEl) return;
    const any = img.tools.pix2text.size || img.tools.easyocr.size;
    if (any) svgEl.setAttribute('viewBox', `0 0 ${any[0]} ${any[1]}`);
    if (st.boxes === 'off') { svgEl.innerHTML = ''; return; }
    const t = img.tools[st.boxes];
    const cut = ENGINES[st.boxes].flagBelow;
    svgEl.innerHTML = t.lines.map((ln) => {
      const b = ln.bbox;
      return `<rect class="box b-${st.boxes} ${ln.confidence < cut ? 'flagged' : ''}" x="${b.x1}" y="${b.y1}" width="${b.x2 - b.x1}" height="${b.y2 - b.y1}" rx="4"><title>${esc(ln.text)} (${ln.confidence.toFixed(2)})</title></rect>`;
    }).join('');
  }

  function toolCard(img, e) {
    const t = img.tools[e];
    const reading = wordDiff(img.reference, t.text).map((w) => (w.ok ? esc(w.w) : `<mark class="miss">${esc(w.w)}</mark>`)).join(' ');
    const errs = t.detail.length
      ? `<ul class="errs">${t.detail.map((d) => `<li><span class="err-type">${esc(errorTypeLabel(d.type))}</span><span class="mono">${esc(d.text)}</span></li>`).join('')}</ul>`
      : '';
    const answer = t.answer === null ? '' : `
      <div class="ans-row">
        <span class="muted">${STUDY_MODEL} answered</span>
        <strong class="mono">${esc(t.answer || 'no answer')}</strong>
        ${outcome(!t.changed, 'Same as from the correct text', 'Answer changed')}
      </div>`;
    return `
      <section class="tool-card">
        <header class="tool-head">
          <span class="swatch s-${e}" aria-hidden="true"></span>
          <strong>${ENGINES[e].label}</strong>
          ${outcome(t.free, 'No critical errors', `${t.errors} critical error${t.errors === 1 ? '' : 's'}`)}
          <span class="muted tool-meta">CER ${pct(t.cer, 1)} · ${fmtSeconds(t.seconds)}</span>
        </header>
        <p class="reading-text">${reading || '<span class="muted">Nothing read.</span>'}</p>
        ${errs}
        ${answer}
      </section>`;
  }

  return {
    update(nextArg) {
      if (!st.data) { st.pending = nextArg; return; }
      if (nextArg) openDetail(nextArg);
      else if (st.detail) closeDetail();
    },
    unmount() {
      window.removeEventListener('resize', onResize);
      window.removeEventListener('keydown', onKey);
      document.body.classList.remove('modal-open');
    },
  };
}
