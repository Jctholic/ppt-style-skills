#!/usr/bin/env python3
"""Customize the single-slide template without touching native wave geometry."""
import argparse
import json
import posixpath
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as E
from PIL import Image, ImageOps

N = {"p":"http://schemas.openxmlformats.org/presentationml/2006/main",
     "a":"http://schemas.openxmlformats.org/drawingml/2006/main",
     "r":"http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
LABELS = dict(title="Title", subtitle="Subtitle", presenter="Presenter label", date="Date",
              organization1="Organization line 1", organization2="Organization line 2")
def xp(o,s): return o.xpath(s,namespaces=N)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--template",type=Path,default=Path(__file__).resolve().parents[1]/"assets/template.pptx")
    ap.add_argument("--photo",type=Path)
    ap.add_argument("--content",type=Path)
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    if args.output.resolve()==args.template.resolve():ap.error("Output must not overwrite template")
    content=json.loads(args.content.read_text(encoding="utf-8")) if args.content else {}
    unexpected=set(content)-set(LABELS)
    if unexpected:ap.error(f"Unknown content fields: {unexpected}")
    with ZipFile(args.template) as src: files={n:src.read(n) for n in src.namelist()}
    key="ppt/slides/slide1.xml"; relkey="ppt/slides/_rels/slide1.xml.rels"
    root=E.fromstring(files[key]); rel={e.get("Id"):e.get("Target") for e in E.fromstring(files[relkey])}
    names={xp(obj,"./*/p:cNvPr")[0].get("name"):obj for obj in xp(root,".//p:sp|.//p:pic")}
    for field,value in content.items():
        runs=xp(names[LABELS[field]],".//a:t")
        if not runs:raise ValueError(f"Missing editable text: {field}")
        runs[0].text=str(value)
        for run in runs[1:]:run.text=""
    if content:files[key]=E.tostring(root,encoding="UTF-8",xml_declaration=True,standalone=True)
    if args.photo:
        pic=names["Aerial village photo"]
        rid=xp(pic,".//a:blip")[0].get("{"+N["r"]+"}embed")
        target=rel[rid]; part=target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join("ppt/slides",target))
        with Image.open(BytesIO(files[part])) as orig: size=orig.size
        with Image.open(args.photo) as img:
            im=ImageOps.fit(ImageOps.exif_transpose(img).convert("RGB"),size,method=Image.Resampling.LANCZOS,centering=(.5,.56))
            out=BytesIO();im.save(out,"JPEG",quality=90,optimize=True);files[part]=out.getvalue()
    for key in list(files):
        if key.startswith("ppt/notesSlides/notesSlide") and key.endswith(".xml"):
            notes=E.fromstring(files[key])
            for t in notes.iter("{*}t"):
                if t.text=='照片为原创生成示意素材，不指代实际村庄。' and args.photo:
                    t.text='原模板的示意照片已替换。'
            files[key]=E.tostring(notes,encoding="UTF-8",xml_declaration=True,standalone=True)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(args.output,"x",ZIP_DEFLATED) as out:
        for n,b in files.items():out.writestr(n,b)
    print(args.output)
if __name__=="__main__":main()
