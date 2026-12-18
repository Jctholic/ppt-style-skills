#!/usr/bin/env python3
"""Customize the native scroll while preserving the fixed highlight window."""
import argparse, json, posixpath, math
from copy import deepcopy
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as E
from PIL import Image, ImageOps

N={"p":"http://schemas.openxmlformats.org/presentationml/2006/main",
   "a":"http://schemas.openxmlformats.org/drawingml/2006/main",
   "r":"http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
def xp(o,s):return o.xpath(s,namespaces=N)
def update_lines(obj,lines):
    body=xp(obj,"./p:txBody")[0]
    pars=xp(body,"./a:p")
    first=pars[0]
    for p in pars:body.remove(p)
    for val in lines or [""]:
        p=deepcopy(first); runs=xp(p,".//a:t")
        if not runs:raise ValueError("Expected reusable editable text run")
        runs[0].text=val
        for r in runs[1:]:r.text=""
        body.append(p)
def media_part(obj,rel):
    rid=xp(obj,".//a:blip")[0].get("{"+N["r"]+"}embed")
    t=rel[rid]
    return t.lstrip("/") if t.startswith("/") else posixpath.normpath(posixpath.join("ppt/slides",t))
def image_data(path,original,transparent):
    with Image.open(BytesIO(original)) as im:size=im.size
    with Image.open(path) as src:
        im=ImageOps.exif_transpose(src)
        b=BytesIO()
        if transparent:
            im=im.convert("RGBA");a=im.getchannel("A")
            if a.getextrema()[0]==255 or not a.getbbox():raise ValueError("Portrait must be a nonempty transparent PNG")
            im=im.crop(a.getbbox());im.thumbnail(size,Image.Resampling.LANCZOS)
            canvas=Image.new("RGBA",size);canvas.alpha_composite(im,((size[0]-im.width)//2,size[1]-im.height))
            canvas.quantize(colors=256,method=Image.Quantize.FASTOCTREE).save(b,"PNG",optimize=True)
        else:
            ImageOps.fit(im.convert("RGB"),size,method=Image.Resampling.LANCZOS).save(b,"JPEG",quality=89,optimize=True)
        return b.getvalue()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--template",type=Path,default=Path(__file__).resolve().parents[1]/"assets/template.pptx")
    p.add_argument("--content",type=Path);p.add_argument("--landscape",type=Path);p.add_argument("--paper",type=Path);p.add_argument("--portrait",type=Path)
    p.add_argument("--duration",type=float,help="seconds; original 60")
    p.add_argument("--output",type=Path,required=True);args=p.parse_args()
    if args.template.resolve()==args.output.resolve():p.error("Output must not overwrite template")
    if args.duration is not None and (not math.isfinite(args.duration) or args.duration<=0):p.error("Duration must be positive")
    cfg=json.loads(args.content.read_text(encoding="utf-8")) if args.content else {}
    with ZipFile(args.template) as z:files={n:z.read(n) for n in z.namelist()}
    k="ppt/slides/slide1.xml";r=E.fromstring(files[k]);rel={e.get("Id"):e.get("Target") for e in E.fromstring(files["ppt/slides/_rels/slide1.xml.rels"])}
    objs={xp(o,"./*/p:cNvPr")[0].get("name"):o for o in xp(r,".//p:pic|.//p:sp")}
    for key,name in [("author","AUTHOR"),("title","POEM TITLE"),("seal","SEAL TEXT")]:
        if key in cfg:update_lines(objs[name],list(str(cfg[key])) if key=="seal" else [str(cfg[key])])
    if "intro" in cfg:
        a=cfg["intro"]
        if not isinstance(a,list) or len(a)>3:raise ValueError("intro must contain at most 3 lines")
        for i in range(3):update_lines(objs[f"INFO {i+1}"],[str(a[i])] if i<len(a) else [""])
    n=30
    if "verses" in cfg:
        v=cfg["verses"]
        if not isinstance(v,list) or not 1<=len(v)<=30 or any(not isinstance(s,str) or not 1<=len(s)<=9 for s in v):raise ValueError("1–30 nonempty verse columns, at most 9 characters each")
        n=len(v)
        for i in range(30):update_lines(objs[f"VERSE-{i:02d}"],list(v[i]) if i<n else [""])
    motion=xp(r,".//p:animMotion")[0]
    if "verses" in cfg:
        motion.set("path",f"M 0 0 L {(n-1)*68/1280:.9f} 0 E")
    if args.duration is not None:xp(motion,"./p:cBhvr/p:cTn")[0].set("dur",str(round(args.duration*1000)))
    files[k]=E.tostring(r,xml_declaration=True,encoding="UTF-8",standalone=True)
    for supplied,names,alpha in [(args.landscape,["SCROLL LANDSCAPE"],False),(args.paper,["TOP PAPER","BOTTOM PAPER"],False),(args.portrait,["LI BAI PORTRAIT"],True)]:
        if supplied:
            parts={media_part(objs[name],rel) for name in names}
            for part in parts:files[part]=image_data(supplied,files[part],alpha)
    for key in list(files):
        if key.startswith("ppt/notesSlides/notesSlide") and key.endswith(".xml"):
            notes=E.fromstring(files[key])
            for t in notes.iter("{*}t"):
                if t.text and '匀速向右滚动 60 秒' in t.text:
                    seconds=int(xp(motion,"./p:cBhvr/p:cTn")[0].get("dur"))/1000
                    t.text=t.text.replace('60 秒',f'{seconds:g} 秒') if n>1 else '单列诗文固定显示在阅读窗中。'
                elif t.text=='李白《将进酒》（古典诗歌，公版）' and any(field in cfg for field in ('author','title','verses')):
                    t.text='诗文已按输入内容更新，请按实际版本标注出处。'
                elif t.text=='素材为原创生成示意图。' and (args.landscape or args.paper or args.portrait):
                    t.text='原模板配图为生成示意图，部分或全部素材已替换。'
            files[key]=E.tostring(notes,encoding="UTF-8",xml_declaration=True,standalone=True)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(args.output,"x",ZIP_DEFLATED) as out:
        for n,b in files.items():out.writestr(n,b)
    print(args.output)
if __name__=="__main__":main()
