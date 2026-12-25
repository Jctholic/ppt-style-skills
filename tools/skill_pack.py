#!/usr/bin/env python3
"""Inventory skill folders and assemble text-only technical packages locally."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
RECORD = "technical-package.json"
EXTENSIONS = {".md", ".py", ".json", ".js", ".mjs", ".txt"}


def folders():
    return {p.parent.name: p.parent for p in sorted(ROOT.glob("ppt-*/SKILL.md"))
            if p.parent.name not in {"ppt-style-library", "ppt-muse"}}


def payload(folder):
    record = folder / RECORD
    if record.is_symlink() or not record.is_file():
        raise ValueError(f"{folder.name}: no local {RECORD}")
    meta = json.loads(record.read_text(encoding="utf-8"))
    if not isinstance(meta, dict) or meta.get("skill") != folder.name:
        raise ValueError("record does not match the skill folder")
    for field in ("reference", "implementation", "contributions", "tests", "rights_review"):
        if not isinstance(meta.get(field), str) or not meta[field].strip():
            raise ValueError("record missing " + field)
    names = meta.get("include")
    if not isinstance(names, list) or not names or not all(isinstance(s, str) for s in names):
        raise ValueError("include must be a nonempty array of file names")
    if len(set(names)) != len(names) or "SKILL.md" not in names or RECORD in names:
        raise ValueError("include SKILL.md once, without duplicates or the automatic record")
    contents = {}
    for name in sorted(names + [RECORD]):
        p = PurePosixPath(name)
        file = folder / name
        if (p.is_absolute() or "\\" in name or ":" in name or p.as_posix() != name
                or any(s.startswith(".") or s.lower() in {"assets", "media", "examples"} for s in p.parts)
                or p.suffix.lower() not in EXTENSIONS or file.resolve() != file
                or not file.is_file() or file.stat().st_size > 512*1024):
            raise ValueError("unsafe or unsupported package path: " + name)
        raw = file.read_bytes()
        text = raw.decode("utf-8")
        if "\x00" in text or re.search(r'data:[^,\s]+;base64,', text, re.I):
            raise ValueError("binary or embedded payload in " + name)
        contents[name] = raw
    return contents


def inventory():
    rows = []
    for name, folder in folders().items():
        doc = (folder/"SKILL.md").read_text(encoding="utf-8")
        files = [p for p in folder.rglob("*") if p.is_file() and not p.is_symlink()]
        row = dict(skill=name, decks=sum(p.suffix.lower()==".pptx" for p in files),
                   scripts=sum(p.parent.name=="scripts" and p.suffix in (".py", ".js", ".mjs") for p in files),
                   legacy_path="/workspace/" in doc,
                   missing_reference="原演示的作者和发布链接待补" in doc,
                   package="unlisted")
        if (folder/RECORD).exists():
            row["package"] = "listed"
            row["included_files"] = len(payload(folder))
        rows.append(row)
    return rows


def pack(folder, output):
    if output.suffix.lower() != ".zip":
        raise ValueError("use a new .zip file")
    files = payload(folder)
    digest = "".join(hashlib.sha256(data).hexdigest()+"  "+path+"\n" for path,data in files.items())
    files["SHA256SUMS"] = digest.encode("utf-8")
    with ZipFile(output, "x") as z:
        for path, data in files.items():
            z.writestr(ZipInfo(folder.name + "/" + path), data, compress_type=ZIP_DEFLATED)
    print(f"Packed {len(files)} files into {output}. Check licensing and playback separately.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    audit = commands.add_parser("audit", help="print counts or a JSON inventory")
    audit.add_argument("--json", action="store_true")
    build = commands.add_parser("pack", help="package explicit paths from a skill record")
    build.add_argument("skill")
    build.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "audit":
            rows = inventory()
            if args.json:
                print(json.dumps(rows, indent=2, ensure_ascii=False))
            else:
                print(f"{len(rows)} skills, {sum(r['decks'] for r in rows)} bundled decks")
                print(sum(r["legacy_path"] for r in rows), "guides mention /workspace/")
                print(sum(r["missing_reference"] for r in rows), "guides mark original tutorials as missing")
                print(sum(r["package"] == "listed" for r in rows), "explicit package manifests")
                print("Inventory only. No rights or playback assessment.")
        else:
            folder = folders().get(args.skill)
            if folder is None:
                raise ValueError("unknown skill")
            pack(folder, args.output)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"ERROR: {exc}\n")


if __name__ == "__main__":
    main()
