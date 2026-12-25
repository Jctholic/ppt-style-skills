#!/usr/bin/env python3
"""Change the single group photo and the five native camera focus states."""
import argparse, io, json, math
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image, ImageOps
from lxml import etree as E
P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
M='http://schemas.microsoft.com/office/powerpoint/2015/09/main'
NS={'p':P,'a':A,'m':M}
W,H=1280,720
EMU=9525
def clamp(v,a,b):return max(a,min(v,b))
def one(r,q,**kw):
    found=r.xpath(q,namespaces=NS,**kw)
    if len(found)!=1:raise ValueError(f'Expected one {q} got {len(found)}')
    return found[0]
def rect(obj,x,y,w=None,h=None):
    tr=one(obj,'./p:spPr/a:xfrm');off=one(tr,'./a:off');ext=one(tr,'./a:ext')
    off.set('x',str(round(x*EMU)));off.set('y',str(round(y*EMU)))
    if w is not None:ext.set('cx',str(round(w*EMU)));ext.set('cy',str(round(h*EMU)))
def offset(obj,dx,dy):
    off=one(obj,'./p:spPr/a:xfrm/a:off')
    off.set('x',str(round(int(off.get('x'))+dx*EMU)))
    off.set('y',str(round(int(off.get('y'))+dy*EMU)))
def shape(r,name):
    return one(r,'.//p:sp[p:nvSpPr/p:cNvPr[@name=$name]]',name=name)
def set_text(obj,lines):
    runs=obj.xpath('.//a:t',namespaces=NS)
    if len(runs)!=len(lines):raise ValueError('Template text run count changed')
    for run,txt in zip(runs,lines):run.text=txt
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('photo',type=Path);ap.add_argument('profiles',type=Path);ap.add_argument('output',type=Path)
    ap.add_argument('--template',type=Path,default=Path(__file__).resolve().parents[1]/'assets/template.pptx')
    args=ap.parse_args()
    if args.output.exists():ap.error('Output already exists')
    people=json.loads(args.profiles.read_text(encoding='utf-8')).get('people')
    if not isinstance(people,list) or len(people)!=5:ap.error('people must have exactly five profiles')
    for j,d in enumerate(people):
        if not isinstance(d.get('name'),str) or not isinstance(d.get('role'),str):ap.error(f'person {j}: name and role required')
        desc=d.get('description')
        if not isinstance(desc,list) or len(desc)!=3 or any(not isinstance(x,str) for x in desc):ap.error(f'person {j}: exactly three description lines')
        focus=d.get('focus')
        if not isinstance(focus,list) or len(focus)!=2 or not all(isinstance(x,(int,float)) and math.isfinite(x) and 0<=x<=1 for x in focus):ap.error(f'person {j}: focus must be [0–1,0–1]')
        if not isinstance(d.get('zoom',2.1),(float,int)) or not 1.25<=d.get('zoom',2.1)<=3:ap.error(f'person {j}: zoom must be 1.25–3')
        if d.get('card','left') not in ('left','right'):ap.error(f'person {j}: card must be left or right')
    im=ImageOps.exif_transpose(Image.open(args.photo)).convert('RGB')
    im=ImageOps.fit(im,(1600,900),method=Image.Resampling.LANCZOS);buf=io.BytesIO();im.save(buf,format='JPEG',quality=84,optimize=True)
    with ZipFile(args.template) as z:fs={k:z.read(k) for k in z.namelist()}
    media=[k for k in fs if k.startswith('ppt/media/')]
    if len(media)!=1 or not media[0].endswith(('.jpeg','.jpg')):raise ValueError('Template must have one shared JPEG')
    fs[media[0]]=buf.getvalue()
    for j,d in enumerate(people):
        k=f'ppt/slides/slide{j+2}.xml';r=E.fromstring(fs[k]);z=d.get('zoom',2.1)
        sx,sy=d['focus'][0]*W,d['focus'][1]*H;side=d.get('card','left')
        tx=750 if side=='left' else 520;ty=330
        x=clamp(tx-sx*z,W-W*z,0);y=clamp(ty-sy*z,H-H*z,0)
        cx=x+sx*z;cy=y+sy*z
        rect(one(r,'.//p:pic'),x,y,W*z,H*z)
        fw,fh=475,514
        rect(shape(r,'!! Focus brackets'),clamp(cx-fw/2,22,W-fw-22),clamp(cy-fh/2,33,H-fh-33),fw,fh)
        card=shape(r,'!! Translucent card');off=one(card,'./p:spPr/a:xfrm/a:off')
        nx=47 if side=='left' else 892;ny=350;dx=nx-int(off.get('x'))/EMU;dy=ny-int(off.get('y'))/EMU
        for name in ['!! Translucent card',f'Person {j} name',f'Person {j} role background',f'Person {j} role',f'Person {j} introduction']:
            offset(shape(r,name),dx,dy)
        for key,lines in [('name',[d['name']]),('role',[d['role']]),('introduction',d['description'])]:set_text(shape(r,f'Person {j} {key}'),lines)
        if len(r.xpath('.//m:morph',namespaces=NS))!=1:raise ValueError('Missing Morph on focus slide')
        fs[k]=E.tostring(r,encoding='UTF-8',standalone=True,xml_declaration=True)
    for key in list(fs):
        if key.startswith('ppt/notesSlides/notesSlide') and key.endswith('.xml'):
            notes=E.fromstring(fs[key])
            for t in notes.iter('{*}t'):
                if t.text:
                    t.text=t.text.replace('模板合照由 AI 生成，展示虚构的森林考察队。','原模板配图为虚构动物团队，当前合照已替换。')
                    t.text=t.text.replace('角色与故事均为虚构。','人物资料已按本次输入更新。')
            fs[key]=E.tostring(notes,encoding='UTF-8',standalone=True,xml_declaration=True)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(args.output,'w',ZIP_DEFLATED) as z:
        for k,b in fs.items():z.writestr(k,b)
if __name__=='__main__':main()
