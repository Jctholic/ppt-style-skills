#!/usr/bin/env python3
"""Customize a five-state native Morph heritage wheel without changing geometry."""
import argparse, json, re, posixpath
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as E
from PIL import Image, ImageOps

N={"p":"http://schemas.openxmlformats.org/presentationml/2006/main",
   "a":"http://schemas.openxmlformats.org/drawingml/2006/main",
   "r":"http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
def xp(o,s):return o.xpath(s,namespaces=N)
def color(v):
    v=v.lstrip("#").upper()
    if not re.fullmatch("[0-9A-F]{6}",v):raise ValueError("Expected six hex digits for color")
    return v
def set_text(obj,value):
    runs=xp(obj,".//a:t")
    if not runs:raise ValueError("Missing editable text")
    runs[0].text=str(value)
    for r in runs[1:]:r.text=""
def part(obj,rel):
    rid=xp(obj,".//a:blip")[0].get("{"+N["r"]+"}embed")
    t=rel[rid]
    return t.lstrip("/") if t.startswith("/") else posixpath.normpath(posixpath.join("ppt/slides",t))
def media(path,original):
    with Image.open(BytesIO(original)) as im:size=im.size
    with Image.open(path) as src:
        img=ImageOps.fit(ImageOps.exif_transpose(src).convert("RGB"),size,method=Image.Resampling.LANCZOS,centering=(.5,.35))
        b=BytesIO();img.save(b,"JPEG",quality=90,optimize=True);return b.getvalue()
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--template",type=Path,default=Path(__file__).resolve().parents[1]/"assets/template.pptx")
    ap.add_argument("--photos",nargs=4,type=Path);ap.add_argument("--content",type=Path);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
    if args.output.resolve()==args.template.resolve():ap.error("Output must not overwrite template")
    cfg=json.loads(args.content.read_text(encoding="utf-8")) if args.content else {}
    txt={}
    for k,n in [("logoTop","TOP"),("logoLower","LOWER"),("logoEnglish1","ENG 1"),("logoEnglish2","ENG 2")]:
        if k in cfg:txt["!! LOGO "+n]=cfg[k]
    if "seal" in cfg:txt["!! SEAL TEXT"]=cfg["seal"]
    items=cfg.get("items",[])
    if not isinstance(items,list) or len(items)>4:raise ValueError("At most four items")
    colors={}
    if "coverColor" in cfg:colors[0]=color(cfg["coverColor"])
    for j,item in enumerate(items):
        if "title" in item:txt[f"!! CAP TITLE {j}"]=item["title"]
        if "lines" in item:
            arr=item["lines"]
            if not isinstance(arr,list) or len(arr)>2:raise ValueError("At most two lines per item")
            for i in range(2):txt[f"!! CAP DESC {j} {i}"]=arr[i] if i<len(arr) else ""
        if "color" in item:colors[j+1]=color(item["color"])
    with ZipFile(args.template) as z:fs={n:z.read(n) for n in z.namelist()}
    photos=[set() for _ in range(4)]
    for i in range(5):
        f=f"ppt/slides/slide{i+1}.xml";rk=f"ppt/slides/_rels/slide{i+1}.xml.rels"
        r=E.fromstring(fs[f]);rel={e.get("Id"):e.get("Target") for e in E.fromstring(fs[rk])}
        objs={xp(o,"./*/p:cNvPr")[0].get("name"):o for o in xp(r,".//p:sp|.//p:pic")}
        for j in range(4):photos[j].add(part(objs[f"!! PHOTO {j}"],rel))
        for n,v in txt.items():set_text(objs[n],v)
        if i in colors:
            c=colors[i]
            bg=xp(r,"./p:cSld/p:bg/p:bgPr/a:solidFill/a:srgbClr")
            if bg:bg[0].set("val",c)
            for n in ["!! BACKGROUND",*(f"!! VEIL {j}" for j in range(4))]:
                xp(objs[n],"./p:spPr/a:solidFill/a:srgbClr")[0].set("val",c)
        if txt or i in colors:fs[f]=E.tostring(r,xml_declaration=True,encoding="UTF-8",standalone=True)
    if args.photos:
        for j,path in enumerate(args.photos):
            if len(photos[j])!=1:raise ValueError("Expected one shared media part per sector")
            for p in photos[j]:fs[p]=media(path,fs[p])
    if args.photos or txt:
        for key in list(fs):
            if key.startswith('ppt/notesSlides/notesSlide') and key.endswith('.xml'):
                notes=E.fromstring(fs[key])
                for t in notes.iter('{*}t'):
                    if t.text and t.text.startswith(('四项非遗为原创示意图','中国非物质文化遗产网')):
                        t.text='原模板说明：'+t.text
                fs[key]=E.tostring(notes,encoding='UTF-8',xml_declaration=True)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(args.output,"x",ZIP_DEFLATED) as out:
        for n,b in fs.items():out.writestr(n,b)
    print(args.output)
if __name__=="__main__":main()
