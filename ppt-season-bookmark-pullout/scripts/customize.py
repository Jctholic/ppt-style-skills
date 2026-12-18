#!/usr/bin/env python3
"""Replace the approved four-season bookmark deck's media, labels and gradients."""
import argparse,io,json,posixpath,re,zipfile
from pathlib import Path
from PIL import Image,ImageOps
from lxml import etree as E
P='http://schemas.openxmlformats.org/presentationml/2006/main';A='http://schemas.openxmlformats.org/drawingml/2006/main';R='http://schemas.openxmlformats.org/officeDocument/2006/relationships';N={'p':P,'a':A,'r':R}
def xp(o,q):return o.xpath(q,namespaces=N)
def enc(o):return E.tostring(o,encoding='UTF-8',xml_declaration=True,standalone=True)
def img(path,size):
    im=ImageOps.fit(ImageOps.exif_transpose(Image.open(path)).convert('RGB'),size,method=Image.Resampling.LANCZOS)
    f=io.BytesIO();im.save(f,format='JPEG',quality=92,subsampling=0,optimize=True);return f.getvalue()
def txt(o,value):
    ts=xp(o,'.//a:t');ts[0].text=str(value)
    for t in ts[1:]:t.text=''
def color(s):return isinstance(s,str) and re.fullmatch(r'[0-9A-Fa-f]{6}',s)
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('config',type=Path);ap.add_argument('output',type=Path);a=ap.parse_args()
    cfg=json.loads(a.config.read_text(encoding='utf8'));root=a.config.resolve().parent
    for key,count in [('images',4),('labels',4),('chinese',4),('paragraph',5),('label_colors',4)]:
        if key in cfg and (not isinstance(cfg[key],list) or len(cfg[key])!=count or not all(isinstance(x,str) and x for x in cfg[key])):raise ValueError(f'{key} must contain {count} nonempty strings')
    for key in ['title','background']:
        if key in cfg and (not isinstance(cfg[key],str) or not cfg[key]):raise ValueError(f'{key} must be a nonempty string')
    if 'gradients' in cfg and (len(cfg['gradients'])!=4 or any(len(g)!=3 or not all(color(x) for x in g) for g in cfg['gradients'])):raise ValueError('four gradients, three hex colors each')
    if 'label_colors' in cfg and not all(color(x) for x in cfg['label_colors']):raise ValueError('label colors should be six digit hex, without #')
    texts={}
    for key,name in [('labels','!! SEASON '),('chinese','!! CN '),('paragraph','!! PARAGRAPH ')]:
        for j,x in enumerate(cfg.get(key,[])):texts[name+str(j)]=x
    if 'title' in cfg:texts['!! TITLE']=cfg['title']
    template=Path(__file__).resolve().parents[1]/'assets/template.pptx'
    with zipfile.ZipFile(template) as z:files={k:z.read(k) for k in z.namelist()}
    media={}
    for i in range(1,6):
        k=f'ppt/slides/slide{i}.xml';s=E.fromstring(files[k]);rels=E.fromstring(files[f'ppt/slides/_rels/slide{i}.xml.rels']);rmap={q.get('Id'):q.get('Target') for q in rels}
        for obj in xp(s,'./p:cSld/p:spTree/p:pic|./p:cSld/p:spTree/p:sp'):
            name=xp(obj,'./*/p:cNvPr/@name')[0]
            if name in texts:txt(obj,texts[name])
            if name.startswith('!! SLEEVE ') and 'gradients' in cfg:
                j=int(name[-1]);stops=xp(obj,'./p:spPr/a:gradFill/a:gsLst/a:gs/a:srgbClr')
                for el,c in zip(stops,cfg['gradients'][j]):el.set('val',c.upper())
            if name.startswith(('!! SEASON ','!! CN ')) and 'label_colors' in cfg:
                j=int(name[-1])
                for el in xp(obj,'.//a:rPr/a:solidFill/a:srgbClr|.//a:defRPr/a:solidFill/a:srgbClr|.//a:endParaRPr/a:solidFill/a:srgbClr'):el.set('val',cfg['label_colors'][j].upper())
            if (name=='!! BACKDROP' and 'background' in cfg) or (name.startswith('!! INSERT PHOTO ') and 'images' in cfg):
                src=cfg['background'] if name=='!! BACKDROP' else cfg['images'][int(name[-1])]
                rel=rmap[xp(obj,'.//a:blip/@r:embed')[0]];target=rel.lstrip('/') if rel.startswith('/') else posixpath.normpath(posixpath.join('ppt/slides',rel))
                if target not in media:media[target]=img(root/src,Image.open(io.BytesIO(files[target])).size)
        files[k]=enc(s)
        note=f'ppt/notesSlides/notesSlide{i}.xml'
        if 'images' in cfg and note in files:
            notes=E.fromstring(files[note])
            for t in xp(notes,'.//a:t'):
                if t.text=='春花、夏荷、秋叶、冬柿为原创生成照片素材。':
                    t.text='原模板中的四季示例图片已替换。'
            files[note]=enc(notes)
    files.update(media);a.output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(a.output,'x',zipfile.ZIP_DEFLATED) as z:
        for k,v in files.items():z.writestr(k,v)
if __name__=='__main__':main()
