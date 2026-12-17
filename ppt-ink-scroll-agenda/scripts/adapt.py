"""Update the scroll cover and five vertical chapter labels on all three slides."""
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
    from PIL import Image, ImageOps
    parts = {}
    def put(index, im):
        buf = BytesIO()
        im.save(buf, 'PNG')
        for n in (index, index+11, index+22):
            parts[f'ppt/media/image{n if n>1 else ""}.png'] = buf.getvalue()
    if args.image:
        with Image.open(args.image) as src:
            color = ImageOps.fit(ImageOps.exif_transpose(src).convert('RGB'), (1920,1080))
        put(1, color)
    if args.title:
        with Image.open(args.title) as src:
            ink = src.convert('RGBA')
            alpha = ink.getchannel('A')
            if src.format != 'PNG' or not alpha.getbbox() or alpha.getextrema()[0] != 0:
                raise ValueError('Expected a transparent title PNG')
            ink = ImageOps.contain(ink.crop(alpha.getbbox()), (1140,242), Image.Resampling.LANCZOS)
            canvas = Image.new('RGBA', (1140,242))
            canvas.alpha_composite(ink, ((1140-ink.width)//2,(242-ink.height)//2))
            put(4, canvas)
    return parts

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('copy', nargs='?', type=Path)
    cli.add_argument('output', nargs='?', type=Path)
    cli.add_argument('--image', type=Path)
    cli.add_argument('--title', type=Path)
    args = cli.parse_args()
    with ZipFile(TEMPLATE) as src:
        slides = {f'ppt/slides/slide{i}.xml':ET.fromstring(src.read(f'ppt/slides/slide{i}.xml')) for i in (1,2,3)}
        if not any(vars(args).values()):
            text = fields(list(slides.values())[1])
            data = {key:text[key].text or '' for key in ('赛事','演讲人')}
            for n in range(1,6):
                data[f'第{n}章'] = ''.join(text[f'第{n}章-{j}'].text or '' for j in range(5))
            print(json.dumps(data,ensure_ascii=False,indent=2))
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
                if not isinstance(value,str) or '\n' in value or '\r' in value:
                    cli.error(f'Unknown field or invalid single line: {name}')
                if name in ('赛事','演讲人'):
                    text[name].text = value
                elif name in {f'第{n}章' for n in range(1,6)}:
                    if len(value)>5:
                        cli.error(f'{name} must fit five vertical character slots')
                    for j,char in enumerate(value.ljust(5)):
                        text[f'{name}-{j}'].text = char if char != ' ' else ''
                else:
                    cli.error(f'Unknown field: {name}')
            changes[key] = ET.tostring(root,encoding='UTF-8',xml_declaration=True)
        with ZipFile(args.output,'x') as dst:
            for item in src.infolist():
                key = item.filename
                dst.writestr(item,changes[key] if key in changes else src.read(key))

if __name__ == '__main__':
    main()
