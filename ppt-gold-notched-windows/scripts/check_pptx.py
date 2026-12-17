#!/usr/bin/env python3
"""Check the gold-notched-window slide's editable paths and animation targets."""
import argparse
from posixpath import dirname, join, normpath
import sys
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile

P = "http://schemas.openxmlformats.org/presentationml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS = {"p": P, "a": A}
PAPER = "镂空宣纸蒙版"
GOLD = "窗棂金边"
ART = "东方画卷底图"
TEXT = {"书法标题", "朱红篆印", "画卷题注"}


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def check(file, no):
    with ZipFile(file) as z:
        part = "ppt/presentation.xml"
        doc = ET.fromstring(z.read(part))
        rels = ET.fromstring(z.read("ppt/_rels/presentation.xml.rels"))
        targets = {x.attrib["Id"]: x.attrib["Target"] for x in rels
                   if x.get("Type") == R + "/slide" and x.get("TargetMode") != "External"}
        ids = doc.findall("p:sldIdLst/p:sldId", NS)
        need(1 <= no <= len(ids), "slide number out of range")
        path = targets[ids[no-1].attrib[f"{{{R}}}id"]]
        slide = ET.fromstring(z.read(normpath(join(dirname(part), path)).lstrip("/")))

    objs = {}
    for i, obj in enumerate(slide.find("p:cSld/p:spTree", NS)):
        nv = obj.find("./*/p:cNvPr", NS)
        if nv is not None:
            name = nv.attrib["name"]
            need(name not in objs or name not in {PAPER, GOLD, ART, *TEXT}, "duplicate layer: " + name)
            objs[name] = (i, nv.attrib["id"], obj)
    need({PAPER, GOLD, ART, *TEXT} <= objs.keys(), "expected named template layers are missing")
    need(objs[ART][2].tag == f"{{{P}}}pic" and
         objs[ART][0] < objs[PAPER][0] < objs[GOLD][0] < min(objs[k][0] for k in TEXT),
         "picture, paper, gold, and text are in the wrong layer order")

    def loops(obj):
        paths = obj.findall("p:spPr/a:custGeom/a:pathLst/a:path", NS)
        need(len(paths) == 1, "expected one editable compound path")
        path = paths[0]
        contours = []
        for el in path:
            local = el.tag.split("}")[-1]
            if local == "moveTo":
                contours.append([])
            need(contours, "path must start with a moveTo")
            contours[-1].append(ET.tostring(el))
        return contours, len(path.findall("a:close", NS))

    paper, closed = loops(objs[PAPER][2])
    gold, gold_closed = loops(objs[GOLD][2])
    need(len(paper) >= 2 and closed == len(paper), "paper needs a closed outer path and closed window holes")
    need(gold == paper[1:] and gold_closed == len(gold), "gold must follow only the holes, not the outer frame")
    need(all(objs[k][2].find("p:txBody", NS) is not None for k in TEXT), "text should stay editable")

    timing = slide.find("p:timing", NS)
    need(timing is not None, "animation timing is missing")
    scale = timing.findall(".//p:animScale", NS)
    need(len(scale) == 1, "expected one background zoom")
    behavior = scale[0].find("p:cBhvr", NS)
    target = behavior.find("p:tgtEl/p:spTgt", NS)
    need(target.get("spid") == objs[ART][1], "zoom must target the picture only")
    by = scale[0].find("p:by", NS)
    need(by.get("x") == by.get("y") and int(by.get("x")) > 100000, "expected uniform zoom-in")
    fades = timing.findall(".//p:animEffect", NS)
    fade_ids = {f.find("p:cBhvr/p:tgtEl/p:spTgt", NS).get("spid") for f in fades
                if f.get("filter") == "fade" and f.get("transition") == "in"}
    need(fade_ids == {objs[k][1] for k in TEXT}, "expected title, seal and caption fade-ins")
    animated = {e.get("spid") for e in timing.findall(".//p:spTgt", NS)}
    need(animated == fade_ids | {objs[ART][1]}, "paper or gold unexpectedly animates")
    dur = behavior.find("p:cTn", NS).get("dur")
    print(f"PASS: {len(gold)} editable windows, fixed gold, picture zoom {int(by.get('x'))/1000:g}% / {dur} ms.")
    print("Static structure only; verify presentation playback separately.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pptx")
    cli.add_argument("--slide", type=int, default=1)
    a = cli.parse_args()
    try:
        check(a.pptx, a.slide)
    except (ValueError, AttributeError, KeyError, ET.ParseError, BadZipFile, OSError) as e:
        print(f"FAIL: {e}", file=sys.stderr)
        sys.exit(1)
