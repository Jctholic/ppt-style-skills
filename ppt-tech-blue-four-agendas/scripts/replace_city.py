#!/usr/bin/env python3
"""Replace the shared city photo, including all matched crops, in the approved template."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import posixpath

from lxml import etree as E
from PIL import Image, ImageOps

ROOT=Path(__file__).resolve().parents[1]
NS={"p":"http://schemas.openxmlformats.org/presentationml/2006/main",
    "a":"http://schemas.openxmlformats.org/drawingml/2006/main",
    "r":"http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "rel":"http://schemas.openxmlformats.org/package/2006/relationships"}


def encode(image, fmt="JPEG"):
    buf=BytesIO()
    if fmt=="JPEG":
        image.convert("RGB").save(buf,fmt,quality=94,optimize=True)
    else:
        image.save(buf,fmt,optimize=True)
    return buf.getvalue()


def picture_path(src, page, name):
    root=E.fromstring(src.read(f"ppt/slides/slide{page}.xml"))
    rels=E.fromstring(src.read(f"ppt/slides/_rels/slide{page}.xml.rels"))
    matches=root.xpath("//p:pic[p:nvPicPr/p:cNvPr/@name=$name]",namespaces=NS,name=name)
    if len(matches)!=1:
        raise ValueError(f"Missing or ambiguous {name} on page {page}.")
    rid=matches[0].xpath("string(p:blipFill/a:blip/@r:embed)",namespaces=NS)
    path=rels.xpath("string(rel:Relationship[@Id=$rid]/@Target)",namespaces=NS,rid=rid)
    if not path:
        raise ValueError(f"Missing media relationship for {name}.")
    return path.lstrip("/") if path.startswith("/") else posixpath.normpath(posixpath.join("ppt/slides",path))


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("image",type=Path)
    args=parser.parse_args()
    template=ROOT/"assets/template.pptx"
    if args.output.exists() or args.output.resolve()==template.resolve():
        parser.error("Choose a new output path.")
    with Image.open(args.image) as im:
        photo=ImageOps.fit(ImageOps.exif_transpose(im).convert("RGB"),(1280,720),method=Image.Resampling.LANCZOS)
    full=encode(photo)
    # Crop from the very same encoded source that is embedded as the background.
    photo=Image.open(BytesIO(full)).convert("RGB")
    with ZipFile(template) as src:
        arc=picture_path(src,1,"City background")
        main=picture_path(src,2,"City background")
        band=picture_path(src,2,"Aligned photo band")
        brush=picture_path(src,3,"Brush city")
        fourth=picture_path(src,4,"City background")
        if main!=fourth or len({arc,main,band,brush})!=4:
            raise ValueError("Unexpected template media structure.")
        with Image.open(BytesIO(src.read(brush))) as old:
            alpha=old.convert("RGBA").getchannel("A")
        new_brush=photo.crop((590,0,1280,690)).convert("RGBA")
        if new_brush.size!=alpha.size:
            raise ValueError("Brush mask size mismatch.")
        new_brush.putalpha(alpha)
        replacements={main:full,
                      arc:encode(photo.resize((1280,590),Image.Resampling.LANCZOS)),
                      band:encode(photo.crop((0,342,1280,409))),
                      brush:encode(new_brush,"PNG")}
        with ZipFile(args.output,"x") as dst:
            for info in src.infolist():
                dst.writestr(info,replacements.get(info.filename,src.read(info.filename)))
    print(args.output)
if __name__=="__main__":
    main()
