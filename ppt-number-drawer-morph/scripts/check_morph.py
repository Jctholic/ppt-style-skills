#!/usr/bin/env python3
"""Validate the four-slide native number-drawer geometry and transitions."""
import argparse
from xml.etree import ElementTree as ET
from zipfile import ZipFile

N = {
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'mc': 'http://schemas.openxmlformats.org/markup-compatibility/2006',
    'm': 'http://schemas.microsoft.com/office/powerpoint/2015/09/main',
    'p14': 'http://schemas.microsoft.com/office/powerpoint/2010/main',
}

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def fields(slide):
    out = {}
    for shape in slide.findall('./p:cSld/p:spTree/p:sp', N):
        name = shape.find('./p:nvSpPr/p:cNvPr', N).get('name', '')
        if not name.startswith('!!'):
            continue
        require(name not in out, f'duplicate pairing: {name}')
        tr = shape.find('./p:spPr/a:xfrm', N)
        o, e = tr.find('a:off', N), tr.find('a:ext', N)
        xywh = tuple(int(v) for v in (o.get('x'), o.get('y'), e.get('cx'), e.get('cy')))
        out[name] = (xywh, tuple(t.text or '' for t in shape.findall('.//a:t', N)))
    return out

def check(path):
    with ZipFile(path) as z:
        require(z.testzip() is None, 'damaged ZIP')
        p = ET.fromstring(z.read('ppt/presentation.xml'))
        require(len(p.findall('./p:sldIdLst/p:sldId', N)) == 4, 'expected four slides')
        slides = [ET.fromstring(z.read(f'ppt/slides/slide{i}.xml')) for i in range(1,5)]
    h = int(p.find('p:sldSz', N).get('cy'))
    base = fields(slides[0])
    require(len(base) == 33, 'expected 33 named native objects per slide')
    for i,s in enumerate(slides):
        names = fields(s)
        require(names.keys() == base.keys(), f'slide {i+1}: inconsistent pairing names')
        m = s.find('./mc:AlternateContent/mc:Choice/p:transition/m:morph', N)
        require(m is None if i == 0 else m is not None and m.get('option') == 'byObject', f'slide {i+1}: unexpected Morph setting')
        require(s.find('p:timing', N) is None, f'slide {i+1}: object timing added')
        if i:
            require(s.find('./mc:AlternateContent/mc:Fallback/p:transition/p:fade', N) is not None, 'Fade fallback missing')
        digits = []
        for key,(b,t) in base.items():
            a,v = names[key]
            if key.startswith('!!Chapter '):
                require(t == v and a == (b[0],b[1]-i*h,b[2],b[3]), f'{key}: broken text track')
            if key.startswith('!!Rail '):
                require(a[:2] == b[:2] and a[3] == b[3], f'{key}: rail left anchor shifted')
            if key.startswith('!!Number '):
                require(a[1:] == b[1:] and t == v, f'{key}: digit did not stay on its row')
                digits.append((int(v[0]),a[0]))
        require(sorted(d for d,_ in digits) == [1,2,3,4], 'bad digits')
        require(max(digits,key=lambda x:x[1])[0] == i+1 and len(set(x for _,x in digits)) == 2, 'wrong active drawer')
    print('OK: four slides, 33 paired objects, upward text slots, three native Morph transitions.')

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pptx')
    try:
        check(parser.parse_args().pptx)
    except (ValueError, OSError, KeyError, ET.ParseError) as exc:
        parser.exit(1, f'Check failed: {exc}\n')
