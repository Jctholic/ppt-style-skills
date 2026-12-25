"""Run: python3 -m unittest discover -s tests -v"""
import importlib.util
import io
import json
import math
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("fan", ROOT / "scripts/fan.py")
fan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fan)


class FanTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def build(self, opts, name="demo.pptx"):
        c = fan.config(opts)
        dest = self.folder / name
        fan.build(c, self.folder, dest)
        fan.verify(dest, c)
        return dest

    def test_presets_without_art(self):
        for name in ("afterglow", "tide"):
            deck = self.build(json.loads((ROOT / "presets" / (name+".json")).read_text("utf8")), name+".pptx")
            with ZipFile(deck) as z:
                self.assertFalse(any(p.startswith("ppt/media/") for p in z.namelist()))
                self.assertIsNone(z.testzip())
                for p in z.namelist():
                    ET.fromstring(z.read(p))

    def test_orientation_and_registration(self):
        for count, spread in [(3, 45), (9, 137.25), (32, 180)]:
            for direction in ("clockwise", "counterclockwise"):
                opts = dict(leaves=count, spread_deg=spread, direction=direction)
                deck = self.build(opts, f"{count}-{direction}.pptx")
                with ZipFile(deck) as z:
                    for page in [1, 2]:
                        root = ET.fromstring(z.read(f"ppt/slides/slide{page}.xml"))
                        centers = []
                        for s in root.findall(".//p:sp", fan.NS):
                            points = s.findall(".//a:path/a:lnTo/a:pt", fan.NS)
                            if not points:
                                continue
                            arc = [(int(pt.get("x"))-50000, int(pt.get("y"))-50000) for pt in points]
                            outer = [(x,y) for x,y in arc if math.hypot(x,y) > 49998]
                            angles = [math.degrees(math.atan2(y,x)) for x,y in outer]
                            xf = s.find("p:spPr/a:xfrm", fan.NS)
                            centers.append((max(angles)+min(angles))/2 + int(xf.get("rot"))/60000)
                        self.assertEqual(len(centers), count)
                        width = 0 if page == 1 else spread * (count-1)/count
                        self.assertAlmostEqual(max(centers)-min(centers), width, delta=.003)
                        if page == 1:
                            self.assertEqual(centers[0] < -90, direction == "clockwise")

    def test_image_credit_and_shared_fill(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Image input requires Pillow")
        Image.new("RGB", (200, 150), "navy").save(self.folder / "test.png")
        deck = self.build({"image":"test.png", "credit":"Local test & QA"})
        with ZipFile(deck) as z:
            self.assertEqual([p for p in z.namelist() if p.startswith("ppt/media/")], ["ppt/media/panel.png"])
            with Image.open(io.BytesIO(z.read("ppt/media/panel.png"))) as image:
                self.assertEqual(image.size, (1536,1536))
                self.assertEqual(image.getpixel((768,100)), (0,0,128,255))
            for i in [1,2]:
                r = ET.fromstring(z.read(f"ppt/notesSlides/notesSlide{i}.xml"))
                self.assertIn("Local test & QA", "".join(r.itertext()))

    def test_parameter_errors(self):
        for bad in [{"leaves": 2}, {"leaves": 33}, {"leaves": True}, {"spread_deg": 181},
                    {"duration_ms": -5}, {"palette": []}, {"palette": ["#001122"]},
                    {"image": "uncredited.jpg"}, {"direction": "both"}, {"title": []},
                    {"duration": 1200}, {"title": ["abc\nxyz"]}]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                fan.config(bad)

    def test_no_overwrite_and_escaping(self):
        out = self.build({"title": ["R&D <tests>"]})
        first = out.read_bytes()
        with self.assertRaises(FileExistsError):
            self.build({})
        self.assertEqual(first, out.read_bytes())
        with ZipFile(out) as deck:
            self.assertIn(b"R&amp;D &lt;tests&gt;", deck.read("ppt/slides/slide1.xml"))

    def test_tamper_detection(self):
        original = self.build({})
        bad = self.folder/"bad.pptx"
        with ZipFile(original) as src, ZipFile(bad, "w") as dst:
            for part in src.namelist():
                data = src.read(part)
                if part == "ppt/slides/slide2.xml":
                    data = data.replace(b'dur="1400"', b'dur="0"')
                dst.writestr(part, data)
        with self.assertRaisesRegex(ValueError, "timing"):
            fan.verify(bad, fan.config({}))


if __name__ == "__main__":
    unittest.main()
