#!/usr/bin/env python3
"""Replace six carousel topics, their backgrounds and shared card pictures."""
import argparse,io,json,posixpath
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree as E
from PIL import Image,ImageEnhance,ImageOps
P='http://schemas.openxmlformats.org/presentationml/2006/main';A='http://schemas.openxmlformats.org/drawingml/2006/main';R='http://schemas.openxmlformats.org/officeDocument/2006/relationships';M='http://schemas.microsoft.com/office/powerpoint/2015/09/main'
N={'p':P,'a':A,'r':R,'m':M}
def one(o,q,**kw):
    found=o.xpath(q,namespaces=N,**kw)
    if len(found)!=1:raise ValueError(f'Expected one {q}, got {len(found)}')
    return found[0]
def text(r,name,value):
    ob=one(r,'.//p:sp[p:nvSpPr/p:cNvPr[@name=$name]]',name=name)
    one(ob,'.//a:t').text=value
def encode_image(path,size,quality,brightness=1):
    im=ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    im=ImageOps.fit(im,size,Image.Resampling.LANCZOS)
    if brightness!=1:im=ImageEnhance.Brightness(im).enhance(brightness)
    b=io.BytesIO();im.save(b,format='JPEG',quality=quality,optimize=True)
    return b.getvalue()
def media_path(blip,rel):
    rid=blip.get('{'+R+'}embed')
    t=next(el.get('Target') for el in rel if el.get('Id')==rid)
    return t.lstrip('/') if t.startswith('/') else posixpath.normpath(posixpath.join('ppt/slides',t))
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('config',type=Path);ap.add_argument('output',type=Path)
    ap.add_argument('--template',type=Path,default=Path(__file__).resolve().parents[1]/'assets/template.pptx')
    args=ap.parse_args()
    if args.output.exists():ap.error('Output already exists')
    items=json.loads(args.config.read_text(encoding='utf-8')).get('items')
    if not isinstance(items,list) or len(items)!=6:ap.error('Exactly six items required')
    backgrounds=[];cards=[]
    for j,it in enumerate(items):
        for k in ['title','label','body']:
            if not isinstance(it.get(k),str) or not it[k].strip() or '\n' in it[k] or '\r' in it[k]:ap.error(f'Item {j+1}: {k} must be one nonempty string')
        bg=it.get('background') or it.get('image');card=it.get('card') or it.get('image')
        if not bg or not card:ap.error(f'Item {j+1}: supply image, or background and card')
        backgrounds.append(encode_image(args.config.parent/bg,(1152,648),76,.48))
        cards.append(encode_image(args.config.parent/card,(300,400),86))
    with ZipFile(args.template) as z:fs={k:z.read(k) for k in z.namelist()}
    replaced={}
    for i,it in enumerate(items):
        k=f'ppt/slides/slide{i+1}.xml';r=E.fromstring(fs[k]);rel=E.fromstring(fs[f'ppt/slides/_rels/slide{i+1}.xml.rels'])
        for label,field in [('Title','title'),('Label','label'),('Body','body')]:text(r,f'{label} {i}',it[field])
        bp=media_path(one(r,'./p:cSld/p:bg/p:bgPr/a:blipFill/a:blip'),rel);replaced[bp]=backgrounds[i]
        for j in range(4):
            c=(i+j)%6
            ob=one(r,'.//p:pic[p:nvPicPr/p:cNvPr[@name=$name]]',name=f'!! Card {c}')
            mp=media_path(one(ob,'./p:blipFill/a:blip'),rel)
            if mp in replaced and replaced[mp]!=cards[c]:raise ValueError('Unexpected shared image conflict')
            replaced[mp]=cards[c]
        if len(r.xpath('.//a:hlinkClick',namespaces=N))!=11 or len(r.xpath('.//m:morph',namespaces=N))!=1:raise ValueError('Template navigation mismatch')
        fs[k]=E.tostring(r,encoding='UTF-8',standalone=True,xml_declaration=True)
    if len(replaced)!=12 or not all(k in fs and k.lower().endswith(('.jpg','.jpeg')) for k in replaced):raise ValueError('Expected six shared card and six background JPEG parts')
    fs.update(replaced)
    for key in list(fs):
        if key.startswith('ppt/notesSlides/notesSlide') and key.endswith('.xml'):
            notes=E.fromstring(fs[key])
            for t in notes.iter('{*}t'):
                if t.text:
                    t.text=t.text.replace('示例风景为 AI 生成的旅行插图，不是实拍。','原模板使用 AI 生成的旅行插图，当前图片已替换。')
            fs[key]=E.tostring(notes,encoding='UTF-8',standalone=True,xml_declaration=True)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(args.output,'w',ZIP_DEFLATED) as z:
        for k,b in fs.items():z.writestr(k,b)
if __name__=='__main__':main()
