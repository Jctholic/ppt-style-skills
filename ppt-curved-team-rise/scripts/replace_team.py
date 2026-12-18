#!/usr/bin/env python3
"""Replace the six member names, roles and optional portraits, preserving native groups and entrance animation."""
import argparse,json,posixpath
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from io import BytesIO
from PIL import Image,ImageOps
from lxml import etree as E
P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
NS={'p':P,'a':A,'r':R}
def find(root,name):
    n=root.xpath('.//p:cNvPr[@name=$name]',namespaces=NS,name=name)
    if len(n)!=1:raise ValueError(f'Expected exactly one object named {name}')
    return n[0].getparent().getparent()
def replace_text(root,name,value):
    if not isinstance(value,str) or not value.strip() or len(value.splitlines())!=1:raise ValueError(f'{name}: single-line text required')
    box=find(root,name)
    texts=box.xpath('./p:txBody//a:t',namespaces=NS)
    if len(texts)!=1:raise ValueError(f'Unexpected text structure: {name}')
    texts[0].text=value
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ('template','members','output'):ap.add_argument(k,type=Path)
    args=ap.parse_args()
    if args.template.resolve()==args.output.resolve():raise ValueError('Use a separate output path.')
    data=json.loads(args.members.read_text(encoding='utf-8'))
    if not isinstance(data,list) or len(data)!=6:raise ValueError('Provide six members.')
    with ZipFile(args.template) as z:files={n:z.read(n) for n in z.namelist()}
    sl='ppt/slides/slide1.xml';root=E.fromstring(files[sl]);rel=E.fromstring(files['ppt/slides/_rels/slide1.xml.rels'])
    used=set()
    for i,m in enumerate(data):
        replace_text(root,f'CARD-{i}-name',m['name']);replace_text(root,f'CARD-{i}-role',m['role'])
        pic=find(root,f'PORTRAIT-{i}')
        rid=pic.xpath('.//a:blip/@r:embed',namespaces=NS)[0]
        target=next(x.get('Target') for x in rel if x.get('Id')==rid)
        dst=target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join('ppt/slides',target))
        if dst in used:raise ValueError('Unexpected shared portrait image.')
        used.add(dst)
        if m.get('image'):
            source=args.members.parent/Path(m['image'])
            with Image.open(source) as raw:
                photo=ImageOps.grayscale(ImageOps.exif_transpose(raw)).convert('RGB')
                with Image.open(BytesIO(files[dst])) as old:
                    w,h=old.size
                photo=ImageOps.fit(photo,(w,h),method=Image.Resampling.LANCZOS,centering=(0.5,0.4))
                b=BytesIO();photo.save(b,'JPEG',quality=94);files[dst]=b.getvalue()
    files[sl]=E.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
    with ZipFile(args.output,'w',ZIP_DEFLATED) as z:
        for k,v in files.items():z.writestr(k,v)
if __name__=='__main__':main()
