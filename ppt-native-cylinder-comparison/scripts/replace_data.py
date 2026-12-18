#!/usr/bin/env python3
"""Synchronize four-quarter data, workbook caches, axis and KPI text."""
import argparse, math, json
from copy import copy
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as E
from openpyxl import load_workbook

P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
C='http://schemas.openxmlformats.org/drawingml/2006/chart'
N={'p':P,'a':A,'c':C}
def xp(r,sel,**kw):return r.xpath(sel,namespaces=N,**kw)
def xml(r):return E.tostring(r,encoding='UTF-8',xml_declaration=True,standalone=True)
def update_text(r,name,value,color=None,maxchars=None):
    s=xp(r,'.//p:sp[p:nvSpPr/p:cNvPr[@name=$name]]',name=name)
    if len(s)!=1:raise ValueError(f'Unexpected text object {name}')
    ts=xp(s[0],'.//a:t');ts[0].text=str(value)
    for t in ts[1:]:t.text=''
    if color:
        for c in xp(s[0],'.//a:rPr/a:solidFill/a:srgbClr|.//a:defRPr/a:solidFill/a:srgbClr'):
            c.set('val',color)
    if maxchars and len(str(value))>maxchars:
        for pr in xp(s[0],'.//a:rPr[@sz]|.//a:defRPr[@sz]'):
            size=int(pr.get('sz'));pr.set('sz',str(max(1600,round(size*maxchars/len(str(value))/50)*50)))
def axis_top(v):
    if v==0:return 10,1
    power=10**math.floor(math.log10(v/10))
    step=next(x*power for x in (1,2,2.5,5,10) if x*power>=v/10)
    return (math.floor(v/step)+1)*step,step
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('template',type=Path);a.add_argument('json',type=Path);a.add_argument('output',type=Path);args=a.parse_args()
    if args.output.exists() or args.template.resolve()==args.output.resolve():a.error('Choose a new output file.')
    e=json.loads(args.json.read_text(encoding='utf-8'))
    cur=e['current'];prev=e['previous'];year=e['current_year'];past=e['previous_year']
    if type(year)!=int or type(past)!=int or past!=year-1 or not 1000<=past<=9999 or year>9999:a.error('Provide two consecutive four-digit years.')
    if not all(isinstance(v,list) and len(v)==4 and all(type(x) in (int,float) and math.isfinite(x) and x>=0 for x in v) for v in (cur,prev)):a.error('Four nonnegative numeric quarterly revenue values per year required (ten-thousand CNY).')
    totals=[sum(map(lambda v:Decimal(str(v)),arr)) for arr in (cur,prev)]
    revenue=str((totals[0]/10000).quantize(Decimal('.01'),rounding=ROUND_HALF_UP))
    if totals[1]==0: growth='—';heading='上年营收为零';color='75838C'
    elif totals[0]==totals[1]:
        growth='0.0%';heading='业绩与上年持平';color='75838C'
    else:
        g=(totals[0]-totals[1])/totals[1]*100
        rounded=abs(g).quantize(Decimal('.1'),rounding=ROUND_HALF_UP)
        growth=str(rounded)+'%' if rounded else '<0.1%'
        heading='业绩较上年下降' if g<0 else '业绩较上年增长';color='B04C43' if g<0 else '00804C'
    with ZipFile(args.template) as z:files={n:z.read(n) for n in z.namelist()}
    ck='ppt/slides/charts/chart1.xml';wk='ppt/slides/charts/embeddings/package.xlsx';sk='ppt/slides/slide1.xml'
    chart=E.fromstring(files[ck]);s=E.fromstring(files[sk]);ser=xp(chart,'.//c:barChart/c:ser')
    assert len(ser)==2
    wb=load_workbook(BytesIO(files[wk]));ws=wb.active
    for j,(yr,vals) in enumerate(((year,cur),(past,prev))):
        label=f'{yr}年';ws.cell(1,j+2).value=label;xp(ser[j],'./c:tx//c:pt/c:v')[0].text=label
        cache=xp(ser[j],'./c:val//c:pt/c:v');assert len(cache)==4
        for i,(cell,val) in enumerate(zip(cache,vals),2):
            ws.cell(i,j+2).value=val;cell.text=str(val)
    source=e.get('source','用户提供数据')
    if not isinstance(source,str):a.error('source must be text.')
    ws['A7']='Source：'+source+'；单位：万元。'
    top,step=axis_top(max(cur+prev));xp(chart,'.//c:valAx/c:scaling/c:max')[0].set('val',str(top));xp(chart,'.//c:valAx/c:majorUnit')[0].set('val',str(step))
    update_text(s,'Year text',f'{year}年');update_text(s,'Revenue value',revenue,maxchars=4);update_text(s,'Growth heading',heading);update_text(s,'Growth value',growth,color,maxchars=6)
    update_text(s,'Sample note','数据来源见备注')
    note='ppt/notesSlides/notesSlide1.xml'
    if note in files:
        r=E.fromstring(files[note])
        for t in xp(r,'.//a:t'):
            if t.text and '示例季度零售营收' in t.text:
                t.text=f'{year}年季度营收（万元）：{cur}；{past}年：{prev}。本年总计 {totals[0]} 万元（{revenue} 亿元）；同比：{growth}（{heading}）。'
            elif t.text and '数据为示例' in t.text:t.text=f'版式参考：P0081 豚胖胖的PPT https://xhslink.com/o/Uwkqpr6ODt；数据来源：{source}。'
        files[note]=xml(r)
    b=BytesIO();wb.save(b);files[wk]=b.getvalue();files[ck]=xml(chart);files[sk]=xml(s)
    with ZipFile(args.output,'w',ZIP_DEFLATED) as z:
        for k,v in files.items():z.writestr(k,v)
    with ZipFile(args.output) as z:
        if z.testzip():raise ValueError('Invalid package')
if __name__=='__main__':main()
