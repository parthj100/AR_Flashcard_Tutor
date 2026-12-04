"""
Typeset the kit's problems as clean images, so a typeset image and a real
photo of the SAME problem can be compared.

Uses the kit's own screen page (screen.html), the page that was photographed
for the screen photos, so the wording, font and math layout match and the
capture is what changes.

Writes, next to problems.jsonl:
  photos/rendered/<id>.png        sharp, as on the screen
  photos/rendered_blur/<id>.png   the same image, Gaussian-blurred (radius 2)

and adds a manifest.csv row for each (condition rendered or rendered_blur), so
every script that reads the manifest can use them.

These are typeset from the problem text, not made by an AI image model.

Run:
  .venv/bin/python data/tools/render_typeset.py
"""

from __future__ import annotations

import argparse
import csv
import json
import shutil
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_kit import ROOT, chrome  # noqa: E402

W, H = 1400, 1000


def text_fits(im: Image.Image) -> bool:
    """True when the image has text and none of it touches an edge."""
    box = ImageChops.invert(im.convert("L")).getbbox()
    return box is not None and box[0] > 10 and box[1] > 10 and box[2] < W - 10 and box[3] < H - 10


def add_to_manifest(manifest: Path, problems: list[dict]) -> int:
    """Add the typeset images' rows; rows that are already there are left alone."""
    with manifest.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        cols, rows = reader.fieldnames, list(reader)
    have = {r["image_id"] for r in rows}
    new = [{**dict.fromkeys(cols, ""), "image_id": f"{p['id']}_{cond}", "problem_id": p["id"], "shot": i,
            "condition": cond, "split": p.get("pilot_split", "dev"), "path": f"photos/{cond}/{p['id']}.png",
            "device": "render", "lighting": "render", "angle": "render"}
           for cond in ("rendered", "rendered_blur") for i, p in enumerate(problems, 1)]
    new = [r for r in new if r["image_id"] not in have]
    with manifest.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows + new)
    return len(new)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Typeset the kit's problems as clean images.")
    ap.add_argument("--kit", type=Path, default=ROOT / "data" / "pilot")
    ap.add_argument("--blur", type=float, default=2.0, help="Gaussian blur radius in pixels")
    args = ap.parse_args(argv)

    problems = [json.loads(l) for l in (args.kit / "problems.jsonl").read_text("utf-8").splitlines() if l]
    sharp, blur = args.kit / "photos" / "rendered", args.kit / "photos" / "rendered_blur"
    sharp.mkdir(parents=True, exist_ok=True)
    blur.mkdir(parents=True, exist_ok=True)
    bad = []
    profile = Path(tempfile.mkdtemp(prefix="lens-chrome-"))
    try:
        for i, p in enumerate(problems, 1):
            raw = profile / "raw.png"
            chrome([f"--window-size={W},{H}", f"--screenshot={raw}",
                    f"{(args.kit / 'screen.html').resolve().as_uri()}?bare=1&i={i}"], profile, raw)
            im = Image.open(raw).convert("RGB")
            if not text_fits(im):
                bad.append(p["id"])
            im.save(sharp / f"{p['id']}.png")
            im.filter(ImageFilter.GaussianBlur(args.blur)).save(blur / f"{p['id']}.png")
            print(f"[{i}/{len(problems)}] {p['id']}", flush=True)
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    print(f"Added {add_to_manifest(args.kit / 'manifest.csv', problems)} manifest row(s)")
    if bad:
        print("WARNING: empty, or text touches the edge:", ", ".join(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
