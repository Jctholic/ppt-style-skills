#!/usr/bin/env python3
"""Replace ten headings and bodies; preserve every petal, transition, and text-box shape."""
import argparse,json
from pathlib import Path
from copy import deepcopy
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree as E
P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
NS={'p':P,'a':A}
def q(ns,t):return f'{{{ns}}}{t}'
def replace(root,name,txt):
    c=root.xpath('.//p:cNvPr[@name=$name]',namespaces=NS,name=name)
    if len(c)!=1:raise ValueError(f'Missing or duplicate object: {name}')
    body=c[0].getparent().getparent().find(q(P,'txBody'))
    pars=body.findall(q(A,'p'))
    proto=deepcopy(pars[0])
    for p in pars:body.remove(p)
    for line in txt.splitlines():
        p=deepcopy(proto)
        runs=p.findall(q(A,'r'))
        if not runs:raise ValueError(f'{name} lacks a styled text run')
        for r in runs[1:]:p.remove(r)
        runs[0].find(q(A,'t')).text=line
        body.append(p)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for key in ('template','entries','output'):ap.add_argument(key,type=Path)
    args=ap.parse_args()
    if args.template.resolve()==args.output.resolve():raise ValueError('Choose a separate output file.')
    data=json.loads(args.entries.read_text(encoding='utf-8'))
    if not isinstance(data,list) or len(data)!=10:raise ValueError('Provide exactly 10 items.')
    with ZipFile(args.template) as z:files={k:z.read(k) for k in z.namelist()}
    path='ppt/slides/slide2.xml';root=E.fromstring(files[path])
    for i,d in enumerate(data):
        heading,body=d['heading'],d['body']
        if not isinstance(heading,str) or not heading.strip() or len(heading.splitlines())!=1:raise ValueError(f'Item {i+1}: use one nonempty heading line.')
        if not isinstance(body,str) or not body.strip() or not 1<=len(body.splitlines())<=2:raise ValueError(f'Item {i+1}: use one or two body lines.')
        replace(root,'HEAD-'+str(i),heading)
        replace(root,'COPY-'+str(i),body)
    files[path]=E.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
    with ZipFile(args.output,'w',ZIP_DEFLATED) as z:
        for k,v in files.items():z.writestr(k,v)
if __name__=='__main__':main()
