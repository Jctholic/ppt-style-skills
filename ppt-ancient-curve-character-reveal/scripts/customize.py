"""Replace themed text and imagery while retaining the two curved Morph states."""
import argparse, io, re
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from PIL import Image,ImageOps
from lxml import etree as E
P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
N={'p':P,'a':A}
def xp(r,s):return r.xpath(s,namespaces=N)
def xml(r):return E.tostring(r,encoding='UTF-8',standalone=True,xml_declaration=True)
def enc(im,fmt,**kw):
 b=io.BytesIO();im.save(b,fmt,**kw);return b.getvalue()
def rgb(value):
 value=value.lstrip('#')
 if not re.fullmatch('[0-9a-fA-F]{6}',value):raise ValueError('Use a six-digit RGB hex color.')
 return value.upper()
def slots(values):
 # Read right-to-left, following vertically arranged Chinese title conventions.
 if len(values)!=3 or any(len(s)>n for s,n in zip(values,(2,3,2))):
  raise ValueError('The three title columns allow 2, 3, 2 characters from right to left.')
 out={}
 for c,(s,maxn) in enumerate(zip(reversed(values),(2,3,2))):
  for j in range(maxn):out[f'logo-{c}-{j}']=s[j] if j<len(s) else ''
 return out
def customize(src,out,args):
 if src.resolve()==out.resolve():raise ValueError('Choose a separate output path.')
 with ZipFile(src) as z:fs={k:z.read(k) for k in z.namelist()}
 if args.painting:
  p=ImageOps.exif_transpose(Image.open(args.painting)).convert('RGB')
  fs['ppt/media/image.jpeg']=enc(ImageOps.fit(p,(1280,720),Image.Resampling.LANCZOS),'JPEG',quality=90,optimize=True)
 if args.portrait:
  p=ImageOps.exif_transpose(Image.open(args.portrait)).convert('RGBA')
  a=p.getchannel('A')
  if a.getextrema()[0]>=250:raise ValueError('Use a portrait with true transparency.')
  box=a.getbbox()
  if not box:raise ValueError('Portrait is empty.')
  p=p.crop(box)
  old=Image.open(io.BytesIO(fs['ppt/media/image.png']))
  # Keep the open state face and torso registration, anchor the picture to top.
  p=ImageOps.contain(p,old.size,Image.Resampling.LANCZOS)
  padded=Image.new('RGBA',old.size);padded.alpha_composite(p,((old.width-p.width)//2,0))
  fs['ppt/media/image.png']=enc(padded,'PNG',optimize=True)
 fields=slots(args.title_columns) if args.title_columns else {}
 for key,val in [('logo-english',args.english),('logo-seal-text',args.title_seal),('name-stamp-text',args.name_seal),('!! SYNOPSIS',args.synopsis)]:
  if val is not None:fields[key]=val
 for prefix,val in [('name-series',args.series),('name-character',args.character)]:
  if val is not None:
   if len(val)>2:raise ValueError(f'{prefix} has two vertical character slots; redesign text boxes for longer names.')
   for j in range(2):fields[f'{prefix}-{j}']=val[j] if j<len(val) else ''
 for i in (1,2):
  k=f'ppt/slides/slide{i}.xml';r=E.fromstring(fs[k])
  for s in xp(r,'//p:sp'):
   name=xp(s,'./p:nvSpPr/p:cNvPr/@name')[0]
   if name in fields:
    ts=xp(s,'.//a:t')
    if ts:
     strings=fields[name].split('\n')
     if len(strings)>len(ts):
      strings=strings[:len(ts)-1]+[' '.join(strings[len(ts)-1:])]
     for j,t in enumerate(ts):t.text=strings[j] if j<len(strings) else ''
   if args.panel_color and name in ['!! LEFT WAVE PANEL','!! RIGHT WAVE PANEL']:
    for c in xp(s,'./p:spPr/a:solidFill/a:srgbClr'):c.set('val',rgb(args.panel_color))
  fs[k]=xml(r)
  if args.painting or args.portrait or fields:
   nk=f'ppt/notesSlides/notesSlide{i}.xml';nr=E.fromstring(fs[nk])
   for t in xp(nr,'//a:t'):
    if t.text and '示例片名与角色名称' in t.text:t.text='主题、图文已按使用者要求更换；使用者确认素材权利。'
   fs[nk]=xml(nr)
 with ZipFile(out,'w',ZIP_DEFLATED) as z:
  for n,b in fs.items():z.writestr(n,b)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--template',type=Path,default=Path(__file__).resolve().parents[1]/'assets/template.pptx')
 p.add_argument('--output',required=True,type=Path)
 p.add_argument('--painting',type=Path);p.add_argument('--portrait',type=Path)
 p.add_argument('--title-columns',nargs=3,metavar=('RIGHT','MIDDLE','LEFT'))
 p.add_argument('--english');p.add_argument('--title-seal');p.add_argument('--series');p.add_argument('--name-seal');p.add_argument('--character');p.add_argument('--synopsis');p.add_argument('--panel-color')
 args=p.parse_args();customize(args.template,args.output,args)
