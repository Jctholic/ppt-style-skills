#!/usr/bin/env python3
"""Replace content in the approved five-state carousel without changing Morph identity."""
import argparse,io,json,posixpath,re,zipfile
from pathlib import Path
from PIL import Image,ImageOps
from lxml import etree as E
P="http://schemas.openxmlformats.org/presentationml/2006/main"
A="http://schemas.openxmlformats.org/drawingml/2006/main"
R="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
N={"p":P,"a":A,"r":R}
def xp(x,q):return x.xpath(q,namespaces=N)
def enc(x):return E.tostring(x,encoding="UTF-8",xml_declaration=True,standalone=True)
def to_image(path,size,decor):
    src=ImageOps.exif_transpose(Image.open(path))
    if decor:
        if "A" not in src.getbands() and "transparency" not in src.info:raise ValueError("decor must have transparency")
        src=src.convert("RGBA")
        if src.getchannel("A").getextrema()[0]==255:raise ValueError("decor must not be opaque")
        src=src.resize(size,Image.Resampling.LANCZOS);fmt="PNG"
    else:
        src=ImageOps.fit(src.convert("RGB"),size,method=Image.Resampling.LANCZOS,centering=(.5,.2));fmt="JPEG"
    out=io.BytesIO();src.save(out,format=fmt,quality=91,optimize=True);return out.getvalue()
def run():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("config",type=Path);ap.add_argument("output",type=Path);a=ap.parse_args()
    cfg=json.loads(a.config.read_text(encoding="utf-8"));base=a.config.resolve().parent
    template=Path(__file__).resolve().parents[1]/"assets/template.pptx"
    for key,count in [("images",5),("english_title",2),("verse",4),("colors",5)]:
        if key in cfg and (not isinstance(cfg[key],list) or len(cfg[key])!=count or not all(isinstance(v,str) and v for v in cfg[key])):raise ValueError(f"{key} must contain {count} strings")
    for key in ["title","subtitle","decor"]:
        if key in cfg and (not isinstance(cfg[key],str) or not cfg[key]):raise ValueError(f"{key} must be a nonempty string")
    if "colors" in cfg and not all(re.fullmatch(r"[0-9a-fA-F]{6}",v) for v in cfg["colors"]):raise ValueError("colors must be six-digit hex values without #")
    texts={}
    for key,name in [("title","!! CN TITLE"),("subtitle","!! CN SUBTITLE")]:
        if key in cfg:texts[name]=cfg[key]
    if "english_title" in cfg:
        for name,value in zip(["!! EN TITLE A","!! EN TITLE B"],cfg["english_title"]):texts[name]=value
    if "verse" in cfg:
        for j,value in enumerate(cfg["verse"]):texts[f"!! VERSE {j}"]=value
    with zipfile.ZipFile(template) as z:files={k:z.read(k) for k in z.namelist()}
    media={}
    for i in range(5):
        k=f"ppt/slides/slide{i+1}.xml";s=E.fromstring(files[k])
        rs=E.fromstring(files[f"ppt/slides/_rels/slide{i+1}.xml.rels"]);rels={r.get("Id"):r.get("Target") for r in rs}
        if "colors" in cfg:
            col=cfg["colors"][i].upper()
            for node in xp(s,"./p:cSld/p:bg/p:bgPr/a:solidFill/a:srgbClr"):node.set("val",col)
        for obj in xp(s,"./p:cSld/p:spTree/p:sp|./p:cSld/p:spTree/p:pic"):
            name=xp(obj,"./*/p:cNvPr/@name")[0]
            if name in texts:
                ts=xp(obj,".//a:t");ts[0].text=texts[name]
                for t in ts[1:]:t.text=""
            if name=="!! TV SCREEN OPENING" and "colors" in cfg:
                xp(obj,"./p:spPr/a:solidFill/a:srgbClr")[0].set("val",col)
            if (name.startswith("!! PHOTO ") and "images" in cfg) or (name=="!! DECOR" and "decor" in cfg):
                rid=xp(obj,".//a:blip/@r:embed")[0];target=rels[rid]
                target=target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join("ppt/slides",target))
                if target not in media:
                    decor=name=="!! DECOR";src=base/(cfg["decor"] if decor else cfg["images"][int(name[-1])])
                    size=Image.open(io.BytesIO(files[target])).size
                    media[target]=to_image(src,size,decor)
        files[k]=enc(s)
    if "images" in cfg:
        for key in list(files):
            if key.startswith('ppt/notesSlides/notesSlide') and key.endswith('.xml'):
                notes=E.fromstring(files[key])
                for t in notes.iter('{*}t'):
                    if t.text=='照片为生成的虚构人物示意素材。':
                        t.text='原模板使用生成的虚构人物示意图，当前照片已替换。'
                files[key]=enc(notes)
    files.update(media);a.output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(a.output,"x",zipfile.ZIP_DEFLATED) as z:
        for k,v in files.items():z.writestr(k,v)
if __name__=="__main__":run()
