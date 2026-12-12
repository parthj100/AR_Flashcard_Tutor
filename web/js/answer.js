// Finding and comparing final answers. A port of extract_answer, normalize,
// as_number and same_answer in benchmarks/answer_test.py, so the app judges
// "same answer" the way the study did.

export function extractAnswer(reply) {
  const found = [...String(reply).matchAll(/ANSWER\s*:\s*(.+)/gi)];
  if (found.length) return found[found.length - 1][1].trim();
  const boxed = boxedParts(reply);
  return boxed.length ? boxed[boxed.length - 1] : '';
}

function boxedParts(s) {
  const out = [];
  let i = 0;
  while ((i = s.indexOf('\\boxed{', i)) !== -1) {
    let depth = 1;
    let j = i + 7;
    while (j < s.length && depth) {
      if (s[j] === '{') depth += 1;
      else if (s[j] === '}') depth -= 1;
      j += 1;
    }
    out.push(s.slice(i + 7, j - 1));
    i = j;
  }
  return out;
}

function normalize(ans) {
  let s = String(ans).trim().replace(/\.+$/, '');
  if (/\bno\b.*\bsolutions?\b/i.test(s)) return 'nosolution';
  if (s.includes('\\boxed{')) s = boxedParts(s).at(-1);
  s = s.replace(/\\[dtc]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}/g, '($1)/($2)');
  s = s.replace(/\\text\{([^{}]*)\}/g, '$1');
  s = s.replace(/\\left|\\right|\\[,;!]|\\\$|\$|\\\(|\\\)|\\\[|\\\]|\*\*/g, '');
  s = s.replace(/(?<=\d),(?=\d{3}\b)/g, '');   // 1,000 -> 1000
  s = s.replace(/^\s*[a-z]\s*=\s*/i, '');      // x = 2 -> 2
  return s.replace(/[\s{}]+/g, '').toLowerCase();
}

function asNumber(ans) {
  const s = normalize(ans).replaceAll('(', '').replaceAll(')', '').replaceAll('%', '');
  const nums = s.match(/-?\d+(?:\.\d+)?(?:\/\d+(?:\.\d+)?)?/g) || [];
  if (nums.length !== 1) return null;
  const rest = s.replace(nums[0], '#');
  if (/√|\^|π|\\|sqrt|pi\b|#[a-z](?![a-z])/.test(rest)) return null;  // a root, power, pi, 2x or 4i
  const [a, b] = nums[0].split('/');
  const x = Number(a);
  if (b === undefined) return x;
  const y = Number(b);
  return y === 0 ? null : x / y;
}

export function sameAnswer(a, b) {
  if (!a || !b) return false;
  const x = asNumber(a);
  const y = asNumber(b);
  if (x !== null && y !== null) return Math.abs(x - y) <= 1e-6 * Math.max(1, Math.abs(x));
  return normalize(a) === normalize(b);
}
