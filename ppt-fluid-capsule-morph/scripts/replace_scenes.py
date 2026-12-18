#!/usr/bin/env python3
"""Replace four template photographs and all background-aligned capsule crops."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
import posixpath
from zipfile import ZipFile

from lxml import etree as E
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
      "rel": "http://schemas.openxmlformats.org/package/2006/relationships"}


def jpeg(img):
    buffer = BytesIO()
    img.save(buffer, "JPEG", quality=93, optimize=True)
    return buffer.getvalue()


def resolve(rels, rid):
    if not rid:
        raise ValueError("Picture relationship missing.")
    path = rels.xpath("string(rel:Relationship[@Id=$rid]/@Target)", namespaces=NS, rid=rid)
    if not path:
        raise ValueError(f"Missing relationship: {rid}")
    return path.lstrip("/") if path.startswith("/") else posixpath.normpath(posixpath.join("ppt/slides", path))


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("images", nargs=4, type=Path)
    args = p.parse_args()
    template = ROOT / "assets/template.pptx"
    if args.output.exists() or args.output.resolve() == template.resolve():
        p.error("Choose a new output path.")
    replacements = {}
    with ZipFile(template) as src:
        for i, path in enumerate(args.images, 1):
            with Image.open(path) as im:
                scene = ImageOps.fit(ImageOps.exif_transpose(im).convert("RGB"), (1280, 720),
                                     method=Image.Resampling.LANCZOS)
            root = E.fromstring(src.read(f"ppt/slides/slide{i}.xml"))
            rels = E.fromstring(src.read(f"ppt/slides/_rels/slide{i}.xml.rels"))
            rid = root.xpath("string(//p:pic[p:nvPicPr/p:cNvPr/@name='!! Scene background']/p:blipFill/a:blip/@r:embed)", namespaces=NS)
            dest = resolve(rels, rid)
            if dest in replacements:
                raise ValueError("Backgrounds unexpectedly share a media part.")
            replacements[dest] = jpeg(scene)
            for j in range(5):
                matches = root.xpath("//p:sp[p:nvSpPr/p:cNvPr/@name=$name]", namespaces=NS, name=f"!! Capsule {j}")
                if len(matches) != 1:
                    raise ValueError(f"Missing capsule {j} on slide {i}")
                sp = matches[0]
                off, ext = sp.xpath("./p:spPr/a:xfrm/a:off|./p:spPr/a:xfrm/a:ext", namespaces=NS)
                x, y, w, h = (round(int(v)/9525) for v in (off.get("x"), off.get("y"), ext.get("cx"), ext.get("cy")))
                if not (0 <= x < x+w <= 1280 and 0 <= y < y+h <= 720):
                    raise ValueError(f"Capsule {j} outside canvas.")
                rid = sp.xpath("string(p:spPr/a:blipFill/a:blip/@r:embed)", namespaces=NS)
                dest = resolve(rels, rid)
                if dest in replacements:
                    raise ValueError("Capsules unexpectedly share a media part.")
                replacements[dest] = jpeg(scene.crop((x, y, x+w, y+h)))
        if len(replacements) != 24 or not set(replacements) <= set(src.namelist()):
            raise ValueError("Expected four distinct backgrounds and twenty distinct capsule images.")
        with ZipFile(args.output, "x") as dst:
            for info in src.infolist():
                dst.writestr(info, replacements.get(info.filename, src.read(info.filename)))
    print(args.output)


if __name__ == "__main__":
    main()
