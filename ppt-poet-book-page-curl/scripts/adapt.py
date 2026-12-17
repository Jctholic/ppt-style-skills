"""Export or update the three portrait spreads without rebuilding transitions."""
import argparse
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as ET

BOOK = Path(__file__).resolve().parents[1] / 'assets/book.pptx'

def fields(root):
    return {next(s.iter('{*}cNvPr')).get('name'):next(s.iter('{*}t'))
            for s in root.iter('{*}sp') if s.find('.//{*}t') is not None}

def picture(path, size, portrait):
    from PIL import Image, ImageOps
    with Image.open(path) as src:
        im = ImageOps.exif_transpose(src).convert('RGBA')
        if portrait:
            im = ImageOps.fit(im, size, centering=(.5,.35))
        else:
            im = ImageOps.contain(im, size)
        bg = Image.new('RGB', size, 'white')
        bg.paste(im, ((size[0]-im.width)//2, (size[1]-im.height)//2), im.getchannel('A'))
        buf = BytesIO()
        bg.save(buf, 'PNG')
        return buf.getvalue()

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('data', nargs='?', type=Path)
    cli.add_argument('output', nargs='?', type=Path)
    args = cli.parse_args()
    with ZipFile(BOOK) as src:
        slides = {str(i): ET.fromstring(src.read(f'ppt/slides/slide{i}.xml')) for i in (1,2,3)}
        if not args.data:
            print(json.dumps({i:{**{k:v.text for k,v in fields(r).items()},'画像':'','题字':''}
                              for i,r in slides.items()}, ensure_ascii=False, indent=2))
            return
        if not args.output or args.output.suffix.lower() != '.pptx':
            cli.error('Specify a new .pptx path')
        edits = json.loads(args.data.read_text(encoding='utf-8-sig'))
        if not isinstance(edits,dict) or edits.keys()-slides.keys():
            cli.error('Use slide keys 1, 2, 3')
        changes = {}
        for i,row in edits.items():
            root = slides[i]
            text = fields(root)
            if not isinstance(row,dict):
                cli.error('Each page must be an object')
            for key,val in row.items():
                if not isinstance(val,str) or '\n' in val or '\r' in val:
                    cli.error(f'Expected single line for {key}')
                if key in text:
                    text[key].text = val
                elif key in ('画像','题字'):
                    if not val:
                        continue
                    portrait = key == '画像'
                    index = 4*(int(i)-1)+(2 if portrait else 3)
                    size = (1078,1144) if portrait else (538 if i=='3' else 386,190)
                    changes[f'ppt/media/image{index}.png'] = picture(args.data.parent/val,size,portrait)
                    pic = root.findall('.//{*}pic')[1 if portrait else 2]
                    next(pic.iter('{*}cNvPr')).set('name',f'第{i}页{key}')
                else:
                    cli.error(f'Unknown field: {key}')
            changes[f'ppt/slides/slide{i}.xml'] = ET.tostring(root,encoding='UTF-8',xml_declaration=True)
        with ZipFile(args.output,'x') as dst:
            for entry in src.infolist():
                k = entry.filename
                dst.writestr(entry,changes[k] if k in changes else src.read(k))

if __name__ == '__main__':
    main()
