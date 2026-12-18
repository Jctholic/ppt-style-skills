"""Replace all six pictures at every angle without altering the slide transitions."""
from io import BytesIO
from pathlib import Path
from urllib.parse import unquote
from xml.etree import ElementTree as E
from zipfile import ZipFile, ZIP_DEFLATED
import argparse
import math
import posixpath
import re

import numpy as np
from PIL import Image, ImageEnhance, ImageOps

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "pr": "http://schemas.openxmlformats.org/package/2006/relationships",
    "ct": "http://schemas.openxmlformats.org/package/2006/content-types",
}
IMAGE_REL = NS["r"] + "/image"

def q(ns, local):
    return "{" + NS[ns] + "}" + local

def texture(photo, path, cos_theta):
    limits = float(path.get("w")), float(path.get("h"))
    width, height = [max(2, round(v * .00081)) for v in limits]
    points = [
        (float(p.get("x")) * .00081, float(p.get("y")) * .00081)
        for step in path if (p := step.find("a:pt", NS)) is not None
    ]
    if len(points) != 4:
        raise ValueError("Expected a quadrilateral picture crop")
    u, v = photo.width - 1, photo.height - 1
    source = [(0, 0), (u, 0), (u, v), (0, v)] if cos_theta >= 0 else [(u, 0), (0, 0), (0, v), (u, v)]
    rows, values = [], []
    for (x, y), (sx, sy) in zip(points, source):
        rows += [[x, y, 1, 0, 0, 0, -sx*x, -sx*y], [0, 0, 0, x, y, 1, -sy*x, -sy*y]]
        values.extend((sx, sy))
    coeffs = np.linalg.solve(rows, values)
    rgb = ImageEnhance.Brightness(photo).enhance(.54 + .46 * max(0, cos_theta))
    warped = rgb.transform((width, height), Image.Transform.PERSPECTIVE,
                           coeffs, Image.Resampling.BICUBIC)
    output = BytesIO()
    warped.save(output, "JPEG", quality=91, subsampling=0, optimize=True)
    return output.getvalue()

def main(template, output, source_images):
    photos = []
    for filename in source_images:
        with Image.open(filename) as src:
            photos.append(ImageOps.fit(ImageOps.exif_transpose(src).convert("RGB"),
                                        (675, 475), Image.Resampling.LANCZOS, centering=(.5,.49)))
    with ZipFile(template) as original:
        if original.testzip() is not None:
            raise ValueError("Template archive is damaged")
        parts = {name: original.read(name) for name in original.namelist()}
    E.register_namespace("", NS["pr"])
    generated = set()  # Reuse only textures generated during this invocation.
    for page in range(1, 20):
        pose = (page - 1) % 18
        slide_path = f"ppt/slides/slide{page}.xml"
        rel_path = f"ppt/slides/_rels/slide{page}.xml.rels"
        slide = E.fromstring(parts[slide_path])
        rels = E.fromstring(parts[rel_path])
        indexed = {r.get("Id"):r for r in rels}
        found = set()
        for pic in slide.findall(".//p:pic", NS):
            name = pic.find("p:nvPicPr/p:cNvPr", NS).get("name")
            match = re.fullmatch(r"!! 六面照片 ([1-6])", name)
            if not match:
                continue
            face = int(match[1]) - 1
            found.add(face)
            crop = pic.find("p:spPr/a:custGeom/a:pathLst/a:path", NS)
            blip = pic.find("p:blipFill/a:blip", NS)
            rel = indexed[blip.get(q("r","embed"))]
            if rel.get("Type") != IMAGE_REL or crop is None:
                raise ValueError(f"Invalid photo relationship on slide {page}")
            filename = f"hex-gallery-{pose:02d}-{face+1}.jpg"
            path = f"ppt/media/{filename}"
            if path not in generated:
                cos_theta = math.cos(math.radians(face*60 - pose*20))
                parts[path] = texture(photos[face],crop,cos_theta)
                generated.add(path)
            rel.set("Target",f"../media/{filename}")
        if found != set(range(6)):
            raise ValueError(f"Missing carousel photos on slide {page}")
        parts[rel_path] = E.tostring(rels,encoding="UTF-8",xml_declaration=True)
    # Remove only media that no remaining internal relationship references.
    keep = set()
    for key, data in parts.items():
        if key.endswith(".rels"):
            origin = key.split("/_rels/",1)[0] if "/_rels/" in key else ""
            for rel in E.fromstring(data):
                target = rel.get("Target","")
                if target and rel.get("TargetMode") != "External":
                    absolute = target.lstrip("/") if target.startswith("/") else posixpath.join(origin, target)
                    keep.add(posixpath.normpath(unquote(absolute)))
    for k in list(parts):
        if k.startswith("ppt/media/") and k not in keep:
            del parts[k]
    types = E.fromstring(parts["[Content_Types].xml"])
    for o in list(types):
        if o.tag == q("ct","Override") and o.get("PartName","").startswith("/ppt/media/") and o.get("PartName")[1:] not in parts:
            types.remove(o)
    if not any(o.get("Extension","").lower()=="jpg" for o in types):
        E.SubElement(types,q("ct","Default"),Extension="jpg",ContentType="image/jpeg")
    E.register_namespace("", NS["ct"])
    parts["[Content_Types].xml"] = E.tostring(types,encoding="UTF-8",xml_declaration=True)
    with ZipFile(output, "x", compression=ZIP_DEFLATED) as archived:
        for name, data in parts.items():
            archived.writestr(name,data)
    print(f"Replaced the six faces through all 19 angular states: {output}")

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("template",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("photos",nargs=6,type=Path)
    args=parser.parse_args()
    main(args.template,args.output,args.photos)
