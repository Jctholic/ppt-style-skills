"""Replace four team portraits and their profiles while preserving native Morph."""
import argparse, io, json, posixpath
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from PIL import Image,ImageOps
from lxml import etree as E
P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
N={'p':P,'a':A}
U=9525
CENTERS=[166,457,795,1107]
def xp(r,s):return r.xpath(s,namespaces=N)
def xml(r):return E.tostring(r,encoding='UTF-8',standalone=True,xml_declaration=True)
def enc(im,fmt,**kw):
 b=io.BytesIO();im.save(b,fmt,**kw);return b.getvalue()
def crop(path):
 im=ImageOps.exif_transpose(Image.open(path)).convert('RGBA')
 a=im.getchannel('A')
 if a.getextrema()[0]>=250:raise ValueError(f'Use true transparent PNG: {path}')
 box=a.getbbox()
 if not box:raise ValueError(f'Empty image: {path}')
 im=im.crop(box);im.thumbnail((700,900),Image.Resampling.LANCZOS)
 if im.width/im.height>.7:raise ValueError('Use a vertical half-body portrait (width/height ≤0.7).')
 return im
def assetmap(fs):
 r=E.fromstring(fs['ppt/slides/slide1.xml']);rr=E.fromstring(fs['ppt/slides/_rels/slide1.xml.rels'])
 m={e.get('Id'):e.get('Target') for e in rr}
 out={}
 for p in xp(r,'//p:pic'):
  name=xp(p,'./p:nvPicPr/p:cNvPr/@name')[0];target=m[xp(p,'.//a:blip')[0].get('{'+R+'}embed')]
  out[name]=target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join('ppt/slides',target))
 return out
def set_text(s,value):
 ts=xp(s,'.//a:t')
 if not ts:return
 lines=str(value).split('\n')
 if len(lines)>len(ts):lines=lines[:len(ts)-1]+[' '.join(lines[len(ts)-1:])]
 for j,t in enumerate(ts):t.text=lines[j] if j<len(lines) else ''
def customize(src,out,config,base):
 if src.resolve()==out.resolve():raise ValueError('Use a new output name.')
 with ZipFile(src) as z:fs={k:z.read(k) for k in z.namelist()}
 people=config.get('members',[{} for _ in range(4)])
 if len(people)!=4:raise ValueError('Provide exactly four member records.')
 amap=assetmap(fs);ratios={}
 if 'background' in config:
  image=ImageOps.exif_transpose(Image.open(base/config['background'])).convert('RGB')
  fs[amap['!! FIXED WINDOW LIGHT']]=enc(ImageOps.fit(image,(1280,720),Image.Resampling.LANCZOS),'JPEG',quality=90,optimize=True)
 for j,m in enumerate(people):
  if 'portrait' in m:
   im=crop(base/m['portrait']);ratios[j]=im.width/im.height
   fs[amap[f'!! MEMBER {j}']]=enc(im,'PNG',optimize=True)
 for i in range(4):
  k=f'ppt/slides/slide{i+1}.xml';root=E.fromstring(fs[k])
  for pic in xp(root,'//p:pic'):
   name=xp(pic,'./p:nvPicPr/p:cNvPr/@name')[0]
   if not name.startswith('!! MEMBER '):continue
   j=int(name.rsplit(' ',1)[1])
   if j not in ratios:continue
   ratio=ratios[j];h=620 if j==i else 348
   w=h*ratio
   # avoid clipping the end members or crowding into headline space.
   max_w=320 if j in (0,3) else 374
   if w>max_w:h=max_w/ratio;w=max_w
   xf=xp(pic,'./p:spPr/a:xfrm')[0]
   off=xp(xf,'./a:off')[0];ext=xp(xf,'./a:ext')[0]
   off.set('x',str(round((CENTERS[j]-w/2)*U)));off.set('y',str(round((720-h)*U)))
   ext.set('cx',str(round(w*U)));ext.set('cy',str(round(h*U)))
  replacement={}
  if 'tag' in config:replacement['!! fixed team tag text']=config['tag']
  for key in ['role','name','description']:
   if key in people[i]:replacement[f'bio-{i}-{key}']=people[i][key]
  for s in xp(root,'//p:sp'):
   name=xp(s,'./p:nvSpPr/p:cNvPr/@name')[0]
   if name in replacement:set_text(s,replacement[name])
  fs[k]=xml(root)
  if ratios or replacement or 'background' in config:
   nk=f'ppt/notesSlides/notesSlide{i+1}.xml';nr=E.fromstring(fs[nk])
   for t in xp(nr,'//a:t'):
    if t.text and '四位人物均为 AI' in t.text:t.text='原模板说明：'+t.text+' 请另行核对替换素材的授权。'
    if t.text and t.text.startswith('本页突出 '):t.text=f'本页突出第 {i+1} 位成员；切换时原成员缩小灰化，新成员放大变全彩。'
   fs[nk]=xml(nr)
 with ZipFile(out,'x',ZIP_DEFLATED) as z:
  for n,b in fs.items():z.writestr(n,b)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--template',type=Path,default=Path(__file__).resolve().parents[1]/'assets/template.pptx')
 p.add_argument('--config',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
 a=p.parse_args();customize(a.template,a.output,json.loads(a.config.read_text(encoding='utf-8')),a.config.resolve().parent)
