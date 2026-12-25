#!/usr/bin/env python3
"""Replace the same registered team photo on all five slides of the P0122 template."""
import argparse
import io
import os
from pathlib import Path
import re
import tempfile
from zipfile import ZipFile
from PIL import Image, ImageOps

def replace_photo(template, photo, output):
    if output.resolve() in (template.resolve(), photo.resolve()):
        raise ValueError("Use a different output path.")
    with Image.open(photo) as source:
        crop = ImageOps.fit(ImageOps.exif_transpose(source).convert("RGB"),
                            (1600, 900), Image.Resampling.LANCZOS)
        data = io.BytesIO()
        crop.save(data, format="JPEG", quality=92, optimize=True)
    with ZipFile(template) as original:
        targets = [n for n in original.namelist()
                   if re.fullmatch(r"ppt/media/image\d*\.jpeg", n)]
        if len(targets) != 5 or len({original.read(n) for n in targets}) != 1:
            raise ValueError("Expected the five identical JPEG photos of the P0122 template.")
        with tempfile.NamedTemporaryFile(dir=output.parent, delete=False) as temp:
            scratch = Path(temp.name)
        try:
            with ZipFile(scratch, "w") as result:
                for entry in original.infolist():
                    content = data.getvalue() if entry.filename in targets else original.read(entry)
                    if entry.filename.startswith("ppt/notesSlides/notesSlide"):
                        content = content.replace(
                            "模板合照由 AI 生成，角色均为虚构".encode(),
                            "合照已替换，请补充新图片的来源".encode(),
                        )
                    result.writestr(entry, content)
            os.replace(scratch, output)
        finally:
            scratch.unlink(missing_ok=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("template", "photo", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        replace_photo(args.template, args.photo, args.output)
    except (ValueError, OSError) as err:
        parser.exit(1, f"{err}\n")
