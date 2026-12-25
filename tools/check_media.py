#!/usr/bin/env python3
"""Compare all PPTX media against the exact files retired from five legacy decks."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
BASE = json.loads((ROOT/"tools/legacy-media.json").read_text(encoding="utf-8"))
OLD = {sha:f"{path} / {key}" for path,files in BASE["templates"].items() for key,sha in files.items()}


def scan(root):
    for path in sorted(root.rglob("*.pptx")):
        name = path.relative_to(root).as_posix()
        if path.is_symlink() or any(s.startswith(".") for s in path.relative_to(root).parts):
            continue
        with ZipFile(path) as z:
            failure = z.testzip()
            if failure:
                raise ValueError(f"{name}: damaged entry {failure}")
            for item in z.infolist():
                key = item.filename
                if item.is_dir() or not key.startswith("ppt/media/"):
                    continue
                with z.open(item) as stream:
                    digest = sha256()
                    for chunk in iter(lambda: stream.read(1024*1024),b""):
                        digest.update(chunk)
                sha = digest.hexdigest()
                yield name,key,Path(key).suffix.lower(),item.file_size,sha,OLD.get(sha,"")


def safe(value):
    return "'"+value if isinstance(value,str) and value.startswith(("=","+","-","@","\t","\r")) else value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv",type=Path,help="new local inventory file")
    args = parser.parse_args()
    rows = list(scan(ROOT))
    matches = [r for r in rows if r[-1]]
    print(f"{len(rows)} media entries, {len(OLD)} retired hashes, {len(matches)} exact matches")
    print(dict(Counter(r[2] for r in rows)))
    print("Exact-byte comparison only. Re-encoding, crops, layout, animation and rights need separate review.")
    for name,key,_,_,_,origin in matches:
        print(name,key,"matches",origin)
    if args.csv:
        with args.csv.open("x",encoding="utf-8-sig",newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["文件","包内路径","类型","字节数","SHA-256","与五份旧模板完全匹配的文件（空白仅表示未匹配）"])
            writer.writerows([safe(v) for v in row] for row in rows)
    return int(bool(matches))


if __name__=="__main__":
    raise SystemExit(main())
