"""Rebuild the picture layers in the two-state native Morph template."""
import argparse, io
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from PIL import Image,ImageOps
from lxml import etree as E
N={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
U=9525
def xp(root,query):return root.xpath(query,namespaces=N)
def xml(root):return E.tostring(root,encoding='UTF-8',standalone=True,xml_declaration=True)
def enc(im,fmt,**kwargs):
 b=io.BytesIO();im.save(b,fmt,**kwargs);return b.getvalue()
def prep(subject,scene):
 cut=ImageOps.exif_transpose(Image.open(subject)).convert('RGBA')
 a=cut.getchannel('A')
 if a.getextrema()[0]>=250:raise ValueError('Provide a transparent-background subject PNG.')
 box=a.point(lambda v:255 if v>22 else 0).getbbox()
 if not box:raise ValueError('Subject image is empty.')
 cut=cut.crop(box);cut.thumbnail((960,900),Image.Resampling.LANCZOS)
 ratio=cut.width/cut.height
 if ratio>1.49:
  raise ValueError('The subject is too wide to break the top bezel; crop to a more upright silhouette.')
 sav=ImageOps.exif_transpose(Image.open(scene)).convert('RGB')
 screen=ImageOps.fit(sav,(960,600),method=Image.Resampling.LANCZOS,centering=(.5,.54))
 full=ImageOps.fit(sav,(1280,720),method=Image.Resampling.LANCZOS).convert('RGBA')
 ghost=ImageOps.contain(cut,(850,680),Image.Resampling.LANCZOS)
 full.alpha_composite(ghost,(480,10));full=full.convert('RGB')
 faded=Image.blend(full,Image.new('RGB',full.size,'#FBF8F4'),.88)
 desk=Image.blend(full.crop((0,592,1280,720)),Image.new('RGB',(1280,128),'#422415'),.892)
 faded.paste(desk,(0,592))
 return cut,screen,faded,ratio

def customize(src,out,subject,scene,title,desc):
 if src.resolve()==out.resolve():raise ValueError('Choose a different output file.')
 if bool(subject)!=bool(scene):raise ValueError('Supply subject and scene together to keep the ghost wallpaper aligned.')
 with ZipFile(src) as z:files={n:z.read(n) for n in z.namelist()}
 ratio=None
 if subject:
  cut,screen,wall,ratio=prep(subject,scene)
  files['ppt/media/image.png']=enc(cut,'PNG',optimize=True)
  files['ppt/media/image2.jpeg']=enc(screen,'JPEG',quality=91,optimize=True)
  files['ppt/media/image.jpeg']=enc(wall,'JPEG',quality=90,optimize=True)
 for i in (1,2):
  k=f'ppt/slides/slide{i}.xml';r=E.fromstring(files[k])
  if ratio is not None:
   pic=xp(r,'//p:pic[p:nvPicPr/p:cNvPr[@name="!! LION OUT OF SCREEN"]]')[0]
   xf=xp(pic,'./p:spPr/a:xfrm')[0];h=min(333 if i==1 else 513,665/ratio);w=ratio*h
   off=xp(xf,'./a:off')[0];ext=xp(xf,'./a:ext')[0]
   off.set('x',str(round((826-w/2)*U)));off.set('y',str(round((568-h)*U)))
   ext.set('cx',str(round(w*U)));ext.set('cy',str(round(h*U)))
   # keep the existing alpha effect and Morph identifiers, only adjust bounds
  for name,value in [('!! LION NAME',title),('!! LION DESCRIPTION',desc)]:
   if value is None:continue
   shapes=xp(r,f'//p:sp[p:nvSpPr/p:cNvPr[@name="{name}"]]')
   for sh in shapes:
    runs=xp(sh,'.//a:t')
    if runs:
     runs[0].text=value
     for run in runs[1:]:run.text=''
  files[k]=xml(r)
  if subject:
   nk=f'ppt/notesSlides/notesSlide{i}.xml'
   nr=E.fromstring(files[nk])
   for t in xp(nr,'//a:t'):
    if t.text and ('AI 生成' in t.text or '草原均' in t.text):
     t.text='主题与图片已替换；素材及授权由使用者负责。'
   files[nk]=xml(nr)
 with ZipFile(out,'w',ZIP_DEFLATED) as z:
  for n,b in files.items():z.writestr(n,b)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--template',type=Path,default=Path(__file__).resolve().parents[1]/'assets'/'template.pptx')
 p.add_argument('--output',required=True,type=Path)
 p.add_argument('--subject',type=Path,help='Transparent PNG')
 p.add_argument('--scene',type=Path,help='A landscape photo without the subject')
 p.add_argument('--title');p.add_argument('--description')
 a=p.parse_args()
 customize(a.template,a.output,a.subject,a.scene,a.title,a.description)
