#!/usr/bin/env python3
import argparse,json,posixpath
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from io import BytesIO
from PIL import Image,ImageOps,ImageFilter
from lxml import etree as E
import numpy as np
N={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
def bytes_of(im,fmt):
 b=BytesIO()
 if fmt=='JPEG':im.convert('RGB').save(b,fmt,quality=88,optimize=True)
 else:im.save(b,fmt,optimize=True)
 return b.getvalue()
def perspective(path):
 W,H=840,630
 src=[(0,0),(W-1,0),(W-1,H-1),(0,H-1)]
 dst=[(0,110),(W-1,0),(W-1,H-1),(0,H-1)]
 mat=[];v=[]
 for (x,y),(u,b) in zip(dst,src):
  mat.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-b*x,-b*y]]);v.extend([u,b])
 coef=np.linalg.solve(np.array(mat,float),np.array(v,float))
 im=ImageOps.fit(Image.open(path).convert('RGB'),(W,H),method=Image.Resampling.LANCZOS)
 a=im.convert('RGBA').transform((W,H),Image.Transform.PERSPECTIVE,tuple(coef),Image.Resampling.BICUBIC,fillcolor=(0,0,0,0))
 b=a.transpose(Image.Transpose.FLIP_TOP_BOTTOM).crop((0,0,W,140)).filter(ImageFilter.GaussianBlur(2))
 alpha=(np.asarray(b.getchannel('A')).astype(float)*np.clip(1-np.arange(140)[:,None]/140,0,1)*.20).astype('uint8')
 b.putalpha(Image.fromarray(alpha))
 return bytes_of(a,'PNG'),bytes_of(b,'PNG')
def main():
 p=argparse.ArgumentParser();p.add_argument('--config',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--template',type=Path,default=Path(__file__).resolve().parent.parent/'assets/template.pptx');a=p.parse_args()
 if a.output.exists():p.error('Output exists; choose a new file')
 cfg=json.loads(a.config.read_text());base=a.config.resolve().parent
 cards=cfg.get('cards',[{} for _ in range(8)])
 if len(cards)!=8 or not all(isinstance(i,dict) for i in cards):p.error('Exactly eight cards required')
 if 'heading' in cfg and len(cfg['heading'])!=2:p.error('Heading must be two characters')
 if 'year' in cfg and (not isinstance(cfg['year'],str) or not cfg['year'].isdigit() or len(cfg['year'])!=4):p.error('Year must be a four-digit string')
 if 'duration' in cfg and not 5<=float(cfg['duration'])<=120:p.error('Duration must be 5–120 seconds')
 if 'intro' in cfg:
  intro=cfg['intro'].splitlines()
  if not 1<=len(intro)<=3 or any(len(x)>41 for x in intro):p.error('Intro: up to three lines of 41 characters')
  intro+=['']*(3-len(intro))
 with ZipFile(a.template) as z:fs={k:z.read(k) for k in z.namelist()}
 key='ppt/slides/slide1.xml';root=E.fromstring(fs[key]);rels={c.get('Id'):c.get('Target') for c in E.fromstring(fs['ppt/slides/_rels/slide1.xml.rels'])}
 imgs={}
 for j,m in enumerate(cards):
  if 'title' in m and len(m['title'])>7:p.error('Card title at most 7 characters')
  if 'caption' in m and len(m['caption'])>36:p.error('Card caption at most 36 characters')
  if 'photo' in m:imgs[j]=perspective(base/m['photo'])
 for s in root.xpath('.//p:sp|.//p:pic',namespaces=N):
  cp=s.xpath('./*/p:cNvPr',namespaces=N)[0];n=cp.get('name');t=s.xpath('.//a:t',namespaces=N)
  if n=='FIXED BACKGROUND' and 'background' in cfg:
   fs['ppt/media/image.jpeg']=bytes_of(ImageOps.fit(Image.open(base/cfg['background']).convert('RGB'),(1280,720),method=Image.Resampling.LANCZOS),'JPEG')
  elif n in ('荣誉-荣','荣誉-誉') and 'heading' in cfg:t[0].text=cfg['heading'][0 if n=='荣誉-荣' else 1]
  elif n=='年份' and 'year' in cfg:t[0].text=cfg['year']
  elif n=='INTRODUCTION' and 'intro' in cfg:
   assert len(t)==3
   for node,line in zip(t,intro):node.text=line
  elif n.startswith('CARD '):
   j=int(n.split()[-1]);m=cards[j]
   if n.startswith('CARD title '):
    old=t[0].text;title=m.get('title',old[4:]);t[0].text=cfg.get('year',old[:4])+title
   elif n.startswith('CARD caption ') and 'caption' in m:t[0].text=m['caption']
   elif j in imgs and n.startswith(('CARD photo ','CARD reflection ')):
    rid=s.xpath('.//a:blip/@r:embed',namespaces=N)[0];target=rels[rid];target=target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join('ppt/slides',target));fs[target]=imgs[j][0 if n.startswith('CARD photo ') else 1]
 if 'duration' in cfg:
  motion=root.xpath('.//p:animMotion/p:cBhvr/p:cTn',namespaces=N);assert len(motion)==1;motion[0].set('dur',str(round(float(cfg['duration'])*1000)))
 fs[key]=E.tostring(root,encoding='UTF-8',standalone=True,xml_declaration=True)
 nk='ppt/notesSlides/notesSlide1.xml'
 if nk in fs and (imgs or 'duration' in cfg):
  note=E.fromstring(fs[nk])
  for t in note.xpath('.//a:t',namespaces=N):
   if not t.text:continue
   if 'duration' in cfg and '匀速滚动 20 秒' in t.text:
    seconds=int(motion[0].get('dur'))/1000
    t.text=t.text.replace('匀速滚动 20 秒',f'匀速滚动 {seconds:g} 秒')
   if imgs and '活动照片为 AI 生成' in t.text:
    replaced='、'.join(str(j+1) for j in sorted(imgs))
    t.text=f'第 {replaced} 张照片已替换，请核对来源及授权。'
    if len(imgs)<8:t.text+='未替换的模板照片为 AI 生成的虚构示意素材。'
  fs[nk]=E.tostring(note,encoding='UTF-8',standalone=True,xml_declaration=True)
 a.output.parent.mkdir(parents=True,exist_ok=True)
 with ZipFile(a.output,'x',ZIP_DEFLATED) as z:
  for k,v in fs.items():z.writestr(k,v)
 print(a.output)
if __name__=='__main__':main()
