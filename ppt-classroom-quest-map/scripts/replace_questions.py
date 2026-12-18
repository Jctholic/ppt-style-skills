#!/usr/bin/env python3
"""Replace five question cards and their answer notes without rebuilding PPTX."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

from lxml import etree

NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
ROOT = Path(__file__).resolve().parents[1]


def replace_text(root, name, text):
    shapes = root.xpath("//p:sp[p:nvSpPr/p:cNvPr/@name=$name]", namespaces=NS, name=name)
    if len(shapes) != 1:
        raise ValueError(f"Expected one shape named {name}")
    runs = shapes[0].xpath(".//a:t", namespaces=NS)
    if len(runs) != 1:
        raise ValueError(f"Expected one text run in {name}")
    runs[0].text = text


def encode(root):
    return etree.tostring(root, encoding="UTF-8", xml_declaration=True, standalone=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("questions", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    template = ROOT / "assets/template.pptx"
    if args.output.resolve() == template.resolve() or args.output.exists():
        parser.error("Choose a new output path; the template and existing files are preserved.")
    questions = json.loads(args.questions.read_text(encoding="utf-8"))
    if not isinstance(questions, list) or len(questions) != 5:
        parser.error("Supply exactly five questions.")
    changes = {}
    with ZipFile(template) as src:
        for i, task in enumerate(questions):
            if not isinstance(task, dict) or not all(isinstance(task.get(k), str) for k in ("heading", "question", "answer")):
                parser.error(f"Question {i+1} requires heading, question and answer strings.")
            lines = task.get("lines")
            if not isinstance(lines, list) or len(lines) != 3 or any(not isinstance(s, str) for s in lines):
                parser.error(f"Question {i+1} requires exactly three line strings.")
            page = 3 + 4*i
            slide = f"ppt/slides/slide{page}.xml"
            root = etree.fromstring(src.read(slide))
            replace_text(root, "PANEL|小标题", task["heading"])
            replace_text(root, "PANEL|题目", task["question"])
            for j, line in enumerate(lines, 1):
                replace_text(root, f"PANEL|问题行{j}", line)
            changes[slide] = encode(root)

            note = f"ppt/notesSlides/notesSlide{page}.xml"
            root = etree.fromstring(src.read(note))
            runs = root.xpath("//p:sp[p:nvSpPr/p:nvPr/p:ph/@type='body']//a:t", namespaces=NS)
            if len(runs) != 3:
                raise ValueError(f"Unexpected notes structure in {note}")
            runs[1].text = task["answer"]
            changes[note] = encode(root)
        with ZipFile(args.output, "x") as dst:
            for entry in src.infolist():
                dst.writestr(entry, changes.get(entry.filename, src.read(entry.filename)))
    print(args.output)


if __name__ == "__main__":
    main()
