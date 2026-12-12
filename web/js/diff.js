// Word-level diff between the correct text and a reading, for highlighting.
// Returns the reading's words with ok=false where a word is not in the correct text.

export function wordDiff(reference, reading) {
  const a = split(reference);
  const b = split(reading);
  const n = a.length;
  const m = b.length;
  // Longest common subsequence table.
  const L = Array.from({ length: n + 1 }, () => new Uint16Array(m + 1));
  for (let i = n - 1; i >= 0; i--) {
    for (let j = m - 1; j >= 0; j--) {
      L[i][j] = a[i] === b[j] ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
    }
  }
  const okB = new Array(m).fill(false);
  let i = 0;
  let j = 0;
  while (i < n && j < m) {
    if (a[i] === b[j]) { okB[j] = true; i++; j++; }
    else if (L[i + 1][j] >= L[i][j + 1]) i++;
    else j++;
  }
  return b.map((w, k) => ({ w, ok: okB[k] }));
}

const split = (s) => String(s || '').split(/\s+/).filter(Boolean);
