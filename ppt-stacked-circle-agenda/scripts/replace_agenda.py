#!/usr/bin/env python3
"""Replace both palettes' agenda words and optionally their colors."""
import argparse,json,re
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree as E
P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
M='http://schemas.microsoft.com/office/powerpoint/2015/09/main'
N={'p':P,'a':A,'m':M}
def one(o,q,**kw):
    f=o.xpath(q,namespaces=N,**kw)
    if len(f)!=1:raise ValueError(f'Expected one {q}; got {len(f)}')
    return f[0]
def shape(r,name):return one(r,'.//p:sp[p:nvSpPr/p:cNvPr[@name=$n]]',n=name)
def text(r,name,lines):
    runs=shape(r,name).xpath('.//a:t',namespaces=N)
    if len(runs)!=len(lines):raise ValueError('Template text changed for '+name)
    for el,v in zip(runs,lines):el.text=v
def rgb(s):
    if not isinstance(s,str) or not re.fullmatch(r'#?[0-9a-fA-F]{6}',s):raise ValueError('Expected RGB hex color')
    return s.lstrip('#').upper()
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('config',type=Path);ap.add_argument('output',type=Path)
    ap.add_argument('--template',type=Path,default=Path(__file__).resolve().parents[1]/'assets/template.pptx')
    args=ap.parse_args()
    if args.output.exists():ap.error('Output already exists')
    c=json.loads(args.config.read_text(encoding='utf-8'))
    topics=c.get('topics');heading=c.get('heading','CONTENT')
    if not isinstance(heading,str) or not heading.strip():ap.error('heading must be a nonempty string')
    if not isinstance(topics,list) or len(topics)!=4 or any(not isinstance(t,list) or len(t)!=2 or any(not isinstance(v,str) or not v.strip() for v in t) for t in topics):ap.error('topics must contain four pairs of nonempty lines')
    for n in ('purple','blue'):
        if n in c:
            d=c[n]
            if not isinstance(d.get('circles'),list) or len(d['circles'])!=5:ap.error(f'{n}.circles must contain five colors')
            d['circles']=[rgb(v) for v in d['circles']];d['background']=rgb(d['background'])
    with ZipFile(args.template) as z:fs={k:z.read(k) for k in z.namelist()}
    for i in range(1,5):
        k=f'ppt/slides/slide{i}.xml';r=E.fromstring(fs[k]);theme='Purple' if i<=2 else 'Blue'
        text(r,f'!! CONTENT {theme}',[heading])
        for j,t in enumerate(topics):text(r,f'!! Topic {j} {theme}',t)
        if theme.lower() in c:
            d=c[theme.lower()]
            one(r,'./p:cSld/p:bg/p:bgPr/a:solidFill/a:srgbClr').set('val',d['background'])
            for j,v in enumerate(d['circles']):
                one(shape(r,f'!! Circle {j} {theme}'),'./p:spPr/a:solidFill/a:srgbClr').set('val',v)
        if len(r.xpath('.//a:outerShdw',namespaces=N))!=5:raise ValueError('Missing circle shadows')
        if i%2==0 and len(r.xpath('.//m:morph',namespaces=N))!=1:raise ValueError('Missing Morph')
        fs[k]=E.tostring(r,encoding='UTF-8',standalone=True,xml_declaration=True)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(args.output,'w',ZIP_DEFLATED) as z:
        for k,b in fs.items():z.writestr(k,b)
if __name__=='__main__':main()
