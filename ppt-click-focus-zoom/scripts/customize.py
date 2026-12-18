#!/usr/bin/env python3
"""Replace the labels/text in the five-slide click-focus template without changing slide links or object identities."""
import argparse, json, re, posixpath
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as E
from PIL import Image

P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
NS={'p':P,'a':A,'r':R}
def q(ns,tag): return f'{{{ns}}}{tag}'
def get(root,name): 
    result=root.xpath('.//p:cNvPr[@name=$name]',namespaces=NS,name=name)
    if len(result)!=1: raise ValueError(f'Expected one object named {name!r}')
    return result[0].getparent().getparent()
def put(obj,value):
    body=obj.find(q(P,'txBody'))
    pars=body.findall(q(A,'p'))
    if not pars: raise ValueError('Missing text paragraph.')
    proto=deepcopy(pars[0])
    lines=value.splitlines() or ['']
    for p in pars: body.remove(p)
    for line in lines:
        p=deepcopy(proto)
        runs=p.findall(q(A,'r'))
        if not runs: raise ValueError('Unexpected text structure.')
        for r in runs[1:]: p.remove(r)
        t=runs[0].find(q(A,'t'))
        t.text=line
        body.append(p)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('template',type=Path);parser.add_argument('content',type=Path);parser.add_argument('output',type=Path)
    parser.add_argument('--image',type=Path)
    args=parser.parse_args()
    if args.template.resolve()==args.output.resolve(): raise ValueError('Use a different output path.')
    config=json.loads(args.content.read_text(encoding='utf-8'))
    values={'!! TITLE':config['title']}
    for key in ['chest','hand','head','leg']:
        d=config[key]
        for field in ['label','body']:
            if not isinstance(d[field],str) or not d[field].strip(): raise ValueError(f'{key}.{field} must be nonempty text.')
        if '\n' in d['label'] or len(d['body'].splitlines())>3: raise ValueError(f'{key}: use a single-line label and no more than three body lines.')
        values['!! '+key+'-label']=d['label']
        values['!! '+key+'-text']=d['body']
    if not isinstance(values['!! TITLE'],str) or '\n' in values['!! TITLE']: raise ValueError('Title must be one line.')
    with ZipFile(args.template) as z: files={n:z.read(n) for n in z.namelist()}
    img=None
    if args.image:
        with Image.open(args.image) as photo:
            if photo.format!='JPEG' or abs(photo.width/photo.height-16/9)>0.015: raise ValueError('Use a 16:9 JPEG.')
        img=args.image.read_bytes()
    for i in range(1,6):
        path=f'ppt/slides/slide{i}.xml'
        root=E.fromstring(files[path])
        for name,value in values.items(): put(get(root,name),value)
        if img:
            rid=get(root,'!! SCENE').xpath('.//a:blip/@r:embed',namespaces=NS)[0]
            rel=E.fromstring(files[f'ppt/slides/_rels/slide{i}.xml.rels'])
            target=next(x.get('Target') for x in rel if x.get('Id')==rid)
            dest=posixpath.normpath(posixpath.join('ppt/slides',target)).lstrip('/')
            if dest not in files: raise ValueError(f'Missing source image: {dest}')
            if not dest.lower().endswith(('.jpg','.jpeg')): raise ValueError('Unexpected source image format.')
            files[dest]=img
        files[path]=E.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
    with ZipFile(args.output,'w',ZIP_DEFLATED) as z:
        for k,v in files.items(): z.writestr(k,v)
if __name__=='__main__': main()
