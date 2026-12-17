"""Replace the still background and transparent final lettering in the native cover."""
import argparse
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from PIL import Image, ImageOps

cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument("photo", type=Path)
cli.add_argument("title", type=Path, help="16:9 transparent PNG with final lettering")
cli.add_argument("output", type=Path)
args = cli.parse_args()
if args.output.suffix.lower() != ".pptx" or args.output.exists():
    cli.error("Choose a new .pptx path")
with Image.open(args.photo) as src:
    photo = ImageOps.fit(ImageOps.exif_transpose(src).convert("RGB"), (2208, 1242))
with Image.open(args.title) as src:
    if src.format != "PNG" or abs(src.width/src.height - 16/9) > .002:
        cli.error("Use a transparent 16:9 PNG")
    layer = src.convert("RGBA").resize(photo.size, Image.Resampling.LANCZOS)
alpha = layer.getchannel("A")
box = alpha.getbbox()
if not box or box[1] < 174 or box[3] > 1048:
    cli.error("Keep all lettering within the middle 70% of the transparent canvas")
region = (0, 174, 2208, 1048)
panel = photo.crop(region)
overlay = layer.crop(region)
panel.paste(overlay, mask=overlay.getchannel("A"))
def png(im):
    buf = BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()
edits = {"ppt/media/image.png": png(photo), "ppt/media/image2.png": png(panel)}
template = Path(__file__).resolve().parents[1] / "assets/cover.pptx"
with ZipFile(template) as src, ZipFile(args.output, "x") as dst:
    for entry in src.infolist():
        key = entry.filename
        dst.writestr(entry, edits[key] if key in edits else src.read(key))
