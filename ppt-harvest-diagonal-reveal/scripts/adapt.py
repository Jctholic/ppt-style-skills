"""Adapt both slides of the native diagonal reveal, keeping photo registration."""
import argparse
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as ET

TEMPLATE = Path(__file__).resolve().parents[1] / 'assets/cover.pptx'

def fields(root):
    result = {}
    for shape in root.iter('{*}sp'):
        runs = list(shape.iter('{*}t'))
        if runs:
            name = next(shape.iter('{*}cNvPr')).get('name')
            if len(runs) != 1 or name in result:
                raise ValueError('Unexpected text structure')
            result[name] = runs[0]
    return result

def images(args):
    from PIL import Image, ImageOps, ImageFilter, ImageEnhance
    parts = {}
    def put(index, im):
        buf = BytesIO()
        im.save(buf, 'PNG')
        for n in (index, index+3):
            parts[f'ppt/media/image{n if n>1 else ""}.png'] = buf.getvalue()
    if args.image:
        with Image.open(args.image) as src:
            color = ImageOps.fit(ImageOps.exif_transpose(src).convert('RGB'), (1920,1080))
        put(2, color)
        # The gray picture is placed from y=10% to 90%, with black bars above and below.
        gray = ImageOps.grayscale(color.crop((0,108,1920,972)))
        put(1, ImageEnhance.Brightness(gray.filter(ImageFilter.GaussianBlur(3))).enhance(.80))
    if args.title:
        with Image.open(args.title) as src:
            ink = src.convert('RGBA')
            alpha = ink.getchannel('A')
            if src.format != 'PNG' or not alpha.getbbox() or alpha.getextrema()[0] != 0:
                raise ValueError('Expected a transparent title PNG')
            ink = ImageOps.contain(ink.crop(alpha.getbbox()), (946,360), Image.Resampling.LANCZOS)
            canvas = Image.new('RGBA', (946,360))
            canvas.alpha_composite(ink, ((946-ink.width)//2,(360-ink.height)//2))
            put(3, canvas)
    return parts

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('copy', nargs='?', type=Path)
    cli.add_argument('output', nargs='?', type=Path)
    cli.add_argument('--image', type=Path)
    cli.add_argument('--title', type=Path)
    args = cli.parse_args()
    with ZipFile(TEMPLATE) as src:
        slides = {f'ppt/slides/slide{i}.xml':ET.fromstring(src.read(f'ppt/slides/slide{i}.xml')) for i in (1,2)}
        if not any(vars(args).values()):
            print(json.dumps({k:v.text for k,v in fields(list(slides.values())[1]).items()},ensure_ascii=False,indent=2))
            return
        if not args.copy or not args.output or args.output.suffix.lower() != '.pptx':
            cli.error('Supply copy.json and a new .pptx output')
        edits = json.loads(args.copy.read_text(encoding='utf-8-sig'))
        if not isinstance(edits,dict):
            cli.error('Expected a JSON object')
        changes = images(args) if args.image or args.title else {}
        for key,root in slides.items():
            text = fields(root)
            for name,value in edits.items():
                if name not in text or not isinstance(value,str) or '\n' in value or '\r' in value:
                    cli.error(f'Unknown field or invalid single line: {name}')
                text[name].text = value
            changes[key] = ET.tostring(root,encoding='UTF-8',xml_declaration=True)
        with ZipFile(args.output,'x') as dst:
            for item in src.infolist():
                key = item.filename
                dst.writestr(item,changes[key] if key in changes else src.read(key))

if __name__ == '__main__':
    main()
