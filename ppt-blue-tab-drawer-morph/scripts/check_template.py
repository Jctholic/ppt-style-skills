"""Check the distributed six-state accordion template."""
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
PX = 9525

def require(value, error):
    if not value:
        raise ValueError(error)

def check(filename):
    with ZipFile(filename) as archive:
        require(archive.testzip() is None, "Bad ZIP package")
        show = ET.fromstring(archive.read("ppt/presentation.xml"))
        require(len(show.findall("p:sldIdLst/p:sldId", NS)) == 6, "Expected six slides")
        previous = ids = None
        for frame in range(6):
            page = ET.fromstring(archive.read(f"ppt/slides/slide{frame+1}.xml"))
            tree = page.find("p:cSld/p:spTree", NS)
            groups = tree.findall("p:grpSp", NS)
            require(len(groups) == 5, f"Slide {frame+1}: expected five ordered drawers")
            pos, new_ids = [], []
            for j,g in enumerate(groups):
                pr = g.find("p:nvGrpSpPr/p:cNvPr", NS)
                require(pr.get("name") == f"!! 抽页 0{j+1}", "Drawer matching or stacking changed")
                new_ids.append(pr.find("a:extLst/a:ext/a16:creationId", NS).get("id"))
                xf = g.find("p:grpSpPr/a:xfrm", NS)
                off = xf.find("a:off", NS)
                ext = xf.find("a:ext", NS)
                require(int(off.get("y")) == 0 and int(ext.get("cy")) == 720*PX, "Drawer must fill the slide height")
                right = int(off.get("x")) + int(ext.get("cx"))
                require(right == ((1280 if j < frame else 652)-j*124)*PX, "Drawer right edge is off its stop")
                pos.append(int(off.get("x")))
                require(len(g.findall("p:sp/p:txBody", NS)) >= 10, "Drawer captions must remain editable")
            require(len(set(new_ids)) == 5 and (ids is None or ids == new_ids), "Morph objects are not stable")
            tr = page.find("mc:AlternateContent/mc:Choice/p:transition", NS)
            if previous:
                require([x-y for x,y in zip(pos,previous)] == [628*PX if j == frame-1 else 0 for j in range(5)], "Only the active drawer may move")
                require(tr is not None and tr.get("advClick") == "1" and tr.get("advTm") is None, "Expected click advance")
                m = tr.find("morph:morph", NS)
                require(m is not None and m.get("option") == "byObject", "Expected object Morph")
            else:
                require(tr is None, "Cover should not have an entrance transition")
            previous, ids = pos, new_ids
    print("Verified six slides, five editable drawers, and exactly one slide-in on each click.")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: check_template.py template.pptx")
    check(sys.argv[1])
