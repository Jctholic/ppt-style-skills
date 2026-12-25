"""Check the fixed five-person roster template, or replace both images of one slot."""
import argparse
from io import BytesIO
import posixpath
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

N = {'p':'http://schemas.openxmlformats.org/presentationml/2006/main',
     'a':'http://schemas.openxmlformats.org/drawingml/2006/main',
     'r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
     'p14':'http://schemas.microsoft.com/office/powerpoint/2010/main'}

def need(yes, msg):
    if not yes:
        raise ValueError(msg)

def read(z, name):
    return ET.fromstring(z.read(name))

def media(slot, lit):
    return f'ppt/media/spotlight-player-{slot}'+('' if lit else '-dim')+'.png'

def check(z):
    need(z.testzip() is None, 'damaged ZIP member')
    props = read(z, 'ppt/presProps.xml').find('p:showPr', N)
    need(props is not None and props.get('useTimings') == '1', 'timed playback is off')
    active = (0,3,2,4,1,5)
    geom = None
    allslides = [x for x in z.namelist() if x.startswith('ppt/slides/slide') and x.endswith('.xml')]
    need(len(allslides) == 6,'expected six slides')
    for i, lit in enumerate(active, 1):
        page = read(z, f'ppt/slides/slide{i}.xml')
        rel = read(z, f'ppt/slides/_rels/slide{i}.xml.rels')
        refs = {e.get('Id'): posixpath.normpath(posixpath.join('ppt/slides',e.get('Target'))).lstrip('/')
                for e in rel if e.get('TargetMode') != 'External'}
        pics = page.findall('p:cSld/p:spTree/p:pic', N)
        need(len(pics) == 5, f'page {i}: expected five individual portraits')
        bounds = {}
        for pic in pics:
            nm = pic.find('p:nvPicPr/p:cNvPr', N).get('name')
            j = int(nm.split()[-1])
            need(j in range(1,6) and j not in bounds, f'page {i}: illegal figure slot')
            blip = pic.find('p:blipFill/a:blip',N)
            target = refs[blip.get(f'{{{N["r"]}}}embed')]
            need(target == media(j, j == lit) and z.read(target).startswith(b'\x89PNG'),
                 f'page {i}: wrong portrait or lit state in slot {j}')
            bounds[j] = [(e.tag, sorted(e.attrib.items())) for e in pic.find('p:spPr/a:xfrm',N).iter()]
        packed = list(bounds.items())
        need(geom is None or packed==geom, f'page {i}: portrait placement or stacking differs')
        geom = packed
        tr = page.find('p:transition', N)
        need(tr is not None and tr.get('advClick') == '1' and tr.get('advTm') == ('1000' if i==1 else '2100' if i<6 else None),
             f'page {i}: wrong advance or final hold')
        if i == 1:
            need(tr.find('p:cut',N) is not None and page.find('p:timing',N) is None,'opening should be a clean dark tableau')
            continue
        need(tr.find('p:fade',N) is not None and tr.get(f'{{{N["p14"]}}}dur') == '520', f'page {i}: missing native 520ms crossfade')
        fade = page.findall('p:timing//p:animEffect', N)
        groups = page.findall('p:cSld/p:spTree/p:grpSp/p:nvGrpSpPr/p:cNvPr', N)
        delay = [x.get('delay') for x in page.findall('p:timing//p:stCondLst/p:cond',N)]
        need(len(fade)==1 and fade[0].get('filter')=='fade' and fade[0].get('transition')=='in'
             and fade[0].find('p:cBhvr/p:cTn', N).get('dur')=='300' and '210' in delay
             and len(groups)==1 and fade[0].find('p:cBhvr/p:tgtEl/p:spTgt', N).get('spid')==groups[0].get('id'),
             f'page {i}: missing 210ms-delayed 300ms info fade')
    print('Verified: fixed 5 portraits, 5 crossfades, 5 info fades, automatic opening and final hold.')

def png(im):
    b=BytesIO()
    im.save(b,'PNG',optimize=True)
    return b.getvalue()

def replace(z, slot, photo, out):
    from PIL import Image, ImageOps
    with Image.open(BytesIO(z.read(media(slot, True)))) as old:
        size = old.size
    with Image.open(photo) as raw:
        img = ImageOps.exif_transpose(raw).convert('RGBA')
    a = img.getchannel('A')
    need(a.getextrema()[0]==0 and a.getextrema()[1]>=220,'supply a cutout with transparent background')
    img = img.crop(a.point(lambda v:255 if v>18 else 0).getbbox())
    img = ImageOps.contain(img, size, Image.Resampling.LANCZOS)
    base = Image.new('RGBA', size)
    base.alpha_composite(img,((size[0]-img.width)//2, size[1]-img.height))
    bands = base.split()
    dim = Image.merge('RGBA',tuple(c.point(lambda v:round(v*.214+b)) for c,b in zip(bands[:3],(1,4,9))) + bands[3:])
    imgs = {media(slot, True):png(base),media(slot, False):png(dim)}
    with ZipFile(out, 'x', ZIP_DEFLATED) as dst:
        for nm in z.namelist():
            content = imgs[nm] if nm in imgs else z.read(nm)
            if nm.startswith('ppt/notesSlides/notesSlide'):
                content = content.replace(
                    '模板球员和无队徽的青金色球衣由 AI 生成。'.encode(),
                    '原模板的球员由 AI 生成。已替换部分或全部人像，请补充新图来源。'.encode())
                content = content.replace('当前只点亮一名虚构球员'.encode(), '当前只点亮一名球员'.encode())
            dst.writestr(nm, content)
    with ZipFile(out) as done:
        check(done)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='cmd',required=True)
    for verb in ('check','replace'):
        c=sub.add_parser(verb)
        c.add_argument('deck',type=Path)
        if verb=='replace':
            c.add_argument('out',type=Path)
            c.add_argument('--slot',type=int,choices=range(1,6),required=True)
            c.add_argument('--photo',type=Path,required=True)
    a=p.parse_args()
    try:
        with ZipFile(a.deck) as z:
            check(z)
            if a.cmd=='replace':
                replace(z,a.slot,a.photo,a.out)
    except (ValueError, OSError, KeyError, AttributeError, ImportError, ET.ParseError) as err:
        p.exit(1,f'{err}\n')
if __name__=='__main__':
    main()
