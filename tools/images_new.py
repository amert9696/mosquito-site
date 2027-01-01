#!/usr/bin/env python3
"""Web images for the home page's "new version" part: the three pictures of the slider, room crops and store-picture crops.

    python3 tools/images_new.py /path/to/source-pictures

Adds to src/assets/img/ and its manifest.json; leaves everything tools/images.py made alone. The sources (gold_bg.jpg,
h_big.png and the game's store pictures at 2752x2064) stay outside the repo. Same encoder and needs as images.py.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

from images import FONTS, OUT, encode

SRC = Path(sys.argv[1])
# id -> (file, crop box without the picture's caption, widths)
CROPS = {
    "new-bite": ("bite_clean.jpg", (0, 0, 2752, 1548), (640, 1280)),
    "new-rackets": ("rack.jpg", (0, 0, 2752, 1548), (640, 1280)),
    "new-tent": ("tent.jpg", (0, 0, 2752, 1548), (640, 1280)),
    "new-exterminator": ("suit.jpg", (0, 0, 2752, 1548), (640, 1280)),
    "new-pool": ("rooms.jpg", (786, 0, 1700, 1142), (480, 800)),
    "new-metro": ("rooms.jpg", (0, 1176, 672, 2016), (480, 672)),
    "new-metro-wide": ("rooms.jpg", (0, 1340, 672, 1718), (640,)),
    "new-meeting": ("rooms.jpg", (1726, 0, 2640, 1142), (480, 800)),
}
NIGHT = (11, 18, 38)


def ramp(w, h, x0, x1):
    """Horizontal mask: 0 left of x0, 255 right of x1, smooth between."""
    line = Image.new("L", (w, 1))
    for x in range(w):
        t = min(1.0, max(0.0, (x - x0) / (x1 - x0)))
        line.putpixel((x, 0), round(255 * t * t * (3 - 2 * t)))
    return line.resize((w, h))


def hero_wide():
    """2400x1100, for the link preview: the insect on the right, night on the left where the text stands."""
    w, h = 2400, 1100
    bg = Image.open(SRC / "gold_bg.jpg").convert("RGB")
    back = bg.resize((w, round(bg.height * w / bg.width))).crop((0, 100, w, 100 + h)).filter(ImageFilter.GaussianBlur(120))
    im = Image.composite(back, Image.new("RGB", (w, h), NIGHT), ramp(w, h, 650, 1700))
    bug = Image.open(SRC / "h_big.png").convert("RGBA")
    bw = 1580
    bug = bug.resize((bw, round(bug.height * bw / bug.width)), Image.LANCZOS)
    bug = Image.merge("RGBA", (*ImageEnhance.Brightness(bug.convert("RGB")).enhance(1.18).split(), bug.getchannel("A")))
    # the sting and the left legs run off the source picture: let them sink into the dark instead of ending in a line
    bug.putalpha(ImageChops.multiply(bug.getchannel("A"), ramp(bw, bug.height, 60, 480)))
    im.paste(bug, (w - bw + 110, h - bug.height + 20), bug)
    return im


# the three design pictures: id -> (left edge in the 2400x1260 wide picture, scale width, phone crop)
SPECIALS = {
    "special-goldseam": ("design_goldseam.jpg", 727, 1900, (470, 40, 2490, 1490)),
    "special-lantern": ("design_lantern.jpg", 765, 1900, (420, 30, 2440, 1480)),
    "special-crystal": ("design_crystal.jpg", 800, 2000, (400, 110, 2270, 1453)),
}


def special_wide(name, left, width):
    """2400x1260: the insect right of the text; the dark room and the arm run on to the left as a soft mirror image."""
    w, h = 2400, 1260
    im = Image.open(SRC / name).convert("RGB")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    top = h - im.height
    big = Image.new("RGB", (left + width, h))
    big.paste(im, (left, top))
    big.paste(ImageOps.mirror(im).crop((width - left, 0, width, im.height)), (0, top))
    big.paste(ImageOps.flip(big.crop((0, top, left + width, 2 * top))), (0, 0))
    soft = big.filter(ImageFilter.GaussianBlur(40))
    keep = ImageChops.multiply(ramp(*big.size, left, left + 160), ramp(h, left + width, top, top + 120).transpose(Image.TRANSPOSE))
    return Image.composite(big, soft, keep).crop((0, 0, w, h))


def share_card():
    """1200x630 link preview. Give it a new file name when it changes (also OG_CARD in build.py): previews are cached by URL."""
    wide = hero_wide()
    im = wide.resize((1200, round(wide.height * 1200 / wide.width)), Image.LANCZOS)
    card = Image.new("RGB", (1200, 630), NIGHT)
    card.paste(im.resize((1375, 630), Image.LANCZOS).crop((135, 0, 1335, 630)), (0, 0))
    shade = ImageChops.invert(ramp(1200, 630, 120, 640)).point(lambda v: round(v * .8))
    card = Image.composite(Image.new("RGB", card.size, NIGHT), card, shade)
    d = ImageDraw.Draw(card)

    def font(size):
        f = ImageFont.truetype(str(FONTS / "cinzel.ttf"), size)
        f.set_variation_by_axes([700])
        return f
    d.text((64, 198), "MOSQUITO", font=font(76), fill=(245, 240, 228))
    d.text((66, 318), "Rebuilt from scratch.", font=font(38), fill=(226, 189, 110))
    d.text((66, 372), "Coming soon.", font=font(38), fill=(226, 189, 110))
    card.save(OUT / "share-rebuilt.jpg", quality=88, optimize=True, progressive=True)


def add(manifest, key, img, widths, src, **q):
    entry = {"src": src, "variants": []}
    for w in widths:
        h = round(img.height * w / img.width)
        stem = f"{key}-{w}"
        encode(img.resize((w, h), Image.LANCZOS), stem, **q)
        entry["variants"].append({"w": w, "h": h, "stem": stem})
    manifest[key] = entry


def main():
    path = OUT / "manifest.json"
    manifest = json.loads(path.read_text())
    for key, (name, left, width, box) in SPECIALS.items():
        add(manifest, key, special_wide(name, left, width), (1280, 1920), name, quality_webp=78, quality_avif=56)
        add(manifest, key + "-tall", Image.open(SRC / name).convert("RGB").crop(box), (720, 1080), name, quality_webp=78, quality_avif=56)
    for key, (name, box, widths) in CROPS.items():
        add(manifest, key, Image.open(SRC / name).convert("RGB").crop(box), widths, name)
    share_card()
    path.write_text(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main()
