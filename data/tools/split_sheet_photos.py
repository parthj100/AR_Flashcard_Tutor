"""
Import photos of sheets that hold both the printed problem and a handwritten
copy of it, by cutting each photo into a printed image and a handwritten one.

The December photo set was taken this way: the handwritten copy is written
under the printed problem on the same page of sheets.pdf, and each page was
photographed whole, footer included. The footer (shot number and ID, under
the dashed line) says which problem a photo shows, so the order the photos
were taken in does not matter, and it is cut away with everything else below
the text, so OCR never sees it.

Step 1, find the boxes (writes photos/sheet_crops.csv and photos/sheet_crops.jpg):

  .venv/bin/python data/tools/split_sheet_photos.py --from ~/Downloads/sheets --propose

  On each photo it finds the rows of ink on the page. The widest empty gap
  is the space above the dashed line; the text above it is split again at
  its own widest gap (printed above, handwriting below), and each block is
  padded by 3% of the page. Open sheet_crops.jpg, fix any
  box in the CSV by hand, and fill in shot and problem_id from each footer.
  Boxes are fractions of the upright photo: x0, y0 (top left) to x1, y1.

Step 2, cut and import:

  .venv/bin/python data/tools/split_sheet_photos.py --from ~/Downloads/sheets \\
      --device "iPhone 16 Pro" --lighting "room light" --angle overhead --writer ""

Each box is cut from the full-size photo, then saved like import_photos.py
does: upright, no metadata, long side 2048 px, as
photos/printed/<id>_printed.jpg and photos/handwritten/<id>_handwritten.jpg.
The manifest gets the setup and a note naming the source photo, and
photos/contact_printed.jpg / contact_handwritten.jpg show the result.
"""

from __future__ import annotations

import argparse
import csv
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_photos import EXTS, ROOT, contact_sheet, not_an_image, open_upright, shrink  # noqa: E402

FIELDS = ["photo", "shot", "problem_id",
          "printed_x0", "printed_y0", "printed_x1", "printed_y1",
          "hand_x0", "hand_y0", "hand_x1", "hand_y1"]
PARTS = (("printed", "printed"), ("handwritten", "hand"))  # (condition, CSV column prefix)
NOTE = "cut from sheet photo {} (printed problem and handwritten copy on one page)"


def find_boxes(img: Image.Image, pad: float = 0.03) -> tuple[tuple, tuple]:
    """Printed and handwritten boxes on an upright sheet photo, as fractions."""
    W, H = img.size
    h = round(1000 * H / W)
    g = np.asarray(img.convert("L").resize((1000, h)), dtype=float)
    paper = g > (np.percentile(g, 5) + np.percentile(g, 95)) / 2  # page vs dark table
    rows, cols = np.where(paper.mean(1) > 0.6)[0], np.where(paper.mean(0) > 0.6)[0]
    y0, y1, x0, x1 = rows[0], rows[-1], cols[0], cols[-1]
    m = int(0.04 * (x1 - x0))  # stay off the page edges
    page = g[y0 + m:y1 - m, x0 + m:x1 - m]
    ink = (page < np.median(page) - 50).sum(1)
    bands, start = [], None
    for y, c in enumerate(list(ink) + [0]):
        if c > 2 and start is None:
            start = y
        elif c <= 2 and start is not None:
            bands.append((start + y0 + m, y + y0 + m, ink[start:y].sum()))
            start = None
    bands = [b for b in bands if b[1] - b[0] >= 3 and b[2] >= 200]  # drop specks

    def widest_gap(bs):  # index of the band above the widest gap
        return max(range(len(bs) - 1), key=lambda i: bs[i + 1][0] - bs[i][1])

    if len(bands) < 3:
        raise ValueError("expected printed text, handwriting and the footer")
    # The widest gap on the page is the empty space above the dashed line.
    f = widest_gap(bands)
    text, footer = bands[:f + 1], bands[f + 1]
    if len(text) < 2:
        raise ValueError("found fewer than two lines of text above the footer")
    k = widest_gap(text)
    cut = (text[k][1] + text[k + 1][0]) / 2
    p = pad * h

    def box(top, bottom, lo, hi):
        return (x0 / 1000, max(lo, top - p) / h, x1 / 1000, min(hi, bottom + p) / h)

    return (box(text[0][0], text[k][1], y0, cut),
            box(text[k + 1][0], text[-1][1], cut, footer[0] - 0.005 * h))


def draw_boxes(items: list[tuple[str, Image.Image, dict]], out: Path) -> None:
    tw, th, cols = 300, 400, 6
    n_rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, n_rows * (th + 24)), "white")
    d = ImageDraw.Draw(sheet)
    for k, (label, img, r) in enumerate(items):
        im = img.resize((tw, th))
        di = ImageDraw.Draw(im)
        for (_, pre), colour in zip(PARTS, ((220, 0, 0), (0, 0, 230))):
            x0, y0, x1, y1 = (float(r[f"{pre}_{c}"]) for c in ("x0", "y0", "x1", "y1"))
            di.rectangle([x0 * tw, y0 * th, x1 * tw, y1 * th], outline=colour, width=3)
        x, y = (k % cols) * tw, (k // cols) * (th + 24)
        sheet.paste(im, (x, y))
        d.text((x + 4, y + th + 5), label, fill="black")
    sheet.save(out, "JPEG", quality=85)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Cut sheet photos into printed and handwritten images.")
    ap.add_argument("--kit", type=Path, default=ROOT / "data" / "pilot")
    ap.add_argument("--from", dest="src", type=Path, required=True, help="folder of sheet photos")
    ap.add_argument("--boxes", type=Path, help="crop boxes (default: <kit>/photos/sheet_crops.csv)")
    ap.add_argument("--propose", action="store_true", help="find boxes and write the CSV, import nothing")
    ap.add_argument("--device", default="")
    ap.add_argument("--lighting", default="")
    ap.add_argument("--angle", default="")
    ap.add_argument("--writer", default="", help="who wrote the handwritten copies")
    args = ap.parse_args(argv)
    boxes = args.boxes or args.kit / "photos" / "sheet_crops.csv"
    src = args.src.expanduser()
    tmp = Path(tempfile.mkdtemp(prefix="lens-sheets-"))
    try:
        return propose(src, boxes, tmp) if args.propose else cut(args, src, boxes, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def propose(src: Path, boxes: Path, tmp: Path) -> int:
    old = {}
    if boxes.exists():
        with boxes.open(encoding="utf-8") as fh:
            old = {r["photo"]: r for r in csv.DictReader(fh)}
    files = sorted(p for p in src.iterdir() if p.suffix.lower() in EXTS and not not_an_image(p))
    rows, shown = [], []
    for f in files:
        img = open_upright(f, tmp)
        printed, hand = find_boxes(img)
        r = {"photo": f.name, "shot": old.get(f.name, {}).get("shot", ""),
             "problem_id": old.get(f.name, {}).get("problem_id", "")}
        for pre, b in (("printed", printed), ("hand", hand)):
            r.update({f"{pre}_{c}": f"{v:.3f}" for c, v in zip(("x0", "y0", "x1", "y1"), b)})
        rows.append(r)
        shown.append((f"{f.stem} {r['problem_id']}", img.reduce(8), r))
        print(f"{f.name}: printed y {printed[1]:.2f}-{printed[3]:.2f}, handwritten y {hand[1]:.2f}-{hand[3]:.2f}")
    boxes.parent.mkdir(parents=True, exist_ok=True)
    with boxes.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    draw_boxes(shown, boxes.with_suffix(".jpg"))
    print(f"Wrote {boxes} and {boxes.with_suffix('.jpg')}: check every box, fill in shot and problem_id.")
    return 0


def cut(args, src: Path, boxes: Path, tmp: Path) -> int:
    with boxes.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    missing = [r["photo"] for r in rows if not (src / r["photo"]).is_file() or not r["problem_id"]]
    ids = [r["problem_id"] for r in rows]
    if missing or len(set(ids)) != len(ids):
        sys.exit(f"error: photos missing or without a problem_id: {missing}; repeated IDs: "
                 f"{sorted({i for i in ids if ids.count(i) > 1})}")

    photos = args.kit / "photos"
    written: dict[str, list] = {cond: [] for cond, _ in PARTS}
    source: dict[str, str] = {}
    for r in sorted(rows, key=lambda r: int(r["shot"])):
        img = open_upright(src / r["photo"], tmp)
        W, H = img.size
        for cond, pre in PARTS:
            x0, y0, x1, y1 = (float(r[f"{pre}_{c}"]) for c in ("x0", "y0", "x1", "y1"))
            out = photos / cond / f"{r['problem_id']}_{cond}.jpg"
            out.parent.mkdir(parents=True, exist_ok=True)
            shrink(img.crop((round(x0 * W), round(y0 * H), round(x1 * W), round(y1 * H)))).save(
                out, "JPEG", quality=92)
            written[cond].append((int(r["shot"]), r["problem_id"], out))
            source[f"{r['problem_id']}_{cond}"] = r["photo"]
        print(f"#{int(r['shot']):02d} {r['photo']} -> {r['problem_id']}")

    manifest = args.kit / "manifest.csv"
    with manifest.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        cols, mrows = reader.fieldnames, list(reader)
    for m in mrows:
        if m["image_id"] not in source:
            continue
        m["path"] = f"photos/{m['condition']}/{m['image_id']}.jpg"
        for k in ("device", "lighting", "angle"):
            m[k] = getattr(args, k)
        m["writer"] = args.writer if m["condition"] == "handwritten" else ""
        # Notes from an earlier import of this image no longer apply; keep anything else.
        keep = [n for n in m["notes"].split("; ") if n and not n.startswith(("rotated ", "cut from sheet photo"))]
        m["notes"] = "; ".join(keep + [NOTE.format(source[m["image_id"]])])
    with manifest.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(mrows)

    for cond, items in written.items():
        contact_sheet(items, photos / f"contact_{cond}.jpg")
    print(f"Imported {len(rows)} sheet photo(s) as printed and handwritten images; manifest updated.")
    print(f"Check them at a glance: {photos}/contact_printed.jpg and contact_handwritten.jpg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
