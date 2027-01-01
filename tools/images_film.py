#!/usr/bin/env python3
"""The full-bleed pictures: three hero slides, the scenes, the rooms and the show case.

    python3 tools/images_film.py /path/to/art-sources [name ...]

Every picture has its own upright crop for phones (-tall). The sources stay outside the repo. Needs numpy and OpenCV
for the pool sky (the store caption is taken out of it) on top of what images.py needs.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageFilter

from images import OUT, encode

SRC = Path(sys.argv[1])
ONLY = set(sys.argv[2:])
GROUND = (11, 13, 19)
# id -> file, wide crop, upright crop; boxes leave the store captions out
SCENES = {
    "scene-slap": ("film_slap.jpg", (0, 0, 1400, 647), (350, 0, 1160, 647)),
    "scene-bite": ("bite_clean.jpg", (0, 0, 2752, 1548), (720, 0, 1860, 1620)),
    "scene-eye": ("bite_clean.jpg", (760, 740, 1960, 1415), (830, 720, 1400, 1440)),
    "scene-vein": ("under_skin.png", (0, 0, 2868, 1065), (1030, 0, 1830, 1065)),
    "scene-window": ("attic.jpg", (0, 0, 1280, 592), (470, 0, 1180, 592)),
    "scene-tent": ("tent.jpg", (0, 0, 2752, 1548), (860, 0, 2370, 2064)),
    "scene-rackets": ("rack.jpg", (0, 0, 2752, 1548), (1000, 0, 2700, 2064)),
    "scene-suit": ("suit.jpg", (0, 0, 2752, 1548), (860, 0, 2330, 2064)),
}
ROOMS = {"room-metro": (2, 1174, 676, 2062), "room-cinema": (694, 1174, 1366, 2062),
         "room-gym": (1386, 1174, 2058, 2062), "room-meeting": (1726, 2, 2600, 1148)}
SHOW_BOX = (150, 130, 1530, 992)
SHOW = ["menu_aegypti_new.jpg:aegypti", "mosq_death_gold:culex", "mosquito_char_albopictus", "mosquito_char_anopheles", "mosquito_char_culiseta",
        "mosquito_char_gallinipper", "mosquito_char_wyeomyia"] + [
    "mosq_" + n for n in ("skin_jade skin_ghost skin_ember skin_velvet skin_firefly look_vampire look_cyber look_ghost "
                          "look_dragon look_ninja look_queen look_toxic look_galaxy look_skeleton wings_crimson wings_gilded "
                          "wings_frost wings_aurora wings_neon wings_smoke wings_bat wings_owl wings_night wings_heartbeat").split()]
# upright hero: file, left edge of a 1180 px wide crop
TALL = {"special-goldseam": ("design_goldseam.jpg", 520), "special-lantern": ("design_lantern.jpg", 1130),
        "special-crystal": ("design_crystal.jpg", 1010)}
# wide hero: file, room added on the left, picture width, clean strip at the picture's left edge (source px, no leg, no
# reflections), height of the arm's edge at the start and at the end of that strip (source px)
WIDE = {"special-goldseam": ("design_goldseam.jpg", 727, 1900, 520, 1000, 1030), "special-lantern": ("design_lantern.jpg", 765, 1900, 400, 950, 965),
        "special-crystal": ("design_crystal.jpg", 800, 2000, 440, 1165, 1120)}
mf = OUT / "manifest.json"
manifest = json.loads(mf.read_text())


def put(key, im, widths, webp=76, avif=50, src=""):
    w0, h0 = im.size
    out = []
    for w in widths:
        h = round(h0 * w / w0)
        encode(im.resize((w, h), Image.LANCZOS), f"{key}-{w}", quality_webp=webp, quality_avif=avif)
        out.append({"w": w, "h": h, "stem": f"{key}-{w}"})
    manifest[key] = {"src": src, "variants": out}
    print(key, [(v["w"], (OUT / (v["stem"] + ".avif")).stat().st_size // 1000) for v in out])


def want(key):
    return not ONLY or key in ONLY


def pool():
    """The pool without the store caption: the sky behind the letters is fitted from the clean sky around them."""
    p = cv2.imread(str(SRC / "rooms.jpg"))[2:1148, 2:1700].astype(np.float32)
    h, w = p.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    red = cv2.dilate(((p[..., 2] > p[..., 0] + 45) & (p[..., 2] > p[..., 1] + 45)).astype(np.uint8), np.ones((9, 9)))
    words = np.zeros((h, w), np.uint8)
    words[60:470, 130:800] = 1
    top = (yy < 560) & (red == 0) & (p[..., 0] > 120) & (p[..., 0] > p[..., 2] + 30)
    sky = top & (words == 0) & (xx < 980)
    basis = lambda x, y: np.stack([np.ones_like(x), x, y, x * y, x * x, y * y, x * x * y, x * y * y, y ** 3], -1)
    f = basis(xx / w, yy / h)
    fit = np.stack([f @ np.linalg.lstsq(f[sky][::7], p[..., c][sky][::7], rcond=None)[0] for c in range(3)], -1)
    a = cv2.GaussianBlur(((words == 1) & (red == 0)).astype(np.float32), (0, 0), 3)[..., None]
    a = np.where(red[..., None] > 0, 0, a)
    p = p * (1 - a) + (fit + np.random.default_rng(1).normal(0, 1.3, p.shape)) * a
    return Image.fromarray(np.clip(p, 0, 255).astype(np.uint8)[..., ::-1])


def smooth(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def hero_wide(name, left, width, strip, e0, e1):
    """2400x1260, the insect right of the words. Only the bare skin beside the picture's edge is carried on to the left,
    sheared along the arm, so nothing of the insect or its light can show up twice. The room behind it stays soft dark."""
    im = Image.open(SRC / name).convert("RGB")
    k = width / im.width
    im = im.resize((width, round(im.height * k)), Image.LANCZOS)
    w, top = 2400, 1260 - im.height
    a = np.asarray(im).astype(np.float32)
    c, y0, m = strip * k, top + e0 * k, (e1 - e0) / strip
    yy, xx = np.mgrid[0:1260, 0:left + width].astype(np.float32)
    d = left - xx                                     # distance to the picture's edge
    sx = np.abs((d + c) % (2 * c) - c)                # there and back over the clean strip
    fall = m * 260 * np.tanh(d / 260)                 # the arm keeps its slope, then levels out
    shift = np.where(d > 0, -fall - m * sx, 0)
    sy = np.abs(yy - top - shift)
    sy = np.minimum(sy, 2 * (im.height - 1) - sy)
    big = cv2.remap(a, np.where(d > 0, sx, xx - left).astype(np.float32), sy.astype(np.float32), cv2.INTER_CUBIC)[:, :w]
    soft = cv2.GaussianBlur(big, (0, 0), 46)
    yy, xx, d = yy[:, :w], xx[:, :w], d[:, :w]
    side = smooth(xx, left - 10, left + 190)          # 1 = the picture itself
    roof = smooth(yy, top, top + 120)
    line = y0 - np.where(d > 0, m * 260 * np.tanh(d / 260), 0)
    arm = smooth(yy, line - 90, line - 30)
    keep = np.maximum(side * roof, (1 - side) * arm)[..., None]
    out = big * keep + soft * (1 - keep)
    shade = 1 - .62 * (1 - smooth(xx, 0, left + 420))  # the light falls off towards the words
    return Image.fromarray(np.clip(out * shade[..., None], 0, 255).astype(np.uint8))


def hero_tall(name, x):
    """The insect close up, more of the dark room above it (for the title), the arm sinking into the page below."""
    im = Image.open(SRC / name).convert("RGB").crop((x, 0, x + 1180, 1536))
    up, down = 400, 300
    out = Image.new("RGB", (1180, up + 1536 + down), GROUND)
    roof = im.crop((0, 0, 1180, 260)).transpose(Image.FLIP_TOP_BOTTOM).resize((1180, up + 200)).filter(ImageFilter.GaussianBlur(50))
    out.paste(roof, (0, 0))
    mask = Image.new("L", (1180, 1536), 255)
    for y in range(200):
        mask.paste(round(255 * y / 200), (0, y, 1180, y + 1))
    out.paste(im, (0, up), mask)
    low = im.crop((0, 1236, 1180, 1536)).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(6))
    out.paste(low, (0, up + 1536))
    a = np.asarray(out).astype(float)
    h = a.shape[0]
    t = np.clip((np.arange(h) - (up + 1010)) / 420, 0, 1)
    t = (t * t * (3 - 2 * t))[:, None, None] * .94
    a = a * (1 - t) + np.array(GROUND) * t
    return Image.fromarray(a.astype(np.uint8))


for key, (f, wide, tall) in SCENES.items():
    if not want(key):
        continue
    im = Image.open(SRC / f).convert("RGB")
    put(key, im.crop(wide), (1280, 1920, 2752) if key == "scene-bite" else (1280, 1920) if wide[2] - wide[0] > 1400 else (1200,) if key == "scene-eye" else (min(1400, wide[2]),), src=f)
    t = im.crop(tall)
    put(key + "-tall", t, (780, 1170) if t.size[0] > 1100 else (min(780, t.size[0]),), src=f)
if want("scene-pool"):
    p = pool()
    put("scene-pool", p.crop((0, 90, 1698, 1046)), (1200, 1698), src="rooms.jpg")
    put("scene-pool-tall", p.crop((820, 0, 1640, 1146)), (780,), src="rooms.jpg")
for key, box in ROOMS.items():
    if want(key):
        put(key, Image.open(SRC / "rooms.jpg").convert("RGB").crop(box), (672,), src="rooms.jpg")
for n in SHOW:
    f, _, k = n.partition(":")
    key = "show-" + (k or f.replace("mosquito_char_", "").replace("mosq_", "").replace("_", "-"))
    if want(key):
        if f.endswith(".jpg"):
            put(key, Image.open(SRC / "show" / f).convert("RGB").crop((130, 0, 1165, 647)), (780, 1035), src=f)
        else:
            put(key, Image.open(SRC / "show" / (f + ".png")).convert("RGB").crop(SHOW_BOX), (780, 1380), src=f)
for key, (f, *how) in WIDE.items():
    if want(key):
        put(key, hero_wide(f, *how), (1280, 1920), webp=78, avif=54, src=f)
for key, (f, x) in TALL.items():
    if want(key + "-tall"):
        put(key + "-tall", hero_tall(f, x), (780, 1080), src=f)
mf.write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n")
