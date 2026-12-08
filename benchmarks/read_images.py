"""
Read every image in a manifest with every OCR tool and save the readings,
for the combined benchmark (compare_conditions.py scores them).

  .venv/bin/python benchmarks/read_images.py
  .venv/bin/python benchmarks/read_images.py --resume      # only what is missing

Runs the tools directly with the app's settings (OCR/engines.py), so no
service is needed. Every box is kept (no confidence threshold), and each tool
reads one image first to warm up, which is not timed.

Synthetic rows are skipped: the typeset images (rendered, rendered_blur) are
the combined benchmark's clean images.

The MathWriting handwriting test (data/mathwriting, built by
data/tools/build_mathwriting.py) is read the same way:
  .venv/bin/python benchmarks/read_images.py --manifest data/mathwriting/manifest.csv \
      --out data/mathwriting/results/combined/readings.jsonl

Output: one JSON line per image and tool.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "OCR"))

CONDITIONS = ("rendered", "rendered_blur", "screen", "printed", "handwritten", "mathwriting")


def load_image(path: Path) -> Image.Image:
    return ImageOps.exif_transpose(Image.open(path)).convert("RGB")


def manifest_images(manifest: Path) -> list[dict]:
    """Rows that have an image and a condition this benchmark uses."""
    out = []
    with manifest.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["condition"] not in CONDITIONS or not r["path"].strip():
                continue
            path = manifest.parent / r["path"]
            if not path.is_file():
                sys.exit(f"error: image not found for {r['image_id']}: {path}")
            out.append({"photo_id": f"{r['condition']}/{path.stem}", "problem_id": r["problem_id"],
                        "photo_type": r["condition"], "path": path})
    return sorted(out, key=lambda r: (CONDITIONS.index(r["photo_type"]), r["photo_id"]))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Read every image with every OCR tool.")
    ap.add_argument("--manifest", type=Path, default=ROOT / "data" / "pilot" / "manifest.csv")
    ap.add_argument("--out", type=Path,
                    default=ROOT / "data" / "pilot" / "results" / "combined" / "readings.jsonl")
    ap.add_argument("--models", nargs="+", default=["easyocr", "pix2text"])
    ap.add_argument("--condition", nargs="+", choices=CONDITIONS)
    ap.add_argument("--resume", action="store_true", help="keep the readings already in --out")
    args = ap.parse_args(argv)

    from engines import get_engine  # slow to import, so after the arguments are checked

    images = [r for r in manifest_images(args.manifest)
              if not args.condition or r["photo_type"] in args.condition]
    if not images:
        sys.exit("error: no images to read")
    done = set()
    if args.resume and args.out.exists():
        done = {(r["photo_id"], r["model"]) for r in map(json.loads, args.out.read_text("utf-8").splitlines())}
    args.out.parent.mkdir(parents=True, exist_ok=True)

    with args.out.open("a" if args.resume else "w", encoding="utf-8") as f:
        for model in args.models:
            todo = [r for r in images if (r["photo_id"], model) not in done]
            if not todo:
                continue
            engine = get_engine(model)
            engine.load()
            engine.read(load_image(todo[0]["path"]))  # warm-up, not timed
            for i, r in enumerate(todo, 1):
                im = load_image(r["path"])
                t0 = time.perf_counter()
                lines = engine.read(im)
                secs = time.perf_counter() - t0
                f.write(json.dumps({
                    "photo_id": r["photo_id"], "problem_id": r["problem_id"], "photo_type": r["photo_type"],
                    "model": model, "model_version": engine.version, "model_settings": engine.settings,
                    "seconds": round(secs, 4), "image_size": [im.width, im.height], "lines": lines,
                }, ensure_ascii=False) + "\n")
                f.flush()
                print(f"[{model}] {i}/{len(todo)} {r['photo_id']} {secs:.2f} s", flush=True)
    print(f"-> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
