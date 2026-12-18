#!/usr/bin/env python3
"""Replace poem title, subtitle, and 1–22 vertical columns in all three scroll states."""
import argparse,json
from pathlib import Path
from copy import deepcopy
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree as E
P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
NS={'p':P,'a':A}
def q(ns,t):return f'{{{ns}}}{t}'
def get(root,name):
    result=root.xpath('.//p:cNvPr[@name=$name]',namespaces=NS,name=name)
    if len(result)!=1:raise ValueError(f'Missing or duplicate object {name}.')
    return result[0].getparent().getparent()
def put(obj,lines):
    body=obj.find(q(P,'txBody'));pars=body.findall(q(A,'p'));proto=deepcopy(pars[0])
    for p in pars:body.remove(p)
    for line in lines:
        p=deepcopy(proto);runs=p.findall(q(A,'r'))
        if not runs:raise ValueError('Unexpected text structure.')
        for r in runs[1:]:p.remove(r)
        runs[0].find(q(A,'t')).text=line;body.append(p)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for key in ('template','poem','output'):ap.add_argument(key,type=Path)
    args=ap.parse_args()
    if args.template.resolve()==args.output.resolve():raise ValueError('Choose a different output file.')
    config=json.loads(args.poem.read_text(encoding='utf-8'));cols=config['columns']
    if not isinstance(cols,list) or not 1<=len(cols)<=22:raise ValueError('Supply one to 22 columns.')
    if any(not isinstance(v,str) or not v.strip() or len(v)>8 or '\n' in v for v in cols):raise ValueError('Use one to eight characters per column, including punctuation; split longer clauses.')
    for k in ('title','subtitle'):
        if not isinstance(config[k],str) or not config[k].strip() or '\n' in config[k]:raise ValueError(f'{k}: use a single nonempty line.')
    with ZipFile(args.template) as z:files={k:z.read(k) for k in z.namelist()}
    for i in range(1,4):
        path=f'ppt/slides/slide{i}.xml';root=E.fromstring(files[path])
        put(get(root,'!! TITLE'),[config['title']]);put(get(root,'!! SUBTITLE'),[config['subtitle']])
        max_span=948 if i==3 else 918
        spacing=min(94,max_span/max(1,len(cols)-1))
        start=640+spacing*(len(cols)-1)/2
        for j in range(22):
            obj=get(root,f'!! VERSE-{j:02d}')
            if j>=len(cols):
                obj.getparent().remove(obj);continue
            put(obj,list(cols[j]))
            step=28.5 if i==3 else 27
            mid=417 if i==3 else 465
            h=len(cols[j])*step+6
            xf=obj.find(q(P,'spPr')).find(q(A,'xfrm'));off=xf.find(q(A,'off'));ext=xf.find(q(A,'ext'))
            off.set('x',str(round((start-spacing*j-25)*9525)))
            off.set('y',str(round((mid-h/2)*9525)))
            ext.set('cy',str(round(h*9525)))
        files[path]=E.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
    with ZipFile(args.output,'w',ZIP_DEFLATED) as z:
        for k,v in files.items():z.writestr(k,v)
if __name__=='__main__':main()
