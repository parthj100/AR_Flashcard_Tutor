// Scan page: photo -> OCR (Pix2Text, EasyOCR or both) -> check flagged lines ->
// the local model solves the problem.

import { ENGINES, ENGINE_ORDER, STUDY_MODEL, CONDITIONS, conditionLabel } from './config.js';
import { ocrRead, solve } from './services.js';
import { extractAnswer, sameAnswer } from './answer.js';
import { status, engineState } from './status.js';
import { loadProblems, loadStudy, photoUrl } from './data.js';
import { esc, $, icon, renderOcrLine, renderReply as replyHtml, renderAnswer, fmtSeconds, outcome } from './ui.js';

const SOURCE_KEY = 'lens.scan.source';
const MODE_KEY = 'lens.scan.mode';
const MODEL_KEY = 'lens.scan.model';
const STUDY_KEY = 'lens.scan.studyCondition';
const MAX_SIDE = 2048; // the study's photos were 2048 px on the long side

const SOURCES = [
  ['upload', `${icon.upload(14)}Upload`],
  ['camera', `${icon.camera(14)}Camera`],
  ['study', `${icon.image(14)}Study photos`],
];
const MODES = [['pix2text', 'Pix2Text'], ['easyocr', 'EasyOCR'], ['both', 'Both']];

const studyImageKey = (condition, problemId) =>
  condition.startsWith('rendered') ? `${condition}/${problemId}` : `${condition}/${problemId}_${condition}`;

export function mount(root) {
  const st = {
    source: pick(localStorage.getItem(SOURCE_KEY), SOURCES, 'upload'),
    mode: pick(localStorage.getItem(MODE_KEY), MODES, 'pix2text'),
    studyCondition: localStorage.getItem(STUDY_KEY) || 'printed',
    image: null,       // { dataUrl, w, h, study?: { key, problemId, condition } }
    token: 0,          // bumps when the photo changes, so late OCR replies are dropped
    readings: {},      // engine -> OCR reply
    busy: {},
    errors: {},
    active: null,      // engine whose reading fills the problem text
    boxEngine: null,   // engine whose boxes are drawn while hovering its card
    hoverLine: null,
    stream: null,      // camera
    camError: null,
    solving: null,     // AbortController while the model is answering
    result: null,      // { model, reply, answer, tokens, seconds, error, streaming }
  };

  root.innerHTML = `
  <div class="page scan-page">
    <header class="page-head">
      <p class="eyebrow">Scan</p>
      <h1 class="display">Read a math problem from a photo</h1>
      <p class="lede">OCR reads the photo. Check the lines it is unsure of and fix any misread number or
        symbol, then a local model works the problem.</p>
    </header>
    <div class="scan-grid">
      <section class="panel photo-panel" aria-labelledby="h-photo">
        <div class="panel-head">
          <h2 class="step" id="h-photo"><span class="step-n">1</span>Photo</h2>
          <div class="seg" id="src-seg" aria-label="Photo source"></div>
        </div>
        <div class="stage" id="stage"></div>
        <div class="panel-foot">
          <span class="field-label">Read with</span>
          <div class="seg" id="mode-seg" aria-label="OCR tool"></div>
          <button type="button" class="btn ghost sm" id="reread" hidden>${icon.refresh(14)}Read again</button>
        </div>
      </section>

      <div class="scan-col">
        <section class="panel" aria-labelledby="h-check">
          <div class="panel-head">
            <h2 class="step" id="h-check"><span class="step-n">2</span>Check the reading</h2>
            <span class="panel-meta" id="read-meta"></span>
          </div>
          <div class="readings" id="readings"></div>
        </section>

        <section class="panel" aria-labelledby="h-solve">
          <div class="panel-head">
            <h2 class="step" id="h-solve"><span class="step-n">3</span>Solve</h2>
            <label class="select-wrap"><span class="sr-only">Model</span><select id="model"></select></label>
          </div>
          <div class="panel-body">
            <label class="field-label" for="transcript">Problem text sent to the model</label>
            <textarea id="transcript" class="transcript" rows="5" spellcheck="false"
              placeholder="The reading appears here. You can also type or paste a problem."></textarea>
            <div id="reference"></div>
            <div class="solve-row">
              <button type="button" class="btn primary" id="solve">Solve</button>
              <span class="foot-note" id="solve-note"></span>
            </div>
            <div id="reply" aria-live="polite"></div>
          </div>
        </section>
      </div>
    </div>
  </div>`;

  const stage = $('#stage', root);
  const readingsEl = $('#readings', root);
  const transcript = $('#transcript', root);
  const modelSel = $('#model', root);

  // --- Segmented controls ------------------------------------------------------

  function renderSegs() {
    $('#src-seg', root).innerHTML = segButtons(SOURCES, st.source);
    $('#mode-seg', root).innerHTML = segButtons(MODES, st.mode);
    $('#reread', root).hidden = !st.image;
  }

  $('#src-seg', root).addEventListener('click', (ev) => {
    const b = ev.target.closest('[data-v]');
    if (!b) return;
    st.source = b.dataset.v;
    localStorage.setItem(SOURCE_KEY, st.source);
    clearImage();
  });

  $('#mode-seg', root).addEventListener('click', (ev) => {
    const b = ev.target.closest('[data-v]');
    if (!b || b.dataset.v === st.mode) return;
    st.mode = b.dataset.v;
    localStorage.setItem(MODE_KEY, st.mode);
    renderSegs();
    const engines = modeEngines();
    if (!engines.includes(st.active)) {
      const next = engines.find((e) => st.readings[e]);
      st.active = null;
      if (next) setActive(next);
    }
    renderReadings();
    renderBoxes();
    if (st.image) readMissing();
  });

  $('#reread', root).addEventListener('click', () => {
    if (!st.image) return;
    for (const e of modeEngines()) { delete st.readings[e]; delete st.errors[e]; }
    if (modeEngines().includes(st.active)) st.active = null;
    st.token += 1;
    st.busy = {};
    renderReadings();
    renderBoxes();
    readMissing();
  });

  const modeEngines = () => (st.mode === 'both' ? ENGINE_ORDER : [st.mode]);

  // --- Stage: picker, camera or the chosen photo --------------------------------

  function renderStage() {
    stopCamera();
    if (st.image) {
      stage.className = 'stage has-photo';
      stage.innerHTML = `
        <div class="shot">
          <div class="shot-frame">
            <img src="${st.image.dataUrl}" alt="The photo being read" />
            <svg class="boxes" viewBox="0 0 ${st.image.w} ${st.image.h}" preserveAspectRatio="none" aria-hidden="true"></svg>
            <div class="veil" hidden><span class="spinner"></span><span class="veil-text"></span></div>
          </div>
        </div>
        <div class="shot-bar">
          <span class="shot-caption">${st.image.study
            ? `${esc(st.image.study.problemId)} · ${esc(conditionLabel(st.image.study.condition))}`
            : `${st.image.w} × ${st.image.h}`}</span>
          <button type="button" class="btn ghost sm" id="change">Change photo</button>
        </div>`;
      $('#change', stage).addEventListener('click', clearImage);
      renderBoxes();
      renderVeil();
      return;
    }
    stage.className = `stage pick-${st.source}`;
    if (st.source === 'upload') renderUpload();
    else if (st.source === 'camera') renderCamera();
    else renderStudyPicker();
  }

  function renderUpload() {
    stage.innerHTML = `
      <label class="drop" id="drop">
        <input type="file" id="file" accept="image/*" hidden />
        <span class="drop-icon">${icon.upload(22)}</span>
        <span class="drop-title">Drop a photo of a math problem</span>
        <span class="drop-sub">or <u>choose a file</u> · JPEG or PNG</span>
        <span class="drop-err" id="drop-err" hidden></span>
      </label>`;
    const drop = $('#drop', stage);
    $('#file', stage).addEventListener('change', (ev) => ev.target.files[0] && useFile(ev.target.files[0]));
    drop.addEventListener('dragover', (ev) => { ev.preventDefault(); drop.classList.add('over'); });
    drop.addEventListener('dragleave', () => drop.classList.remove('over'));
    drop.addEventListener('drop', (ev) => {
      ev.preventDefault();
      drop.classList.remove('over');
      const f = [...ev.dataTransfer.files].find((x) => x.type.startsWith('image/') || /\.(heic|heif)$/i.test(x.name));
      if (f) useFile(f);
    });
  }

  async function useFile(file) {
    try {
      setImage(await fileToImage(file));
    } catch (err) {
      const box = $('#drop-err', stage);
      if (box) { box.hidden = false; box.textContent = err.message; }
    }
  }

  function renderCamera() {
    if (st.camError) {
      stage.innerHTML = `<div class="cam-msg">${icon.alert(20)}<p>${esc(st.camError)}</p>
        <button type="button" class="btn sm" id="cam-retry">Try again</button></div>`;
      $('#cam-retry', stage).addEventListener('click', () => { st.camError = null; renderStage(); });
      return;
    }
    stage.innerHTML = `
      <div class="cam">
        <video playsinline muted></video>
        <div class="corners" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
        <p class="cam-hint">Fit the whole problem inside the corners</p>
        <button type="button" class="shutter" id="shutter" aria-label="Take photo (space)"></button>
      </div>`;
    $('#shutter', stage).addEventListener('click', capture);
    startCamera($('video', stage));
  }

  async function startCamera(video) {
    if (!navigator.mediaDevices?.getUserMedia) {
      st.camError = 'The camera needs http://localhost or https. Open the app from the local server.';
      renderStage();
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: { ideal: 'environment' }, width: { ideal: 1920 }, height: { ideal: 1080 } },
        audio: false,
      });
      if (st.source !== 'camera' || st.image || !video.isConnected) {
        stream.getTracks().forEach((t) => t.stop());
        return;
      }
      st.stream = stream;
      video.srcObject = stream;
      await video.play();
    } catch (err) {
      st.camError = err.name === 'NotAllowedError' ? 'Camera permission was denied. Allow it in the site settings, then try again.'
        : err.name === 'NotFoundError' ? 'No camera was found on this device.'
        : `Could not open the camera: ${err.message}`;
      if (st.source === 'camera' && !st.image) renderStage();
    }
  }

  function stopCamera() {
    st.stream?.getTracks().forEach((t) => t.stop());
    st.stream = null;
  }

  function capture() {
    const video = $('video', stage);
    if (!video?.videoWidth) return;
    const { canvas, w, h } = drawScaled(video, video.videoWidth, video.videoHeight);
    setImage({ dataUrl: canvas.toDataURL('image/jpeg', 0.92), w, h });
  }

  async function renderStudyPicker() {
    stage.innerHTML = `
      <div class="study-pick">
        <div class="chips" id="study-chips">${CONDITIONS.map((c) =>
          `<button type="button" class="chip ${c.id === st.studyCondition ? 'on' : ''}" data-c="${c.id}" aria-pressed="${c.id === st.studyCondition}">${esc(c.label)}</button>`).join('')}</div>
        <div class="study-grid" id="study-grid"><p class="muted">Loading the study's photos…</p></div>
      </div>`;
    $('#study-chips', stage).addEventListener('click', (ev) => {
      const b = ev.target.closest('[data-c]');
      if (!b) return;
      st.studyCondition = b.dataset.c;
      localStorage.setItem(STUDY_KEY, st.studyCondition);
      renderStudyPicker();
    });
    let problems;
    try {
      problems = await loadProblems();
    } catch (err) {
      $('#study-grid', stage).innerHTML = `<p class="muted">Could not load the study's photos (${esc(err.message)}). Serve the app from the repo root.</p>`;
      return;
    }
    const grid = $('#study-grid', stage);
    if (!grid) return;
    grid.innerHTML = problems.map((p) => {
      const key = studyImageKey(st.studyCondition, p.id);
      return `<button type="button" class="study-thumb" data-key="${esc(key)}" data-pid="${esc(p.id)}" title="${esc(p.text)}">
        <img src="${photoUrl(key)}" alt="" loading="lazy" /><span>${esc(p.id)}</span></button>`;
    }).join('');
    grid.addEventListener('click', async (ev) => {
      const b = ev.target.closest('[data-key]');
      if (!b) return;
      b.classList.add('loading');
      try {
        const img = await urlToImage(photoUrl(b.dataset.key));
        img.study = { key: b.dataset.key, problemId: b.dataset.pid, condition: st.studyCondition };
        setImage(img);
      } catch (err) {
        b.classList.remove('loading');
        b.title = err.message;
      }
    });
  }

  // --- Photo state ---------------------------------------------------------------

  function setImage(img) {
    st.token += 1;
    Object.assign(st, { image: img, readings: {}, busy: {}, errors: {}, active: null, boxEngine: null, hoverLine: null, result: null });
    st.solving?.abort();
    transcript.value = '';
    renderSegs();
    renderStage();
    renderReadings();
    renderReference();
    renderReply();
    renderSolveState();
    readMissing();
  }

  function clearImage() {
    st.token += 1;
    Object.assign(st, { image: null, readings: {}, busy: {}, errors: {}, active: null, boxEngine: null, hoverLine: null, camError: null });
    renderSegs();
    renderStage();
    renderReadings();
    renderReference();
  }

  async function readMissing() {
    const token = st.token;
    for (const e of modeEngines()) {
      if (st.readings[e] || st.busy[e]) continue;
      st.busy[e] = true;
      delete st.errors[e];
      renderReadings();
      renderVeil();
      try {
        const res = await ocrRead(st.image.dataUrl, e);
        if (token !== st.token) return;
        st.readings[e] = res;
        if (!st.active || !st.readings[st.active]) setActive(e);
      } catch (err) {
        if (token !== st.token) return;
        st.errors[e] = err.message === 'Failed to fetch' || err instanceof TypeError
          ? 'The OCR service is not answering. Is OCR/ocr_serve.py running?'
          : err.message;
      } finally {
        if (token === st.token) st.busy[e] = false;
      }
      renderReadings();
      renderVeil();
      renderBoxes();
    }
  }

  function setActive(e) {
    st.active = e;
    transcript.value = st.readings[e]?.raw_text ?? '';
    renderSolveState();
  }

  // --- Veil and boxes on the photo ---------------------------------------------------

  function renderVeil() {
    const veil = $('.veil', stage);
    if (!veil) return;
    const busy = modeEngines().filter((e) => st.busy[e]);
    veil.hidden = !busy.length;
    if (busy.length) $('.veil-text', veil).textContent = `Reading with ${ENGINES[busy[0]].label}…`;
  }

  function renderBoxes() {
    const svgEl = $('svg.boxes', stage);
    if (!svgEl) return;
    const e = st.boxEngine || st.active;
    const res = e && st.readings[e];
    if (!res) { svgEl.innerHTML = ''; return; }
    const cut = ENGINES[e].flagBelow;
    svgEl.innerHTML = res.lines.map((ln, i) => {
      const b = ln.bbox;
      const cls = ['box', `b-${e}`, ln.confidence < cut ? 'flagged' : '', st.hoverLine === i && st.boxEngine === e ? 'hot' : ''].join(' ');
      return `<rect class="${cls}" x="${b.x1}" y="${b.y1}" width="${b.x2 - b.x1}" height="${b.y2 - b.y1}" rx="4" />`;
    }).join('');
  }

  // --- Readings -------------------------------------------------------------------------

  function renderReadings() {
    $('#read-meta', root).innerHTML = modeEngines()
      .map((e) => `${ENGINES[e].label} flags lines under ${ENGINES[e].cutLabel}`)
      .join(' · ');
    $('#read-meta', root).title = 'Cut-offs that caught 80% of each tool\'s bad readings in the study (confidence.md).';

    if (!st.image) {
      readingsEl.innerHTML = status.ocr.state === 'offline' ? offlineHelp() : `
        <div class="empty">
          <p>Choose a photo to read it.</p>
          <p class="muted">Numbers and math symbols are <span class="crit">highlighted</span>: a misread there
            usually changes the answer. Lines the tool is unsure of are flagged for you to check.</p>
        </div>`;
      return;
    }
    const both = st.mode === 'both';
    readingsEl.innerHTML = modeEngines().map((e) => {
      const res = st.readings[e];
      const head = `
        <header class="reading-head">
          <span class="swatch s-${e}" aria-hidden="true"></span>
          <strong>${ENGINES[e].label}</strong>
          <span class="reading-meta">${res ? `${res.lines.length} line${res.lines.length === 1 ? '' : 's'} · ${fmtSeconds(res.inference_ms / 1000)}` : ''}</span>
          ${both && res ? `<button type="button" class="btn ${st.active === e ? 'on' : 'ghost'} sm" data-use="${e}" ${st.active === e ? 'aria-pressed="true"' : ''}>${st.active === e ? 'Sent to model' : 'Use this reading'}</button>` : ''}
        </header>`;
      if (st.busy[e]) {
        const loading = engineState(e) === 'loading' ? ' The model is still loading in the OCR service.' : '';
        return `<article class="reading">${head}<p class="reading-wait"><span class="spinner sm"></span>Reading…${loading}</p></article>`;
      }
      if (st.errors[e]) {
        return `<article class="reading">${head}<p class="reading-err">${icon.alert(14)}${esc(st.errors[e])}</p>
          <button type="button" class="btn sm" data-retry="${e}">Try again</button></article>`;
      }
      if (!res) return `<article class="reading">${head}</article>`;
      const cut = ENGINES[e].flagBelow;
      const flagged = res.lines.filter((ln) => ln.confidence < cut).length;
      const summary = !res.lines.length
        ? `<p class="flag-summary warn">${icon.alert(14)}No text found. Try a sharper, closer photo.</p>`
        : flagged
          ? `<p class="flag-summary warn">${icon.alert(14)}${flagged} of ${res.lines.length} line${res.lines.length === 1 ? '' : 's'} to check</p>`
          : `<p class="flag-summary ok">${icon.check(14)}No line under ${ENGINES[e].cutLabel} confidence</p>`;
      const lines = res.lines.map((ln, i) => {
        const isFlagged = ln.confidence < cut;
        return `
          <li class="line ${isFlagged ? 'flagged' : ''}" data-engine="${e}" data-idx="${i}">
            <span class="conf" title="Confidence ${ln.confidence.toFixed(2)}">
              <span class="conf-bar"><i style="width:${Math.round(ln.confidence * 100)}%"></i></span>
              <span class="conf-num">${ln.confidence.toFixed(2)}</span>
            </span>
            <span class="line-text">${renderOcrLine(ln.text, { latex: e === 'pix2text' && ln.kind !== 'text' })}</span>
            ${isFlagged ? `<span class="tag warn">${icon.alert(12)}Check</span>` : ''}
          </li>`;
      }).join('');
      return `<article class="reading ${both && st.active === e ? 'active' : ''}" data-card="${e}">${head}${summary}<ol class="lines">${lines}</ol></article>`;
    }).join('');
  }

  readingsEl.addEventListener('click', (ev) => {
    const use = ev.target.closest('[data-use]');
    if (use) {
      setActive(use.dataset.use);
      renderReadings();
      renderBoxes();
      return;
    }
    const retry = ev.target.closest('[data-retry]');
    if (retry) {
      delete st.errors[retry.dataset.retry];
      readMissing();
    }
  });

  readingsEl.addEventListener('mouseover', (ev) => {
    const card = ev.target.closest('[data-card]');
    const line = ev.target.closest('.line');
    const engine = card?.dataset.card || null;
    const idx = line ? Number(line.dataset.idx) : null;
    if (engine === st.boxEngine && idx === st.hoverLine) return;
    st.boxEngine = engine;
    st.hoverLine = idx;
    renderBoxes();
  });
  readingsEl.addEventListener('mouseleave', () => {
    st.boxEngine = null;
    st.hoverLine = null;
    renderBoxes();
  });

  function offlineHelp() {
    return `
      <div class="offline">
        <p><strong>The OCR service is not running.</strong> Start it from the repo root:</p>
        <code>.venv/bin/python OCR/ocr_serve.py</code>
        <p class="muted">The Results page works without it.</p>
      </div>`;
  }

  // --- Reference text for the study's photos ---------------------------------------------

  async function renderReference() {
    const el = $('#reference', root);
    const study = st.image?.study;
    if (!study) { el.innerHTML = ''; return; }
    const problems = await loadProblems().catch(() => []);
    if (st.image?.study !== study) return;
    const p = problems.find((x) => x.id === study.problemId);
    if (!p) { el.innerHTML = ''; return; }
    el.innerHTML = `
      <details class="reference">
        <summary>Correct text for this study photo</summary>
        <p class="ref-text">${esc(p.reference)}</p>
        <button type="button" class="btn ghost sm" id="use-ref">Send the correct text instead</button>
      </details>`;
    $('#use-ref', el).addEventListener('click', () => {
      transcript.value = p.reference;
      renderSolveState();
    });
  }

  // --- Model and solving ------------------------------------------------------------------

  function renderModelSelect() {
    const models = status.llm.models;
    const saved = localStorage.getItem(MODEL_KEY);
    const current = modelSel.value || saved;
    const want = models.includes(current) ? current
      : models.find((m) => m.split(':')[0] === STUDY_MODEL) || models[0] || '';
    const html = models.length
      ? models.map((m) => `<option value="${esc(m)}" ${m === want ? 'selected' : ''}>${esc(m)}</option>`).join('')
      : '<option value="">No model</option>';
    if (modelSel.innerHTML !== html) modelSel.innerHTML = html;
    modelSel.value = want;
    modelSel.disabled = !models.length;
  }

  modelSel.addEventListener('change', () => {
    localStorage.setItem(MODEL_KEY, modelSel.value);
    renderSolveState();
  });

  function renderSolveState() {
    const btn = $('#solve', root);
    const note = $('#solve-note', root);
    if (st.solving) {
      btn.innerHTML = `${icon.stop(14)}Stop`;
      btn.disabled = false;
      note.textContent = '';
      return;
    }
    btn.textContent = 'Solve';
    const text = transcript.value.trim();
    if (status.llm.state === 'offline') {
      btn.disabled = true;
      note.innerHTML = `Ollama is not running. Start it with <code>OLLAMA_ORIGINS='*' ollama serve</code>`;
    } else if (status.llm.state === 'ready' && !status.llm.models.length) {
      btn.disabled = true;
      note.innerHTML = `No model installed. Run <code>ollama pull ${STUDY_MODEL}</code>`;
    } else {
      btn.disabled = !text || !modelSel.value;
      const model = modelSel.value.split(':')[0];
      note.textContent = !modelSel.value ? ''
        : model === STUDY_MODEL ? 'Same prompt and settings as the study (temperature 0, seed 2026).'
        : `The study used ${STUDY_MODEL}; answers from ${model} are not comparable.`;
    }
  }

  transcript.addEventListener('input', renderSolveState);

  $('#solve', root).addEventListener('click', async () => {
    if (st.solving) { st.solving.abort(); return; }
    const text = transcript.value.trim();
    if (!text || !modelSel.value) return;
    const ctrl = new AbortController();
    const token = st.token;
    st.solving = ctrl;
    st.result = { model: modelSel.value, text, reply: '', streaming: true };
    renderSolveState();
    renderReply();
    try {
      const out = await solve(modelSel.value, text, {
        signal: ctrl.signal,
        onText: (t) => {
          if (st.result && token === st.token) { st.result.reply = t; renderReplyText(); }
        },
      });
      if (token === st.token) Object.assign(st.result, out, { answer: extractAnswer(out.reply), streaming: false });
    } catch (err) {
      if (token === st.token && st.result) {
        st.result.streaming = false;
        st.result.error = err.name === 'AbortError' ? 'Stopped.'
          : err instanceof TypeError ? 'Ollama is not answering. Was it started with OLLAMA_ORIGINS=\'*\'?'
          : err.message;
      }
    } finally {
      st.solving = null;
      renderSolveState();
      if (token === st.token) renderReply();
    }
  });

  function renderReply() {
    const el = $('#reply', root);
    const r = st.result;
    if (!r) { el.innerHTML = ''; return; }
    const meta = [r.tokens && `${r.tokens} tokens`, r.seconds && fmtSeconds(r.seconds)].filter(Boolean).join(' · ');
    el.innerHTML = `
      <div class="reply">
        <div class="reply-head">
          <span class="eyebrow">${esc(r.model.split(':')[0])} · working</span>
          <span class="reply-meta">${esc(meta)}</span>
        </div>
        <div class="reply-body${r.streaming ? ' streaming' : ''}" id="reply-text"></div>
        ${r.error ? `<p class="reading-err">${icon.alert(14)}${esc(r.error)}</p>` : ''}
        ${!r.streaming && !r.error ? answerBlock(r) : ''}
        <div id="compare"></div>
      </div>`;
    renderReplyText();
    if (!r.streaming && !r.error) renderCompare(r);
  }

  function renderReplyText() {
    const el = $('#reply-text', root);
    if (!el || !st.result) return;
    const r = st.result;
    // While streaming, plain text (a half-written formula would not draw); then the math.
    if (r.streaming || r.error) el.textContent = r.reply || (r.streaming ? 'Thinking…' : '');
    else el.innerHTML = replyHtml(r.reply);
  }

  function answerBlock(r) {
    return r.answer
      ? `<div class="answer"><span class="answer-label">Answer</span><span class="answer-value" title="${esc(r.answer)}">${renderAnswer(r.answer)}</span></div>`
      : '<p class="muted">The reply has no "ANSWER:" line.</p>';
  }

  // For a study photo, compare with the answer the model gave to the correct text in the study.
  async function renderCompare(r) {
    const study = st.image?.study;
    if (!study || !r.answer) return;
    let data;
    try { data = await loadStudy(); } catch { return; }
    const base = data.baseline[study.problemId];
    const el = $('#compare', root);
    if (!base?.length || !el || st.result !== r) return;
    const same = base.some((b) => sameAnswer(b, r.answer));
    const studyModel = r.model.split(':')[0] === STUDY_MODEL;
    el.innerHTML = `
      <div class="compare">
        <p>From the correct text, ${STUDY_MODEL} answered <strong>${esc(base[0])}</strong> in the study${base[1] && !sameAnswer(base[0], base[1]) ? ` (and <strong>${esc(base[1])}</strong> when asked again)` : ''}.</p>
        ${outcome(same, 'Same answer as from the correct text', 'A different answer from the correct text')}
        ${studyModel ? '' : `<p class="muted">This answer came from ${esc(r.model)}, so the comparison is only a rough guide.</p>`}
      </div>`;
  }

  // --- Keyboard and status ------------------------------------------------------------------

  const onKey = (ev) => {
    if (ev.code === 'Space' && st.source === 'camera' && st.stream && !st.image && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName)) {
      ev.preventDefault();
      capture();
    }
  };
  const onStatus = () => {
    renderModelSelect();
    renderSolveState();
    if (!st.image) renderReadings();
  };
  window.addEventListener('keydown', onKey);
  window.addEventListener('lens:status', onStatus);

  renderSegs();
  renderStage();
  renderReadings();
  renderModelSelect();
  renderSolveState();

  return {
    unmount() {
      st.token += 1;
      stopCamera();
      st.solving?.abort();
      window.removeEventListener('keydown', onKey);
      window.removeEventListener('lens:status', onStatus);
    },
  };
}

// --- Helpers ---------------------------------------------------------------------------------

function pick(value, options, fallback) {
  return options.some(([v]) => v === value) ? value : fallback;
}

function segButtons(items, current) {
  return items.map(([v, label]) =>
    `<button type="button" class="seg-btn ${v === current ? 'on' : ''}" data-v="${v}" aria-pressed="${v === current}">${label}</button>`).join('');
}

// Draw a source onto a canvas no bigger than MAX_SIDE on its long side.
function drawScaled(source, w, h) {
  const scale = Math.min(1, MAX_SIDE / Math.max(w, h));
  const cw = Math.round(w * scale);
  const ch = Math.round(h * scale);
  const canvas = document.createElement('canvas');
  canvas.width = cw;
  canvas.height = ch;
  canvas.getContext('2d').drawImage(source, 0, 0, cw, ch);
  return { canvas, w: cw, h: ch };
}

// An uploaded file, turned upright (phone photos carry their rotation in EXIF,
// which the OCR service would not apply) and scaled to the study's size.
async function fileToImage(file) {
  let bitmap;
  try {
    bitmap = await createImageBitmap(file, { imageOrientation: 'from-image' });
  } catch {
    throw new Error(/\.(heic|heif)$/i.test(file.name)
      ? 'This browser cannot open HEIC photos. Export the photo as JPEG and try again.'
      : 'This file could not be opened as an image.');
  }
  const { canvas, w, h } = drawScaled(bitmap, bitmap.width, bitmap.height);
  bitmap.close?.();
  return { dataUrl: canvas.toDataURL('image/jpeg', 0.92), w, h };
}

// A study photo, sent as its original bytes so the OCR sees exactly what the benchmark saw.
async function urlToImage(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  const blob = await r.blob();
  const dataUrl = await new Promise((resolve, reject) => {
    const fr = new FileReader();
    fr.onload = () => resolve(fr.result);
    fr.onerror = () => reject(fr.error);
    fr.readAsDataURL(blob);
  });
  const img = new Image();
  img.src = dataUrl;
  await img.decode();
  return { dataUrl, w: img.naturalWidth, h: img.naturalHeight };
}
