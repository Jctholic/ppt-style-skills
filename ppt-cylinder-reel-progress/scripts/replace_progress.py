#!/usr/bin/env python3
"""Update the five progress states while preserving native object identity."""
import argparse,json
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree as E
P='http://schemas.openxmlformats.org/presentationml/2006/main';A='http://schemas.openxmlformats.org/drawingml/2006/main'
N={'p':P,'a':A}
def q(u,k):return '{'+u+'}'+k
def xp(r,sel,**kw):return r.xpath(sel,namespaces=N,**kw)
def xml(r):return E.tostring(r,encoding='UTF-8',xml_declaration=True,standalone=True)
def shape(r,name):
    s=xp(r,'.//p:sp[p:nvSpPr/p:cNvPr[@name=$name]]',name=name)
    if len(s)!=1:raise ValueError(f'Ambiguous/missing {name}')
    return s[0]
def set_text(s,lines):
    body=xp(s,'./p:txBody')[0];paras=xp(body,'./a:p')
    if not paras:raise ValueError('Missing paragraph')
    template=deepcopy(paras[0])
    for p in paras:body.remove(p)
    for line in lines:
        p=deepcopy(template);ts=xp(p,'.//a:t');ts[0].text=line
        for t in ts[1:]:t.text=''
        body.append(p)
def set_y(s,y,h=None):
    off,ext=xp(s,'./p:spPr/a:xfrm/a:off|./p:spPr/a:xfrm/a:ext')
    off.set('y',str(round(y*9525)))
    if h is not None:ext.set('cy',str(round(h*9525)))
def rebuild_column_path(s,h):
    path=xp(s,'./p:spPr/a:custGeom/a:pathLst/a:path')[0];H=round(h*100);W=7800;R=min(850,H*.7);path.set('h',str(H))
    for child in list(path):path.remove(child)
    def pts(tag,coords=()):
        e=E.SubElement(path,q(A,tag))
        for x,y in coords:E.SubElement(e,q(A,'pt'),x=str(round(x)),y=str(round(y)))
    pts('moveTo',[(0,0)]);pts('lnTo',[(W,0)]);pts('lnTo',[(W,H-R)])
    pts('cubicBezTo',[(W,H-R*.25),(W*.77,H),(W*.5,H)])
    pts('cubicBezTo',[(W*.23,H),(0,H-R*.25),(0,H-R)])
    pts('lnTo',[(0,0)]);pts('close')
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('template',type=Path);p.add_argument('config',type=Path);p.add_argument('output',type=Path);args=p.parse_args()
    if args.output.exists() or args.output.resolve()==args.template.resolve():p.error('Choose a new output file.')
    data=json.loads(args.config.read_text(encoding='utf-8'));entries=data.get('stages');heading=data.get('heading')
    if not isinstance(heading,str) or not heading.strip() or not isinstance(entries,list) or len(entries)!=5:p.error('Provide a heading and exactly 5 stages.')
    for e in entries:
        if not isinstance(e,dict) or type(e.get('value'))!=int or not 0<=e['value']<=99 or not all(isinstance(e.get(k),str) and e[k].strip() for k in ('label','title')) or not isinstance(e.get('body'),list) or not 1<=len(e['body'])<=4 or not all(isinstance(v,str) and v.strip() and '\n' not in v for v in e['body']):p.error('Each stage requires value 0–99, label, title and 1–4 body lines.')
    with ZipFile(args.template) as z:files={n:z.read(n) for n in z.namelist()}
    for i in range(6):
        k=f'ppt/slides/slide{i+1}.xml';r=E.fromstring(files[k]);now=0 if i==0 else entries[i-1]['value'];idx=max(i-1,0);e=entries[idx]
        set_text(shape(r,'!! Title'),[heading])
        for j,d in enumerate(entries):
            h=max(4,round(425*d['value']/100)) if j<i else 4;top=584-h
            bar=shape(r,f'!! Bar body {j}');set_y(bar,top,h);rebuild_column_path(bar,h)
            set_y(shape(r,f'!! Bar cap {j}'),top-9)
            label=shape(r,f'!! Percentage {j}');set_y(label,top-42);set_text(label,[f"{d['value']}%"])
            set_text(shape(r,f'!! Quarter label {j}'),[d['label']])
        for reel,digit in enumerate((now//10,now%10)):
            g=xp(r,'.//p:grpSp[p:nvGrpSpPr/p:cNvPr[@name=$name]]',name=f'!! Digit strip {reel}')
            assert len(g)==1
            off=xp(g[0],'./p:grpSpPr/a:xfrm/a:off')[0];off.set('y',str((108-220*digit)*9525))
        set_text(shape(r,f'quarter-tag {idx}'),[e['label']])
        set_text(shape(r,f'section-title {idx}'),[e['title']])
        set_text(shape(r,f'section-body {idx}'),e['body'])
        set_text(shape(r,f'section-result {idx}'),[f"完成率：{e['value']}%"])
        files[k]=xml(r)
        note=f'ppt/notesSlides/notesSlide{i+1}.xml'
        if note in files:
            n=E.fromstring(files[note])
            for t in xp(n,'.//a:t'):
                if t.text:t.text=t.text.replace('数字和文案为演示示例。','原模板中的数字和文案为演示示例。')
                if t.text and '示例实际 512 吨' in t.text:t.text='本次数据：'+'；'.join(f"{d['label']} {d['value']}%" for d in entries)+'。请核对各阶段完成率的统计口径。'
            files[note]=xml(n)
    with ZipFile(args.output,'w',ZIP_DEFLATED) as z:
        for k,v in files.items():z.writestr(k,v)
    with ZipFile(args.output) as z:
        if z.testzip():raise ValueError('Invalid package.')
if __name__=='__main__':main()
