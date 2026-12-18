#!/usr/bin/env python3
"""Customize the two-state editable portrait pop-out template."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
from lxml import etree as ET
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
NS = {"p":"http://schemas.openxmlformats.org/presentationml/2006/main",
      "a":"http://schemas.openxmlformats.org/drawingml/2006/main"}
W, H = 1280, 720

def image_bytes(im, fmt):
    b=BytesIO()
    if fmt=="JPEG": im.convert("RGB").save(b,fmt,quality=88,optimize=True)
    else: im.save(b,fmt,optimize=True)
    return b.getvalue()

def find_font(config, base):
    if config.get("font"):
        return str(base/config["font"]), int(config.get("font_index",0))
    for path,index in [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",2),
        ("/System/Library/Fonts/PingFang.ttc",0),
        ("/System/Library/Fonts/STHeiti Light.ttc",0),
        ("C:/Windows/Fonts/msyh.ttc",0),
    ]:
        if Path(path).is_file(): return path,index
    raise ValueError("A Chinese font is required; set font and optional font_index in config.")

def generate_media(config, base):
    bg=ImageOps.fit(Image.open(base/config["landscape"]).convert("RGB"),(W,H),method=Image.Resampling.LANCZOS)
    raw=Image.open(base/config["portrait"])
    if not ("A" in raw.getbands() or "transparency" in raw.info):
        raise ValueError("portrait must be a transparent PNG")
    subject=raw.convert("RGBA")
    alpha=subject.getchannel("A")
    if alpha.getextrema()[0]>=250 or not alpha.point(lambda v:255 if v>30 else 0).getbbox():
        raise ValueError("portrait must contain both visible and transparent pixels")
    subject=subject.crop(alpha.point(lambda v:255 if v>15 else 0).getbbox())
    ratio=subject.width/subject.height
    if ratio>0.77 or ratio<0.18:
        raise ValueError("Use a full-head, portrait-proportioned cutout (width/height 0.18–0.77)")
    subject.thumbnail((850,1300),Image.Resampling.LANCZOS)
    def composite(x,y,h):
        fg=subject.resize((round(h*ratio),h),Image.Resampling.LANCZOS)
        img=bg.convert("RGBA")
        img.alpha_composite(fg,(round(x-fg.width/2),y))
        return img.convert("RGB")
    photo=composite(770,104,607)
    blur=ImageEnhance.Brightness(composite(621,104,607).filter(ImageFilter.GaussianBlur(22))).enhance(.47)
    font,index=find_font(config,base)
    def ft(size): return ImageFont.truetype(font,size,index=index)
    im=Image.new("RGB",(W,H),"#f9f8f8");d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,28),fill="#fff")
    d.rectangle((11,6,25,20),fill="#c43b28")
    d.text((33,5),"演示文稿  -  PowerPoint",fill="#4c5055",font=ft(13))
    d.text((1169,5),"—     □     ×",fill="#50545a",font=ft(13))
    d.rectangle((0,28,W,54),fill="#fbfbfb")
    for x,t in [(14,"文件"),(72,"开始"),(124,"插入"),(180,"设计"),(241,"切换"),(305,"动画"),(370,"幻灯片放映"),(471,"审阅"),(528,"视图"),(584,"帮助")]:
        d.text((x,32),t,font=ft(13),fill="#4c4c4c")
    d.rectangle((67,51,101,54),fill="#c43b28")
    d.rectangle((0,54,W,111),fill="#fff")
    for i,t in enumerate(["粘贴","剪切","复制","新建幻灯片","版式","字体","字号","对齐","形状","排列","设计器"]):
        x=15+i*107;d.rounded_rectangle((x+16,62,x+36,79),radius=2,outline="#adb1b6")
        d.line((x+21,67,x+32,75),fill="#788a9a",width=2);d.text((x+6,82),t,font=ft(10),fill="#56595e")
    d.line((0,112,W,112),fill="#d1d3d4",width=2)
    d.rectangle((0,113,152,694),fill="#eeeeee")
    d.rectangle((11,124,139,204),outline="#c27937",width=2)
    im.paste(photo.resize((124,70),Image.Resampling.LANCZOS),(13,129))
    d.text((15,213),"1",font=ft(10),fill="#74777a")
    d.rectangle((154,112,W,694),fill="#e6e7e8")
    im.paste(bg.resize((940,529),Image.Resampling.LANCZOS),(247,137))
    d.rectangle((0,695,W,H),fill="#fbfbfb");d.text((12,698),"幻灯片 1，共 1 张",font=ft(11),fill="#666")
    src=[(0,0),(1279,0),(1279,719),(0,719)]
    dst=[(105,0),(1175,0),(1450,320),(-170,320)]
    m=[];v=[]
    for (x,y),(u,b) in zip(dst,src):
        m.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-b*x,-b*y]])
        v.extend([u,b])
    co=np.linalg.solve(np.array(m,float),np.array(v,float))
    tilted=im.convert("RGBA").transform((1280,320),Image.Transform.PERSPECTIVE,tuple(co),Image.Resampling.BICUBIC,fillcolor=(0,0,0,0))
    if config.get("foreground"):
        fg=Image.open(base/config["foreground"]).convert("RGBA").resize((720,128),Image.Resampling.LANCZOS)
    else:
        fg=bg.crop((395,592,1115,720)).convert("RGBA")
        arr=np.tile(np.clip((np.arange(128)-7)/42,0,1)[:,None],(1,720))
        fg.putalpha(Image.fromarray((arr*255).astype(np.uint8)))
    media={"ppt/media/image.jpeg":image_bytes(blur,"JPEG"),
           "ppt/media/image2.jpeg":image_bytes(im,"JPEG"),
           "ppt/media/image.png":image_bytes(tilted,"PNG"),
           "ppt/media/image2.png":image_bytes(subject,"PNG"),
           "ppt/media/image5.png":image_bytes(fg,"PNG")}
    return media,ratio

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config",required=True,type=Path)
    ap.add_argument("--output",required=True,type=Path)
    ap.add_argument("--template",type=Path,default=ROOT/"assets/template.pptx")
    args=ap.parse_args()
    if args.output.exists(): ap.error("Output already exists; choose a new name.")
    config=json.loads(args.config.read_text(encoding="utf-8"))
    if bool(config.get("landscape")) != bool(config.get("portrait")):
        ap.error("landscape and portrait must be supplied together")
    if config.get("foreground") and not config.get("landscape"):
        ap.error("foreground requires landscape and portrait")
    if "tags" in config and (not isinstance(config["tags"],list) or len(config["tags"])!=3 or not all(isinstance(t,str) and len(t)<=8 for t in config["tags"])):
        ap.error("tags must contain exactly three strings, up to eight characters each")
    if "title" in config and (not isinstance(config["title"],str) or len(config["title"])>10):ap.error("title: at most ten characters")
    desc=config.get("description")
    if desc is not None:
        if not isinstance(desc,str):ap.error("description must be text")
        lines=desc.splitlines()
        if not 1<=len(lines)<=3 or any(len(line)>27 for line in lines):ap.error("description: 1–3 lines, each up to 27 characters")
        lines += [""]*(3-len(lines))
    with ZipFile(args.template) as z: files={k:z.read(k) for k in z.namelist()}
    ratio=None
    if config.get("landscape"):
        media,ratio=generate_media(config,args.config.resolve().parent);files.update(media)
    for i in (1,2):
        p=f"ppt/slides/slide{i}.xml"; root=ET.fromstring(files[p])
        for s in root.xpath(".//p:spTree/p:sp|.//p:spTree/p:pic",namespaces=NS):
            cp=s.xpath(".//p:cNvPr",namespaces=NS)[0];name=cp.get("name")
            nodes=s.xpath(".//a:t",namespaces=NS)
            if name=="!! Title" and "title" in config:nodes[0].text=config["title"]
            elif name=="!! Explanation" and desc is not None:
                assert len(nodes)==3
                for node,line in zip(nodes,lines):node.text=line
            elif name.startswith("!! Label ") and "tags" in config:nodes[0].text=config["tags"][int(name[-1])]
            elif name=="!! Leader" and ratio is not None:
                off=s.xpath("./p:spPr/a:xfrm/a:off",namespaces=NS)[0]
                ext=s.xpath("./p:spPr/a:xfrm/a:ext",namespaces=NS)[0]
                height=int(ext.get("cy"));width=round(height*ratio)
                center=int(off.get("x"))+int(ext.get("cx"))//2
                off.set("x",str(center-width//2));ext.set("cx",str(width))
        files[p]=ET.tostring(root,encoding="UTF-8",xml_declaration=True,standalone=True)
        nk=f"ppt/notesSlides/notesSlide{i}.xml"
        if ratio is not None and nk in files:
            note=ET.fromstring(files[nk])
            for t in note.xpath(".//a:t",namespaces=NS):
                if t.text and "人物与田野为原创" in t.text:
                    t.text="已替换人物与背景，请核对新素材的来源和授权。"
            files[nk]=ET.tostring(note,encoding="UTF-8",xml_declaration=True,standalone=True)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(args.output,"x",ZIP_DEFLATED) as out:
        for path,blob in files.items():out.writestr(path,blob)
    print(args.output)
if __name__=="__main__":main()
