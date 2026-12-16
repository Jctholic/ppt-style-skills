#!/usr/bin/env python3
"""Validate this two-slide fan layout and replace its shared artwork."""
import argparse
from io import BytesIO
from pathlib import Path
from posixpath import basename, dirname, join, normpath
import sys
import xml.etree.ElementTree as ET
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "m": "http://schemas.microsoft.com/office/powerpoint/2015/09/main",
}
RID = "{" + NS["r"] + "}"
PREFIX = "!!扇叶 "
BACKGROUND = "!!淡化的荷塘背景"
FULL = 360 * 60000


def need(condition, message):
    if not condition:
        raise ValueError(message)


def read_xml(z, name):
    return ET.fromstring(z.read(name))


def relation_targets(z, path, kind):
    rels = join(dirname(path), "_rels", basename(path) + ".rels")
    return {
        n.attrib["Id"]: normpath(join(dirname(path), n.attrib["Target"]))
        .lstrip("/")
        for n in read_xml(z, rels)
        if n.get("Type") == NS["r"] + "/" + kind and n.get("TargetMode") != "External"
    }


def image_target(obj, paths):
    blip = obj.find(".//a:blip", NS)
    need(blip is not None, "shape has no editable image fill")
    return paths[blip.attrib[RID + "embed"]]


def slide_data(z, path, opened):
    root = read_xml(z, path)
    targets = relation_targets(z, path, "image")
    leaves = {}
    for s in root.findall(".//p:sp", NS):
        n = s.find("p:nvSpPr/p:cNvPr", NS)
        name = n.get("name", "") if n is not None else ""
        if not name.startswith(PREFIX):
            continue
        need(name not in leaves, "duplicate object name: " + name)
        props = s.find("p:spPr", NS)
        need(props.find("a:custGeom/a:pathLst", NS) is not None, "missing editable fan path")
        fill = props.find("a:blipFill", NS)
        need(fill is not None and fill.get("rotWithShape") in ("1", "true"),
             "fan fill must rotate with its leaf")
        rects = [fill.find("a:srcRect", NS), fill.find("a:stretch/a:fillRect", NS)]
        need(all(e is None or all(int(v) == 0 for v in e.attrib.values()) for e in rects)
             and rects[1] is not None, "fan fill has a different crop")
        xfrm = props.find("a:xfrm", NS)
        need(xfrm is not None and not any(xfrm.get(k) in ("1", "true") for k in ("flipH","flipV")),
             "missing or flipped fan transform")
        off = xfrm.find("a:off", NS)
        ext = xfrm.find("a:ext", NS)
        box = tuple(int(e.attrib[k]) for e,k in ((off,"x"),(off,"y"),(ext,"cx"),(ext,"cy")))
        path_xml = ET.tostring(props.find("a:custGeom/a:pathLst", NS))
        leaves[name] = (box, int(xfrm.get("rot", "0")) % FULL, image_target(fill, targets), path_xml)
    morph = root.findall(".//m:morph", NS)
    if opened:
        need(len(morph) == 1 and morph[0].get("option") == "byObject",
             "open slide needs object Morph")
    else:
        need(not morph, "closed slide must not have Morph")
    backgrounds = [pic for pic in root.findall(".//p:pic", NS)
                   if pic.find("p:nvPicPr/p:cNvPr", NS).get("name") == BACKGROUND]
    need(len(backgrounds) == 1, "cannot identify the full-slide background")
    return leaves, image_target(backgrounds[0], targets)


def check(z, first):
    doc = "ppt/presentation.xml"
    pres = read_xml(z, doc)
    targets = relation_targets(z, doc, "slide")
    slides = pres.findall("p:sldIdLst/p:sldId", NS)
    need(1 <= first < len(slides), "closed and opened slides must be adjacent")
    pair = [targets[slides[i].attrib[RID+"id"]] for i in (first-1, first)]
    a, bg1 = slide_data(z, pair[0], False)
    b, bg2 = slide_data(z, pair[1], True)
    need(a.keys() == b.keys() and len(a) >= 3, "fan leaves are missing or mismatched")
    need(all(a[k][3] == b[k][3] for k in a), "a leaf path changed between states")
    boxes = {v[0] for v in list(a.values())+list(b.values())}
    need(len(boxes) == 1, "fan leaves no longer share a pivot and bounding box")
    box = boxes.pop()
    need(box[2] == box[3] > 0, "fan leaves need one common square frame")
    images = {v[2] for v in list(a.values())+list(b.values())}
    need(len(images) == 1, "fan leaves do not use a single registered image")
    fan = images.pop()
    need(fan not in (bg1,bg2) and all(n in z.namelist() for n in (bg1,bg2,fan)),
         "artwork parts are missing or incorrectly shared with the background")
    need(all(v[1] == 0 for v in b.values()), "opened leaf rotations must be zero")
    need(sum(v[1] == 0 for v in a.values()) == 1 and len({v[1] for v in a.values()}) == len(a),
         "closed angles must be distinct, with one fixed leaf")
    size = pres.find("p:sldSz", NS)
    return (int(size.attrib["cx"]),int(size.attrib["cy"])), box, (bg1,bg2,fan), len(a)


def replace(source, artwork, output, first):
    from PIL import Image, ImageOps

    need(not output.exists(), "output already exists; choose a new filename")
    with ZipFile(source) as z:
        (cx,cy), (x,y,w,h), (bg1,bg2,fan), _ = check(z, first)
        need(all(n.lower().endswith((".jpg",".jpeg")) for n in (bg1,bg2,fan)),
             "replacement expects the template's JPEG media parts")
        with Image.open(BytesIO(z.read(bg1))) as old:
            width,height = old.size
        with Image.open(artwork) as new:
            page = ImageOps.fit(ImageOps.exif_transpose(new).convert("RGB"), (width,height),
                                method=Image.Resampling.LANCZOS)
        # Out-of-frame samples extend the nearest edge. This keeps the same
        # registration without a dark flash while a leaf turns into view.
        left,top = round(x*width/cx), round(y*height/cy)
        fw,fh = round(w*width/cx), round(h*height/cy)
        need(0 < fw <= 8192 and 0 < fh <= 8192, "unsupported frame dimensions")
        src = page.load()
        xs = [max(0,min(width-1,left+i)) for i in range(fw)]
        ys = [max(0,min(height-1,top+j)) for j in range(fh)]
        registered = Image.new("RGB",(fw,fh))
        registered.putdata([src[i,j] for j in ys for i in xs])

        def encode(im):
            result = BytesIO()
            im.save(result,"JPEG",quality=93,subsampling=0)
            return result.getvalue()
        bg = encode(page)
        payload = {bg1:bg,bg2:bg,fan:encode(registered)}
        with ZipFile(output,"x",ZIP_DEFLATED) as out:
            for n in z.namelist():
                out.writestr(n,payload[n] if n in payload else z.read(n))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    for cmd in ("check","replace"):
        c = sub.add_parser(cmd)
        c.add_argument("pptx",type=Path)
        if cmd == "replace":
            c.add_argument("artwork",type=Path)
            c.add_argument("output",type=Path)
        c.add_argument("--from-slide",type=int,default=1,help="1-based closed slide number")
    args = p.parse_args()
    try:
        output = args.pptx
        if args.cmd == "replace":
            replace(args.pptx,args.artwork,args.output,args.from_slide)
            output = args.output
        with ZipFile(output) as z:
            _,box,_,count = check(z,args.from_slide)
        print(f"PASS: {count} native leaves share one pivot and registered fill; object Morph on opened slide.")
        print("Verify picture seams and playback in the target slideshow app.")
    except (OSError, ValueError, KeyError, AttributeError, BadZipFile, ET.ParseError, ImportError) as exc:
        print(f"FAIL: {exc}",file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
