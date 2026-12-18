"""Validate geometry and object continuity of the four-stop editable template."""
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "a16": "http://schemas.microsoft.com/office/drawing/2014/main",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "morph": "http://schemas.microsoft.com/office/powerpoint/2015/09/main",
}
UNIT = 9525

def require(test, message):
    if not test:
        raise ValueError(message)

def check(filepath):
    with ZipFile(filepath) as archive:
        require(archive.testzip() is None, "Damaged package")
        show = ET.fromstring(archive.read("ppt/presentation.xml"))
        require(len(show.findall("p:sldIdLst/p:sldId", NS)) == 4, "Expected four states")
        prev_y = None
        prev_names = None
        for i in range(4):
            slide = ET.fromstring(archive.read(f"ppt/slides/slide{i+1}.xml"))
            morph = slide.findall("mc:AlternateContent/mc:Choice/p:transition/morph:morph", NS)
            require(len(morph) == (1 if i else 0), f"State {i+1}: wrong transition count")
            if i:
                require(morph[0].get("option") == "byObject", "Expected object Morph")
                tr = slide.find("mc:AlternateContent/mc:Choice/p:transition", NS)
                require(tr.get("advClick") == "1" and tr.get("advTm") is None, "Expected click advance")
            tree = slide.find("p:cSld/p:spTree", NS)
            wheel = tree.find("p:grpSp", NS)
            x = wheel.find("p:grpSpPr/a:xfrm", NS)
            require(int(x.get("rot", "0")) % 21600000 == (-i * 5400000) % 21600000, f"State {i+1}: wheel angle")
            require(len(wheel.findall("p:sp", NS)) == 8, "Expected four editable sectors and four labels")
            names = {}
            for node in tree.findall(".//p:cNvPr", NS):
                identifier = node.find("a:extLst/a:ext/a16:creationId", NS)
                if identifier is not None:
                    name = node.get("name")
                    require(name not in names, "Repeated object name")
                    names[name] = identifier.get("id")
            require(prev_names is None or names == prev_names, "Object identities changed between states")
            prev_names = names
            positions = {}
            for shape in tree.findall("p:sp", NS):
                name = shape.find("p:nvSpPr/p:cNvPr", NS).get("name")
                if name.startswith("!! 目录条 "):
                    off = shape.find("p:spPr/a:xfrm/a:off", NS)
                    positions[int(name.rsplit(" ", 1)[1])] = int(off.get("y"))
            require(len(positions) == 4 and positions[i] == 326*UNIT, f"State {i+1}: active chapter is not centered")
            if prev_y:
                require(all(prev_y[k]-positions[k] == 204*UNIT for k in positions), "Chapter strip must roll up together")
            prev_y = positions
    print("Validated four editable states and three click-driven Morph transitions.")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: check_template.py template.pptx")
    check(sys.argv[1])
