#!/usr/bin/env python3
"""Validate the editable, four-click bottom-origin native Wipe template."""
import argparse
from collections import Counter
from xml.etree import ElementTree as ET
from zipfile import ZipFile

NS = {'p': 'http://schemas.openxmlformats.org/presentationml/2006/main'}

def need(condition, message):
    if not condition:
        raise ValueError(message)

def check(path):
    with ZipFile(path) as z:
        need(z.testzip() is None, 'damaged package')
        pres = ET.fromstring(z.read('ppt/presentation.xml'))
        need(len(pres.findall('./p:sldIdLst/p:sldId', NS)) == 1, 'expected one slide')
        s = ET.fromstring(z.read('ppt/slides/slide1.xml'))
    groups = {o.get('id'): o.get('name', '') for o in s.findall(
        './p:cSld/p:spTree/p:grpSp/p:nvGrpSpPr/p:cNvPr', NS)}
    main = s.find('.//p:cTn[@nodeType="mainSeq"]', NS)
    need(main is not None, 'missing native animation sequence')
    gates = main.findall('./p:childTnLst/p:par/p:cTn', NS)
    need(len(gates) == 4, 'expected four click gates')
    hit = []
    for i, gate in enumerate(gates, 1):
        cond = gate.find('./p:stCondLst/p:cond', NS)
        need(cond is not None and cond.get('delay') == 'indefinite', f'Q{i}: gate is not click-triggered')
        effects = [e for e in gate.findall('.//p:cTn', NS) if e.get('presetID')]
        need([e.get('nodeType') for e in effects] == ['clickEffect', 'withEffect'], f'Q{i}: object pair not synchronized')
        for effect, role in zip(effects, ('柱体', '卡片')):
            need(effect.get('presetID') == '22' and effect.get('presetSubtype') == '4', f'Q{i}: wrong Wipe preset')
            c = effect.find('./p:stCondLst/p:cond', NS)
            need(c is not None and c.get('delay') == '0', f'Q{i}: effect does not start on the same click')
            an = effect.find('./p:childTnLst/p:animEffect', NS)
            need(an is not None and an.get('filter') == 'wipe(down)' and an.get('transition') == 'in', f'Q{i}: wrong filter')
            target = an.find('./p:cBhvr/p:tgtEl/p:spTgt', NS)
            timer = an.find('./p:cBhvr/p:cTn', NS)
            need(timer is not None and timer.get('dur') == '480', f'Q{i}: default duration changed')
            sid = target.get('spid') if target is not None else None
            need(groups.get(sid, '').startswith(f'Q{i} {role}'), f'Q{i}: wrong or missing {role} group')
            hit.append(sid)
    need(len(Counter(hit)) == 8, 'expected eight distinct group targets')
    print('OK: single editable slide, four clicks, eight bottom-origin Wipes.')

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('pptx')
    try:
        check(ap.parse_args().pptx)
    except (ValueError, OSError, KeyError, ET.ParseError) as e:
        ap.exit(1, f'Check failed: {e}\n')
