"""Update all four native-Morph states consistently; never change object IDs."""
import argparse
import io
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as E
from PIL import Image, ImageOps, ImageDraw

P = 'http://schemas.openxmlformats.org/presentationml/2006/main'
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
N = {'p': P, 'a': A}
def xp(root, query): return root.xpath(query, namespaces=N)
def xml(root): return E.tostring(root, encoding='UTF-8', xml_declaration=True, standalone=True)
def png(image):
    b = io.BytesIO()
    image.save(b, 'PNG', optimize=True)
    return b.getvalue()
def image_from(path):
    image = ImageOps.exif_transpose(Image.open(path)).convert('RGBA')
    box = image.getchannel('A').getbbox()
    if box is None: raise ValueError(f'Empty image: {path}')
    return image.crop(box)
def fit(image, size):
    result = Image.new('RGBA', size)
    image = ImageOps.contain(image, size, method=Image.Resampling.LANCZOS)
    result.alpha_composite(image, ((size[0]-image.width)//2, (size[1]-image.height)//2))
    return result
def icon(image, explicit=None):
    result = Image.new('RGBA', (160,160), 'white')
    if explicit:
        crop = ImageOps.fit(explicit, (160,160), method=Image.Resampling.LANCZOS)
    else:
        top = image.crop((0,0,image.width, max(1,round(image.height*.60))))
        crop = ImageOps.contain(top, (150,150), method=Image.Resampling.LANCZOS)
    result.alpha_composite(crop, ((160-crop.width)//2,(160-crop.height)//2))
    mask = Image.new('L', (320,320))
    ImageDraw.Draw(mask).ellipse((2,2,317,317),fill=255)
    result.putalpha(mask.resize((160,160),Image.Resampling.LANCZOS))
    return result
def color(v):
    if not isinstance(v,str) or len(v.lstrip('#'))!=6:
        raise ValueError(f'Expected RGB hex: {v}')
    v=v.lstrip('#').upper(); int(v,16); return v

def customize(src, out, config, base):
    if src.resolve() == out.resolve(): raise ValueError('Use a new output filename.')
    with ZipFile(src) as z: files={n:z.read(n) for n in z.namelist()}
    people=config.get('characters')
    if people is not None and len(people)!=4: raise ValueError('Specify exactly four characters.')
    people=people or [{} for _ in range(4)]
    # Use relation IDs and names instead of relying on enumeration order.
    root=E.fromstring(files['ppt/slides/slide1.xml'])
    rel=E.fromstring(files['ppt/slides/_rels/slide1.xml.rels'])
    targets={x.get('Id'):x.get('Target').lstrip('/') for x in rel}
    asset_map={}
    for pic in xp(root,'//p:pic'):
        name=xp(pic,'./p:nvPicPr/p:cNvPr')[0].get('name')
        rid=xp(pic,'.//a:blip')[0].get('{'+R+'}embed')
        asset_map[name]=targets[rid]
    for j,c in enumerate(people):
        if 'image' in c:
            raw=image_from(base/c['image'])
            hero=asset_map[f'!! person-hero-{j}']
            orig=Image.open(io.BytesIO(files[hero]))
            files[hero]=png(fit(raw, orig.size))
            explicit=image_from(base/c['thumbnail']) if 'thumbnail' in c else None
            files[asset_map[f'!! icon-{j}']]=png(icon(raw,explicit))
        elif 'thumbnail' in c:
            raw=image_from(base/c['thumbnail'])
            files[asset_map[f'!! icon-{j}']]=png(icon(raw,raw))

    for i in range(4):
        path=f'ppt/slides/slide{i+1}.xml'
        root=E.fromstring(files[path])
        replacement={}
        for name,key in [('!! series','title'),('!! wheel-mark','wheel_label')]:
            if key in config: replacement[name]=str(config[key])
        for j,p in enumerate(people):
            for suffix,key in [('name','name'),('text','description')]:
                if key in p: replacement[f'!! person-{suffix}-{j}']=str(p[key])
        for s in xp(root,'//p:sp'):
            name=xp(s,'./p:nvSpPr/p:cNvPr')[0].get('name')
            if name in replacement:
                runs=xp(s,'.//a:t')
                if runs:
                    runs[0].text=replacement[name]
                    for t in runs[1:]: t.text=''
            for shp,key in [('!! backdrop','background'),('!! orbital shade','orbit')]:
                if name==shp and key in people[i]:
                    for t in xp(s,'./p:spPr/a:solidFill/a:srgbClr'):
                        t.set('val',color(people[i][key]))
            if name=='!! series':
                for stop in xp(s,'.//a:gradFill/a:gsLst/a:gs'):
                    key='title_color' if stop.get('pos')=='0' else 'background'
                    if key in people[i]:
                        for t in xp(stop,'./a:srgbClr'): t.set('val',color(people[i][key]))
        files[path]=xml(root)
    if any('image' in c or 'thumbnail' in c for c in people):
        for k in list(files):
            if k.startswith('ppt/notesSlides/notesSlide') and k.endswith('.xml'):
                note=E.fromstring(files[k])
                for t in xp(note,'//a:t'):
                    if t.text and t.text.startswith('模板中的森林考察队'):
                        t.text='已替换部分或全部角色素材，请按实际图源更新署名。'
                files[k]=E.tostring(note,encoding='UTF-8',xml_declaration=True,standalone=True)
    with ZipFile(out,'x',ZIP_DEFLATED) as z:
        for n,b in files.items(): z.writestr(n,b)

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--template',type=Path,default=Path(__file__).resolve().parents[1]/'assets/template.pptx')
    parser.add_argument('--config',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    config=json.loads(args.config.read_text(encoding='utf-8'))
    customize(args.template,args.output,config,args.config.resolve().parent)
