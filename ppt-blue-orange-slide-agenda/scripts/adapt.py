"""Export or replace text and header image in the blue and orange agenda."""
import argparse
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as ET

TEMPLATE = Path(__file__).resolve().parents[1] / 'assets/template.pptx'
SLIDE = 'ppt/slides/slide1.xml'

def header_image(path):
    from PIL import Image, ImageOps
    with Image.open(path) as image:
        header = ImageOps.fit(ImageOps.exif_transpose(image).convert('RGB'), (1280, 334))
    out = BytesIO()
    header.save(out, 'PNG')
    return out.getvalue()

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('data', type=Path, nargs='?')
    cli.add_argument('output', type=Path, nargs='?')
    args = cli.parse_args()
    with ZipFile(TEMPLATE) as source:
        root = ET.fromstring(source.read(SLIDE))
        fields = {s.find('.//{*}cNvPr').get('name'): s.find('.//{*}t')
                  for s in root.iter('{*}sp') if s.find('.//{*}t') is not None}
        if not args.data:
            print(json.dumps({**{k:v.text for k,v in fields.items()}, '页眉图片':''},
                             ensure_ascii=False, indent=2))
            return
        if not args.output or args.output.suffix.lower() != '.pptx' or args.output.exists():
            cli.error('Choose a new .pptx file')
        changes = json.loads(args.data.read_text(encoding='utf-8-sig'))
        if not isinstance(changes, dict):
            cli.error('Expected a JSON object')
        replacements = {}
        for key, val in changes.items():
            if not isinstance(val, str) or '\n' in val or '\r' in val:
                cli.error(f'Expected one line for {key}')
            if key == '页眉图片':
                if val:
                    replacements['ppt/media/image.png'] = header_image(args.data.parent / val)
            elif key in fields:
                fields[key].text = val
            else:
                cli.error(f'Unknown field: {key}')
        replacements[SLIDE] = ET.tostring(root, encoding='UTF-8', xml_declaration=True)
        with ZipFile(args.output, 'x', ZIP_DEFLATED) as dest:
            for key in source.namelist():
                dest.writestr(key, replacements[key] if key in replacements else source.read(key))

if __name__ == '__main__':
    main()
