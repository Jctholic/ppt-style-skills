"""Adapt the five timeline nodes and keep both copies of every seam identical."""
import argparse
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as ET

TEMPLATE = Path(__file__).resolve().parents[1] / 'assets/template.pptx'
MEDIA = ['ppt/media/image' + (str(i+1) if i else '') + '.png' for i in range(5)]
SLIDES = [f'ppt/slides/slide{i+1}.xml' for i in range(5)]

def fields(i):
    return dict(year=f'year{i}', title=f'title{i}', line1=f'body{i}0', line2=f'body{i}1')

def replace_images(parts, paths):
    from PIL import Image, ImageOps, ImageDraw
    panels = []
    for i, path in enumerate(paths):
        if path is None:
            with Image.open(BytesIO(parts[MEDIA[i]])) as im:
                panels.append(im.convert('RGB').crop((im.width-1280, 0, im.width, 720)))
            continue
        with Image.open(path) as src:
            panel = ImageOps.fit(ImageOps.exif_transpose(src).convert('RGB'), (1280,720))
        shade = Image.radial_gradient('L').resize(panel.size).point(lambda v: 95+v*.38)
        panel = Image.composite(Image.new('RGB',panel.size), panel, shade)
        pen = ImageDraw.Draw(panel,'RGBA')
        pen.rectangle((0 if i else 640,358,1279 if i<4 else 640,361),(255,255,255,191))
        pen.ellipse((618,338,661,381),fill='white')
        panels.append(panel)
    for i, name in enumerate(MEDIA):
        if paths[i] is None and (not i or paths[i-1] is None):
            continue
        pair = Image.new('RGB',(2560 if i else 1280,720))
        if i:
            pair.paste(panels[i-1],(0,0))
        pair.paste(panels[i],(1280 if i else 0,0))
        out = BytesIO()
        pair.save(out,'PNG')
        parts[name] = out.getvalue()
        notes = f'ppt/notesSlides/notesSlide{i+1}.xml'
        if notes in parts:
            root = ET.fromstring(parts[notes])
            for text in root.iter('{*}t'):
                if (text.text or '').startswith('模板中的历史场景'):
                    text.text = '本页含替换后的时间轴配图，请按实际来源更新署名。'
            parts[notes] = ET.tostring(root,encoding='UTF-8',xml_declaration=True)

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('data', nargs='?', type=Path)
    cli.add_argument('output', nargs='?', type=Path)
    args = cli.parse_args()
    with ZipFile(TEMPLATE) as z:
        parts = {k:z.read(k) for k in z.namelist()}
    roots = [ET.fromstring(parts[k]) for k in SLIDES]
    copies = {}
    for root in roots:
        for shape in root.iter('{*}sp'):
            key = shape.find('.//{*}cNvPr').get('name')
            copies.setdefault(key,[]).append(shape.find('.//{*}t'))
    if not args.data:
        rows = [{**{k:copies[v][0].text for k,v in fields(i).items()},'image':''} for i in range(5)]
        print(json.dumps(rows,ensure_ascii=False,indent=2))
        return
    if not args.output or args.output.suffix.lower()!='.pptx' or args.output.exists():
        cli.error('Choose a new .pptx file')
    rows = json.loads(args.data.read_text(encoding='utf-8-sig'))
    if not isinstance(rows,list) or len(rows)!=5:
        cli.error('Expected five timeline nodes')
    paths = [None]*5
    for i,row in enumerate(rows):
        keys = fields(i)
        if not isinstance(row,dict) or set(row)-set(keys)-{'image'}:
            cli.error(f'Invalid fields at node {i+1}')
        for key,value in row.items():
            if not isinstance(value,str) or '\n' in value or '\r' in value:
                cli.error(f'Expected single-line string at node {i+1}: {key}')
            if key=='image':
                if value:
                    paths[i] = args.data.parent/value
            else:
                for text in copies[keys[key]]:
                    text.text = value
    for name,root in zip(SLIDES,roots):
        parts[name] = ET.tostring(root,encoding='UTF-8',xml_declaration=True)
    if any(paths):
        replace_images(parts,paths)
    with ZipFile(args.output,'x',ZIP_DEFLATED) as out:
        for name,data in parts.items():
            out.writestr(name,data)

if __name__=='__main__':
    main()
