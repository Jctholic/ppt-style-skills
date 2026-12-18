"""Refresh four consecutive months in the editable binder calendar."""
import argparse, calendar, copy, io, posixpath, uuid
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image,ImageOps
from lxml import etree as E
P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
N={'p':P,'a':A}
U=9525
MONTH_CN=['一月','二月','三月','四月','五月','六月','七月','八月','九月','十月','十一月','十二月']
def xp(r,s):return r.xpath(s,namespaces=N)
def xml(r):return E.tostring(r,encoding='UTF-8',standalone=True,xml_declaration=True)
def shape_name(s):return xp(s,'./p:nvSpPr/p:cNvPr/@name')[0]
def text(s,value):
 runs=xp(s,'.//a:t')
 if runs:
  runs[0].text=str(value)
  for t in runs[1:]:t.text=''
def recolor(s,color):
 for c in xp(s,'.//a:rPr/a:solidFill/a:srgbClr|.//a:defRPr/a:solidFill/a:srgbClr'):
  c.set('val',color)
def update_days(tree,lookup,kind,year,month,weekend):
 first,last=calendar.monthrange(year,month)
 first=(first+1)%7 # Sunday is column 0
 old=[v for k,v in lookup.items() if k.startswith(kind+'-day-')]
 assert old,kind
 sample=copy.deepcopy(old[0]);index=tree.index(old[0])
 for s in old:tree.remove(s)
 nextid=max(map(int,xp(tree,'.//p:cNvPr/@id')))+1
 for day in range(1,last+1):
  row,col=divmod(first+day-1,7)
  s=copy.deepcopy(sample);cp=xp(s,'./p:nvSpPr/p:cNvPr')[0]
  name=f'{kind}-day-{day}';cp.set('name',name);cp.set('id',str(nextid+day))
  for eid in cp.xpath('.//*[local-name()="creationId"]'):
   eid.set('id','{'+str(uuid.uuid5(uuid.NAMESPACE_URL,f'calendar/{year}/{month}/{name}')).upper()+'}')
  text(s,day if kind=='mini' else f'{day:02d}')
  if kind=='mini':
   x,y=195+col*366/7,522+19+row*15
   recolor(s,weekend if col in (0,6) else '575A5C')
  else:
   x,y=716+col*437/7+7,179+30+row*60+4
   recolor(s,weekend if col in (0,6) else '4B4C50')
  off=xp(s,'./p:spPr/a:xfrm/a:off')[0];off.set('x',str(round(x*U)));off.set('y',str(round(y*U)))
  tree.insert(index+day-1,s)
def customize(src,out,year,start,images,labels):
 if src.resolve()==out.resolve():raise ValueError('Use a new output filename.')
 with ZipFile(src) as z:fs={k:z.read(k) for k in z.namelist()}
 for i in range(4):
  month=(start-1+i)%12+1;yy=year+(start-1+i)//12
  k=f'ppt/slides/slide{i+1}.xml';r=E.fromstring(fs[k]);tree=xp(r,'./p:cSld/p:spTree')[0]
  lookup={shape_name(s):s for s in xp(tree,'./p:sp')}
  for key,value in [('month-number',month),('calendar-year',yy),('large-month',calendar.month_name[month]),('large-month-cn',MONTH_CN[month-1])]:
   text(lookup[key],value)
  if labels:text(lookup['dino-title'],labels[i])
  weekend=xp(lookup['week-0'],'.//a:rPr/a:solidFill/a:srgbClr/@val')[0]
  # Recompute lookup after each insertion so that element IDs remain unique.
  for kind in ('mini','large'):
   lookup={shape_name(s):s for s in xp(tree,'./p:sp')}
   update_days(tree,lookup,kind,yy,month,weekend)
  if images:
   pic=xp(tree,'./p:pic')[0];blip=xp(pic,'.//a:blip')[0];rid=blip.get('{'+R+'}embed')
   rel=E.fromstring(fs[f'ppt/slides/_rels/slide{i+1}.xml.rels'])
   target=next(e.get('Target') for e in rel if e.get('Id')==rid)
   target=target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join('ppt/slides',target))
   orig=Image.open(io.BytesIO(fs[target]));im=ImageOps.exif_transpose(Image.open(images[i])).convert('RGBA')
   im=ImageOps.contain(im,orig.size,Image.Resampling.LANCZOS)
   fitted=Image.new('RGBA',orig.size);fitted.alpha_composite(im,((orig.width-im.width)//2,(orig.height-im.height)//2))
   b=io.BytesIO();fitted.save(b,'PNG',optimize=True);fs[target]=b.getvalue()
  fs[k]=xml(r)
  nk=f'ppt/notesSlides/notesSlide{i+1}.xml';nr=E.fromstring(fs[nk])
  for t in xp(nr,'//a:t'):
   if t.text and ('2027。点击' in t.text or '2027。' in t.text):
    t.text=f'{calendar.month_name[month]} {yy}。点击进入下一个月，使用双页卷曲切换。'
   if images and t.text and '恐龙插图原创生成' in t.text:t.text='插画由使用者提供；日期使用公历计算。'
  fs[nk]=xml(nr)
 with ZipFile(out,'x',ZIP_DEFLATED) as z:
  for k,b in fs.items():z.writestr(k,b)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--template',type=Path,default=Path(__file__).resolve().parents[1]/'assets'/'template.pptx')
 p.add_argument('--output',required=True,type=Path)
 p.add_argument('--year',type=int,default=2027)
 p.add_argument('--start-month',type=int,choices=range(1,13),default=1)
 p.add_argument('--images',nargs=4,type=Path)
 p.add_argument('--labels',nargs=4)
 a=p.parse_args()
 if not 1<=a.year<=9998:p.error('Year must be 1–9998.')
 customize(a.template,a.output,a.year,a.start_month,a.images,a.labels)
