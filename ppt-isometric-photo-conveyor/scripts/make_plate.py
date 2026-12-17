"""Convert a landscape photograph to a 462x302 transparent isometric plate."""
import argparse
from PIL import Image, ImageDraw, ImageFilter, ImageOps

CORNERS = [(46, 111), (266, 236), (414, 151), (194, 26)]
SIZE = (462, 302)

def make_plate(source, destination):
    with Image.open(source) as original:
        im = ImageOps.fit(ImageOps.exif_transpose(original).convert("RGB"), (440, 290),
                          Image.Resampling.LANCZOS).convert("RGBA")
    im = ImageOps.flip(im)
    mask = Image.new("L", im.size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 439, 289), radius=13, fill=255)
    im.putalpha(mask)
    (x, y), (px, py), _, (qx, qy) = CORNERS
    a, b, c, d = px-x, qx-x, py-y, qy-y
    det = a*d-b*c
    coefficients = []
    for (ux, uy), size in [((d/det, -b/det), im.width-1), ((-c/det, a/det), im.height-1)]:
        coefficients.extend((ux*size, uy*size, -(ux*x+uy*y)*size))
    plate = im.transform(SIZE, Image.Transform.AFFINE, coefficients, Image.Resampling.BICUBIC)
    shadow = Image.new("L", SIZE)
    ImageDraw.Draw(shadow).polygon([(x-21, y+25) for x, y in CORNERS], fill=106)
    result = Image.new("RGBA", SIZE, (70, 68, 59, 0))
    result.putalpha(shadow.filter(ImageFilter.GaussianBlur(15)))
    thickness = Image.new("RGBA", SIZE, (39, 41, 41, 255))
    thickness.putalpha(plate.getchannel("A"))
    for offset in range(13, 0, -1):
        result.alpha_composite(thickness, (0, offset))
    result.alpha_composite(plate)
    result.save(destination, format="PNG", optimize=True)

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source")
    cli.add_argument("destination")
    args = cli.parse_args()
    make_plate(args.source, args.destination)
