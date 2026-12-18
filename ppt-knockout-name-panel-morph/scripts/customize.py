from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree as E
import numpy as np,uuid,hashlib,posixpath
P='http://schemas.openxmlformats.org/presentationml/2006/main';A='http://schemas.openxmlformats.org/drawingml/2006/main';MC='http://schemas.openxmlformats.org/markup-compatibility/2006';D='http://schemas.microsoft.com/office/powerpoint/2010/main';F='http://schemas.microsoft.com/office/powerpoint/2015/09/main';A16='http://schemas.microsoft.com/office/drawing/2014/main'
N={'p':P,'a':A,'a16':A16}
U=9525
def q(u,k):return '{'+u+'}'+k
def add(o,u,k,**kw):return E.SubElement(o,q(u,k),{z:str(v) for z,v in kw.items()})
def p(o,k,**kw):return add(o,P,k,**kw)
def a(o,k,**kw):return add(o,A,k,**kw)
def xp(o,s):return o.xpath(s,namespaces=N)
def enc(r):return E.tostring(r,encoding='UTF-8',standalone=True,xml_declaration=True)
def cmd(pa,k,pts):
 e=a(pa,k)
 for x,y in pts:a(e,'pt',x=round(x*10),y=round(y*10))
def contour(pa,pts):
 if len(pts)<3:return
 for i,(x,y) in enumerate(pts):cmd(pa,'moveTo' if i==0 else 'lnTo',[(x,y)])
 a(pa,'close')
def glyph_paths(word,x,y,w,h,font):
 from matplotlib.textpath import TextPath
 from matplotlib.font_manager import FontProperties
 tp=TextPath((0,0),word,size=100,prop=FontProperties(fname=font));bb=tp.get_extents()
 for poly in tp.to_polygons():
  ar=np.array(poly);ar[:,0]=x+(ar[:,0]-bb.xmin)/bb.width*w;ar[:,1]=y+(bb.ymax-ar[:,1])/bb.height*h
  yield ar[::-1]
def panel(sp,words,font):
 g=E.Element(q(A,'custGeom'))
 for n in ['avLst','gdLst','ahLst','cxnLst']:a(g,n)
 a(g,'rect',l='l',t='t',r='r',b='b')
 pa=a(a(g,'pathLst'),'path',w=12800,h=7200,stroke=0)
 cmd(pa,'moveTo',[(32,0)]);cmd(pa,'lnTo',[(1280,0)]);cmd(pa,'lnTo',[(1280,720)]);cmd(pa,'lnTo',[(32,720)])
 cmd(pa,'cubicBezTo',[(14,720),(0,706),(0,688)]);cmd(pa,'lnTo',[(0,32)]);cmd(pa,'cubicBezTo',[(0,14),(14,0),(32,0)]);a(pa,'close')
 for word,y in zip(words,[54,267,480]):
  width=min(472, max(280, len(word)*145))
  for c in glyph_paths(word,42,y,width,176,font):contour(pa,c)
 old=xp(sp,'./a:prstGeom|./a:custGeom')[0];sp.replace(old,g)

import argparse,io
from pathlib import Path
from PIL import Image,ImageOps

def replace(source,output,photo,words,font,fields,center=(0.5,0.35),sanitize=False):
 with ZipFile(source) as z: fs={k:z.read(k) for k in z.namelist()}
 if photo:
  im=ImageOps.exif_transpose(Image.open(photo)).convert('RGB')
  im=ImageOps.fit(im,(1280,720),method=Image.Resampling.LANCZOS,centering=center)
  buf=io.BytesIO();im.save(buf,'JPEG',quality=91,optimize=True)
  fs['ppt/media/image.jpeg']=buf.getvalue()
 for i in range(1,4):
  k=f'ppt/slides/slide{i}.xml';r=E.fromstring(fs[k])
  for o in xp(r,'//p:sp|//p:pic'):
   cp=xp(o,'./*/p:cNvPr')[0];n=cp.get('name')
   if n=='!! FIXED PORTRAIT': cp.set('descr','User-supplied or original example portrait')
   if n=='!! CUTOUT PANEL' and words: panel(xp(o,'./p:spPr')[0],words,font)
   if n in fields:
    ts=xp(o,'.//a:t')
    if ts: ts[0].text=fields[n]
    for t in ts[1:]:t.text=''
  fs[k]=enc(r)
  if sanitize:
   k=f'ppt/notesSlides/notesSlide{i}.xml';r=E.fromstring(fs[k])
   body=xp(r,'//p:sp[p:nvSpPr/p:nvPr/p:ph[@type="body"]]/p:txBody')[0]
   for pp in xp(body,'./a:p'):body.remove(pp)
   for s in ['Portrait panel: click to open, then click to close.','Native vector cutouts reveal the stationary image; profile text is editable.','Example image is an original fictional athlete. Layout inspiration: https://xhslink.com/o/3dNw9IbVAE8']:
    a(a(a(body,'p'),'r'),'t').text=s
   fs[k]=enc(r)
 with ZipFile(output,'x',ZIP_DEFLATED) as z:
  for k,v in fs.items():z.writestr(k,v)

if __name__=='__main__':
 p=argparse.ArgumentParser(description='Customize the three-state native PPT name-panel Morph.')
 p.add_argument('--template',type=Path,default=Path(__file__).resolve().parents[1]/'assets'/'template.pptx')
 p.add_argument('--output',required=True,type=Path)
 p.add_argument('--photo',type=Path,help='Rights-cleared image: cropped to 16:9.')
 p.add_argument('--center',nargs=2,type=float,default=(0.5,0.35),metavar=('X','Y'))
 p.add_argument('--words',nargs=3,help='Three uppercase latin name lines, 1–8 letters each.')
 p.add_argument('--font',type=Path,help='Local bold condensed TTF/OTF, e.g. Anton (required with --words).')
 p.add_argument('--series');p.add_argument('--name');p.add_argument('--quote');p.add_argument('--details',nargs=5)
 p.add_argument('--mark');p.add_argument('--credit')
 args=p.parse_args()
 if args.template.resolve()==args.output.resolve():p.error('Choose a separate output path.')
 if args.words and (not args.font or not args.font.is_file()):p.error('--words requires a valid --font file.')
 if args.words and any(not w.isascii() or not w.isalpha() or not 1<=len(w)<=8 for w in args.words):p.error('Use 1–8 latin letters per line.')
 if any(not 0<=v<=1 for v in args.center):p.error('Center coordinates must be in [0, 1].')
 fields={k:v for k,v in {'!! GAME MARK':args.mark,'!! COPYRIGHT':args.credit,'!! FAINT SERIES':args.series,'!! NAME':args.name,'!! QUOTE':args.quote}.items() if v is not None}
 if args.details:fields.update({f'!! BIODATA {j}':s for j,s in enumerate(args.details)})
 replace(args.template,args.output,args.photo,[w.upper() for w in args.words] if args.words else None,str(args.font),fields,tuple(args.center))
