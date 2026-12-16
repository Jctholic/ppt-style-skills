#!/usr/bin/env python3
"""Check the chapter template, or replace its shared full-slide/digit photo."""
import argparse
from io import BytesIO
from pathlib import Path
import posixpath
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

N = dict(p="http://schemas.openxmlformats.org/presentationml/2006/main",
         a="http://schemas.openxmlformats.org/drawingml/2006/main",
         r="http://schemas.openxmlformats.org/officeDocument/2006/relationships")


def need(test, message):
    if not test:
        raise ValueError(message)


def rels(z, part):
    folder, basename = posixpath.split(part)
    xml = ET.fromstring(z.read(f"{folder}/_rels/{basename}.rels"))
    return {x.get("Id"): posixpath.normpath(posixpath.join(folder, x.get("Target", ""))).lstrip("/")
            for x in xml if x.get("TargetMode") != "External"}


def slides(z):
    part = "ppt/presentation.xml"
    root = ET.fromstring(z.read(part))
    rel = rels(z, part)
    pages = [rel[x.get(f"{{{N['r']}}}id")] for x in root.findall("p:sldIdLst/p:sldId", N)]
    size = root.find("p:sldSz", N)
    need(pages and size is not None, "No slides or size")
    return pages, (size.get("cx"), size.get("cy"))


def validate(z):
    need(z.testzip() is None, "CRC error")
    pages, size = slides(z)
    need(int(size[0]) * 9 == int(size[1]) * 16, "Expected 16:9")
    result = []
    for part in pages:
        tree = ET.fromstring(z.read(part))
        layers = list(tree.find("p:cSld/p:spTree", N))
        pic, digit, veil, title = None, None, None, {}
        for i, layer in enumerate(layers):
            node = layer.find("./*/p:cNvPr", N)
            if node is None:
                continue
            name = node.get("name", "")
            if name == "全幅章节背景":
                need(pic is None, f"{part}: duplicate photo")
                pic = i, layer
            if name == "由左渐隐的黑色蒙版":
                need(veil is None, f"{part}: duplicate gradient")
                veil = i, layer
            if re.fullmatch(r"镂空数字 [0-9]+", name):
                need(digit is None, f"{part}: duplicate number")
                digit = i, layer, name.split()[-1]
            if name in ("章节标题", "英文副题"):
                need(name not in title and any((t.text or "").strip() for t in layer.findall(".//a:t", N)),
                     f"{part}: missing text or duplicate {name}")
                title[name] = node.get("id")
        need(pic and veil and digit and len(title) == 2 and pic[0] < veil[0] < digit[0], f"{part}: incorrect layers")
        for layer in (pic[1], veil[1], digit[1]):
            xf = layer.find("p:spPr/a:xfrm", N)
            off, ext = xf.find("a:off", N), xf.find("a:ext", N)
            need((off.get("x"), off.get("y"), ext.get("cx"), ext.get("cy")) == ("0", "0", *size)
                 and xf.get("rot", "0") == "0", f"{part}: misregistered layer")
        need(veil[1].find("p:spPr/a:gradFill", N) is not None, f"{part}: missing gradient")
        for layer in (pic[1], digit[1]):
            crop = layer.find(".//a:srcRect", N)
            need(crop is None or all(int(v) == 0 for v in crop.attrib.values()), f"{part}: unexpected crop")
        key = f"{{{N['r']}}}embed"
        root_blip = pic[1].find("p:blipFill/a:blip", N)
        digit_blip = digit[1].find("p:spPr/a:blipFill/a:blip", N)
        need(root_blip is not None and digit_blip is not None and root_blip.get(key)
             and root_blip.get(key) == digit_blip.get(key), f"{part}: photos must share a relationship")
        source = rels(z, part)[root_blip.get(key)]
        need(source.startswith("ppt/media/") and source in z.namelist(), f"{part}: missing image")
        closes = digit[1].findall("p:spPr/a:custGeom/a:pathLst/a:path/a:close", N)
        need(len(closes) >= (3 if digit[2] == "8" else 2 if digit[2] in "0469" else 1), f"{part}: open path or lost counter")
        events = [e for e in tree.findall("p:timing//p:cTn", N) if e.get("presetClass") == "entr"]
        need(len(events) == 3, f"{part}: expected three entrances")
        targets = set()
        digit_id = digit[1].find("p:nvSpPr/p:cNvPr", N).get("id")
        begins = tree.findall("p:timing/p:tnLst/p:par/p:cTn/p:childTnLst/p:seq/p:cTn/p:childTnLst/p:par/p:cTn", N)
        need(len(begins) == 1 and begins[0].find("p:stCondLst/p:cond", N).get("delay") == "0",
             f"{part}: expected automatic playback")
        wrappers = begins[0].findall("p:childTnLst/p:par/p:cTn", N)
        need(len(wrappers) == 3, f"{part}: unexpected animation sequence")
        for index, (event, wrapper) in enumerate(zip(events, wrappers)):
            delay = wrapper.find("p:stCondLst/p:cond", N).get("delay")
            need(delay == ("0" if index == 0 else "380"), f"{part}: unexpected delay")
            need((event.get("presetID"), event.get("presetSubtype")) == ("2", "8"), f"{part}: not a left fly-in")
            moves = event.findall("p:childTnLst/p:anim/p:cBhvr", N)
            spids = {m.find("p:tgtEl/p:spTgt", N).get("spid") for m in moves}
            axes = {m.findtext("p:attrNameLst/p:attrName", namespaces=N) for m in moves}
            need(len(moves) == 2 and axes == {"ppt_x", "ppt_y"} and len(spids) == 1 and
                 all(m.find("p:cTn", N).get("dur") == ("480" if index == 0 else "440") for m in moves), f"{part}: invalid fly-in")
            need((spids == {digit_id}) if index == 0 else spids.issubset(title.values()),
                 f"{part}: number must enter before both titles")
            targets.update(spids)
        need(targets == {digit_id, *title.values()} and tree.find("p:transition", N) is None, f"{part}: unexpected animation target or transition")
        result.append(source)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="action", required=True)
    for cmd in ("check", "replace"):
        p = subs.add_parser(cmd)
        p.add_argument("pptx", type=Path)
        if cmd == "replace":
            p.add_argument("out", type=Path)
            p.add_argument("--slide", required=True, type=int)
            p.add_argument("--photo", required=True, type=Path)
    args = parser.parse_args()
    try:
        with ZipFile(args.pptx) as source:
            pages = validate(source)
            if args.action == "replace":
                from PIL import Image, ImageOps
                need(1 <= args.slide <= len(pages), "Slide number is out of range")
                path = pages[args.slide - 1]
                need(path.lower().endswith((".jpg", ".jpeg")) and pages.count(path) == 1,
                     "Selected photo must be a JPEG unique to one slide")
                need(args.pptx.resolve() != args.out.resolve(), "Choose an output different from the template")
                with Image.open(args.photo) as im:
                    im = ImageOps.fit(ImageOps.exif_transpose(im).convert("RGB"), (1600, 900), Image.Resampling.LANCZOS)
                    blob = BytesIO()
                    im.save(blob, format="JPEG", quality=88, optimize=True)
                with ZipFile(args.out, "x", ZIP_DEFLATED) as out:
                    for f in source.namelist():
                        out.writestr(f, blob.getvalue() if f == path else source.read(f))
                with ZipFile(args.out) as output:
                    validate(output)
        print(f"OK: {len(pages)} slide(s); registered editable digits, native left fly-ins at 0ms/380ms.")
    except (ValueError, OSError, KeyError, AttributeError, ET.ParseError) as e:
        parser.exit(1, f"{e}\n")


if __name__ == "__main__":
    main()
