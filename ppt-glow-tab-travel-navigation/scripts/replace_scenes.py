#!/usr/bin/env python3
"""Replace the six travel entries and optionally cover and photos without changing native animations/links."""
import argparse,json,posixpath
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from io import BytesIO
from lxml import etree as E
from PIL import Image,ImageOps,ImageFilter,ImageEnhance
P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
NS={'p':P,'a':A,'r':R}
def q(n,t):return f'{{{n}}}{t}'
def find(root,name):
    vals=root.xpath('.//p:cNvPr[@name=$name]',namespaces=NS,name=name)
    if len(vals)!=1:raise ValueError(f'Object {name!r} missing or duplicated.')
    return vals[0].getparent().getparent()
def read_change(root,name,value,multiline=False):
    if not isinstance(value,str) or not value.strip() or (not multiline and len(value.splitlines())!=1):raise ValueError(f'Invalid text for {name}.')
    body=find(root,name).find(q(P,'txBody'))
    pars=body.findall(q(A,'p'));proto=deepcopy(pars[0])
    for p in pars:body.remove(p)
    for line in value.splitlines():
        p=deepcopy(proto);runs=p.findall(q(A,'r'))
        if not runs:raise ValueError(f'Unexpected text runs for {name}')
        for run in runs[1:]:p.remove(run)
        runs[0].find(q(A,'t')).text=line;body.append(p)
def media(root,rels,name):
    rid=find(root,name).xpath('.//a:blip/@r:embed',namespaces=NS)[0]
    target=next(x.get('Target') for x in rels if x.get('Id')==rid)
    return target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join('ppt/slides',target))
def jpeg(im):
    out=BytesIO();im.convert('RGB').save(out,'JPEG',quality=93);return out.getvalue()
def photo(source,dimensions):
    with Image.open(source) as raw:return ImageOps.fit(ImageOps.exif_transpose(raw).convert('RGB'),dimensions,method=Image.Resampling.LANCZOS)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ('template','content','output'):ap.add_argument(k,type=Path)
    args=ap.parse_args()
    if args.template.resolve()==args.output.resolve():raise ValueError('Use a distinct output path.')
    config=json.loads(args.content.read_text(encoding='utf-8'));scenes=config['scenes']
    if not isinstance(scenes,list) or len(scenes)!=6:raise ValueError('Provide exactly six scenes.')
    with ZipFile(args.template) as z:files={k:z.read(k) for k in z.namelist()}
    cover=None
    if config.get('cover'):
        cover=photo(args.content.parent/config['cover'],(1600,900))
        header=ImageEnhance.Brightness(ImageOps.fit(cover,(1280,302),centering=(.5,.47)).filter(ImageFilter.GaussianBlur(47))).enhance(.50)
    for i in range(1,8):
        path=f'ppt/slides/slide{i}.xml';root=E.fromstring(files[path]);rel=E.fromstring(files[f'ppt/slides/_rels/slide{i}.xml.rels'])
        read_change(root,'!! TOUR-TITLE',config['title'])
        if cover is not None:files[media(root,rel,'!! TOUR-BG')]=jpeg(cover if i==1 else header)
        if i>1:
            d=scenes[i-2];j=i-2
            for n,s in enumerate(scenes):read_change(root,f'!! NAV-TEXT-{n}',s['label'])
            read_change(root,f'BODY-{j}-title',d['heading'])
            read_change(root,f'BODY-{j}-copy',d['body'],True)
            if d.get('image'):
                files[media(root,rel,f'PHOTO-{j}')]=jpeg(photo(args.content.parent/d['image'],(960,540)))
        files[path]=E.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
    with ZipFile(args.output,'w',ZIP_DEFLATED) as z:
        for k,v in files.items():z.writestr(k,v)
if __name__=='__main__':main()
