#!/usr/bin/env python3
"""Replace shared art and named editable text while keeping all native states."""
import argparse
import json
import posixpath
import re
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as ET
from PIL import Image, ImageOps

NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}

def xp(el, expr):
    return el.xpath(expr, namespaces=NS)

def pic_part(pic, rel):
    rid = xp(pic, ".//a:blip")[0].get("{"+NS["r"]+"}embed")
    target = rel[rid]
    return target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join("ppt/slides", target))

def picture_bytes(file, original, poster=False):
    with Image.open(file) as im:
        im = ImageOps.exif_transpose(im)
        if poster:
            im = ImageOps.fit(im.convert("RGB"), (1280,720), Image.Resampling.LANCZOS)
            buf=BytesIO(); im.save(buf, "JPEG", quality=86, optimize=True); return buf.getvalue()
        im = im.convert("RGBA")
        if im.getchannel("A").getextrema()[0] == 255:
            raise ValueError(f"{file} is opaque; provide a transparent cutout PNG")
        box=im.getchannel("A").getbbox()
        if not box: raise ValueError(f"{file} is fully transparent")
        im=im.crop(box)
        with Image.open(BytesIO(original)) as orig: size=orig.size
        im.thumbnail(size, Image.Resampling.LANCZOS)
        canvas=Image.new("RGBA", size)
        canvas.alpha_composite(im, ((size[0]-im.width)//2, size[1]-im.height))
        buf=BytesIO(); canvas.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(buf,"PNG",optimize=True);return buf.getvalue()

def update_text(sp,value):
    runs=xp(sp,".//a:t")
    if not runs: raise ValueError("Expected editable text")
    runs[0].text=str(value)
    for run in runs[1:]: run.text=""

def updates(config):
    text={}
    for key, name in [("title","!! MOVIE TITLE"),("subtitle","!! MOVIE SUBTITLE")]:
        if key in config:text[name]=config[key]
    drawers=config.get("drawers",[])
    if not isinstance(drawers,list) or len(drawers)>4:raise ValueError("drawers must contain at most 4 objects")
    colors={}
    for j,d in enumerate(drawers):
        for key, name in [("english","NO"),("name","NAME"),("subtitle","SUB")]:
            if key in d:text[f"!! CHARACTER {name} {j}"]=d[key]
        if "lines" in d:
            if not isinstance(d["lines"],list) or len(d["lines"])>4:raise ValueError("at most 4 lines per drawer")
            for k in range(4):text[f"!! DESCRIPTION {j} {k}"]=d["lines"][k] if k<len(d["lines"]) else ""
        if "color" in d:
            c=d["color"].lstrip("#").upper()
            if not re.fullmatch(r"[0-9A-F]{6}",c):raise ValueError("color must be six hex digits")
            colors[j]=c
    return text,colors

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--template", type=Path, default=Path(__file__).resolve().parents[1]/"assets/template.pptx")
    ap.add_argument("--poster", type=Path)
    ap.add_argument("--portraits", nargs=4, type=Path, metavar=("A","B","C","D"))
    ap.add_argument("--content", type=Path)
    ap.add_argument("--output", type=Path, required=True)
    args=ap.parse_args()
    if args.output.resolve()==args.template.resolve():ap.error("Output must not overwrite template")
    texts,colors=updates(json.loads(args.content.read_text(encoding="utf-8")) if args.content else {})
    with ZipFile(args.template) as src: files={n:src.read(n) for n in src.namelist()}
    names={}
    for i in range(1,6):
        key=f"ppt/slides/slide{i}.xml"; rk=f"ppt/slides/_rels/slide{i}.xml.rels"
        root=ET.fromstring(files[key]); rel={e.get("Id"):e.get("Target") for e in ET.fromstring(files[rk])}
        hits=set()
        for obj in xp(root,".//p:pic|.//p:sp"):
            cp=xp(obj,"./*/p:cNvPr")[0]; name=cp.get("name")
            if obj.tag.endswith("}pic"):
                names.setdefault(name,set()).add(pic_part(obj,rel))
            if name in texts:update_text(obj,texts[name]);hits.add(name)
            for j,c in colors.items():
                if name in (f"!! PANEL {j}", f"!! TAB {j}"):
                    xp(obj,"./p:spPr/a:solidFill/a:srgbClr")[0].set("val",c)
        if hits!=set(texts):raise ValueError(f"Slide {i} missing named text {set(texts)-hits}")
        if texts or colors:files[key]=ET.tostring(root,encoding="UTF-8",xml_declaration=True,standalone=True)
    poster_parts=set().union(*(names[k] for k in ["!! POSTER",*(f"!! WINDOW {i}" for i in range(4))]))
    if len(poster_parts)!=1:raise ValueError("Shared poster invariant failed")
    if args.poster:
        for part in poster_parts:files[part]=picture_bytes(args.poster,files[part],True)
    if args.portraits:
        for j,file in enumerate(args.portraits):
            parts=names[f"!! PORTRAIT {j}"]
            if len(parts)!=1:raise ValueError(f"Shared portrait invariant failed for {j}")
            for part in parts:files[part]=picture_bytes(file,files[part])
    for key in list(files):
        if key.startswith("ppt/notesSlides/notesSlide") and key.endswith(".xml"):
            notes=ET.fromstring(files[key])
            for t in notes.iter("{*}t"):
                if t.text=='模板中的森林海报与四位考察队员由 AI 生成。' and (args.poster or args.portraits):
                    t.text='原模板为示意插画，部分或全部素材已替换。'
            files[key]=ET.tostring(notes,encoding="UTF-8",xml_declaration=True,standalone=True)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(args.output,"x",ZIP_DEFLATED) as out:
        for n,data in files.items():out.writestr(n,data)
    print(args.output)
if __name__=="__main__":main()
