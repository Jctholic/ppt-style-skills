"""Check the stock conveyor's group targets, picture counts, and motion paths."""
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main"}

def require(test, detail):
    if not test:
        raise ValueError(detail)

def check(file):
    with ZipFile(file) as z:
        require(z.testzip() is None, "Damaged ZIP package")
        slide = ET.fromstring(z.read("ppt/slides/slide1.xml"))
    groups = slide.findall("./p:cSld/p:spTree/p:grpSp", NS)
    require(len(groups) == 3, "Expected three independent groups")
    ids = [g.find("./p:nvGrpSpPr/p:cNvPr", NS).get("id") for g in groups]
    require(len(set(ids)) == 3, "Duplicate group ID")
    require(all(len(g.findall("./p:pic", NS)) == 10 for g in groups),
            "Expected ten independently replaceable plates per lane")
    effects = slide.findall("./p:timing//p:animMotion", NS)
    require(len(effects) == 3, "Expected just three native motion effects")
    endpoints = []
    for effect, target in zip(effects, ids):
        b = effect.find("p:cBhvr", NS)
        node = b.find("p:cTn", NS)
        require(b.find("p:tgtEl/p:spTgt", NS).get("spid") == target, "Bad group target")
        require(all(node.get(k) == v for k, v in
            [("dur", "10000"), ("autoRev", "1"), ("accel", "0"), ("decel", "0")]),
            "Expected ten seconds in each direction without easing")
        tokens = effect.get("path").split()
        require(tokens[:4] == ["M", "0", "0", "L"] and tokens[-1] == "E",
                "Expected a straight motion path")
        endpoints.append(tuple(map(float, tokens[4:6])))
    require(endpoints[0] == endpoints[2] == tuple(-p for p in endpoints[1])
            and all(p > 0 for p in endpoints[0]), "Expected alternating diagonal directions")
    start = slide.find('./p:timing//p:cTn[@nodeType="mainSeq"]/p:childTnLst/p:par/p:cTn/p:stCondLst/p:cond', NS)
    require(start is not None and start.get("delay") == "0", "Expected automatic start")
    print("Validated three lanes, 30 independent plates, automatic start, and auto-reverse.")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: check_template.py template.pptx")
    check(sys.argv[1])
