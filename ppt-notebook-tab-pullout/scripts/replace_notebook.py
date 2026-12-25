#!/usr/bin/env python3
"""Replace notebook content while preserving labels, page groups, and native timing."""
import argparse,io,json,posixpath
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from PIL import Image,ImageOps
from lxml import etree as E
P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
N={'p':P,'a':A,'r':R}
def one(o,q,**kw):
    f=o.xpath(q,namespaces=N,**kw)
    if len(f)!=1:raise ValueError(f'Expected one {q}, found {len(f)}')
    return f[0]
def shape(r,name):return one(r,'.//p:sp[p:nvSpPr/p:cNvPr[@name=$name]]',name=name)
def text(r,name,lines):
    runs=shape(r,name).xpath('.//a:t',namespaces=N)
    if len(runs)!=len(lines):raise ValueError('Unexpected template runs '+name)
    for el,value in zip(runs,lines):el.text=value
def write(r):return E.tostring(r,encoding='UTF-8',standalone=True,xml_declaration=True)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('config',type=Path);ap.add_argument('output',type=Path)
    ap.add_argument('--template',type=Path,default=Path(__file__).resolve().parents[1]/'assets/template.pptx')
    args=ap.parse_args()
    if args.output.exists():ap.error('Output already exists')
    items=json.loads(args.config.read_text(encoding='utf-8')).get('items')
    if not isinstance(items,list) or len(items)!=6:ap.error('Exactly six items required')
    for j,item in enumerate(items):
        for k in ['tab','name','role']:
            if not isinstance(item.get(k),str) or not item[k].strip():ap.error(f'Item {j+1}: {k} required')
        for k,l in [('overview',3),('details',9)]:
            v=item.get(k)
            if not isinstance(v,list) or len(v)!=l or any(not isinstance(x,str) or '\n' in x or '\r' in x for x in v):
                ap.error(f'Item {j+1}: {k} needs exactly {l} single-line strings')
    with ZipFile(args.template) as z:fs={k:z.read(k) for k in z.namelist()}
    for i in range(1,8):
        k=f'ppt/slides/slide{i}.xml';r=E.fromstring(fs[k])
        for j,item in enumerate(items):text(r,f'TAB {j} label',[item['tab']])
        if i==1:
            starts=[];dt=0
            for j,item in enumerate(items):
                text(r,f'NOTE {j}',item['overview']);starts.append(dt)
                dt+=700+20*sum(map(len,item['overview']))+100
            # Update six motion and six letter entrance starts but leave other timing untouched.
            motions=r.xpath('.//p:cTn[@presetClass="path"]',namespaces=N)
            letters=r.xpath('.//p:cTn[p:iterate[@type="lt"]]',namespaces=N)
            if len(motions)!=6 or len(letters)!=6:raise ValueError('Template animation mismatch')
            for j in range(6):
                one(motions[j],'./p:stCondLst/p:cond').set('delay',str(starts[j]))
                one(letters[j],'./p:stCondLst/p:cond').set('delay',str(starts[j]+700))
        else:
            item=items[i-2]
            text(r,'Profile name',[item['name']]);text(r,'Profile role',[item['role']])
            for j,value in enumerate(item['details']):text(r,f'DETAIL {j}',[value])
            if item.get('image'):
                rid=one(r,'.//p:pic/p:blipFill/a:blip').get('{'+R+'}embed')
                rel=E.fromstring(fs[f'ppt/slides/_rels/slide{i}.xml.rels'])
                target=next(el.get('Target') for el in rel if el.get('Id')==rid)
                target=target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join('ppt/slides',target))
                if target not in fs or not target.lower().endswith(('.jpeg','.jpg')):raise ValueError('Expected JPEG photo relationship')
                photo=ImageOps.exif_transpose(Image.open(args.config.parent/item['image'])).convert('RGB')
                photo=ImageOps.fit(photo,(420,420),Image.Resampling.LANCZOS)
                b=io.BytesIO();photo.save(b,format='JPEG',quality=83,optimize=True);fs[target]=b.getvalue()
        fs[k]=write(r)
    for key in list(fs):
        if key.startswith('ppt/notesSlides/notesSlide') and key.endswith('.xml'):
            notes=E.fromstring(fs[key])
            for t in notes.iter('{*}t'):
                if t.text:
                    t.text=t.text.replace('模板头像由 AI 生成。六位考察队员和课堂故事均为虚构。','原模板人物为虚构示例，当前教学内容已更新。')
            fs[key]=E.tostring(notes,encoding='UTF-8',standalone=True,xml_declaration=True)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(args.output,'w',ZIP_DEFLATED) as z:
        for k,b in fs.items():z.writestr(k,b)
if __name__=='__main__':main()
