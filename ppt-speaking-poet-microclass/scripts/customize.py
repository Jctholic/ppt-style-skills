#!/usr/bin/env python3
"""Replace the aligned portrait clip, background, and native timed captions."""
import argparse,json,re,posixpath,subprocess,tempfile
from io import BytesIO
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as E
from PIL import Image, ImageOps
N={"p":"http://schemas.openxmlformats.org/presentationml/2006/main",
   "a":"http://schemas.openxmlformats.org/drawingml/2006/main",
   "r":"http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
U=9525
def xp(o,s):return o.xpath(s,namespaces=N)
def part(obj,rel):
    rid=xp(obj,".//a:blip")[0].get("{"+N["r"]+"}embed")
    t=rel[rid];return t.lstrip("/") if t.startswith("/") else posixpath.normpath(posixpath.join("ppt/slides",t))
def update(obj,text):
    body=xp(obj,"./p:txBody")[0];pars=xp(body,"./a:p");first=pars[0]
    for p in pars:body.remove(p)
    for ch in list(text) or [""]:
        p=deepcopy(first);runs=xp(p,".//a:t")
        runs[0].text=ch
        for run in runs[1:]:run.text=""
        body.append(p)
def jpeg(im):
    out=BytesIO();im.convert("RGB").save(out,"JPEG",quality=93,optimize=True);return out.getvalue()
def video_box(s):
    vals=tuple(map(int,s.split(",")))
    if len(vals)!=4:raise ValueError("box must have 4 numbers")
    x,y,w,h=vals
    if min(x,y)<0 or min(w,h)<=0 or w%2 or h%2 or x+w>1280 or y+h>720:raise ValueError("invalid video box")
    return vals
def run(*argv):return subprocess.run(argv,check=True,capture_output=True).stdout
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--template",type=Path,default=Path(__file__).resolve().parents[1]/"assets/template.pptx")
    p.add_argument("--scene",type=Path);p.add_argument("--video",type=Path);p.add_argument("--video-box",type=video_box)
    p.add_argument("--content",type=Path);p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    if args.template.resolve()==args.output.resolve():p.error("Output must not overwrite template")
    if (args.scene or args.video_box) and not args.video:p.error("Scene or video-box changes require matching video")
    cfg=json.loads(args.content.read_text(encoding="utf-8")) if args.content else {}
    if ("clauses" in cfg)!=("startsMs" in cfg):p.error("Provide clauses and startsMs together")
    if "clauses" in cfg and not args.video:p.error("Changed narration requires corresponding video")
    with ZipFile(args.template) as z:fs={n:z.read(n) for n in z.namelist()}
    k="ppt/slides/slide1.xml";r=E.fromstring(fs[k]);rel={e.get("Id"):e.get("Target") for e in E.fromstring(fs["ppt/slides/_rels/slide1.xml.rels"])}
    objs={xp(o,"./*/p:cNvPr")[0].get("name"):o for o in xp(r,".//p:sp|.//p:pic")}
    for key,name in [("author","AUTHOR"),("courtesy","COURTESY NAME"),("description","AUTHOR DESCRIPTION"),("seal","SEAL TEXT")]:
        if key in cfg:update(objs[name],str(cfg[key]))
    video=objs["TALKING PORTRAIT — spoken video"];scene=objs["SCENE"]
    duration=13.28
    if args.video:
        xf=xp(video,"./p:spPr/a:xfrm")[0];off=xp(xf,"./a:off")[0];ext=xp(xf,"./a:ext")[0]
        box=args.video_box or tuple(round(int(v)/U) for v in (off.get("x"),off.get("y"),ext.get("cx"),ext.get("cy")))
        x,y,w,h=box
        src=json.loads(run("ffprobe","-v","error","-show_streams","-show_format","-of","json",str(args.video)))
        audio=[s for s in src["streams"] if s["codec_type"]=="audio"]
        vv=next(s for s in src["streams"] if s["codec_type"]=="video")
        if not audio:p.error("Talking portrait video must have an audio track")
        if abs(vv["width"]/vv["height"]-w/h)>.035:p.error("Video aspect must match its slide box")
        with tempfile.TemporaryDirectory() as d:
            dest=Path(d)/"clip.mp4";poster=Path(d)/"poster.jpg"
            run("ffmpeg","-v","error","-y","-i",str(args.video),"-vf",f"scale={w}:{h}","-c:v","libx264","-pix_fmt","yuv420p","-crf","21","-c:a","aac","-b:a","128k","-movflags","+faststart",str(dest))
            duration=float(run("ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(dest)))
            run("ffmpeg","-v","error","-y","-i",str(dest),"-frames:v","1",str(poster))
            fs["ppt/media/dufu-talk.mp4"]=dest.read_bytes()
            fs[part(video,rel)]=poster.read_bytes()
        off.set("x",str(x*U));off.set("y",str(y*U));ext.set("cx",str(w*U));ext.set("cy",str(h*U))
    if args.scene:
        with Image.open(args.scene) as im:
            fs[part(scene,rel)]=jpeg(ImageOps.fit(ImageOps.exif_transpose(im),(1280,720),method=Image.Resampling.LANCZOS))
    if "clauses" in cfg:
        clauses,ms=cfg["clauses"],cfg["startsMs"]
        if not isinstance(clauses,list) or not 1<=len(clauses)<=6 or any(not isinstance(x,str) or not 1<=len(x)<=10 for x in clauses):p.error("1–6 nonempty columns of at most 10 characters")
        if not isinstance(ms,list) or len(ms)!=len(clauses) or any(type(x)!=int or not 0<=x<duration*1000 for x in ms) or ms!=sorted(ms):p.error("Invalid startsMs")
        effects=xp(r,".//p:cTn[@presetClass='entr']");assert len(effects)==6
        for i in range(6):
            update(objs[f"VERSE {i}"],clauses[i] if i<len(clauses) else "")
            xp(effects[i],"./p:stCondLst/p:cond")[0].set("delay",str(ms[i] if i<len(ms) else round(duration*1000)))
    fs[k]=E.tostring(r,encoding="UTF-8",xml_declaration=True,standalone=True)
    if args.video or args.scene or cfg:
        nk="ppt/notesSlides/notesSlide1.xml"
        if nk in fs:
            notes=E.fromstring(fs[nk])
            for t in xp(notes,"//a:t"):
                if t.text and ("杜甫" in t.text or "口型" in t.text or "旁白" in t.text or "生成" in t.text):
                    t.text="原模板说明："+t.text
            fs[nk]=E.tostring(notes,encoding="UTF-8",xml_declaration=True,standalone=True)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(args.output,"x",ZIP_DEFLATED) as z:
        for n,v in fs.items():z.writestr(n,v)
    print(args.output)
if __name__=="__main__":main()
