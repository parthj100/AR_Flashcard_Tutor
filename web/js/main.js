// Routes between the two pages:  #/scan  and  #/results  (#/results/<image> opens one image).

import * as scan from './scan.js';
import * as results from './results.js';
import { startStatus } from './status.js';
import { $$, hideTip } from './ui.js';

const PAGES = { scan, results };
const view = document.getElementById('view');
let current = null; // { name, page }

function parse() {
  const [, name = 'scan', ...rest] = (location.hash || '#/scan').split('/');
  return { name: PAGES[name] ? name : 'scan', arg: rest.length ? decodeURIComponent(rest.join('/')) : null };
}

function route() {
  const { name, arg } = parse();
  hideTip();
  $$('.tab').forEach((t) => t.classList.toggle('active', t.dataset.page === name));
  if (current?.name === name) {
    current.page.update?.(arg);
    return;
  }
  current?.page.unmount?.();
  view.innerHTML = '';
  window.scrollTo(0, 0);
  current = { name, page: PAGES[name].mount(view, arg) };
}

window.addEventListener('hashchange', route);
startStatus();
route();
