"""Replace the eight events in the approved template without rewriting timing."""
import argparse, json
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
from copy import deepcopy

parser = argparse.ArgumentParser()
parser.add_argument('data',type=Path)
parser.add_argument('output',type=Path)
args=parser.parse_args()
data=json.loads(args.data.read_text(encoding='utf-8'))
events=data['events']
if not isinstance(events,list) or len(events)!=8:
    parser.error('Provide exactly eight events')
template=Path(__file__).resolve().parents[1]/'assets/timeline.pptx'
slide='ppt/slides/slide1.xml'
with ZipFile(template) as src:
    root=E.fromstring(src.read(slide))
    shapes={next(s.iter('{*}cNvPr')).get('name'):s for s in root.iter('{*}sp')}
    def replace(name,lines):
        body=shapes[name].find('{*}txBody')
        ps=body.findall('{*}p')
        if not isinstance(lines,list) or not 1<=len(lines)<=len(ps):
            parser.error(f'{name} needs 1 to {len(ps)} lines')
        for p in ps:
            body.remove(p)
        for line in lines:
            if not isinstance(line,str) or not line.strip() or len(line.splitlines())!=1:
                parser.error(f'Invalid line in {name}')
            p=deepcopy(ps[0])
            t=list(p.iter('{*}t'))
            if len(t)!=1:
                raise ValueError('Unexpected template run count')
            t[0].text=line
            body.append(p)
    replace('Title',[data['title']])
    for i,event in enumerate(events):
        replace('日期'+str(i),[event['date']])
        replace('说明'+str(i),event['lines'])
    with ZipFile(args.output,'x') as dst:
        for entry in src.infolist():
            payload=E.tostring(root,encoding='UTF-8',xml_declaration=True) if entry.filename==slide else src.read(entry)
            dst.writestr(entry,payload)
