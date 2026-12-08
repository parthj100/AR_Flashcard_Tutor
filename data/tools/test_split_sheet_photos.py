"""Tests for split_sheet_photos.py on a drawn sheet: dark table, page, two text blocks, footer."""

import csv
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import split_sheet_photos as sp  # noqa: E402

W, H = 1200, 1600
PRINTED, HAND, DASHES = (200, 330), (450, 530), 1300  # y ranges of the drawn blocks


def sheet(shadow: bool = False) -> Image.Image:
    img = Image.new("L", (W, H), 40)  # table
    d = ImageDraw.Draw(img)
    d.rectangle([100, 80, 1100, 1540], fill=225)  # page
    for y in (200, 250, 300):  # printed lines
        d.rectangle([200, y, 900, y + 30], fill=30)
    for y in (450, 500):  # handwritten lines
        d.rectangle([200, y, 950, y + 30], fill=30)
    for x in range(150, 1050, 40):  # dashed line
        d.rectangle([x, DASHES, x + 20, DASHES + 6], fill=30)
    d.rectangle([150, 1320, 400, 1335], fill=30)  # footer: shot number and ID
    if shadow:
        d.rectangle([100, 1420, 1100, 1540], fill=150)
    return img.convert("RGB")


class TestFindBoxes(unittest.TestCase):
    def check(self, img):
        printed, hand = sp.find_boxes(img)
        self.assertLessEqual(printed[1] * H, PRINTED[0])
        self.assertGreaterEqual(printed[3] * H, PRINTED[1])
        self.assertLess(printed[3] * H, HAND[0])          # no handwriting in the printed image
        self.assertLessEqual(hand[1] * H, HAND[0])
        self.assertGreater(hand[1] * H, PRINTED[1])       # no print in the handwritten image
        self.assertGreaterEqual(hand[3] * H, HAND[1])
        self.assertLess(hand[3] * H, DASHES)              # footer and ID left out
        for b in (printed, hand):
            self.assertAlmostEqual(b[0] * W, 100, delta=3)  # page width
            self.assertAlmostEqual(b[2] * W, 1100, delta=3)

    def test_blocks_split_and_footer_left_out(self):
        self.check(sheet())

    def test_shadow_at_the_bottom_of_the_page(self):
        self.check(sheet(shadow=True))

    def test_blank_page_is_an_error(self):
        blank = Image.new("RGB", (W, H), (40, 40, 40))
        ImageDraw.Draw(blank).rectangle([100, 80, 1100, 1540], fill=(225, 225, 225))
        with self.assertRaises(ValueError):
            sp.find_boxes(blank)


class TestCut(unittest.TestCase):
    def test_cuts_both_images_and_updates_the_manifest(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            (t / "src").mkdir()
            sheet().save(t / "src" / "IMG_1.jpg", quality=95)
            kit = t / "kit"
            (kit / "photos").mkdir(parents=True)
            cols = ["image_id", "problem_id", "shot", "condition", "split", "path",
                    "device", "lighting", "angle", "writer", "notes"]
            with (kit / "manifest.csv").open("w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=cols)
                w.writeheader()
                for cond, notes in (("printed", "rotated 90 deg CCW at import (saved sideways)"),
                                    ("handwritten", "copy: 'cost' for 'costs'"), ("screen", "")):
                    w.writerow({"image_id": f"p1_{cond}", "problem_id": "p1", "shot": "1", "condition": cond,
                                "split": "dev", "path": "", "device": "", "lighting": "", "angle": "",
                                "writer": "", "notes": notes})
            printed, hand = sp.find_boxes(sheet())
            with (kit / "photos" / "sheet_crops.csv").open("w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=sp.FIELDS)
                w.writeheader()
                w.writerow({"photo": "IMG_1.jpg", "shot": "1", "problem_id": "p1",
                            **{f"printed_{c}": v for c, v in zip(("x0", "y0", "x1", "y1"), printed)},
                            **{f"hand_{c}": v for c, v in zip(("x0", "y0", "x1", "y1"), hand)}})

            sp.main(["--kit", str(kit), "--from", str(t / "src"), "--device", "Phone", "--writer", "A"])

            for cond in ("printed", "handwritten"):
                with Image.open(kit / "photos" / cond / f"p1_{cond}.jpg") as img:
                    self.assertEqual(len(img.getexif()), 0)
                    self.assertEqual(img.width, round(printed[2] * W) - round(printed[0] * W))
            with (kit / "manifest.csv").open(encoding="utf-8") as fh:
                rows = {r["image_id"]: r for r in csv.DictReader(fh)}
            self.assertEqual(rows["p1_printed"]["path"], "photos/printed/p1_printed.jpg")
            self.assertEqual(rows["p1_printed"]["writer"], "")
            self.assertEqual(rows["p1_handwritten"]["writer"], "A")
            self.assertEqual(rows["p1_handwritten"]["device"], "Phone")
            self.assertTrue(rows["p1_printed"]["notes"].startswith("cut from sheet photo IMG_1.jpg"))
            self.assertTrue(rows["p1_handwritten"]["notes"].startswith("copy: 'cost' for 'costs'; cut from"))
            self.assertEqual(rows["p1_screen"]["path"], "")


if __name__ == "__main__":
    unittest.main()
