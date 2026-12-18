#!/usr/bin/env python3
"""Customize backgrounds, focus coordinates, true source crop and editable cards."""
import argparse,io,json,posixpath,zipfile
from pathlib import Path
from PIL import Image,ImageOps
from lxml import etree as E
P='http://schemas.openxmlformats.org/presentationml/2006/main';A='http://schemas.openxmlformats.org/drawingml/2006/main';R='http://schemas.openxmlformats.org/officeDocument/2006/relationships';N={'p':P,'a':A,'r':R};U=9525
DEFAULT_CENTERS=[(235,190),(325,492),(690,430),(1010,402),(235,175),(390,290),(610,355),(956,418)]
def xp(o,q):return o.xpath(q,namespaces=N)
def enc(o):return E.tostring(o,encoding='UTF-8',xml_declaration=True,standalone=True)
def img(path):
    im=ImageOps.fit(ImageOps.exif_transpose(Image.open(path)).convert('RGB'),(1600,900),method=Image.Resampling.LANCZOS)
    f=io.BytesIO();im.save(f,format='JPEG',quality=92,subsampling=0,optimize=True);return f.getvalue()
def set_text(o,text):
    ts=xp(o,'.//a:t');ts[0].text=text
    for t in ts[1:]:t.text=''
def shift(o,dx,dy):
    o.set('x',str(round(int(o.get('x'))+dx*U)));o.set('y',str(round(int(o.get('y'))+dy*U)))
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('config',type=Path);ap.add_argument('output',type=Path);a=ap.parse_args()
    cfg=json.loads(a.config.read_text(encoding='utf8'));root=a.config.resolve().parent
    centers=cfg.get('centers',DEFAULT_CENTERS);zoom=float(cfg.get('zoom',1.55))
    if len(centers)!=8 or any(len(c)!=2 or not 174<=c[0]<=1106 or not 174<=c[1]<=546 for c in centers):raise ValueError('provide 8 lens centers within x=174..1106 y=174..546')
    if not 1.05<=zoom<=3.0:raise ValueError('zoom must be in 1.05..3.0')
    images=cfg.get('images');cards=cfg.get('cards')
    if images is not None and len(images)!=2:raise ValueError('images must contain two paths')
    if cards is not None and len(cards)!=4:raise ValueError('cards must contain four objects')
    template=Path(__file__).resolve().parents[1]/'assets/template.pptx'
    with zipfile.ZipFile(template) as z:files={k:z.read(k) for k in z.namelist()}
    replacements={}
    for i,(cx,cy) in enumerate(centers):
        k=f'ppt/slides/slide{i+1}.xml';s=E.fromstring(files[k]);rels=E.fromstring(files[f'ppt/slides/_rels/slide{i+1}.xml.rels']);rmap={q.get('Id'):q.get('Target') for q in rels}
        g=xp(s,'//p:grpSp[p:nvGrpSpPr/p:cNvPr[@name="!! MAGNIFIER FRAME"]]')[0]
        off=xp(g,'./p:grpSpPr/a:xfrm/a:off')[0]
        shift(off,cx-DEFAULT_CENTERS[i][0],cy-DEFAULT_CENTERS[i][1])
        pic=xp(g,'.//p:pic[p:nvPicPr/p:cNvPr[@name="!! LENS VIEW"]]')[0]
        rect=xp(pic,'.//a:srcRect')[0];d=332/zoom
        for n,val in {'l':(cx-d/2)/1280,'r':(1280-cx-d/2)/1280,'t':(cy-d/2)/720,'b':(720-cy-d/2)/720}.items():rect.set(n,str(round(100000*val)))
        if images:
            bg=xp(s,'./p:cSld/p:spTree/p:pic')[0]
            rel=rmap[xp(bg,'.//a:blip/@r:embed')[0]];target=rel.lstrip('/') if rel.startswith('/') else posixpath.normpath(posixpath.join('ppt/slides',rel))
            if target not in replacements:replacements[target]=img(root/images[i//4])
        if cards and i<4:
            card=cards[i];shapes=xp(s,'./p:cSld/p:spTree/p:sp')
            byname={xp(o,'./*/p:cNvPr/@name')[0]:o for o in shapes}
            plate=byname['!! CARD PLATE'];po=xp(plate,'./p:spPr/a:xfrm/a:off')[0];pe=xp(plate,'./p:spPr/a:xfrm/a:ext')[0]
            if 'position' in card:
                x,y=card['position'];w,h=int(pe.get('cx'))/U,int(pe.get('cy'))/U
                if not (0<=x<=1280-w and 0<=y<=720-h):raise ValueError(f'card {i+1} outside canvas')
                dx=x-int(po.get('x'))/U;dy=y-int(po.get('y'))/U
                for o in shapes:shift(xp(o,'./p:spPr/a:xfrm/a:off')[0],dx,dy)
            if 'title' in card:set_text(byname[f'CAPTION {i}'],str(card['title']))
            if 'lines' in card:
                if len(card['lines'])!=3:raise ValueError('each card lines must contain three strings')
                for j,v in enumerate(card['lines']):set_text(byname[f'BODY {i} {j}'],str(v))
        files[k]=enc(s)
        note=f'ppt/notesSlides/notesSlide{i+1}.xml'
        if note in files:
            notes=E.fromstring(files[note])
            for t in xp(notes,'.//a:t'):
                if t.text and '约1.5倍局部放大' in t.text:
                    t.text=t.text.replace('约1.5倍局部放大',f'{zoom:g}倍局部放大')
                    if images or i>=4:
                        t.text=t.text.replace('历史街市画面是原创宋风插画，并非真实名画复制。','')
            files[note]=enc(notes)
    files.update(replacements);a.output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(a.output,'x',zipfile.ZIP_DEFLATED) as z:
        for k,v in files.items():z.writestr(k,v)
if __name__=='__main__':main()
