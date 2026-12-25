#!/usr/bin/env python3
"""Pilot: prepend a generated fan to a sequence of editable one-point speaking slides."""
import argparse
from io import BytesIO
from pathlib import Path
import re
import sys
import textwrap
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/name/"scripts") for name in ("ppt-muse","ppt-folding-fan-morph")]
import fan
import plan

require = plan.require


def line(index, value, y, size, color, x=78, width=1120, bold=False, align="l"):
    require(plan.string(value),"provide a short label")
    units = sum(1 if ord(ch)>255 else (0.76 if ch.isupper() else 0.53) for ch in value)
    pt = min(size, width*0.71/units)
    require(pt >= 18, "shorten this line: "+value)
    style = (f'<p:txBody><a:bodyPr wrap="none" anchor="ctr" lIns="0" tIns="0" rIns="0" bIns="0">'
             f'<a:noAutofit/></a:bodyPr><a:lstStyle/><a:p><a:pPr algn="{align}"/>'
             f'<a:r><a:rPr b="{int(bold)}" sz="{round(pt*100)}">{fan.solid(color)}'
             '<a:latin typeface="Arial"/><a:ea typeface="Microsoft YaHei"/>'
             f'</a:rPr><a:t>{escape(value)}</a:t></a:r></a:p></p:txBody>')
    return fan.shape(index, "Line "+str(index), x, y, width, size*1.85, fan.preset("rect"), "<a:noFill/>", style)


def message(row, design, labels):
    plan.keys(labels,"words colors","illustration")
    words, colors = labels.get("words"),labels.get("colors")
    require(isinstance(words,list) and isinstance(colors,list) and 1 <= len(words)==len(colors) <= 2,
            "supply one or two directly labeled colors")
    require(all(isinstance(v,str) and re.fullmatch("[a-fA-F0-9]{6}",v) for v in colors), "invalid color")
    bg,fg = design["background"],design["foreground"]
    text = [line(2,row["headline"],65,46,fg,bold=True)]
    for i,word in enumerate(words):
        width = 1124/len(words)
        text.append(line(3+i,word,202,94,colors[i],78+width*i,width-12,True,"ctr"))
    lines = textwrap.wrap(row["takeaway"],width=56,break_long_words=False,break_on_hyphens=False)
    require(1 <= len(lines) <= 3,"shorten takeaway for "+row["key"])
    for i,s in enumerate(lines):
        text.append(line(5+i,s,449+58*i,29,fg))
    return (f'<p:sld {fan.NS_ATTRS}><p:cSld><p:bg><p:bgPr>{fan.solid(bg)}<a:effectLst/></p:bgPr></p:bg>'
            f'<p:spTree>{fan.ROOT}{"".join(text)}</p:spTree></p:cSld></p:sld>')


def compose(brief, folder, recipe):
    p = plan.build(brief)
    for name,data in plan.outputs(p).items():
        require((folder/name).read_bytes() == data,"rebuild the plan before assembly")
    rows = p["sections"]
    require(len(rows) >= 2 and rows[0]["selection"]["id"]=="ppt-folding-fan-morph" and
            all(r["selection"]["method"]=="basic" and r["intent"]=="message" for r in rows[1:]),
            "this pilot needs a fan first and only basic message slides after it")
    require(not any(r["gaps"] for r in rows), "resolve evidence gaps first")
    plan.keys(recipe,"fan illustrations","recipe")
    require(set(recipe["illustrations"]) == {r["key"] for r in rows[1:]},"match labels to every message")
    c = fan.config(recipe["fan"])
    require(c["image"] is None, "color-only pilot")
    require(" ".join(c["title"])==rows[0]["headline"] and c["subtitle"]==rows[0]["takeaway"],
            "fan copy differs from plan")
    parts = fan.parts(c,None)
    count = p["slides"]
    pres = "ppt/presentation.xml"
    ids = "".join(f'<p:sldId id="{255+i}" r:id="rId{i+2}"/>' for i in range(3,count+1))
    parts[pres] = parts[pres].replace(b"</p:sldIdLst>",(ids+"</p:sldIdLst>").encode())
    rels = [("slideMaster","slideMasters/slideMaster1.xml"),("slide","slides/slide1.xml"),
            ("slide","slides/slide2.xml"),("notesMaster","notesMasters/notesMaster1.xml")]
    types = []
    for i,r in enumerate([rows[0]]+rows,1):
        notes = f"ppt/notesSlides/notesSlide{i}.xml"
        if i >= 3:
            body = message(r,c,recipe["illustrations"][r["key"]])
            parts[f"ppt/slides/slide{i}.xml"] = (fan.HEAD+body).encode()
            rels.append(("slide",f"slides/slide{i}.xml"))
            for base,kind in [("slides/slide","slide"),("notesSlides/notesSlide","notesSlide")]:
                types.append(f'<Override PartName="/ppt/{base}{i}.xml" ContentType="application/vnd.'
                             f'openxmlformats-officedocument.presentationml.{kind}+xml"/>')
            parts[f"ppt/notesSlides/_rels/notesSlide{i}.xml.rels"] = (fan.HEAD+fan.relationships(
                ("notesMaster","../notesMasters/notesMaster1.xml"),("slide",f"../slides/slide{i}.xml"))).encode()
            parts[f"ppt/slides/_rels/slide{i}.xml.rels"] = (fan.HEAD+fan.relationships(
                ("slideLayout","../slideLayouts/slideLayout1.xml"),("notesSlide",f"../notesSlides/notesSlide{i}.xml"))).encode()
            parts[notes] = re.sub(b"<a:p>.*?</a:p>", b"", parts["ppt/notesSlides/notesSlide1.xml"])
        items = [plan.clock(r["start"])+"–"+plan.clock(r["end"]), r["cues"]]
        items += [key+" · "+p["sources"][key] for key in r["refs"]]
        if p["example"]:
            items.append("Fictional workshop example.")
        extra = "".join(f'<a:p><a:r><a:t>{escape(s)}</a:t></a:r></a:p>' for s in items)
        parts[notes] = parts[notes].replace(b"</p:txBody>",(extra+"</p:txBody>").encode())
    parts["ppt/_rels/presentation.xml.rels"] = (fan.HEAD+fan.relationships(*rels)).encode()
    parts["[Content_Types].xml"] = parts["[Content_Types].xml"].replace(b"</Types>",("".join(types)+"</Types>").encode())
    result = BytesIO()
    with ZipFile(result,"w") as archive:
        for path,data in sorted(parts.items()):
            ET.fromstring(data)
            archive.writestr(ZipInfo(path),data,compress_type=ZIP_DEFLATED)
    return result.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("brief","plan_dir","recipe","output"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    try:
        require(args.output.suffix.lower()==".pptx","supply a new .pptx file")
        data = compose(plan.read(args.brief),args.plan_dir,plan.read(args.recipe))
        with args.output.open("xb") as f:
            f.write(data)
        print(args.output)
    except (ValueError,OSError,TypeError,KeyError) as err:
        parser.error(str(err))


if __name__=="__main__":
    main()
