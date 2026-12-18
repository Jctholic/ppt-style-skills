#!/usr/bin/env python3
"""Replace eight timeline entries while preserving the native motion and shape IDs."""
import argparse, json, re
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as E
NS={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
def set_text(r,name,lines):
    shapes=r.xpath('.//p:sp[p:nvSpPr/p:cNvPr[@name=$name]]',namespaces=NS,name=name)
    if len(shapes)!=1:
        raise ValueError(f'Missing or ambiguous shape: {name}')
    ps=shapes[0].xpath('./p:txBody/a:p',namespaces=NS)
    if len(ps)!=len(lines):
        raise ValueError(f'Unexpected paragraph count: {name}')
    for p,line in zip(ps,lines):
        ts=p.xpath('.//a:t',namespaces=NS)
        if not ts:raise ValueError(f'Missing text run: {name}')
        ts[0].text=line
        for t in ts[1:]:t.text=''
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('template',type=Path);p.add_argument('json',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args()
    if a.template.resolve()==a.output.resolve() or a.output.exists():p.error('Choose a new output file.')
    entries=json.loads(a.json.read_text(encoding='utf-8'))
    if not isinstance(entries,list) or len(entries)!=8:p.error('Exactly 8 entries required.')
    for e in entries:
        if not isinstance(e,dict) or not isinstance(e.get('year'),str) or not re.fullmatch(r'[0-9]{4}',e['year']) or not isinstance(e.get('title'),str) or not e['title'].strip() or not isinstance(e.get('body'),list) or len(e['body'])!=3 or not all(isinstance(s,str) and s.strip() and '\n' not in s for s in e['body']):p.error('Each entry needs year, title and three body lines.')
    if any(entries[i]['year']>=entries[i+1]['year'] for i in range(7)):p.error('Years must be strictly increasing.')
    with ZipFile(a.template) as z:files={n:z.read(n) for n in z.namelist()}
    for i in range(8):
        k=f'ppt/slides/slide{i+1}.xml';r=E.fromstring(files[k])
        r.xpath('./p:cSld',namespaces=NS)[0].set('name',entries[i]['year']+' · '+entries[i]['title'])
        for j,e in enumerate(entries):
            for key,lines in [('wheel-year',[e['year']]),('card-year',[e['year']]),('card-title',[e['title']]),('card-body',e['body'])]:
                set_text(r,f'{key}-{j}',lines)
        files[k]=E.tostring(r,encoding='UTF-8',xml_declaration=True,standalone=True)
    with ZipFile(a.output,'w',ZIP_DEFLATED) as z:
        for k,v in files.items():z.writestr(k,v)
    with ZipFile(a.output) as z:
        if z.testzip():raise ValueError('Invalid output ZIP')
if __name__=='__main__':main()
