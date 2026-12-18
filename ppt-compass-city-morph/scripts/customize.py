#!/usr/bin/env python3
"""Replace the four text/image topics without disrupting the native Morph objects."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from copy import deepcopy
from io import BytesIO
import sys,json,re,math,uuid,posixpath
from lxml import etree as E
from PIL import Image,ImageOps
P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
A16='http://schemas.microsoft.com/office/drawing/2014/main'
N={'p':P,'a':A,'a16':A16,'r':R}
U=9525
def q(u,k):return f'{{{u}}}{k}'
def xp(x,s,**kw):return x.xpath(s,namespaces=N,**kw)
def enc(x):return E.tostring(x,xml_declaration=True,encoding='UTF-8',standalone=True)
def info(x):return xp(x,'./*/p:cNvPr')[0]
def named(x,n):return xp(x,'.//p:sp[p:nvSpPr/p:cNvPr/@name=$n]',n=n)[0]
def color(obj,c):
 for clr in xp(obj,'.//a:solidFill/a:srgbClr'):clr.set('val',c)
def txt(obj,value):
 ts=xp(obj,'.//a:r/a:t')
 if not ts:raise ValueError('Missing text run')
 ts[0].text=value
 for t in ts[1:]:t.text=''
def body(obj,text):
 tx=xp(obj,'./p:txBody')[0]; ps=xp(tx,'./a:p')
 example=deepcopy(ps[0]);blank=deepcopy(ps[1])
 for p in ps:tx.remove(p)
 for i,paragraph in enumerate(text.split('\n')):
  if paragraph:
   p=deepcopy(example);txt(p,paragraph)
  else:p=deepcopy(blank)
  tx.append(p)
def replace_notes(root,credits):
 tx=xp(root,'//p:sp[p:nvSpPr/p:nvPr/p:ph/@type="body"]/p:txBody')[0]
 pars=xp(tx,'./a:p')
 text=lambda p:''.join(xp(p,'.//a:t/text()'))
 for p in pars:
  if text(p).startswith('四张图片均来自'):
   txt(p,'四张照片来源和授权见下方。')
 start=next(i for i,p in enumerate(pars) if text(p)=='Sources')
 proto=deepcopy(pars[start+2])
 for p in pars[start+2:]:tx.remove(p)
 for c in credits:
  p=deepcopy(proto);txt(p,c);tx.append(p)
def modify(config,target):
 topics=json.loads(config.read_text(encoding='utf-8'))
 if not isinstance(topics,list) or len(topics)!=4:raise ValueError('Exactly four topics are required')
 pics=[]
 for t in topics:
  for field in ('title','label','body','image','color','credit'):
   if not isinstance(t.get(field),str) or not t[field].strip():raise ValueError(f'Missing {field}')
  if not re.fullmatch(r'[A-Za-z][A-Za-z -]{0,8}[A-Za-z]',t['label']):raise ValueError('label must be 2–10 Latin letters/spaces/hyphens')
  if not re.fullmatch(r'#[0-9A-Fa-f]{6}',t['color']):raise ValueError('Expected hex color #RRGGBB')
  if len(t['body'])>190 or len(t['body'].split('\n\n'))>2:raise ValueError('Shorten body to at most 190 characters and two paragraphs')
  with Image.open(config.parent/t['image']) as im:
   # optional normalized center for portraits: [0.5, 0.0] preserves top
   ctr=t.get('crop_center',[0.5,0.5])
   if len(ctr)!=2 or any(not 0<=v<=1 for v in ctr):raise ValueError('Invalid crop_center')
   im=ImageOps.fit(ImageOps.exif_transpose(im).convert('RGB'),(800,900),centering=tuple(ctr))
   b=BytesIO();im.save(b,format='JPEG',quality=88,optimize=True);pics.append(b.getvalue())
 template=Path(__file__).resolve().parents[1]/'assets/template.pptx'
 if target.resolve()==template.resolve():raise ValueError('Refusing to overwrite template')
 with ZipFile(template) as z:fs={k:z.read(k) for k in z.namelist()}
 media={}
 for i,t in enumerate(topics):
  key=f'ppt/slides/slide{i+1}.xml';r=E.fromstring(fs[key]);c=t['color'][1:].upper()
  color(xp(r,'./p:cSld/p:bg')[0],c);color(named(r,'!! MASK'),c)
  color(named(r,'!! CENTER'),c)
  # Reassert dark center outline.
  for x in xp(named(r,'!! CENTER'),'./p:spPr/a:ln/a:solidFill/a:srgbClr'):x.set('val','21191B')
  txt(named(r,f'CITY TITLE {i}'),t['title']);body(named(r,f'CITY BODY {i}'),t['body'])
  wheel=xp(r,'//p:grpSp[p:nvGrpSpPr/p:cNvPr/@name="!! COMPASS LABEL WHEEL"]')[0]
  old=[x for x in xp(wheel,'./p:sp') if re.fullmatch(r'!! WHEEL \d+ \d+',info(x).get('name',''))]
  proto=deepcopy(old[0])
  for x in old:wheel.remove(x)
  for j,topic in enumerate(topics):
   label=topic['label'];step=min(10.2,70/max(1,len(label)-1))
   for k,ch in enumerate(label):
    x=deepcopy(proto);cp=info(x);name=f'!! WHEEL {j} {k}'
    cp.set('id',str(200+j*20+k));cp.set('name',name)
    xp(cp,'.//a16:creationId')[0].set('id','{'+str(uuid.uuid5(uuid.NAMESPACE_URL,'P0048/custom/'+name)).upper()+'}')
    txt(x,ch);color(x,'FFFFFF' if j==i else '1C1517')
    angle=j*90-90+(k-(len(label)-1)/2)*step;rad=math.radians(angle)
    xf=xp(x,'./p:spPr/a:xfrm')[0];xf.set('rot',str(round((angle+90)%360*60000)))
    off=xp(xf,'./a:off')[0];off.set('x',str(round((640+76*math.cos(rad)-18)*U)));off.set('y',str(round((360+76*math.sin(rad)-19)*U)))
    wheel.append(x)
  rels=E.fromstring(fs[f'ppt/slides/_rels/slide{i+1}.xml.rels']);ridtarget={e.get('Id'):e.get('Target') for e in rels}
  for obj in xp(r,'//p:pic'):
   cp=info(obj);j=int(cp.get('name').rsplit(' ',1)[1]);cp.set('descr',topics[j]['title'])
   rid=xp(obj,'.//a:blip/@r:embed')[0];path=ridtarget[rid];path=path.lstrip('/') if path.startswith('/') else posixpath.normpath(posixpath.join('ppt/slides',path))
   if path in media and media[path]!=j:raise ValueError('Ambiguous photo resource')
   media[path]=j
  fs[key]=enc(r)
  nk=f'ppt/notesSlides/notesSlide{i+1}.xml'
  notes=E.fromstring(fs[nk]);replace_notes(notes,[u['credit'] for u in topics]);fs[nk]=enc(notes)
 for k,j in media.items():fs[k]=pics[j]
 with ZipFile(target,'w',ZIP_DEFLATED) as z:
  for k,v in fs.items():z.writestr(k,v)
 with ZipFile(target) as z:
  assert z.testzip() is None
  for i in range(1,5):
   r=E.fromstring(z.read(f'ppt/slides/slide{i}.xml'))
   ids=xp(r,'//p:cNvPr/@id');assert len(ids)==len(set(ids))
 print(target)
if __name__=='__main__':
 if len(sys.argv)!=3:raise SystemExit('Usage: customize.py topics.json output.pptx')
 modify(Path(sys.argv[1]),Path(sys.argv[2]))
