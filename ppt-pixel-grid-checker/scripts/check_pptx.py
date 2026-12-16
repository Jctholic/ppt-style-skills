"""Read-only structural check for the 7×5 checkerboard PPTX recipe."""
import argparse
import posixpath
from xml.etree import ElementTree as ET
from zipfile import ZipFile, BadZipFile

N = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main",
     "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
     "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
     "pr": "http://schemas.openxmlformats.org/package/2006/relationships"}


def check(path):
    issues = []
    with ZipFile(path) as z:
        presentation = ET.fromstring(z.read("ppt/presentation.xml"))
        links = ET.fromstring(z.read("ppt/_rels/presentation.xml.rels"))
        targets = {r.attrib["Id"]: r.attrib["Target"] for r in links.findall("pr:Relationship", N)}
        ids = presentation.findall("p:sldIdLst/p:sldId", N)
        if len(ids) < 2:
            issues.append("At least two slides are needed to show the transition.")
        for i, item in enumerate(ids, 1):
            target = targets[item.attrib["{" + N["r"] + "}id"]]
            part = posixpath.normpath(posixpath.join("ppt", target)).lstrip("/")
            s = ET.fromstring(z.read(part))
            if not any(len(t.findall("a:tblGrid/a:gridCol", N)) == 7
                       and len(t.findall("a:tr", N)) == 5 for t in s.findall(".//a:tbl", N)):
                issues.append(f"Slide {i}: no native 7×5 table")
            texts = [shape for shape in s.findall(".//p:sp", N)
                     if any((t.text or "").strip() for t in shape.findall("p:txBody//a:t", N))]
            if len(texts) < 2:
                issues.append(f"Slide {i}: title and body should be editable text objects")
            if s.find(".//p:pic", N) is None:
                issues.append(f"Slide {i}: missing replaceable picture object")
            transition = s.find("p:transition", N)
            checker = None if transition is None else transition.find("p:checker", N)
            if i == 1 and transition is not None:
                issues.append("Slide 1: expected no entry transition")
            if i > 1 and (checker is None or checker.get("dir", "horz") != "horz"):
                issues.append(f"Slide {i}: missing horizontal checkerboard")
            if i > 1 and transition is not None and (
                transition.get("advClick", "1") not in ("1", "true") or transition.get("advTm")
            ):
                issues.append(f"Slide {i}: expected click advance and no timer")
    return len(ids), issues


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pptx")
    args = cli.parse_args()
    try:
        count, failures = check(args.pptx)
    except (BadZipFile, OSError, KeyError, ET.ParseError) as exc:
        cli.exit(2, f"Invalid or unreadable PPTX: {exc}\n")
    print(f"Slides checked: {count}")
    if failures:
        print(*failures, sep="\n")
        raise SystemExit(1)
    print("PASS: native table, text and picture objects; click-only checkerboard.")
    print("Appearance and playback are separate checks.")
