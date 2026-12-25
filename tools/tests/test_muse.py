from io import BytesIO
from pathlib import Path
import posixpath
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tools"))
import check_media
from compose_muse_talk import compose, plan


class Integration(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.brief = plan.read(ROOT/"ppt-muse/examples/ted-talk.json")
        self.recipe = plan.read(ROOT/"examples/muse/color-talk.json")
        self.rebuild()

    def rebuild(self):
        self.p = plan.build(self.brief)
        for key,data in plan.outputs(self.p).items():
            (self.folder/key).write_bytes(data)

    def test_talk(self):
        raw = compose(self.brief,self.folder,self.recipe)
        with ZipFile(BytesIO(raw)) as z,ZipFile(ROOT/"examples/muse/color-talk.pptx") as published:
            self.assertIsNone(z.testzip())
            self.assertEqual(set(z.namelist()),set(published.namelist()))
            for key in z.namelist():
                self.assertEqual(z.read(key),published.read(key))
                self.assertFalse(key.startswith("ppt/media/"))
                node = ET.fromstring(z.read(key))
                if key.endswith(".rels"):
                    base = posixpath.dirname(posixpath.dirname(key))
                    for link in node:
                        self.assertIn(posixpath.normpath(posixpath.join(base,link.get("Target"))),z.namelist())
            pres = ET.fromstring(z.read("ppt/presentation.xml"))
            ids = pres.findall(".//{*}sldId")
            self.assertEqual(len(ids),6)
            self.assertEqual(len({n.get("id") for n in ids}),6)
            for i,row in enumerate([self.p["sections"][0]]+self.p["sections"],1):
                node = ET.fromstring(z.read(f"ppt/slides/slide{i}.xml"))
                notes = ET.fromstring(z.read(f"ppt/notesSlides/notesSlide{i}.xml"))
                self.assertEqual(len(node.findall(".//{*}morph")),int(i==2))
                self.assertEqual("Technique reference" in "".join(notes.itertext()),i<=2)
                self.assertIn(row["cues"],"".join(notes.itertext()))
                self.assertIn(row["headline"]," ".join(node.itertext()))

    def test_handoff(self):
        self.recipe["fan"]["subtitle"]="Unplanned change"
        with self.assertRaises(ValueError):
            compose(self.brief,self.folder,self.recipe)
        self.brief["mode"]="static"
        self.rebuild()
        with self.assertRaises(ValueError):
            compose(self.brief,self.folder,self.recipe)
        self.brief["mode"]="linear"
        self.rebuild()
        (self.folder/"plan.json").write_text("{}")
        with self.assertRaises(ValueError):
            compose(self.brief,self.folder,self.recipe)

    def test_media(self):
        self.assertEqual(len(check_media.OLD),13)
        self.assertEqual(len(check_media.BASE["templates"]),5)
        for path in check_media.BASE["templates"]:
            self.assertTrue((ROOT/path).is_file())
        self.assertFalse(any(row[-1] for row in check_media.scan(ROOT)))
        from unittest.mock import patch
        from hashlib import sha256
        with ZipFile(self.folder/"hidden.pptx","w") as z:
            z.writestr("ppt/media/orphan.png",b"old")
        with patch.dict(check_media.OLD,{sha256(b"old").hexdigest():"retired"}):
            self.assertEqual(next(check_media.scan(self.folder))[-1],"retired")

    def test_native_symbols(self):
        with ZipFile(ROOT/"ppt-search-bar-line-reveal/assets/template.pptx") as z:
            for i in [1,2]:
                r = ET.fromstring(z.read(f"ppt/slides/slide{i}.xml"))
                self.assertIsNotNone(r.find('.//{*}sp/{*}nvSpPr/{*}cNvPr[@id="4"]'))
                self.assertIsNotNone(r.find('.//{*}spTgt[@spid="4"]'))
                self.assertIsNotNone(r.find('.//{*}custGeom'))
                self.assertNotIn(f"ppt/media/image{i*2}.png",z.namelist())


if __name__=="__main__":
    unittest.main()
