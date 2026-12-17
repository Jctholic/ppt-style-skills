#!/usr/bin/env python3
"""Check the PowerPoint OOXML contract for a pair of drawer slides."""
import argparse
from collections import Counter
from pathlib import PurePosixPath
from posixpath import normpath
import sys
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

P = "http://schemas.openxmlformats.org/presentationml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
M = "http://schemas.microsoft.com/office/powerpoint/2015/09/main"
D = "http://schemas.microsoft.com/office/powerpoint/2010/main"
C = "http://schemas.openxmlformats.org/markup-compatibility/2006"
SLIDE_REL = R + "/slide"


def q(ns, local):
    return f"{{{ns}}}{local}"


def check(path, first):
    with ZipFile(path) as z:
        def xml(name):
            return ET.fromstring(z.read(name))

        presentation = xml("ppt/presentation.xml")
        relations = {
            r.get("Id"): r.get("Target") for r in xml("ppt/_rels/presentation.xml.rels")
            if r.get("Type") == SLIDE_REL and r.get("TargetMode", "Internal") == "Internal"
        }
        ids = presentation.findall(f"./{q(P, 'sldIdLst')}/{q(P, 'sldId')}")
        if not 1 <= first < len(ids):
            raise ValueError("need two adjacent slides at the requested position")

        def slide(entry):
            target = relations[entry.get(q(R, "id"))]
            part = target.lstrip("/") if target.startswith("/") else normpath(
                str(PurePosixPath("ppt") / target)
            )
            return xml(part)

        closed, opened = [slide(entry) for entry in ids[first-1:first+1]]

    def shapes(root):
        names = []
        for shape in root.iter():
            if shape.tag not in {q(P, k) for k in ("sp", "pic", "grpSp", "graphicFrame", "cxnSp")}:
                continue
            for nv in shape:
                tag = nv.find(q(P, "cNvPr"))
                if tag is not None and tag.get("name", "").startswith("!!"):
                    names.append((tag.get("name"), shape.tag))
                    break
        counts = Counter(name for name, _ in names)
        duplicates = [name for name, n in counts.items() if n > 1]
        if duplicates:
            raise ValueError("duplicate matching names: " + ", ".join(sorted(duplicates)))
        return dict(names)

    a, b = shapes(closed), shapes(opened)
    if len(a) < 3:
        raise ValueError("expected at least three !! matches (two masks and a reveal subject)")
    if a != b:
        missing = sorted(a.keys() ^ b.keys())
        types = sorted(n for n in a.keys() & b.keys() if a[n] != b[n])
        raise ValueError(f"unpaired names: {missing}; different object types: {types}")
    if closed.find(f".//{q(M, 'morph')}") is not None:
        raise ValueError("remove Morph from the closed slide for this recipe")
    candidates = opened.findall(f"./{q(P, 'transition')}")
    choices = f"./{q(C, 'AlternateContent')}/{q(C, 'Choice')}/{q(P, 'transition')}"
    candidates += opened.findall(choices)
    morphs = [(t, t.find(q(M, "morph"))) for t in candidates]
    morphs = [(t, m) for t, m in morphs if m is not None]
    if len(morphs) != 1 or morphs[0][1].get("option") != "byObject":
        raise ValueError("opened slide needs exactly one p159 Morph with option=byObject")
    t, _ = morphs[0]
    if t.get("advClick", "1") not in ("1", "true") or t.get("advTm") is not None:
        raise ValueError("run Morph on click, not by an automatic slide advance")
    duration = t.get(q(D, "dur"))
    if duration is not None and int(duration) <= 0:
        raise ValueError("Morph duration must be positive")
    print(f"PASS: slides {first} → {first + 1}, {len(a)} matched objects, "
          f"Morph/byObject, duration={duration or 'preset'} ms when explicit.")
    print("Static check only; verify the actual transition in the target slideshow app.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pptx")
    parser.add_argument("--from-slide", type=int, default=1, help="1-based closed slide number")
    args = parser.parse_args()
    try:
        check(args.pptx, args.from_slide)
    except (BadZipFile, ET.ParseError, KeyError, ValueError, OSError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
