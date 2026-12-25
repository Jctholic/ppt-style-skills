"""Export or update the two search panels without rebuilding animations."""
import argparse
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as ET

BOOK = Path(__file__).resolve().parents[1] / 'assets/template.pptx'

def fields(root):
    return {next(s.iter('{*}cNvPr')).get('name'):next(s.iter('{*}t'))
            for s in root.iter('{*}sp') if s.find('.//{*}t') is not None}

def picture(path, size, background):
    from PIL import Image, ImageOps
    with Image.open(path) as src:
        im = ImageOps.exif_transpose(src).convert('RGBA')
        if background:
            im = ImageOps.fit(im, size, centering=(.5,.5))
        else:
            im = ImageOps.contain(im, size)
        bg = Image.new('RGB', size, 'white')
        bg.paste(im, ((size[0]-im.width)//2, (size[1]-im.height)//2), im.getchannel('A'))
        buf = BytesIO()
        bg.save(buf, 'PNG')
        return buf.getvalue()

def insert_icon(slide, page, source, changes):
    """Replace the native line symbol while keeping its animation target and position."""
    a = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
    p = '{http://schemas.openxmlformats.org/presentationml/2006/main}'
    r = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
    marker = slide.find('.//{*}cNvPr[@id="4"]')
    shape = marker.getparent().getparent()
    media = f'ppt/media/image{int(page)*2}.png'
    key = f'ppt/slides/_rels/slide{page}.xml.rels'
    links = ET.fromstring(source.read(key))
    link = 'rIdCustomIcon'
    if any(item.get('Id') == link for item in links):
        raise ValueError('Custom icon ID is already in use')
    ET.SubElement(links, links[0].tag, Id=link, Target='/'+media,
                  Type='http://schemas.openxmlformats.org/officeDocument/2006/relationships/image')
    changes[key] = ET.tostring(links, encoding='UTF-8', xml_declaration=True)
    pic = ET.Element(p+'pic')
    nv = ET.SubElement(pic, p+'nvPicPr')
    nv.append(marker)
    ET.SubElement(nv, p+'cNvPicPr')
    ET.SubElement(nv, p+'nvPr')
    fill = ET.SubElement(pic, p+'blipFill')
    ET.SubElement(fill, a+'blip', {r+'embed':link})
    ET.SubElement(ET.SubElement(fill, a+'stretch'), a+'fillRect')
    prop = ET.SubElement(pic, p+'spPr')
    prop.append(shape.find('.//{*}xfrm'))
    ET.SubElement(ET.SubElement(prop, a+'prstGeom', prst='rect'), a+'avLst')
    shape.getparent().replace(shape, pic)
    return pic


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('data', nargs='?', type=Path)
    cli.add_argument('output', nargs='?', type=Path)
    args = cli.parse_args()
    with ZipFile(BOOK) as src:
        slides = {str(i): ET.fromstring(src.read(f'ppt/slides/slide{i}.xml')) for i in (1,2)}
        if not args.data:
            print(json.dumps({i:{**{k:v.text for k,v in fields(r).items()},'背景':'','图标':''}
                              for i,r in slides.items()}, ensure_ascii=False, indent=2))
            return
        if not args.output or args.output.suffix.lower() != '.pptx':
            cli.error('Specify a new .pptx path')
        edits = json.loads(args.data.read_text(encoding='utf-8-sig'))
        if not isinstance(edits,dict) or edits.keys()-slides.keys():
            cli.error('Use slide keys 1, 2')
        changes = {}
        for i,row in edits.items():
            root = slides[i]
            text = fields(root)
            if not isinstance(row,dict):
                cli.error('Each page must be an object')
            changed = False
            for key,val in row.items():
                if not isinstance(val,str) or '\n' in val or '\r' in val:
                    cli.error(f'Expected single line for {key}')
                if key in text:
                    changed |= text[key].text != val
                    text[key].text = val
                elif key in ('背景','图标'):
                    if not val:
                        continue
                    background = key == '背景'
                    index = 2*(int(i)-1)+(1 if background else 2)
                    size = (1920,1080) if background else ((212,172) if i=='1' else (176,172))
                    changes[f'ppt/media/image{index if index>1 else ""}.png'] = picture(args.data.parent/val,size,background)
                    pic = root.find('.//{*}pic') if background else insert_icon(root, i, src, changes)
                    next(pic.iter('{*}cNvPr')).set('name',f'第{i}页{key}')
                else:
                    cli.error(f'Unknown field: {key}')
            if i == '2' and (changed or row.get('背景')):
                notes = 'ppt/notesSlides/notesSlide2.xml'
                nr = ET.fromstring(src.read(notes))
                for sp in nr.iter('{*}sp'):
                    if sp.find('.//{*}ph[@type="body"]') is not None:
                        for t in sp.iter('{*}t'):
                            if t.text == '模板中的客轮为 AI 生成的历史场景示意图。':
                                if row.get('背景'):
                                    t.text = '本页背景已替换，请补充新图片的来源。'
                            elif changed:
                                t.text = ''
                changes[notes] = ET.tostring(nr,encoding='UTF-8',xml_declaration=True)
            changes[f'ppt/slides/slide{i}.xml'] = ET.tostring(root,encoding='UTF-8',xml_declaration=True)
        with ZipFile(args.output,'x') as dst:
            for entry in src.infolist():
                k = entry.filename
                dst.writestr(entry,changes[k] if k in changes else src.read(k))
            for k in sorted(changes.keys()-set(src.namelist())):
                dst.writestr(k,changes[k])

if __name__ == '__main__':
    main()
