#!/usr/bin/env python3
"""Replace twenty photos and two captions on the approved double-filmstrip template."""
from zipfile import ZipFile, ZIP_DEFLATED
from copy import deepcopy
from pathlib import Path
from io import BytesIO
from itertools import count
import sys,json,posixpath,uuid
from lxml import etree as E
from PIL import Image,ImageOps
P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
N={'p':P,'a':A,'r':R};U=9525;TRAVEL=1428
def q(u,k):return f'{{{u}}}{k}'
def add(o,u,k,**kw):return E.SubElement(o,q(u,k),{z:str(v) for z,v in kw.items()})
def p(o,k,**kw):return add(o,P,k,**kw)
def a(o,k,**kw):return add(o,A,k,**kw)
def xp(o,s,**kw):return o.xpath(s,namespaces=N,**kw)
def enc(r):return E.tostring(r,encoding='UTF-8',standalone=True,xml_declaration=True)
def info(o):return xp(o,'./*/p:cNvPr')[0]
def name(o):return info(o).get('name')
def timing(r,groups,captions):
 timer=count(1)
 def tn(o,**kw):return p(o,'cTn',id=next(timer),**kw)
 def delay(o,ms=0):p(p(o,'stCondLst'),'cond',delay=ms)
 def kid(o):return p(o,'childTnLst')
 def tgt(o,sid,attrs=()):
  p(p(o,'tgtEl'),'spTgt',spid=sid)
  if attrs:
   at=p(o,'attrNameLst')
   for attr in attrs:p(at,'attrName').text=attr
 tm=E.Element(q(P,'timing'));root=tn(p(p(tm,'tnLst'),'par'),dur='indefinite',restart='never',nodeType='tmRoot')
 seq=p(kid(root),'seq',concurrent=1,nextAc='seek');main=tn(seq,dur='indefinite',nodeType='mainSeq');begin=tn(p(kid(main),'par'),fill='hold');delay(begin);base=kid(begin)
 def effect(o,kind,pid,dt,first=False):
  w=tn(p(base,'par'),fill='hold');delay(w)
  e=tn(p(kid(w),'par'),presetID=pid,presetClass=kind,presetSubtype=0,fill='hold',grpId=0,nodeType='afterEffect' if first else 'withEffect');delay(e,dt)
  return kid(e),info(o).get('id')
 for i,g in enumerate(groups):
  k,sid=effect(g,'path',0,0,i==0)
  mo=p(k,'animMotion',origin='layout',path=f'M 0 0 L {(-1 if i==0 else 1)*TRAVEL/1280:.9f} 0 E',pathEditMode='relative',rAng=0)
  bh=p(mo,'cBhvr',additive='base');tn(bh,dur=20000,fill='hold',accel=0,decel=0);tgt(bh,sid,['ppt_x','ppt_y'])
 for l,items in enumerate(captions):
  for j,obj in enumerate(items):
   k,sid=effect(obj,'entr',10,(280 if l==0 else max(2250,280+(len(captions[0])-1)*135+480+100))+(j*(135 if l==0 else 145)))
   se=p(k,'set');bh=p(se,'cBhvr');delay(tn(bh,dur=1,fill='hold'));tgt(bh,sid,['style.visibility']);p(p(se,'to'),'strVal',val='visible')
   fx=p(k,'animEffect',transition='in',filter='fade');bh=p(fx,'cBhvr');tn(bh,dur=480,fill='hold');tgt(bh,sid)
   sc=p(k,'animScale',zoomContents=1);bh=p(sc,'cBhvr',additive='base');tn(bh,dur=480,fill='hold',accel=0,decel=40000);tgt(bh,sid)
   p(sc,'from',x=128000,y=128000);p(sc,'to',x=100000,y=100000)
 for tag,ev in [('prevCondLst','onPrev'),('nextCondLst','onNext')]:p(p(p(p(seq,tag),'cond',evt=ev,delay=0),'tgtEl'),'sldTgt')
 r.insert(next((i for i,o in enumerate(r) if E.QName(o).localname=='extLst'),len(r)),tm)
def change(config_path,output):
 config=json.loads(config_path.read_text(encoding='utf-8'))
 lines=config['lines'];paths=config['images']
 if len(paths)!=20 or len(lines)!=2 or any(not isinstance(s,str) or not 2<=len(s)<=20 or '\n' in s for s in lines):
  raise ValueError('Provide 20 images and two single-line captions, 2–20 characters each.')
 if not isinstance(config.get('credits'),str) or not config['credits'].strip():raise ValueError('Provide image credits.')
 pics=[]
 for pth in paths:
  with Image.open(config_path.parent/pth) as im:
   buf=BytesIO()
   ImageOps.fit(ImageOps.exif_transpose(im).convert('RGB'),(520,340),Image.Resampling.LANCZOS).save(buf,format='JPEG',quality=90,optimize=True)
   pics.append(buf.getvalue())
 template=Path(__file__).resolve().parents[1]/'assets/template.pptx'
 if output.resolve()==template.resolve():raise ValueError('Do not overwrite the approved template!')
 with ZipFile(template) as z:fs={k:z.read(k) for k in z.namelist()}
 media={}
 for n in (1,2):
  key=f'ppt/slides/slide{n}.xml';r=E.fromstring(fs[key]);t=xp(r,'./p:cSld/p:spTree')[0]
  groups=xp(t,'./p:grpSp');assert len(groups)==2
  rels=E.fromstring(fs[f'ppt/slides/_rels/slide{n}.xml.rels'])
  lookup={x.get('Id'):x.get('Target') for x in rels}
  for row,g in enumerate(groups):
   for j,obj in enumerate(xp(g,'./p:pic')):
    rid=xp(obj,'.//a:blip/@r:embed')[0];target=lookup[rid];path=target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join('ppt/slides',target))
    idx=row*10+j
    if path in media and media[path]!=idx:raise ValueError('Ambiguous photo mapping')
    media[path]=idx
    info(obj).set('descr',f'Film photo {idx+1}')
  old=[o for o in xp(t,'./p:sp') if name(o).startswith('CAPTION ')]
  protos=[deepcopy(next(o for o in old if name(o).startswith(f'CAPTION {l} '))) for l in (0,1)]
  for o in old:t.remove(o)
  captions=[[],[]];seq=max(map(int,xp(t,'.//p:cNvPr/@id')))+1
  for l,word in enumerate(lines):
   adv=min([56,72][l],1120/len(word));size=min([41,47][l],adv*.73)
   # Keep full-line centering and independently editable glyphs.
   for j,ch in enumerate(word):
    o=deepcopy(protos[l]);cp=info(o);cp.set('id',str(seq));cp.set('name',f'CAPTION {l} {j}');seq+=1
    for cid in cp.iter('{http://schemas.microsoft.com/office/drawing/2014/main}creationId'):
     cid.set('id','{'+str(uuid.uuid5(uuid.NAMESPACE_URL,f'P0047/{n}/caption/{l}/{j}')).upper()+'}')
    v=xp(o,'.//a:r/a:t');v[0].text=ch
    for attr in xp(o,'.//*[@sz]'):
     attr.set('sz',str(round(size*100)))
    tr=xp(o,'./p:spPr/a:xfrm')[0];off=xp(tr,'./a:off')[0];ext=xp(tr,'./a:ext')[0]
    off.set('x',str(round((640-len(word)*adv/2+j*adv)*U)));ext.set('cx',str(round(adv*U)))
    t.append(o);captions[l].append(o)
  for tm in xp(r,'./p:timing'):r.remove(tm)
  timing(r,groups,captions)
  fs[key]=enc(r)
  nk=f'ppt/notesSlides/notesSlide{n}.xml';notes=E.fromstring(fs[nk])
  for par in xp(notes,'//a:p'):
   ts=xp(par,'.//a:t');txt=''.join(x.text or '' for x in ts)
   if txt.startswith('20 张旅行图像为生成示意'):
    ts[0].text=config['credits']+'；书法字体 Ma Shan Zheng（SIL OFL）。'
    for tt in ts[1:]:tt.text=''
  fs[nk]=enc(notes)
 if len(media)!=20:raise ValueError('Expected 20 shared photo resources')
 for k,idx in media.items():fs[k]=pics[idx]
 with ZipFile(output,'x',ZIP_DEFLATED) as z:
  for k,v in fs.items():z.writestr(k,v)
 with ZipFile(output) as z:
  assert z.testzip() is None
  for n in (1,2):
   r=E.fromstring(z.read(f'ppt/slides/slide{n}.xml'));ids=xp(r,'//p:cNvPr/@id')
   assert len(ids)==len(set(ids))
   assert len(xp(r,'//p:pic'))==20
   assert len(xp(r,'//p:animMotion'))==2
   assert len(xp(r,'//p:animEffect'))==sum(map(len,lines))
   assert all(i in ids for i in xp(r,'//p:spTgt/@spid'))
 print(output)
if __name__=='__main__':
 if len(sys.argv)!=3:raise SystemExit('Usage: customize.py config.json output.pptx')
 change(Path(sys.argv[1]),Path(sys.argv[2]))
