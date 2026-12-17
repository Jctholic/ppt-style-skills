#!/usr/bin/env python3
"""Validate the native compatibility template or replace coordinated alpha PNGs."""
from __future__ import annotations

import argparse
from io import BytesIO
from pathlib import Path
import posixpath
import re
import sys
import zipfile
from xml.dom import Node, minidom

from PIL import Image, ImageEnhance, ImageOps

R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
SLIDE = "ppt/slides/slide1.xml"
RELS = "ppt/slides/_rels/slide1.xml.rels"
V, PERSON, OBJECT = ("V 字照片 · 普通透明图片", "置顶完整人物 · 普通透明图片", "破框足球 · 普通透明图片")
MOTION, TEXT, GHOST = "V 字与完整人物 · 联动组", "题字与正文 · 入场组", "全幅低对比同款人物"
TITLE, SUB = "文字 / Title", "文字 / 副标题"
PARA1, PARA2 = "文字 / 第一段", "文字 / 第二段"
SAMPLE_GLYPHS = set("热血逐梦以热爱之名，赴青春赛场 ")
SHAPE_RATIO = 515 / 768
EMU = 9525


def ok(q, message):
    if not q:
        raise ValueError(message)


def kids(node, name):
    return [c for c in node.childNodes if c.nodeType == Node.ELEMENT_NODE and c.localName == name]


def alln(node, name):
    return list(node.getElementsByTagNameNS("*", name))


def one(elems, label):
    ok(len(elems) == 1, f"expected one {label}, found {len(elems)}")
    return elems[0]


def a(node, key):
    return node.getAttribute(key)


def label(node):
    return a(alln(node, "cNvPr")[0], "name")


def objid(node):
    return a(alln(node, "cNvPr")[0], "id")


def deck(path):
    with zipfile.ZipFile(path) as z:
        infos = z.infolist()
        ok(sum(i.file_size for i in infos) < 125 * 1024 * 1024, "PPTX exceeds 125 MiB unpacked")
        files = {i.filename: z.read(i) for i in infos}
        ok(len(files) == len(infos), "duplicate PPTX members")
    return files


def member(relpath):
    m = relpath.lstrip("/") if relpath.startswith("/") else posixpath.normpath(posixpath.join("ppt/slides", relpath))
    ok(m.startswith("ppt/media/"), f"unexpected picture target: {relpath}")
    return m


def xml_geom(node, key):
    p = one(kids(node, key), "local geometry")
    return one(kids(p, "xfrm"), "editable transform")


def gh(tr, node, x, y):
    e = one(kids(tr, node), node)
    return int(a(e, x)), int(a(e, y))


def img_bytes(pic, reltable, files):
    fill = one(kids(pic, "blipFill"), "ordinary picture fill")
    ref = one(kids(fill, "blip"), "picture data reference").getAttributeNS(R, "embed")
    rel = reltable[ref]
    ok(a(rel, "TargetMode") != "External", f"external photo: {label(pic)}")
    key = member(a(rel, "Target"))
    return key, files[key]


def check(files):
    ok([p for p in files if re.fullmatch(r"ppt/slides/slide\d+\.xml", p)] == [SLIDE],
       "expected a one-slide chevron template")
    s = minidom.parseString(files[SLIDE])
    rels = {a(e, "Id"):e for e in alln(minidom.parseString(files[RELS]), "Relationship")}
    tree = one(alln(s, "spTree"), "shape tree")
    top_groups = {label(p): p for p in kids(tree, "grpSp")}
    motion, copy = top_groups[MOTION], top_groups[TEXT]
    inside = kids(motion, "pic")
    ok([label(p) for p in inside] == [V, PERSON], "require the V below the full person in one native movement group")
    outer = {label(p): p for p in kids(tree, "pic")}
    ghost, ball = outer[GHOST], outer[OBJECT]
    ok(list(tree.childNodes).index(ball) > list(tree.childNodes).index(motion), "break-out object must be above the moving photo group")
    for shape in alln(tree, "spPr"):
        ok(not kids(shape, "blipFill"), "custom image-filled geometry can stretch photograph in a different viewer")
    editable = {label(p):p for p in kids(copy, "sp")}
    ok(set(editable) == {TITLE, SUB, PARA1, PARA2}
       and all(kids(p,"txBody") for p in editable.values()), "title and paragraphs must remain editable")
    layers = {}
    pose = []
    for pic in [*inside, ball]:
        key, raw = img_bytes(pic, rels, files)
        with Image.open(BytesIO(raw)) as im:
            ok(im.format == "PNG", f"{label(pic)} is not a transparent PNG")
            ok(im.width * im.height <= 30_000_000, "picture exceeds 30 MP")
            channels = im.convert("RGBA").getchannel("A")
            ok(channels.getextrema() == (0,255), f"{label(pic)} needs actual transparent and opaque pixels")
            tr = xml_geom(pic,"spPr")
            off = gh(tr,"off","x","y"); ext = gh(tr,"ext","cx","cy")
            ok(min(ext) > 0 and abs(ext[0]/im.width-ext[1]/im.height) < .02,
               f"non-uniformly placed PNG: {label(pic)}")
            pose.append((*off,*ext))
        crop = kids(one(kids(pic,"blipFill"),"ordinary picture"),"srcRect")
        ok(not any(a(e,side) not in ("","0") for e in crop for side in ("l","t","r","b")),
           f"do not crop an already-masked PNG: {label(pic)}")
        layers[label(pic)]=(pic,key)
    ok(len({v[1] for v in layers.values()})==3,"the three PNG media parts must be independent")
    group_transform = xml_geom(motion,"grpSpPr")
    ok(gh(group_transform,"off","x","y")==gh(group_transform,"chOff","x","y")
      and gh(group_transform,"ext","cx","cy")==gh(group_transform,"chExt","cx","cy"),"photo group must use identity coordinate mapping")
    timeline=one(kids(s.documentElement,"timing"),"native timing tree")
    effects=[v for v in alln(timeline,"cTn") if v.hasAttribute("presetID")]
    ok(len(effects)==3, "expected the three native effects")
    for i,(real,target,preset,delay,ms,path) in enumerate(zip(effects,(motion,copy,ball),("2","2","10"),
        ("0","710","1130"),("740","520","310"),("#ppt_x-0.296875","#ppt_x-0.180000",None))):
        ok(a(real,"presetID")==preset and a(real,"presetClass")=="entr" and a(real,"nodeType")==("afterEffect" if i==0 else "withEffect"), "unexpected effect category")
        outer_cond=one(kids(real.parentNode.parentNode.parentNode,"stCondLst"),"timing start list")
        ok(a(one(kids(outer_cond,"cond"),"delay"),"delay")==delay,"unexpected delay")
        ok({a(v,"spid") for v in alln(real,"spTgt")}=={objid(target)},"wrong animation target")
        if path is not None:
            fx=alln(real,"anim")
            ok(len(fx)==2 and path in [a(n,"val") for n in alln(fx[0],"strVal")],"incorrect horizontal start offset")
            ok({a(v,"dur") for el in fx for v in alln(el,"cTn")}=={ms},"incorrect slide-in duration")
        else:
            fad=one(alln(real,"animEffect"),"object fade")
            ok(a(fad,"filter")=="fade" and a(one(alln(fad,"cTn"),"fade duration"),"dur")==ms,"incorrect fade")
    print("Verified 3 ordinary transparent PNG pictures, native text and automatic 0.74s V+person / 0.71+0.52s copy / 1.13+0.31s foreground animation.")
    return s, layers, motion, editable, img_bytes(ghost,rels,files)[0]


def set_geom(node, tag, geometry):
    tr=xml_geom(node,tag)
    x,y,w,h=geometry
    for name,(ak,av),(bk,bv) in (
      ("off",("x",x),("y",y)),("ext",("cx",w),("cy",h)),
      ("chOff",("x",x),("y",y)),("chExt",("cx",w),("cy",h))):
        for el in kids(tr,name):
            el.setAttribute(ak,str(round(av*EMU)));el.setAttribute(bk,str(round(bv*EMU)))


def changing_layers(args, files, layers, motion, ghost_key):
    refs=[args.v,args.person,args.object]
    if not any(refs):
        ok(not args.ghost, "--ghost belongs to a new set of three layers")
        return 0
    ok(all(refs), "supply all three aligned PNG canvases: --v, --person, --object")
    img=[]
    for p in refs:
        with Image.open(p) as im:
            ok(im.format=="PNG" and im.width*im.height<=30_000_000, f"need a PNG under 30 MP: {p}")
            im=im.convert("RGBA")
            ok(im.getchannel("A").getextrema()==(0,255),f"need real transparent edges and an opaque subject: {p}")
            img.append(im)
    w,h=img[0].size
    ok(all(i.size==(w,h) for i in img), "the three full canvases must have exactly the same pixel dimensions")
    ok(abs(w/h-SHAPE_RATIO)<.005, "use a 515×768 canvas or a proportional multiple")
    vb=img[0].getchannel("A").getbbox()
    ok(vb[1]<=2 and vb[3]>=h-2,"the V crop should span the full canvas height")
    scale=720/h
    left=684+(483-w*scale)/2
    geom=[]
    for source,k in zip(img,(V,PERSON,OBJECT)):
        pic,key=layers[k]
        bbox=source.getchannel("A").getbbox()
        cropped=source.crop(bbox)
        buffer=BytesIO();cropped.save(buffer,"PNG",optimize=True)
        files[key]=buffer.getvalue()
        dims=(left+bbox[0]*scale,bbox[1]*scale,cropped.width*scale,cropped.height*scale)
        set_geom(pic,"spPr",dims);geom.append(dims)
    x,y=min(v[0] for v in geom[:2]),min(v[1] for v in geom[:2])
    w,h=max(q[0]+q[2] for q in geom[:2])-x,max(q[1]+q[3] for q in geom[:2])-y
    set_geom(motion,"grpSpPr",(x,y,w,h))
    if args.ghost:
        with Image.open(args.ghost) as g:
            ok(g.width*g.height<=30_000_000,"ghost photo exceeds 30 MP")
            g=ImageOps.fit(ImageOps.exif_transpose(g).convert("RGB"),(1280,720),Image.Resampling.LANCZOS)
            g=ImageEnhance.Color(g).enhance(.14)
    else:
        # Never leave the original athlete as a ghost when the user supplies another person.
        g=Image.new("RGB",(1280,720),"#F9F6EE")
    b=BytesIO();g.save(b,"JPEG",quality=86,optimize=True);files[ghost_key]=b.getvalue()
    return 3


def changing_text(shape,text,font=None):
    body=one(kids(shape,"txBody"),"editable text body")
    paragraphs=kids(body,"p")
    p0=paragraphs[0].cloneNode(True)
    for p in paragraphs:body.removeChild(p)
    for line in text.splitlines():
        p=p0.cloneNode(True)
        for i,t in enumerate(alln(p,"t")):
            while t.firstChild:t.removeChild(t.firstChild)
            t.appendChild(p.ownerDocument.createTextNode(line if not i else ""))
        if font:
            for family in ("latin","ea","cs"):
                for f in alln(p,family):f.setAttribute("typeface",font)
        body.appendChild(p)


def replace(args):
    files=deck(args.deck)
    s,layers,motion,editable,ghost_key=check(files)
    n=changing_layers(args,files,layers,motion,ghost_key)
    for key,data,limit in ((TITLE,args.title,4),(SUB,args.subtitle,17),(PARA1,args.paragraph_1,20),(PARA2,args.paragraph_2,20)):
        if data is None:
            continue
        lines=data.strip().splitlines()
        ok(1<=len(lines)<=(1 if key in (TITLE,SUB) else 2) and all(1<=len(l)<=limit for l in lines),
           f"{key}: use at most {limit} characters on each line; inspect final fit")
        font=None
        if key in (TITLE,SUB):
            font=args.title_font or ("Noto Serif CJK SC" if set(data)-SAMPLE_GLYPHS else None)
        changing_text(editable[key],data.strip(),font);n+=1
    ok(n>0,"no changes requested")
    files[SLIDE]=s.toxml(encoding="UTF-8",standalone=True)
    check(files)
    ok(args.output.suffix.lower()==".pptx","use .pptx output")
    with args.output.open("xb") as f:
        with zipfile.ZipFile(f,"w",zipfile.ZIP_DEFLATED) as out:
            for k,v in files.items():out.writestr(k,v)
    print(f"Wrote {args.output}")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("check");a.add_argument("deck",type=Path)
    b=sub.add_parser("replace");b.add_argument("deck",type=Path);b.add_argument("output",type=Path)
    for flag in ("--v","--person","--object","--ghost"):b.add_argument(flag,type=Path)
    for flag in ("--title","--subtitle","--title-font","--paragraph-1","--paragraph-2"):b.add_argument(flag)
    args=parser.parse_args()
    try:
        if args.cmd=="check":check(deck(args.deck))
        else:replace(args)
    except (ValueError, OSError, KeyError, IndexError, zipfile.BadZipFile) as e:
        parser.exit(1,f"chevron-layers: {e}\n")


if __name__=="__main__":
    main()
