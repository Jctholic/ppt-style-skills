#!/usr/bin/env python3
"""Check the 6x5 template or replace its native photo fills and text."""
from __future__ import annotations

import argparse
import hashlib
import io
import posixpath
import re
import sys
import zipfile
from pathlib import Path
from xml.dom import Node, minidom

P = "http://schemas.openxmlformats.org/presentationml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
SLIDE = "ppt/slides/slide1.xml"
RELS = "ppt/slides/_rels/slide1.xml.rels"
A_GROUP = "入场组 A · 标题、印章、寄语"
B_GROUP = "入场组 B · 六列照片墙和地面反光"
SLOTS = {f"r{r}-c{c}" for c in range(1, 7) for r in range(1, 6)}
PHOTO_NAME = re.compile(r"photo-(r[1-5]-c[1-6])\.(jpg|jpeg|png|webp)", re.I)
TITLE_BITS = {"Title": {"text": "青 春", "limit": 2},
              "圆章文字": {"text": "不", "limit": 1},
              "标题下半部": {"text": "散 场", "limit": 2}}
FALLBACK = "Noto Serif CJK SC"
SAMPLE_GLYPHS = set(" 青春不散场")


def kids(n, tag):
    return [c for c in n.childNodes if c.nodeType == Node.ELEMENT_NODE and c.localName == tag]


def alln(n, tag):
    return list(n.getElementsByTagNameNS("*", tag))


def one(ls, label):
    if len(ls) != 1:
        raise ValueError(f"expected one {label}, found {len(ls)}")
    return ls[0]


def val(n, key):
    return n.getAttribute(key)


def ok(condition, text):
    if not condition:
        raise ValueError(text)


def path_member(target):
    name = (target.lstrip("/") if target.startswith("/")
            else posixpath.normpath(posixpath.join("ppt/slides", target)))
    ok(name.startswith("ppt/media/"), f"unexpected photo relationship: {target}")
    return name


def read_deck(path):
    with zipfile.ZipFile(path) as z:
        info = z.infolist()
        ok(sum(i.file_size for i in info) <= 120 * 1024 * 1024, "PPTX exceeds 120 MiB unpacked")
        files = {i.filename: z.read(i) for i in info}
        ok(len(files) == len(info), "duplicate PPTX members")
    return files


def check(files):
    ok([x for x in files if re.fullmatch(r"ppt/slides/slide\d+\.xml", x)] == [SLIDE],
       "expected the one-slide photo wall")
    slide = minidom.parseString(files[SLIDE])
    rels = minidom.parseString(files[RELS])
    rel = {val(r, "Id"): r for r in alln(rels, "Relationship")}
    tree = one(alln(slide, "spTree"), "shape tree")
    name = lambda n: val(alln(n, "cNvPr")[0], "name")
    top = {name(x): x for x in kids(tree, "grpSp")}
    ok(A_GROUP in top and B_GROUP in top, "one of the animated outer groups is missing")
    left = {name(n) for n in kids(top[A_GROUP], "sp")}
    ok(left == {*TITLE_BITS, "「不」字圆章", "毕业寄语"}, "title group structure changed")
    wall = top[B_GROUP]
    ok({name(n) for n in kids(wall, "sp")} == {f"底部柔和反光 {i}" for i in range(1, 7)},
       "six reflections must stay in the photo-wall group")
    columns = kids(wall, "grpSp")
    ok(len(columns) == 6, "expected six editable photo columns")
    slots = {}
    for c, column in enumerate(columns, 1):
        ok(name(column) == f"第 {c} 列 · 五张校园照片", "unexpected column name/order")
        photos = kids(column, "sp")
        ok(len(photos) == 5, f"expected five photo shapes in column {c}")
        for r, photo in enumerate(photos, 1):
            slot = f"r{r}-c{c}"
            ok(name(photo) == f"照片 {slot}", f"unexpected slot name: {name(photo)}")
            area = one(kids(photo, "spPr"), "photo geometry")
            ok(len(alln(area, "custGeom")) == 1 and len(alln(area, "lnTo")) == 3, f"non-quad photo shape {slot}")
            crop = one(alln(area, "srcRect"), "picture-fill crop")
            ext = one(alln(one(kids(area, "xfrm"), "local shape transform"), "ext"), "photo bounds")
            ref = one(alln(area, "blip"), "picture fill").getAttributeNS(R, "embed")
            relationship = rel[ref]
            ok(val(relationship, "TargetMode") != "External", f"photo {slot} is remotely linked")
            media = path_member(val(relationship, "Target"))
            ok(media.lower().endswith((".jpg", ".jpeg")) and files[media].startswith(b"\xff\xd8"),
               f"unsupported non-JPEG fill: {slot}")
            slots[slot] = (media, crop, int(val(ext, "cx")) / int(val(ext, "cy")))
    ok(set(slots) == SLOTS and len(set(item[0] for item in slots.values())) == 30,
       "each of the 30 slots needs its own editable media part")
    timing = one(kids(slide.documentElement, "timing"), "native animation timeline")
    group_ids = [val(alln(top[g], "cNvPr")[0], "id") for g in (A_GROUP, B_GROUP)]
    effects = [n for n in alln(timing, "cTn") if n.hasAttribute("presetID")]
    ok(len(effects) == 2, "expected two group Fly In effects")
    for i, (fx, sub, begin, duration, formula) in enumerate(zip(
        effects, ("8", "2"), ("0", "1100"), ("450", "520"), ("-#ppt_w/2", "1+#ppt_w/2")
    )):
        ok(val(fx, "presetID") == "2" and val(fx, "presetSubtype") == sub
           and val(fx, "presetClass") == "entr" and val(fx, "nodeType") == ("afterEffect" if i == 0 else "withEffect"),
           f"unexpected Fly In preset for group {i + 1}")
        wrapper = fx.parentNode.parentNode.parentNode
        delay = one(kids(one(kids(wrapper, "stCondLst"), "effect start list"), "cond"), "effect delay")
        ok(val(delay, "delay") == begin, f"unexpected delay for group {i + 1}")
        anims = alln(fx, "anim")
        ok(len(anims) == 2, f"expected editable x/y path data for group {i + 1}")
        for a in anims:
            ok(val(one(alln(a, "cTn"), "fly duration"), "dur") == duration,
               f"unexpected duration for group {i + 1}")
        ok({val(t, "spid") for t in alln(fx, "spTgt")} == {group_ids[i]}, "animation target is not the full group")
        ok(formula in [val(v, "val") for v in alln(anims[0], "strVal")], "fly direction path was changed")
    unique = len({hashlib.sha256(files[x[0]]).digest() for x in slots.values()})
    print(f"6 columns × 5 independent photos ({unique} distinct images); native Fly In: "
          "left title 450 ms; right wall+reflections 520 ms, starting at 1100 ms.")
    return slide, top, slots


def change_text(shape, text, family=None):
    tx = one(kids(shape, "txBody"), "editable text")
    ps = kids(tx, "p")
    if not ps or not alln(ps[0], "t"):
        raise ValueError("missing editable text run")
    first = ps[0].cloneNode(True)
    for p in ps:
        tx.removeChild(p)
    for line in text.splitlines():
        paragraph = first.cloneNode(True)
        ts = alln(paragraph, "t")
        for i, t in enumerate(ts):
            while t.firstChild:
                t.removeChild(t.firstChild)
            t.appendChild(tx.ownerDocument.createTextNode(line if i == 0 else ""))
        if family:
            for kind in ("latin", "ea", "cs"):
                for face in alln(paragraph, kind):
                    face.setAttribute("typeface", family)
        tx.appendChild(paragraph)


def replace(args):
    files = read_deck(args.deck)
    slide, top, slots = check(files)
    changed = 0
    if args.photos:
        try:
            from PIL import Image, ImageOps
        except ImportError as ex:
            raise ValueError("photo replacement needs Python Pillow; check and text-only replacement do not") from ex
        seen = set()
        for f in sorted(args.photos.iterdir()):
            if not f.is_file():
                continue
            match = PHOTO_NAME.fullmatch(f.name)
            if not match:
                continue
            slot = match[1].lower()
            ok(slot not in seen, f"duplicate named photo for {slot}")
            seen.add(slot)
            with Image.open(f) as im:
                ok(im.width * im.height <= 50_000_000, f"photo exceeds 50 MP: {f.name}")
                img = ImageOps.exif_transpose(im).convert("RGB")
                img.thumbnail((1100, 1100), Image.Resampling.LANCZOS)
            media, crop, ratio = slots[slot]
            w, h = img.size
            x = y = 0
            if w / h > ratio:
                x = round(50000 * (1 - ratio / (w / h)))
            else:
                y = round(50000 * (1 - (w / h) / ratio))
            for side, value in (("l", x), ("r", x), ("t", y), ("b", y)):
                crop.setAttribute(side, str(value))
            b = io.BytesIO()
            img.save(b, "JPEG", quality=84, optimize=True)
            files[media] = b.getvalue()
            changed += 1
        ok(bool(seen), "no matching photo-r{1..5}-c{1..6}.{jpg,jpeg,png,webp} files found")
        if args.require_all:
            ok(seen == SLOTS, "missing photos: " + ", ".join(sorted(SLOTS - seen)))
    elif args.require_all:
        raise ValueError("--require-all requires --photos")
    tit = {val(alln(s, "cNvPr")[0], "name"): s for s in kids(top[A_GROUP], "sp")}
    for key, text in (("Title", args.title_top), ("圆章文字", args.seal), ("标题下半部", args.title_bottom)):
        if text is not None or args.title_font:
            text = text if text is not None else TITLE_BITS[key]["text"]
            ok("\n" not in text and "\r" not in text and 1 <= len(text.replace(" ", "")) <= TITLE_BITS[key]["limit"],
               f"keep {key} to {TITLE_BITS[key]['limit']} characters and one line")
            use = args.title_font or (FALLBACK if set(text) - SAMPLE_GLYPHS else None)
            change_text(tit[key], text, use)
            changed += 1
    if args.caption:
        lines = args.caption.read_text(encoding="utf-8").strip().splitlines()
        ok(1 <= len(lines) <= 5 and all(1 <= len(l) <= 15 for l in lines),
           "use 1–5 short caption lines, max 15 characters per line")
        change_text(tit["毕业寄语"], "\n".join(lines))
        changed += 1
    ok(changed > 0, "no changes requested")
    files[SLIDE] = slide.toxml(encoding="UTF-8", standalone=True)
    check(files)
    ok(args.output.suffix.lower() == ".pptx", "write a .pptx file")
    with args.output.open("xb") as f:
        with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED) as out:
            for key, value in files.items():
                out.writestr(key, value)
    print(f"Wrote {args.output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest="mode", required=True)
    checkp = cmd.add_parser("check", help="check original geometry and animation")
    checkp.add_argument("deck", type=Path)
    rp = cmd.add_parser("replace", help="replace photo fills and/or short text in a new file")
    rp.add_argument("deck", type=Path)
    rp.add_argument("output", type=Path)
    rp.add_argument("--photos", type=Path)
    rp.add_argument("--require-all", action="store_true")
    rp.add_argument("--title-top")
    rp.add_argument("--seal")
    rp.add_argument("--title-bottom")
    rp.add_argument("--title-font")
    rp.add_argument("--caption", type=Path, help="UTF-8 file, one short line per row")
    args = parser.parse_args()
    try:
        if args.mode == "check":
            check(read_deck(args.deck))
        else:
            replace(args)
    except (ValueError, OSError, KeyError, IndexError, zipfile.BadZipFile) as ex:
        parser.exit(1, f"photo-wall: {ex}\n")


if __name__ == "__main__":
    main()
