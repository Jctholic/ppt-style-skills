#!/usr/bin/env python3
"""Build a two-slide native fan without reading any example deck. Python 3.9+."""
import argparse
import io
import json
import math
from pathlib import Path
import re
import uuid
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile, ZipInfo

P = "http://schemas.openxmlformats.org/presentationml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
MC = "http://schemas.openxmlformats.org/markup-compatibility/2006"
M = "http://schemas.microsoft.com/office/powerpoint/2015/09/main"
T = "http://schemas.microsoft.com/office/powerpoint/2010/main"
NS = {"p": P, "a": A, "r": R, "mc": MC, "m": M, "p14": T}
NS_ATTRS = " ".join(f'xmlns:{k}="{v}"' for k, v in NS.items())
HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
DEFAULT = dict(leaves=11, spread_deg=154, duration_ms=1400, direction="clockwise",
               palette=["E34460", "FF9041", "FFE495"], background="201733",
               foreground="FFF5E7", kicker="DESIGN LAB", title=["Color in", "motion"],
               subtitle="A workshop on light and contrast", image=None, credit="")
ROOT = ('<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/>'
        '</p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>'
        '<a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>')


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def valid_string(v):
    return isinstance(v, str) and v.strip() and all(ord(c) >= 32 for c in v)


def config(settings):
    require(isinstance(settings, dict), "expected a JSON object")
    extra = settings.keys() - DEFAULT.keys()
    require(not extra, "unknown keys: " + ", ".join(sorted(extra)))
    c = {**DEFAULT, **settings}
    for key, lo, hi in (("leaves", 3, 32), ("duration_ms", 300, 8000)):
        v = c[key]
        require(type(v) is int and lo <= v <= hi, f"{key} must be an integer in {lo}..{hi}")
    v = c["spread_deg"]
    require(type(v) in (float, int) and 45 <= v <= 180, "spread_deg must be 45..180")
    require(c["direction"] in ("clockwise", "counterclockwise"), "invalid direction")
    colors = c["palette"]
    require(isinstance(colors, list) and 1 <= len(colors) <= 32, "use 1..32 palette stops")
    for v in colors + [c["background"], c["foreground"]]:
        require(isinstance(v, str) and re.fullmatch("[0-9A-Fa-f]{6}", v), "use six hexadecimal digits per color")
    require(c["background"].upper() != c["foreground"].upper(), "foreground and background are identical")
    title = c["title"]
    require(isinstance(title, list) and 1 <= len(title) <= 2 and all(valid_string(s) for s in title),
            "title must contain one or two non-empty lines")
    require(all(valid_string(c[k]) for k in ("kicker", "subtitle")), "supply a kicker and subtitle")
    require(c["image"] is None or valid_string(c["image"]), "image must be null or a local path")
    require(isinstance(c["credit"], str) and (not c["credit"] or valid_string(c["credit"])), "invalid credit")
    require(c["image"] is None or valid_string(c["credit"]), "supply a credit for your image")
    require(c["image"] is not None or not c["credit"], "remove the unused image credit")
    return c


def artwork(c, base):
    if not c["image"]:
        return None
    from PIL import Image, ImageOps
    path = base / c["image"]
    with Image.open(path, formats=("JPEG", "PNG")) as im:
        require(im.width * im.height <= 40000000, "artwork exceeds 40 megapixels")
        im = ImageOps.exif_transpose(im).convert("RGBA")
        # Map one crop to the full open sector. The lower, unused half of
        # the registration square stays transparent. Discard source metadata.
        width = round(1536 * math.sin(math.radians(c["spread_deg"] / 2)))
        panel = ImageOps.fit(im, (width, 768), method=Image.Resampling.LANCZOS)
        frame = Image.new("RGBA", (1536, 1536))
        frame.paste(panel, ((1536-width)//2, 0))
        data = io.BytesIO()
        frame.save(data, format="PNG")
        return data.getvalue()


def sample(colors, t):
    x = t * (len(colors)-1)
    left = int(x)
    right = min(left+1, len(colors)-1)
    def channel(j):
        a, b = [int(colors[i][j:j+2], 16) for i in (left, right)]
        return round(a + (b-a) * (x-left))
    return "".join(f"{channel(j):02X}" for j in (0, 2, 4))


def solid(color):
    return f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'


def shape(num, name, x, y, w, h, geom, fill, text="", angle=0):
    # Stable names and IDs across slides let Morph rotate each leaf about
    # the center of the same square, including the transparent portion.
    ident = str(uuid.uuid5(uuid.NAMESPACE_URL, "ppt-muse/fan/" + name)).upper()
    return (f'<p:sp><p:nvSpPr><p:cNvPr id="{num}" name="!! {name}"><a:extLst>'
            '<a:ext uri="{FF2B5EF4-FFF2-40B4-BE49-F238E27FC236}">'
            f'<a16:creationId xmlns:a16="http://schemas.microsoft.com/office/drawing/2014/main" id="{{{ident}}}"/>'
            '</a:ext></a:extLst></p:cNvPr><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm rot="{angle}"><a:off x="{round(x*9525)}" y="{round(y*9525)}"/>'
            f'<a:ext cx="{round(w*9525)}" cy="{round(h*9525)}"/></a:xfrm>{geom}{fill}'
            f'<a:ln><a:noFill/></a:ln></p:spPr>{text}</p:sp>')


def preset(kind):
    return f'<a:prstGeom prst="{kind}"><a:avLst/></a:prstGeom>'


def label(num, name, line, y, size, height, color, bold=False):
    # Conservative fit for Latin and full-width glyphs. Verify typography
    # in the actual player when substituting a font.
    units = sum(1 if ord(ch) > 255 else (0.73 if ch.isupper() else 0.53) for ch in line)
    pt = min(size, 348 / max(1, units))
    require(pt >= 13, f"shorten the {name} line")
    text = ('<p:txBody><a:bodyPr wrap="none" anchor="ctr" lIns="0" tIns="0" rIns="0" bIns="0">'
            '<a:noAutofit/></a:bodyPr><a:lstStyle/><a:p><a:pPr algn="l"/>'
            f'<a:r><a:rPr sz="{round(pt*100)}" b="{int(bold)}">{solid(color)}'
            '<a:latin typeface="Arial"/><a:ea typeface="Microsoft YaHei"/>'
            f'</a:rPr><a:t>{escape(line)}</a:t></a:r></a:p></p:txBody>')
    return shape(num, name, 76, y, 468, height, preset("rect"), "<a:noFill/>", text)


def sector(lo, hi):
    # A rib joins the outer arc to the pivot. All coordinates use the
    # same registration square so picture fragments align at rest.
    def point(r, theta):
        a = math.radians(theta)
        return (round(50000*(1+r*math.cos(a))), round(50000*(1+r*math.sin(a))))
    mid = (lo+hi)/2
    neck = min((hi-lo)/5, 1.65)
    steps = max(4, math.ceil((hi-lo)/1.5))
    arc = [lo+(hi-lo)*i/steps for i in range(steps+1)]
    points = [point(0, mid), point(.36, mid-neck), point(.36, lo),
              *(point(1, a) for a in arc), point(.36, hi), point(.36, mid+neck)]
    cmds = []
    for i, (x, y) in enumerate(points):
        tag = "moveTo" if i == 0 else "lnTo"
        cmds.append(f'<a:{tag}><a:pt x="{x}" y="{y}"/></a:{tag}>')
    return ('<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/>'
            '<a:rect l="0" t="0" r="r" b="b"/><a:pathLst><a:path w="100000" h="100000">'
            + "".join(cmds) + '<a:close/></a:path></a:pathLst></a:custGeom>')


def slide(c, opened):
    n, spread = c["leaves"], c["spread_deg"]
    bg, fg, palette = c["background"], c["foreground"], c["palette"]
    step = spread/n
    gap = min(.55, step*.06)
    r = min(535, 334/math.sin(math.radians(spread/2)))
    x, y = 880, 360 + r/2
    anchor = 0 if c["direction"] == "clockwise" else n-1
    items = [label(2, "Kicker", c["kicker"], 151, 15, 44, palette[-1], True)]
    for i, line in enumerate(c["title"]):
        items.append(label(3+i, f"Title {i+1}", line, 226+99*i+(49 if len(c["title"]) == 1 else 0),
                           68, 109, fg, True))
    items.append(label(5, "Subtitle", c["subtitle"], 479, 19, 58, fg))
    for i in sorted(range(n), key=lambda j: -abs(anchor-j)):
        lo = -90-spread/2+i*step
        rotation = 0 if opened else round((anchor-i)*step*60000)
        fill = solid(sample(palette, i/(n-1)))
        if c["image"]:
            fill = ('<a:blipFill rotWithShape="1"><a:blip r:embed="rId3"/>'
                    '<a:stretch><a:fillRect/></a:stretch></a:blipFill>')
        items.append(shape(10+i, f"Leaf {i+1:02d}", x-r, y-r, 2*r, 2*r,
                           sector(lo+gap/2, lo+step-gap/2), fill, angle=rotation))
    items.append(shape(100, "Pivot", x-15, y-15, 30, 30, preset("ellipse"), solid(fg)))
    items.append(shape(101, "Pin", x-6, y-6, 12, 12, preset("ellipse"), solid(bg)))
    transition = ""
    if opened:
        transition = ('<mc:AlternateContent><mc:Choice Requires="m">'
                      f'<p:transition advClick="1" p14:dur="{c["duration_ms"]}" mc:Ignorable="p14">'
                      '<m:morph option="byObject"/></p:transition></mc:Choice>'
                      '<mc:Fallback><p:transition advClick="1" spd="fast"><p:fade/>'
                      '</p:transition></mc:Fallback></mc:AlternateContent>')
    return (f'<p:sld {NS_ATTRS}><p:cSld><p:bg><p:bgPr>{solid(bg)}<a:effectLst/></p:bgPr></p:bg>'
            f'<p:spTree>{ROOT}{"".join(items)}</p:spTree></p:cSld>{transition}</p:sld>')


def relationships(*entries):
    rows = []
    for i, (kind, path) in enumerate(entries, 1):
        rows.append(f'<Relationship Id="rId{i}" Type="{R}/{kind}" Target="{path}"/>')
    return ('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            + "".join(rows) + '</Relationships>')


def theme():
    scheme = dict(dk1="101010", lt1="FFFFFF", dk2="262336", lt2="FDF6EC",
                  accent1="CA3756", accent2="E68938", accent3="E8C06F",
                  accent4="296F78", accent5="3564A2", accent6="885489",
                  hlink="155DAF", folHlink="733A89")
    colors = "".join(f'<a:{k}><a:srgbClr val="{v}"/></a:{k}>' for k, v in scheme.items())
    fonts = "".join(f'<a:{kind}Font><a:latin typeface="Arial"/><a:ea typeface="Microsoft YaHei"/>'
                    f'<a:cs typeface="Arial"/></a:{kind}Font>' for kind in ("major", "minor"))
    fills = '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>' * 3
    lines = '<a:ln w="12700"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln>' * 3
    effects = "<a:effectStyle><a:effectLst/></a:effectStyle>" * 3
    return (f'<a:theme xmlns:a="{A}" name="Muse"><a:themeElements><a:clrScheme name="Muse">{colors}'
            f'</a:clrScheme><a:fontScheme name="Muse">{fonts}</a:fontScheme><a:fmtScheme name="Muse">'
            f'<a:fillStyleLst>{fills}</a:fillStyleLst><a:lnStyleLst>{lines}</a:lnStyleLst>'
            f'<a:effectStyleLst>{effects}</a:effectStyleLst><a:bgFillStyleLst>{fills}</a:bgFillStyleLst>'
            '</a:fmtScheme></a:themeElements></a:theme>')


def notes(c):
    credit = c["credit"] if c["image"] else "Native color fills. No artwork is embedded."
    lines = ["Click once from slide 1. The second slide holds the open fan.",
             "Artwork: " + credit,
             "Technique reference: Tun Pang Pang, P0146, https://xhslink.com/o/4ww7O1HLZDg",
             "PPT Muse generated the fan geometry from the selected parameters."]
    body = "".join(f'<a:p><a:r><a:t>{escape(s)}</a:t></a:r></a:p>' for s in lines)
    return (f'<p:notes {NS_ATTRS}><p:cSld><p:spTree>{ROOT}<p:sp><p:nvSpPr>'
            '<p:cNvPr id="2" name="Speaker notes"/><p:cNvSpPr/><p:nvPr><p:ph type="body" idx="1"/>'
            f'</p:nvPr></p:nvSpPr><p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/>{body}'
            '</p:txBody></p:sp></p:spTree></p:cSld></p:notes>')


def parts(c, image):
    data = {}
    types = []
    def add(path, body, kind=None):
        data[path] = (HEAD + body).encode("utf-8")
        if kind:
            mime = "application/vnd.openxmlformats-officedocument."
            mime += "theme+xml" if kind == "theme" else "presentationml." + kind + "+xml"
            types.append(f'<Override PartName="/{path}" ContentType="{mime}"/>')
    add("_rels/.rels", relationships(("officeDocument", "ppt/presentation.xml")))
    add("ppt/presentation.xml",
        f'<p:presentation {NS_ATTRS}><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/>'
        '</p:sldMasterIdLst><p:notesMasterIdLst><p:notesMasterId r:id="rId4"/></p:notesMasterIdLst>'
        '<p:sldIdLst><p:sldId id="256" r:id="rId2"/><p:sldId id="257" r:id="rId3"/></p:sldIdLst>'
        '<p:sldSz cx="12192000" cy="6858000"/><p:notesSz cx="6858000" cy="9144000"/>'
        '</p:presentation>', "presentation.main")
    add("ppt/_rels/presentation.xml.rels", relationships(
        ("slideMaster", "slideMasters/slideMaster1.xml"), ("slide", "slides/slide1.xml"),
        ("slide", "slides/slide2.xml"), ("notesMaster", "notesMasters/notesMaster1.xml")))
    add("ppt/theme/theme1.xml", theme(), "theme")
    clr = ('<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" '
           'accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>')
    blank = f'<p:cSld><p:spTree>{ROOT}</p:spTree></p:cSld>'
    add("ppt/slideMasters/slideMaster1.xml", f'<p:sldMaster {NS_ATTRS}>{blank}{clr}'
        '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
        '</p:sldMaster>', "slideMaster")
    add("ppt/slideMasters/_rels/slideMaster1.xml.rels", relationships(
        ("slideLayout", "../slideLayouts/slideLayout1.xml"), ("theme", "../theme/theme1.xml")))
    add("ppt/slideLayouts/slideLayout1.xml",
        f'<p:sldLayout {NS_ATTRS} type="blank" preserve="1">{blank}</p:sldLayout>', "slideLayout")
    add("ppt/slideLayouts/_rels/slideLayout1.xml.rels", relationships(("slideMaster", "../slideMasters/slideMaster1.xml")))
    body = ('<p:sp><p:nvSpPr><p:cNvPr id="2" name="Notes"/><p:cNvSpPr/>'
            '<p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr>'
            '<p:spPr><a:xfrm><a:off x="600000" y="4000000"/><a:ext cx="5600000" cy="3700000"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:sp>')
    add("ppt/notesMasters/notesMaster1.xml", f'<p:notesMaster {NS_ATTRS}><p:cSld>'
        f'<p:spTree>{ROOT}{body}</p:spTree></p:cSld>{clr}</p:notesMaster>', "notesMaster")
    add("ppt/notesMasters/_rels/notesMaster1.xml.rels", relationships(("theme", "../theme/theme1.xml")))
    extra = []
    if image:
        data["ppt/media/panel.png"] = image
        extra = [("image", "../media/panel.png")]
    for i in (1, 2):
        add(f"ppt/slides/slide{i}.xml", slide(c, i == 2), "slide")
        add(f"ppt/slides/_rels/slide{i}.xml.rels", relationships(
            ("slideLayout", "../slideLayouts/slideLayout1.xml"),
            ("notesSlide", f"../notesSlides/notesSlide{i}.xml"), *extra))
        add(f"ppt/notesSlides/notesSlide{i}.xml", notes(c), "notesSlide")
        add(f"ppt/notesSlides/_rels/notesSlide{i}.xml.rels", relationships(
            ("notesMaster", "../notesMasters/notesMaster1.xml"), ("slide", f"../slides/slide{i}.xml")))
    add("[Content_Types].xml",
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>'
        + "".join(types) + '</Types>')
    return data


def verify(source, c):
    """Check original generator output, before editing in a presentation app."""
    n = c["leaves"]
    shapes = {}
    boxes = set()
    with ZipFile(source) as z:
        expected = parts(c, b"image" if c["image"] else None)
        require(len(z.namelist()) == len(set(z.namelist())) and set(z.namelist()) == set(expected),
                "package members differ from this preset")
        for path, data in expected.items():
            if path.endswith(".png"):
                require(z.read(path).startswith(b"\x89PNG\r\n\x1a\n"), "invalid panel")
                continue
            root = ET.fromstring(z.read(path))
            if path.endswith(".rels"):
                require(z.read(path) == data, "unexpected relationship in " + path)
            if not path.startswith("ppt/slides/slide"):
                continue
            opened = path.endswith("slide2.xml")
            ids = [e.get("id") for e in root.findall(".//p:cNvPr", NS)]
            require(len(set(ids)) == len(ids), "duplicate shape ID")
            for s in root.findall(".//p:sp", NS):
                prop = s.find("p:nvSpPr/p:cNvPr", NS)
                name = prop.get("name", "")
                if not name.startswith("!! Leaf "):
                    continue
                i = int(name.split()[-1])-1
                require(0 <= i < n and (opened, i) not in shapes, "duplicate or invalid leaf")
                tr = s.find("p:spPr/a:xfrm", NS)
                box = tuple(int(tr.find("a:"+tag, NS).get(k)) for tag, k in
                            (("off", "x"), ("off", "y"), ("ext", "cx"), ("ext", "cy")))
                boxes.add(box)
                geom = s.find("p:spPr/a:custGeom/a:pathLst/a:path", NS)
                require(geom is not None, "missing editable path")
                angle = int(tr.get("rot", "0"))
                fixed = 0 if c["direction"] == "clockwise" else n-1
                target = 0 if opened else (fixed-i)*c["spread_deg"]/n*60000
                require(abs(angle-target) <= .51, "unexpected rotation")
                fill = s.find("p:spPr/a:blipFill", NS)
                if c["image"]:
                    require(fill is not None and fill.get("rotWithShape") == "1"
                            and fill.find("a:blip", NS).get("{"+R+"}embed") == "rId3", "misaligned artwork")
                else:
                    col = s.find("p:spPr/a:solidFill/a:srgbClr", NS)
                    require(col is not None and col.get("val") == sample(c["palette"], i/(n-1)),
                            "palette mismatch")
                shapes[opened, i] = (name, prop.get("id"), ET.tostring(geom))
            morph = root.findall(".//p:transition/m:morph", NS)
            require(len(morph) == int(opened), "invalid Morph count")
            if opened:
                trans = root.find("./mc:AlternateContent/mc:Choice/p:transition", NS)
                require(trans.get("{"+T+"}dur") == str(c["duration_ms"]) and morph[0].get("option") == "byObject",
                        "incorrect timing or Morph mode")
                require(root.find(".//mc:Fallback/p:transition/p:fade", NS) is not None, "missing fade fallback")
        require(len(shapes) == n*2 and all(shapes[False,i] == shapes[True,i] for i in range(n)),
                "leaf correspondence changed")
        require(len(boxes) == 1, "leaf pivots differ")
        x, y, w, h = boxes.pop()
        require(w == h > 0, "pivot frame must be square")
        for path in expected:
            if not path.endswith(".png"):
                require(z.read(path) == expected[path], f"{path} differs from the configuration")


def build(c, base, out):
    image = artwork(c, base)
    parts_out = parts(c, image)
    buffer = io.BytesIO()
    with ZipFile(buffer, "w") as z:
        for path, data in parts_out.items():
            z.writestr(ZipInfo(path), data, compress_type=ZIP_DEFLATED)
    verify(buffer, c)
    with out.open("xb") as f:
        f.write(buffer.getvalue())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["build", "check"])
    parser.add_argument("preset", type=Path)
    parser.add_argument("pptx", type=Path)
    args = parser.parse_args()
    try:
        c = config(json.loads(args.preset.read_text(encoding="utf-8-sig")))
        if args.command == "build":
            require(args.pptx.suffix.lower() == ".pptx", "choose a .pptx file")
            build(c, args.preset.parent, args.pptx)
        else:
            verify(args.pptx, c)
        print(f"PASS: {c['leaves']} leaves, {c['spread_deg']} degrees, {c['duration_ms']} ms. "
              "Structure checked. Test playback and appearance separately.")
    except (ValueError, KeyError, TypeError, AttributeError, OSError, ImportError, BadZipFile, ET.ParseError) as exc:
        parser.exit(1, f"ERROR: {exc}\n")


if __name__ == "__main__":
    main()
