// The same interval and test as benchmarks/uncertainty.py: Wilson 95% intervals
// for rates and the exact McNemar test for paired comparisons.

const Z = 1.959963984540054;

function wilson(k, n) {
  if (!n) return [0, 0];
  const p = k / n;
  const z2 = Z * Z;
  const den = 1 + z2 / n;
  const centre = (p + z2 / (2 * n)) / den;
  const half = (Z * Math.sqrt((p * (1 - p)) / n + z2 / (4 * n * n))) / den;
  return [Math.max(0, centre - half), Math.min(1, centre + half)];
}

// Two-sided exact McNemar p from the discordant pairs b and c.
export function mcnemar(b, c) {
  const n = b + c;
  if (!n) return 1;
  const k = Math.min(b, c);
  const ln2n = n * Math.LN2;
  let logC = 0;
  let sum = 0;
  for (let i = 0; i <= k; i++) {
    if (i > 0) logC += Math.log((n - i + 1) / i);
    sum += Math.exp(logC - ln2n);
  }
  return Math.min(1, 2 * sum);
}

// P(score of a bad reading < score of a good one), ties count half.
// The same AUC as benchmarks/confidence_check.py.
export function auc(items) {
  const bad = items.filter((d) => d.bad).map((d) => d.score);
  const good = items.filter((d) => !d.bad).map((d) => d.score);
  if (!bad.length || !good.length) return null;
  let s = 0;
  for (const x of bad) for (const y of good) s += x < y ? 1 : x === y ? 0.5 : 0;
  return s / (bad.length * good.length);
}

export const fmtP = (p) => (p < 0.001 ? '< 0.001' : p.toFixed(3));
export const pct = (x, digits = 0) => `${(x * 100).toFixed(digits)}%`;

// One rate with its interval: { k, n, rate, lo, hi }.
export function rate(k, n) {
  const [lo, hi] = wilson(k, n);
  return { k, n, rate: n ? k / n : 0, lo, hi };
}
