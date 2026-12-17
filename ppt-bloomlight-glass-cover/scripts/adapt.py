"""Export editable copy or adapt the bundled single-slide native animation."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as ET

SLIDE = 'ppt/slides/slide1.xml'
IMAGE = 'ppt/media/image.png'
TEMPLATE = Path(__file__).resolve().parents[1] / 'assets/cover.pptx'

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('copy', nargs='?', type=Path)
    cli.add_argument('output', nargs='?', type=Path)
    cli.add_argument('--image', type=Path)
    args = cli.parse_args()
    if bool(args.copy) != bool(args.output) or (args.image and not args.output):
        cli.error('Pass both copy.json and new.pptx, or no arguments to export text')
    with ZipFile(TEMPLATE) as src:
        root = ET.fromstring(src.read(SLIDE))
        fields = {}
        for shape in root.iter('{*}sp'):
            runs = list(shape.iter('{*}t'))
            if runs:
                name = next(shape.iter('{*}cNvPr')).get('name')
                if len(runs) != 1 or name in fields:
                    cli.error('Unexpected text structure')
                fields[name] = runs[0]
        if not args.copy:
            print(json.dumps({k:t.text for k,t in fields.items()}, ensure_ascii=False, indent=2))
            return
        if args.output.suffix.lower() != '.pptx':
            cli.error('Use a new .pptx output path')
        edits = json.loads(args.copy.read_text(encoding='utf-8-sig'))
        if not isinstance(edits, dict):
            cli.error('Expected a JSON object')
        for key, value in edits.items():
            if key not in fields or not isinstance(value,str) or '\n' in value or '\r' in value:
                cli.error(f'Unknown field or invalid single line: {key}')
            fields[key].text = value
        changes = {SLIDE: ET.tostring(root, encoding='UTF-8', xml_declaration=True)}
        if args.image:
            from PIL import Image, ImageOps, ImageFilter
            with Image.open(args.image) as source:
                photo = ImageOps.exif_transpose(source).convert('RGB')
            def png(key, im):
                buf = BytesIO()
                im.save(buf, format='PNG')
                changes[key] = buf.getvalue()
            png(IMAGE, ImageOps.fit(photo, (1600,900)).filter(ImageFilter.GaussianBlur(4)))
            field = ImageOps.fit(photo, (1195,1206))
            for i, y in enumerate((0,164,94,0,164)):
                key = f'ppt/media/image{i+2}.png'
                mask = Image.open(BytesIO(src.read(key))).getchannel('A')
                x = 243*i
                panel = field.crop((x,y,x+223,y+1042))
                panel.putalpha(mask)
                png(key, panel)
        with ZipFile(args.output,'x') as dst:
            for entry in src.infolist():
                dst.writestr(entry, changes[entry.filename] if entry.filename in changes else src.read(entry))

if __name__ == '__main__':
    main()
