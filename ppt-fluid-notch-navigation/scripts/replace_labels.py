#!/usr/bin/env python3
"""Replace shared labels and page headings without changing navigation/motion."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree import ElementTree as ET
import re
A='http://schemas.openxmlformats.org/drawingml/2006/main'
P='http://schemas.openxmlformats.org/presentationml/2006/main'
N={'a':A,'p':P}
def replace_shape_text(source, name, value):
    # Preserve all OOXML namespaces, ignorable-prefix declarations and unknown extensions.
    # Locate the exact shape by its cNvPr name; modify only the text node.
    tag = re.compile(rb'<p:sp(?:\s[^>]*)?>.*?</p:sp>',re.S)
    from xml.sax.saxutils import escape
    target = f'name="{name}"'.encode()
    count=0
    def sub(m):
        nonlocal count
        block=m.group()
        if target not in block:
            return block
        count+=1
        new,n=re.subn(rb'(<a:t(?:\s[^>]*)?>)[^<]*(</a:t>)',
                      lambda v:v.group(1)+escape(value).encode()+v.group(2),block,count=1)
        if n!=1: raise ValueError('Missing editable text: '+name)
        return new
    source=tag.sub(sub,source)
    if count!=1:raise ValueError(f'Expected exactly one shape {name}, got {count}')
    return source
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('config',type=Path)
    ap.add_argument('output',type=Path)
    ap.add_argument('--template',type=Path,default=Path(__file__).resolve().parents[1]/'assets/template.pptx')
    args=ap.parse_args()
    cfg=json.loads(args.config.read_text(encoding='utf-8'))
    for k in ['labels','titles']:
        if not isinstance(cfg.get(k),list) or len(cfg[k])!=5 or any(not isinstance(v,str) or not v.strip() or '\n' in v or '\r' in v for v in cfg[k]):
            ap.error(f'{k} must contain exactly five non-empty single-line strings')
    if args.template.resolve()==args.output.resolve():ap.error('Output must differ from the template')
    if args.output.exists():ap.error('Output already exists')
    with ZipFile(args.template) as z:
        blobs={k:z.read(k) for k in z.namelist()}
    for i in range(5):
        k=f'ppt/slides/slide{i+1}.xml'
        b=blobs[k]
        for j in range(5):
            b=replace_shape_text(b,f'!! Nav label {j}',cfg['labels'][j])
        b=replace_shape_text(b,f'P{i}|header text',f'{i+1:02d}  {cfg["titles"][i]}')
        root=ET.fromstring(b)
        if len(root.findall('.//a:hlinkClick',N))!=5:raise ValueError(f'Unexpected hyperlink count on page {i+1}')
        blobs[k]=b
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(args.output,'w',ZIP_DEFLATED) as z:
        for k,b in blobs.items():z.writestr(k,b)
if __name__=='__main__':main()
