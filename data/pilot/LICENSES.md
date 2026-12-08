# Licenses for the pilot problems

| What | Source | License | Copyright | Where |
|---|---|---|---|---|
| 20 word problems | **GSM8K** test split, [openai/grade-school-math](https://github.com/openai/grade-school-math) | MIT | (c) 2021 OpenAI | `problems.jsonl` rows `gsm-*` |
| 10 math-symbol problems | **MATH** test split (Hendrycks et al.), [hendrycks/math](https://github.com/hendrycks/math) | MIT | (c) 2021 Dan Hendrycks | `problems.jsonl` rows `math-*` |
| Math typesetting | **KaTeX**, [KaTeX/KaTeX](https://github.com/KaTeX/KaTeX) | MIT | (c) 2013-2020 Khan Academy and other contributors | `sheets.html`, `screen.html` |
| Photos and rendered images | Made by the project team | Our own work | The team | `photos/`, `synthetic/` |

The MATH problems were downloaded from the `EleutherAI/hendrycks_math` copy on Hugging Face
(see [`select_pilot.py`](../tools/select_pilot.py)).

None of these licenses has a "No Derivatives" or "Non-Commercial" clause. Photographing and sharing
the problems is allowed, as long as the notices below stay with them.

---

## MIT License (same text for GSM8K, MATH and KaTeX)

Copyright (c) 2021 OpenAI (GSM8K)
Copyright (c) 2021 Dan Hendrycks (MATH)
Copyright (c) 2013-2020 Khan Academy and other contributors (KaTeX)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
