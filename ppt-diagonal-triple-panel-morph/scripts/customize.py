"""Customize the two diagonal content states and their opening title."""
import argparse,io,json,re,posixpath
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from PIL import Image,ImageOps
from lxml import etree as E
P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
N={'p':P,'a':A}
def xp(r,s):return r.xpath(s,namespaces=N)
def xml(r):return E.tostring(r,encoding='UTF-8',standalone=True,xml_declaration=True)
def rgb(v):
 v=v.lstrip('#')
 if not re.fullmatch('[0-9a-fA-F]{6}',v):raise ValueError('Use six-digit RGB hex.')
 return v.upper()
def photo(path,which):
 im=ImageOps.exif_transpose(Image.open(path)).convert('RGB')
 # visible artwork region is left-aligned on the right-hand panel,
 # but right-aligned on the left-hand panel.
 im=ImageOps.fit(im,(540,720),method=Image.Resampling.LANCZOS,centering=(.5,.28))
 w=650 if which==0 else 745
 canvas=Image.new('RGB',(w,720),im.getpixel((0,0)))
 if which==0:
  canvas.paste(ImageOps.mirror(im.crop((0,0,36,720))),(0,0))
  canvas.paste(im,(36,0))
 else:canvas.paste(im,(w-540,0))
 o=io.BytesIO();canvas.save(o,'JPEG',quality=93,optimize=True);return o.getvalue()
def set_text(s,value):
 runs=xp(s,'.//a:t')
 if not runs:return
 lines=str(value).split('\n')
 if len(lines)>len(runs):lines=lines[:len(runs)-1]+[' '.join(lines[len(runs)-1:])]
 for j,t in enumerate(runs):t.text=lines[j] if j<len(lines) else ''
def assetpart(fs,i):
 r=E.fromstring(fs[f'ppt/slides/slide{i}.xml'])
 rr=E.fromstring(fs[f'ppt/slides/_rels/slide{i}.xml.rels'])
 p=xp(r,'//p:pic[p:nvPicPr/p:cNvPr[@name="!! ILLUSTRATION PANEL"]]')[0]
 rid=xp(p,'.//a:blip')[0].get('{'+R+'}embed')
 target=next(e.get('Target') for e in rr if e.get('Id')==rid)
 return target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join('ppt/slides',target))
def customize(src,out,config,base):
 if src.resolve()==out.resolve():raise ValueError('Choose a separate output.')
 with ZipFile(src) as z:fs={k:z.read(k) for k in z.namelist()}
 chapters=config.get('chapters',[{},{}])
 if len(chapters)!=2:raise ValueError('Provide exactly two chapters.')
 for j,ch in enumerate(chapters):
  if 'image' in ch:
   fs[assetpart(fs,2 if j==0 else 3)]=photo(base/ch['image'],j)
 for i in range(1,4):
  ch=chapters[0 if i<=2 else 1];k=f'ppt/slides/slide{i}.xml';r=E.fromstring(fs[k])
  values={}
  if 'title' in ch:
   title=ch['title']
   if len(title)>4:raise ValueError('The four staggered title slots accept at most four characters.')
   for j in range(4):values[f'title-glyph-{j}']=title[j] if j<len(title) else ''
  if 'seal' in ch:
   seal=ch['seal']
   if len(seal)>2:raise ValueError('Seal has two slots.')
   values['title-seal-top']=seal[:1];values['title-seal-bottom']=seal[1:2]
  if 'english' in ch:values['title-eng']=ch['english']
  if 'sections' in ch:
   if len(ch['sections'])!=2:raise ValueError('Two content sections required per chapter.')
   for j,sec in enumerate(ch['sections']):
    for key,nm in [('heading','heading'),('body','body')]:
     if key in sec:values[f'info-{nm}-{j}']=sec[key]
  for s in xp(r,'//p:sp'):
   n=xp(s,'./p:nvSpPr/p:cNvPr/@name')[0]
   if n in values:set_text(s,values[n])
   if n=='title-panel' and 'panel_color'in ch:
    for c in xp(s,'./p:spPr/a:solidFill/a:srgbClr'):c.set('val',rgb(ch['panel_color']))
   if n=='info-panel' and 'paper_color'in ch:
    for c in xp(s,'./p:spPr/a:solidFill/a:srgbClr'):c.set('val',rgb(ch['paper_color']))
   if 'accent' in ch:
    if n.startswith('info-frame-'):
     for c in xp(s,'./p:spPr/a:ln/a:solidFill/a:srgbClr'):c.set('val',rgb(ch['accent']))
    if n.startswith('info-heading-'):
     for c in xp(s,'.//a:rPr/a:solidFill/a:srgbClr|.//a:defRPr/a:solidFill/a:srgbClr'):c.set('val',rgb(ch['accent']))
  fs[k]=xml(r)
  if config.get('chapters'):
   nk=f'ppt/notesSlides/notesSlide{i}.xml';nr=E.fromstring(fs[nk])
   for t in xp(nr,'//a:t'):
    if t.text and ('插画为原创生成' in t.text or '汉服' in t.text or '说明板' in t.text or '题板' in t.text):
     t.text='原模板说明：'+t.text
   fs[nk]=xml(nr)
 with ZipFile(out,'x',ZIP_DEFLATED) as z:
  for k,b in fs.items():z.writestr(k,b)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--template',type=Path,default=Path(__file__).resolve().parents[1]/'assets/template.pptx')
 p.add_argument('--config',required=True,type=Path);p.add_argument('--output',required=True,type=Path)
 a=p.parse_args();customize(a.template,a.output,json.loads(a.config.read_text(encoding='utf-8')),a.config.resolve().parent)
