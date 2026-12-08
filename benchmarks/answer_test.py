"""
Does a critical error change the answer?

The app hands OCR text to a local model (phi4-mini). This asks that model to
solve each problem from the problem text as written, and again from every OCR
reading of it, and compares the final answers. If critical errors are the ones
that matter, readings with a critical error should change the answer much more
often than readings without one.

- Readings are given to the model as the app gets them: in reading order
  (easyocr+order, pix2text+order), Pix2Text's formulas as LaTeX.
- Same prompt and settings for every call: temperature 0, seed 2026.
- The model ends with "ANSWER: ..."; two answers match if they are the same
  number (18, 18.00 and $18 match, 1/9 and \\frac{1}{9} match), or else the
  same text once spaces, $ and \\boxed are removed.
- The problem text is solved twice. Even at temperature 0 the model does not
  always repeat itself, so a reading's answer counts as unchanged if it matches
  either answer to the problem text.

Reads   <kit>/problems.jsonl, <kit>/results/combined/readings.jsonl and scored.csv
Writes  <kit>/results/combined/answers.jsonl  every answer (--resume keeps them)
        <kit>/results/combined/answers.md     the tables

Run (with Ollama running and phi4-mini pulled):
  .venv/bin/python benchmarks/answer_test.py
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / "OCR")]

from compare_conditions import LABEL, variants  # noqa: E402
from uncertainty import bootstrap, table, wilson  # noqa: E402

TOOLS = ("easyocr+order", "pix2text+order")
PROMPT = ("Solve this math problem. Show brief working, then give the final answer "
          "on its own last line as: ANSWER: <answer>\n\nProblem: {text}")
OPTIONS = {"temperature": 0, "seed": 2026, "num_predict": 1024}


# --- Answers ------------------------------------------------------------------------

def extract_answer(reply: str) -> str:
    """The final answer in a reply: after the last "ANSWER:", else the last \\boxed{}."""
    found = re.findall(r"ANSWER\s*:\s*(.+)", reply, flags=re.I)
    if found:
        return found[-1].strip()
    boxed = _boxed(reply)
    return boxed[-1] if boxed else ""


def _boxed(s: str) -> list[str]:
    out, i = [], 0
    while (i := s.find("\\boxed{", i)) != -1:
        depth, j = 1, i + 7
        while j < len(s) and depth:
            depth += {"{": 1, "}": -1}.get(s[j], 0)
            j += 1
        out.append(s[i + 7:j - 1])
        i = j
    return out


def normalize(ans: str) -> str:
    s = ans.strip().rstrip(".")
    if re.search(r"\bno\b.*\bsolutions?\b", s, flags=re.I):
        return "nosolution"
    s = _boxed(s)[-1] if "\\boxed{" in s else s
    s = re.sub(r"\\[dtc]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"(\1)/(\2)", s)
    s = re.sub(r"\\text\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\left|\\right|\\[,;!]|\\\$|\$|\\\(|\\\)|\\\[|\\\]|\*\*", "", s)
    s = re.sub(r"(?<=\d),(?=\d{3}\b)", "", s)          # 1,000 -> 1000
    s = re.sub(r"^\s*[a-z]\s*=\s*", "", s, flags=re.I)  # x = 2 -> 2
    return re.sub(r"[\s{}]+", "", s).lower()             # x^{2} -> x^2


def as_number(ans: str) -> Fraction | None:
    """The answer as a number, if it is one number (units and words around it allowed)."""
    s = normalize(ans).replace("(", "").replace(")", "").replace("%", "")
    nums = re.findall(r"-?\d+(?:\.\d+)?(?:/\d+(?:\.\d+)?)?", s)
    if len(nums) != 1:
        return None
    rest = s.replace(nums[0], "#", 1)
    if re.search(r"√|\^|π|\\|sqrt|pi\b|#[a-z](?![a-z])", rest):  # a root, power, pi, 2x or 4i
        return None
    a, _, b = nums[0].partition("/")
    try:
        return Fraction(a) / Fraction(b) if b else Fraction(a)
    except (ValueError, ZeroDivisionError):
        return None


def same_answer(a: str, b: str) -> bool:
    if not a or not b:
        return False
    x, y = as_number(a), as_number(b)
    if x is not None and y is not None:
        return abs(x - y) <= Fraction(1, 10**6) * max(1, abs(x))
    return normalize(a) == normalize(b)


# --- Model --------------------------------------------------------------------------

def ask(host: str, model: str, text: str) -> dict:
    body = {"model": model, "stream": False, "options": OPTIONS,
            "messages": [{"role": "user", "content": PROMPT.format(text=text)}]}
    req = urllib.request.Request(f"{host}/api/chat", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        out = json.load(r)
    reply = out["message"]["content"]
    return {"reply": reply, "answer": extract_answer(reply), "tokens": out.get("eval_count"),
            "seconds": round(out.get("total_duration", 0) / 1e9, 2)}


def model_digest(host: str, model: str) -> str:
    with urllib.request.urlopen(f"{host}/api/tags", timeout=10) as r:
        tags = json.load(r)["models"]
    return next((m["digest"][:12] for m in tags if m["name"].split(":")[0] == model.split(":")[0]), "?")


# --- Jobs and report ----------------------------------------------------------------

def jobs(kit: Path) -> list[dict]:
    """Everything to ask: the problem text twice, then every reading in reading order."""
    folder = kit / "results" / "combined"
    problems = [json.loads(l) for l in (kit / "problems.jsonl").read_text("utf-8").splitlines() if l]
    out = [{"key": f"text/{p['id']}/{k}", "problem_id": p["id"], "condition": "text", "tool": "", "text": p["text"]}
           for k in (1, 2) for p in problems]
    for line in (folder / "readings.jsonl").read_text("utf-8").splitlines():
        rd = json.loads(line)
        for tool, lines in variants(rd):
            if tool in TOOLS:
                out.append({"key": f"{rd['photo_id']}|{tool}", "problem_id": rd["problem_id"],
                            "condition": rd["photo_type"], "tool": tool, "image": rd["photo_id"],
                            "text": " ".join(ln["text"] for ln in lines)})
    return out


def summary(answers: list[dict], scored: dict, source: dict, model: str, digest: str) -> str:
    base = {a["problem_id"]: a["answer"] for a in answers if a["key"].endswith("/1") and a["condition"] == "text"}
    again = {a["problem_id"]: a["answer"] for a in answers if a["key"].endswith("/2") and a["condition"] == "text"}
    steady = sum(same_answer(base[p], again.get(p, "")) for p in base)
    rows = []
    for a in answers:
        if a["condition"] != "text":
            p = a["problem_id"]
            same = same_answer(base[p], a["answer"]) or same_answer(again.get(p, ""), a["answer"])
            rows.append({**a, "changed": not same,
                         "critical": not int(scored[(a["image"], a["tool"])]["critical_free"]),
                         "source": source[a["problem_id"]]})

    def rate(sel):
        k, n = sum(r["changed"] for r in sel), len(sel)
        lo, hi = wilson(k, n)
        return f"{k}/{n} ({k / n:.0%}, {lo:.0%}–{hi:.0%})" if n else "-"

    def gap(ids):  # changed rate with a critical error minus without, over resampled problems
        sel = [r for p in ids for r in by_problem[p]]
        yes, no = [r["changed"] for r in sel if r["critical"]], [r["changed"] for r in sel if not r["critical"]]
        return (sum(yes) / len(yes) - sum(no) / len(no)) * 100 if yes and no else None

    by_problem: dict = {}
    for r in rows:
        by_problem.setdefault(r["problem_id"], []).append(r)
    point = gap(list(by_problem))
    lo, hi = bootstrap(list(by_problem), gap)
    conds = [c for c in LABEL if any(r["condition"] == c for r in rows)]
    out = ["# Does a critical error change the answer?", "",
           f"Model: {model} ({digest}), temperature 0, seed 2026. Each answer from an OCR reading is compared",
           "with the answer to the problem text as written. See `benchmarks/answer_test.py`.", "",
           f"Same text asked twice: same answer on {steady}/{len(base)} problems. A reading's answer counts as",
           "unchanged if it matches either answer to the problem text.", "",
           "## Answer changed, by whether the scorer found a critical error", "",
           "Each cell: readings whose answer changed / readings (rate, 95% interval).", ""]
    out += table(["Readings", "All", "Word problems", "Math-symbol problems"],
                 [[label, *(rate([r for r in rows if r["critical"] == crit and (s is None or r["source"] == s)])
                            for s in (None, "gsm8k", "math"))]
                  for label, crit in (("With a critical error", True), ("No critical error", False))])
    out += [f"Difference: {point:+.0f} points (95% bootstrap interval over problems {lo:+.0f} to {hi:+.0f}).", "",
            "## Answer changed, by image type", ""]
    out += table(["Images", *TOOLS], [[LABEL[c], *(rate([r for r in rows if r["condition"] == c and r["tool"] == t])
                                                   for t in TOOLS)] for c in conds])
    missing = sum(not a["answer"] for a in answers)
    if missing:
        out += [f"{missing} replies had no final answer; they count as changed.", ""]
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Does a critical error change the model's answer?")
    ap.add_argument("--kit", type=Path, default=ROOT / "data" / "pilot")
    ap.add_argument("--host", default="http://localhost:11434")
    ap.add_argument("--model", default="phi4-mini")
    ap.add_argument("--resume", action="store_true", help="keep the answers already saved")
    args = ap.parse_args(argv)
    folder = args.kit / "results" / "combined"
    out = folder / "answers.jsonl"

    todo = jobs(args.kit)
    done = {}
    if args.resume and out.exists():
        done = {a["key"]: a for a in map(json.loads, out.read_text("utf-8").splitlines())}
    with out.open("a" if args.resume else "w", encoding="utf-8") as f:
        for i, job in enumerate(todo, 1):
            if job["key"] in done:
                continue
            got = ask(args.host, args.model, job["text"])
            done[job["key"]] = rec = {**job, **got}
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            print(f"{i}/{len(todo)} {job['key']}: {got['answer'][:40]!r} ({got['seconds']} s)", flush=True)

    with (folder / "scored.csv").open(newline="", encoding="utf-8") as fh:
        scored = {(r["image"], r["tool"]): r for r in csv.DictReader(fh)}
    source = {r["problem_id"]: r["source"] for r in scored.values()}
    text = summary([done[j["key"]] for j in todo], scored, source, args.model, model_digest(args.host, args.model))
    (folder / "answers.md").write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
