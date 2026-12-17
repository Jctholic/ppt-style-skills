"""Dump or replace named text boxes in the four-slide landscape template."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as ET

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("changes", nargs="?", type=Path)
    cli.add_argument("output", nargs="?", type=Path)
    args = cli.parse_args()
    if bool(args.changes) != bool(args.output):
        cli.error("Specify both JSON and new PPTX paths, or neither.")
    template = Path(__file__).resolve().parents[1] / "assets/landscape.pptx"
    with ZipFile(template) as src:
        slides, fields = {}, {}
        for i in range(1, 5):
            part = f"ppt/slides/slide{i}.xml"
            root = slides[part] = ET.fromstring(src.read(part))
            for shape in root.iter("{*}sp"):
                runs = list(shape.iter("{*}t"))
                if not runs:
                    continue
                name = next(shape.iter("{*}cNvPr")).get("name")
                key = f"{i}/{name}"
                if len(runs) != 1 or key in fields:
                    cli.error(f"Unexpected template structure at {key}")
                fields[key] = runs[0]
        if args.changes is None:
            print(json.dumps({k: v.text for k, v in fields.items()}, ensure_ascii=False, indent=2))
            return
        edits = json.loads(args.changes.read_text(encoding="utf-8-sig"))
        if not isinstance(edits, dict):
            cli.error("Expected a JSON object")
        for key, value in edits.items():
            if key not in fields or not isinstance(value, str) or not value.strip() or "\n" in value or "\r" in value:
                cli.error(f"Unknown field or invalid single line: {key}")
            fields[key].text = value
        with ZipFile(args.output, "x") as dst:
            for entry in src.infolist():
                root = slides.get(entry.filename)
                raw = src.read(entry) if root is None else ET.tostring(root, encoding="UTF-8", xml_declaration=True)
                dst.writestr(entry, raw)

if __name__ == "__main__":
    main()
