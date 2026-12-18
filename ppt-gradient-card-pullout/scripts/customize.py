#!/usr/bin/env python3
"""Customize the exact approved five-state PPTX without removing Morph identities."""
import argparse, io, json, re, posixpath, zipfile
from pathlib import Path
from PIL import Image, ImageOps
from lxml import etree as E
P="http://schemas.openxmlformats.org/presentationml/2006/main"
A="http://schemas.openxmlformats.org/drawingml/2006/main"
R="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
N={"p":P,"a":A,"r":R}
Q=lambda ns,name:f"{{{ns}}}{name}"
def xp(obj, query): return obj.xpath(query,namespaces=N)
def enc(obj): return E.tostring(obj,xml_declaration=True,encoding="UTF-8",standalone=True)
def media_bytes(path, mode, size):
    im=Image.open(path)
    if mode=="RGB":
        im=ImageOps.fit(im.convert("RGB"),size,method=Image.Resampling.LANCZOS)
        fmt="JPEG"
    else:
        if "A" not in im.getbands() and "transparency" not in im.info:
            raise ValueError(f"Subject must have transparency: {path}")
        im=im.convert("RGBA")
        if im.getchannel("A").getextrema()[0]==255:
            raise ValueError(f"Subject is fully opaque: {path}")
        bbox=im.getchannel("A").getbbox()
        if bbox is None: raise ValueError(f"Subject is empty: {path}")
        im=im.crop(bbox)
        im.thumbnail(size,Image.Resampling.LANCZOS)
        canvas=Image.new("RGBA",size)
        canvas.alpha_composite(im,((size[0]-im.width)//2,size[1]-im.height))
        im=canvas
        fmt="PNG"
    out=io.BytesIO();im.save(out,format=fmt,quality=90,optimize=True);return out.getvalue()
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("config",type=Path);ap.add_argument("output",type=Path)
    args=ap.parse_args();cfg=json.loads(args.config.read_text(encoding="utf8"))
    template=Path(__file__).resolve().parents[1]/"assets/template.pptx"
    root=args.config.resolve().parent
    title=cfg.get("title"); labels=cfg.get("labels"); gradients=cfg.get("gradients"); subjects=cfg.get("subjects")
    if title is not None and (not isinstance(title,str) or not 1<=len(title)<=30): raise ValueError("title must be 1–30 characters")
    if labels is not None:
        if not isinstance(labels,list) or len(labels)!=4 or [len(l) for l in labels]!=[2,2,1,2] or not all(isinstance(x,str) and x and len(x)<=8 for l in labels for x in l): raise ValueError("labels must be four arrays of 2,2,1,2 short strings")
    if subjects is not None and (not isinstance(subjects,list) or len(subjects)!=4): raise ValueError("subjects must contain four paths")
    if gradients is not None and (not isinstance(gradients,list) or len(gradients)!=4 or any(len(g)!=3 or any(not re.fullmatch(r"[0-9A-Fa-f]{6}",x) for x in g) for g in gradients)): raise ValueError("gradients must contain four lists of three hex colors without #")
    with zipfile.ZipFile(template) as z: files={k:z.read(k) for k in z.namelist()}
    replacements={}
    for state in range(1,6):
        key=f"ppt/slides/slide{state}.xml"
        rels=E.fromstring(files[f"ppt/slides/_rels/slide{state}.xml.rels"])
        relmap={r.get("Id"):r.get("Target") for r in rels}
        slide=E.fromstring(files[key])
        for obj in xp(slide,"./p:cSld/p:spTree/p:sp|./p:cSld/p:spTree/p:pic"):
            name=xp(obj,"./*/p:cNvPr/@name")[0]
            content=None
            if name=="!! TITLE" and title is not None: content=title
            if name.startswith("!! NAME ") and labels is not None:
                match=re.fullmatch(r"!! NAME (\d)([ab]?)",name)
                j=int(match[1]);content=labels[j][1 if match[2]=="b" else 0]
            if content is not None:
                ts=xp(obj,".//a:t"); ts[0].text=content
                for t in ts[1:]: t.text=""
            if name.startswith("!! COLOR ") and gradients is not None:
                j=int(name[-1])
                for stop,color in zip(xp(obj,"./p:spPr/a:gradFill/a:gsLst/a:gs/a:srgbClr"),gradients[j]): stop.set("val",color.upper())
            if (name=="!! FOREST" and cfg.get("background")) or (name.startswith("!! BIRD ") and subjects is not None):
                rel=xp(obj,".//a:blip/@r:embed")[0]
                target=relmap[rel]; target=target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join("ppt/slides",target))
                if target not in replacements:
                    im=Image.open(io.BytesIO(files[target])); size=im.size
                    is_bg=name=="!! FOREST";src=root/(cfg["background"] if is_bg else subjects[int(name[-1])])
                    replacements[target]=media_bytes(src,"RGB" if is_bg else "RGBA",size)
        files[key]=enc(slide)
    files.update(replacements)
    if subjects is not None:
        for key in list(files):
            if key.startswith('ppt/notesSlides/notesSlide') and key.endswith('.xml'):
                notes=E.fromstring(files[key])
                for t in notes.iter(Q(A,'t')):
                    if t.text:
                        t.text=t.text.replace('透明鸟图','透明主体').replace('鸟类插图是生成的二维透明图，不是原教程的三维模型。','原模板的鸟类插图已替换。')
                files[key]=enc(notes)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(args.output,"x",zipfile.ZIP_DEFLATED) as z:
        for k,v in files.items():z.writestr(k,v)
if __name__=="__main__":main()
