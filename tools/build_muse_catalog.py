#!/usr/bin/env python3
"""Build a portable, bilingual lookup index from the two maintained catalogs."""
import argparse
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "ppt-muse/references/catalog.json"


def rows(path):
    s = path.read_text(encoding="utf-8")
    group = None
    for line in s.splitlines():
        if line.startswith("## "):
            group = {"封面":"cover", "目录":"agenda", "内容展示":"content",
                     "Covers":"cover", "Agendas and chapter openers":"agenda",
                     "Content layouts":"content"}.get(line[3:].strip())
        hit = re.match(r'^\| \[([^\]]+)\]\(\.{1,2}/(ppt-[\w-]+)/SKILL.md\) \| (.+?) \| ', line)
        if hit:
            if not group:
                raise ValueError(f"Unknown category for {hit[2]}")
            yield hit[2], group, hit[1], re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', hit[3])


def index():
    cn = list(rows(ROOT/"README.md"))
    en = list(rows(ROOT/"docs/skills.en.md"))
    ids = {x[0] for x in cn}
    actual = {f.parent.name for f in ROOT.glob("ppt-*/SKILL.md")} - {"ppt-style-library", "ppt-muse"}
    if ids != actual or len(ids) != len(cn) or [a[:2] for a in cn] != [a[:2] for a in en]:
        raise ValueError("Check missing, duplicate, reordered or uncategorized skills: "+str(ids ^ actual))
    result = []
    for (name, role, zh, zh_hint), (_, _, title, hint) in zip(cn,en):
        directory = ROOT/name
        decks = []
        for f in sorted(directory.glob('assets/*.pptx')):
            with ZipFile(f) as z:
                nodes = [ET.fromstring(z.read(k)) for k in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+.xml',k)]
                tags = [elt.tag.split('}')[-1] for n in nodes for elt in n.iter()]
            decks.append(dict(path=f.relative_to(directory).as_posix(), pages=len(nodes),
                              morph="morph" in tags, links="hlinkClick" in tags))
        result.append(dict(id=name, role=role, zh=zh, en=title, description=hint, summary=zh_hint,
                           decks=decks, scripts=sorted(f.name for f in directory.glob("scripts/*.py"))))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = index()
    text = "[\n" + ",\n".join("  "+json.dumps(row, ensure_ascii=False) for row in data) + "\n]\n"
    if args.check:
        if OUT.read_text(encoding="utf-8") != text:
            parser.error("Stale catalog. Run tools/build_muse_catalog.py.")
    else:
        OUT.write_bytes(text.encode("utf-8"))
    print(f"{len(data)} indexed styles, {sum(bool(d['decks']) for d in data)} with templates")
