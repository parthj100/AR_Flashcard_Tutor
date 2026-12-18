# How we typed the correct text

CER counts every character, so we typed all the problems the same way. Pix2Text's LaTeX is converted to
this style before scoring.

Copy the problem exactly as it appears, and write math like this:

| Write | Instead of |
|---|---|
| `x^2`, `x^(n + 1)`, `10^-3` | `x²`, `x**2` |
| `1/2`, `(a + b)/c`, `3 1/2` | `½`, `\frac{1}{2}` |
| `x^2 - 4 = 21` | `x^2-4=21` |
| `-5` | `- 5` |
| `3 × 4` | `3*4`, `3 x 4` |
| `√(16)`, `∛(27)` | `sqrt(16)` |
| `90°`, `50%`, `$3.00` | `90 degrees` (unless the problem spells it out) |
| `πr^2`, `θ` | `pi r^2` |
| `x_1`, `x_(n - 1)` | `x1`, `x₁` |
| `...` | `…`, `\cdots` |
| `1,000` | `1000` (if the problem has the comma) |

Use `·` when the problem shows a dot. Line breaks count as spaces. Check the text against the original
problem, not against what OCR read.
