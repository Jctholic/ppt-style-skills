#!/usr/bin/env python3
import argparse,json,posixpath
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from io import BytesIO
from PIL import Image,ImageOps
from lxml import etree as E
N={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--config',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--template',type=Path,default=Path(__file__).resolve().parent.parent/'assets/template.pptx');a=p.parse_args()
 if a.output.exists():p.error('Output exists; choose another filename')
 cfg=json.loads(a.config.read_text());base=a.config.resolve().parent
 members=cfg.get('members',[{} for _ in range(6)])
 if len(members)!=6 or not all(isinstance(m,dict) for m in members):p.error('Exactly six members required')
 with ZipFile(a.template) as z:files={k:z.read(k) for k in z.namelist()}
 ratios={};media={}
 for j,m in enumerate(members):
  if 'name' in m and (not isinstance(m['name'],str) or len(m['name'])>8):p.error('Name must contain at most eight characters')
  if 'description' in m:
   lines=m['description'].splitlines()
   if not 1<=len(lines)<=2 or any(len(line)>26 for line in lines):p.error('Description requires 1–2 short lines')
  if 'portrait' in m:
   src=Image.open(base/m['portrait'])
   if 'A' not in src.getbands() and 'transparency' not in src.info:p.error('Portrait must be transparent PNG')
   im=src.convert('RGBA');al=im.getchannel('A')
   box=al.point(lambda v:255 if v>25 else 0).getbbox()
   if not box or al.getextrema()[0]>=250:p.error('Portrait must have transparent margins and visible subject')
   im=im.crop(box);r=im.width/im.height
   if not .15<=r<=.78:p.error('Portrait ratio must be 0.15–0.78')
   im.thumbnail((800,1100),Image.Resampling.LANCZOS);b=BytesIO();im.save(b,'PNG',optimize=True);media[j]=b.getvalue();ratios[j]=r
 if 'background' in cfg:
  im=ImageOps.fit(Image.open(base/cfg['background']).convert('RGB'),(1280,720),method=Image.Resampling.LANCZOS);b=BytesIO();im.save(b,'JPEG',quality=88);files['ppt/media/image.jpeg']=b.getvalue()
 for i in range(6):
  path=f'ppt/slides/slide{i+1}.xml';r=E.fromstring(files[path]);rel=E.fromstring(files[f'ppt/slides/_rels/slide{i+1}.xml.rels']);rels={c.get('Id'):c.get('Target') for c in rel}
  for s in r.xpath('.//p:spTree/p:sp|.//p:spTree/p:pic',namespaces=N):
   name=s.xpath('.//p:cNvPr/@name',namespaces=N)[0];texts=s.xpath('.//a:t',namespaces=N)
   if name.startswith('!! Character '):
    j=int(name.split()[-1])
    if j in media:
     rid=s.xpath('.//a:blip/@r:embed',namespaces=N)[0];t=rels[rid];t=t.lstrip('/') if t.startswith('/') else posixpath.normpath(posixpath.join('ppt/slides',t));files[t]=media[j]
     o=s.xpath('./p:spPr/a:xfrm/a:off',namespaces=N)[0];e=s.xpath('./p:spPr/a:xfrm/a:ext',namespaces=N)[0];h=int(e.get('cy'));cx=int(o.get('x'))+int(e.get('cx'))//2;w=round(h*ratios[j]);o.set('x',str(cx-w//2));e.set('cx',str(w))
   elif name==f'character-name-{i}' and 'name' in members[i]:texts[0].text=members[i]['name']
   elif name==f'character-description-{i}' and 'description' in members[i]:
    lines=members[i]['description'].splitlines()+[''];assert len(texts)==2
    for t,line in zip(texts,lines):t.text=line
   elif name=='!! Mark' and 'mark' in cfg:texts[0].text=cfg['mark']
   elif name=='!! Mark subtitle' and 'subtitle' in cfg:texts[0].text=cfg['subtitle']
  files[path]=E.tostring(r,encoding='UTF-8',xml_declaration=True,standalone=True)
  nk=f'ppt/notesSlides/notesSlide{i+1}.xml'
  if nk in files:
   note=E.fromstring(files[nk])
   for t in note.xpath('.//a:t',namespaces=N):
    if t.text and t.text.startswith('本页当前角色：') and 'name' in members[i]:
     t.text='本页当前角色：'+members[i]['name']
    if media and t.text and t.text.startswith('模板中的六位森林考察队员'):
     t.text='已替换部分或全部角色素材，请按实际图源更新署名。'
   files[nk]=E.tostring(note,encoding='UTF-8',xml_declaration=True,standalone=True)
 a.output.parent.mkdir(parents=True,exist_ok=True)
 with ZipFile(a.output,'x',ZIP_DEFLATED) as z:
  for k,b in files.items():z.writestr(k,b)
 print(a.output)
if __name__=='__main__':main()
