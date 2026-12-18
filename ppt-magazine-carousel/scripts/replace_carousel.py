#!/usr/bin/env python3
"""Replace six scenes, synchronized thumbnails, window crops and text in P0082."""
import argparse
from copy import deepcopy
from io import BytesIO
import json
from pathlib import Path
import posixpath
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as E
from PIL import Image, ImageOps

P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
N={'p':P,'a':A,'r':R}
def xp(o,sel,**kw): return o.xpath(sel,namespaces=N,**kw)
def xml(r): return E.tostring(r,encoding='UTF-8',standalone=True,xml_declaration=True)
def shape(r,name):
    matches=xp(r,'.//p:pic[p:nvPicPr/p:cNvPr[@name=$n]]|.//p:sp[p:nvSpPr/p:cNvPr[@name=$n]]',n=name)
    if len(matches)!=1: raise ValueError(f'Missing or ambiguous shape {name}')
    return matches[0]
def jpg(im,quality=89):
    f=BytesIO();im.save(f,'JPEG',quality=quality,optimize=True);return f.getvalue()
def media(r,rels,name):
    rid=xp(shape(r,name),'.//a:blip/@r:embed')
    if len(rid)!=1: raise ValueError(f'Unexpected image relationship: {name}')
    targets=[rel.get('Target') for rel in rels if rel.get('Id')==rid[0]]
    if len(targets)!=1:raise ValueError(f'Unexpected image target: {rid[0]}')
    target=targets[0];target=target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join('ppt/slides',target))
    if not target.startswith('ppt/media/'): raise ValueError(f'Unexpected target {target}')
    return target
def replace_text(r,name,lines):
    tx=xp(shape(r,name),'./p:txBody')[0];ps=xp(tx,'./a:p')
    if not ps:raise ValueError(f'No text paragraphs: {name}')
    style=deepcopy(ps[0])
    for p in ps:tx.remove(p)
    for line in lines:
        p=deepcopy(style);ts=xp(p,'.//a:t')
        if not ts:raise ValueError(f'No text run: {name}')
        ts[0].text=line
        for t in ts[1:]:t.text=''
        tx.append(p)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('template',type=Path);ap.add_argument('config',type=Path);ap.add_argument('output',type=Path);args=ap.parse_args()
    if args.output.exists() or args.template.resolve()==args.output.resolve():ap.error('Use a new output file.')
    entries=json.loads(args.config.read_text(encoding='utf-8'))
    if not isinstance(entries,list) or len(entries)!=6:ap.error('Exactly six scenes required.')
    scenes=[];thumbs=[]
    for e in entries:
        if not isinstance(e,dict) or not isinstance(e.get('title'),str) or not e['title'].strip() or not isinstance(e.get('image'),str) or not isinstance(e.get('body'),list) or not 1<=len(e['body'])<=7 or not all(isinstance(s,str) and s.strip() and '\n' not in s for s in e['body']):ap.error('Every scene needs image, title and 1–7 body lines.')
        focus=e.get('focus',.72)
        if not isinstance(focus,(float,int)) or not 0<=focus<=1:ap.error('Focus must be between 0 and 1.')
        with Image.open(args.config.parent/e['image']) as im:
            im=ImageOps.fit(ImageOps.exif_transpose(im).convert('RGB'),(1280,720),Image.Resampling.LANCZOS)
        scenes.append(im);x=round((1280-720)*focus);thumbs.append(jpg(im.crop((x,0,x+720,720)).resize((224,224),Image.Resampling.LANCZOS),87))
    with ZipFile(args.template) as z:files={n:z.read(n) for n in z.namelist()}
    replacements={}
    def assign(target,data):
        if target not in files:raise ValueError(f'Missing media part: {target}')
        if target in replacements and replacements[target]!=data:raise ValueError(f'Conflicting image replacement: {target}')
        replacements[target]=data
    for i,e in enumerate(entries):
        k=f'ppt/slides/slide{i+1}.xml';r=E.fromstring(files[k])
        rels=E.fromstring(files[f'ppt/slides/_rels/slide{i+1}.xml.rels'])
        assign(media(r,rels,'!! Scene background'),jpg(scenes[i]))
        for j in range(6):assign(media(r,rels,f'!! Thumbnail {j}'),thumbs[j])
        for j in range(5):
            name=f'!! Light-window {j}';s=shape(r,name)
            off,ext=xp(s,'./p:spPr/a:xfrm/a:off|./p:spPr/a:xfrm/a:ext')
            x,y,w,h=(int(v)/9525 for v in (off.get('x'),off.get('y'),ext.get('cx'),ext.get('cy')))
            crop=scenes[i].crop(tuple(map(round,(x,y,x+w,y+h))))
            assign(media(r,rels,name),jpg(crop,91))
        replace_text(r,f'title-{i}',[e['title']]);replace_text(r,f'body-{i}',e['body'])
        xp(r,'./p:cSld')[0].set('name',e['title']);files[k]=xml(r)
        note=f'ppt/notesSlides/notesSlide{i+1}.xml'
        if note in files:
            rn=E.fromstring(files[note])
            for t in xp(rn,'.//a:t'):
                if t.text and '照片为 AI 生成的旅行主题示意图' in t.text:t.text='场景图片及简介已替换为本次提供的内容；请根据素材来源补充图注。'
            files[note]=xml(rn)
    files.update(replacements)
    with ZipFile(args.output,'w',ZIP_DEFLATED) as z:
        for k,v in files.items():z.writestr(k,v)
    with ZipFile(args.output) as z:
        if z.testzip():raise ValueError('Failed ZIP integrity check')
if __name__=='__main__':main()
