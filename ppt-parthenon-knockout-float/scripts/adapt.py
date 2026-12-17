"""Export editable copy or adapt the bundled single-slide native animation."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as ET

SLIDE = 'ppt/slides/slide1.xml'
IMAGE = 'ppt/media/image.png'
TEMPLATE = Path(__file__).resolve().parents[1] / 'assets/slide.pptx'

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('copy', nargs='?', type=Path)
    cli.add_argument('output', nargs='?', type=Path)
    cli.add_argument('--image', type=Path)
    cli.add_argument('--title', type=Path, help='Transparent PNG with opaque lettering')
    args = cli.parse_args()
    if bool(args.copy) != bool(args.output) or ((args.image or args.title) and not args.output):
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
        if args.image or args.title:
            from PIL import Image, ImageOps
            def store(key, im):
                buf = BytesIO()
                im.save(buf, format='PNG')
                changes[key] = buf.getvalue()
        if args.image:
            with Image.open(args.image) as im:
                store(IMAGE, ImageOps.fit(ImageOps.exif_transpose(im).convert('RGB'), (1920,1080)))
        if args.title:
            with Image.open(args.title) as im:
                ink = im.convert('RGBA').getchannel('A')
                if im.format != 'PNG' or not ink.getbbox() or ink.getextrema()[0] != 0:
                    cli.error('Provide lettering on a transparent PNG canvas')
                ink = ImageOps.contain(ink.crop(ink.getbbox()), (488,104), Image.Resampling.LANCZOS)
            key = 'ppt/media/image2.png'
            panel = Image.open(BytesIO(src.read(key))).convert('RGBA')
            # Restore the plain gradient behind the original lettering from the left edge.
            alpha = panel.getchannel('A')
            alpha.paste(alpha.crop((0,280,1,384)).resize((488,104)), (112,280))
            alpha.paste(0, (112+(488-ink.width)//2,280+(104-ink.height)//2,
                            112+(488-ink.width)//2+ink.width,280+(104-ink.height)//2+ink.height), ink)
            panel.putalpha(alpha)
            store(key, panel)
        with ZipFile(args.output,'x') as dst:
            for entry in src.infolist():
                dst.writestr(entry, changes[entry.filename] if entry.filename in changes else src.read(entry))

if __name__ == '__main__':
    main()
