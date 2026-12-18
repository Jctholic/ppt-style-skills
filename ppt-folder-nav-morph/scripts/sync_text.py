#!/usr/bin/env python3
"""Sync edited visible text from this five-slide template into offscreen copies."""
from argparse import ArgumentParser
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E

NS = {"p":"http://schemas.openxmlformats.org/presentationml/2006/main"}
P = "{"+NS["p"]+"}"

def named_text(container):
    result = {}
    for shape in container.xpath("./p:sp[p:txBody]", namespaces=NS):
        name = shape.xpath("string(p:nvSpPr/p:cNvPr/@name)", namespaces=NS)
        if name in result:
            raise ValueError(f"Duplicate shape name: {name}")
        result[name] = shape
    return result

def group(tree, number):
    matches = tree.xpath("./p:grpSp[p:nvGrpSpPr/p:cNvPr/@name=$name]", namespaces=NS, name=f"!! Content {number}")
    if len(matches)>1:
        raise ValueError(f"Duplicate content group {number}")
    return matches[0] if matches else None

def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    if a.output.exists() or a.source.resolve()==a.output.resolve():
        p.error("Choose a new output path.")
    with ZipFile(a.source) as src:
        paths=[f"ppt/slides/slide{i}.xml" for i in range(1,6)]
        roots=[E.fromstring(src.read(path)) for path in paths]
        trees=[r.xpath("./p:cSld/p:spTree",namespaces=NS)[0] for r in roots]
        fixed=named_text(trees[0])
        fixed={name: shape for name,shape in fixed.items() if name in ("!! Title","!! Subtitle") or name.startswith("!! NAV ")}
        source_groups={}
        for j in range(1,5):
            g=group(trees[j],j)
            if g is None:
                raise ValueError(f"Visible group {j} not present")
            source_groups[j]=named_text(g)
        def apply(target, reference):
            for name, shape in target.items():
                if name in reference:
                    old=shape.find(P+"txBody")
                    shape.replace(old,deepcopy(reference[name].find(P+"txBody")))
        for i, tree in enumerate(trees):
            apply(named_text(tree),fixed)
            for j in range(1,5):
                g=group(tree,j)
                if g is not None and i!=j:
                    dest=named_text(g); ref=source_groups[j]
                    if set(dest)!=set(ref):
                        raise ValueError(f"Group {j} shape names differ on slide {i+1}. Sync full groups manually.")
                    apply(dest,ref)
        changes={path:E.tostring(root,encoding="UTF-8",xml_declaration=True,standalone=True) for path,root in zip(paths,roots)}
        with ZipFile(a.output,"x") as dst:
            for info in src.infolist():
                dst.writestr(info,changes.get(info.filename,src.read(info.filename)))
    print(a.output)
if __name__=="__main__":
    main()
