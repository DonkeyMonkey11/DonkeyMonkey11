#!/usr/bin/env python3
"""Gera assets/banner.png a partir de assets/avatar.png.

Uso: python scripts/make-banner.py  (requer Pillow e as fontes do Windows)
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from PIL import ImageChops

W, H = 1600, 400
ORANGE = (255, 140, 0)
BG = (11, 11, 15)
GRAPHITE = (22, 22, 28)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

# subtle vertical gradient
top = (14, 14, 20)
for y in range(H):
    t = y / H
    c = tuple(int(top[i] + (BG[i] - top[i]) * t) for i in range(3))
    d.line([(0, y), (W, y)], fill=c)

# faint grid
grid = Image.new("RGB", (W, H), BG)
gd = ImageDraw.Draw(grid)
for x in range(0, W, 40):
    gd.line([(x, 0), (x, H)], fill=(26, 26, 33))
for y in range(0, H, 40):
    gd.line([(0, y), (W, y)], fill=(26, 26, 33))
img = Image.blend(img, grid, 0.55)
d = ImageDraw.Draw(img)

# orange glow behind avatar area
glow = Image.new("RGB", (W, H), (0, 0, 0))
gdr = ImageDraw.Draw(glow)
gdr.ellipse([60, 30, 480, 450], fill=(52, 24, 0))
glow = glow.filter(ImageFilter.GaussianBlur(90))
img = Image.blend(img, Image.blend(img, Image.eval(glow, lambda v: v), 0.0), 0.0)
img = Image.composite(img, img, Image.new("L", (W, H), 255))
from PIL import ImageChops
glow = glow.point(lambda v: int(v * 0.55))
img = ImageChops.add(img, glow.filter(ImageFilter.GaussianBlur(60)))
d = ImageDraw.Draw(img)

# avatar, circular
AV = 260
av = Image.open(str(Path(__file__).resolve().parent.parent / "assets" / "avatar.png")).convert("RGB").resize((AV, AV), Image.LANCZOS)
mask = Image.new("L", (AV, AV), 0)
ImageDraw.Draw(mask).ellipse([0, 0, AV - 1, AV - 1], fill=255)
ax, ay = 90, (H - AV) // 2
img.paste(av, (ax, ay), mask)
d.ellipse([ax - 3, ay - 3, ax + AV + 2, ay + AV + 2], outline=ORANGE, width=3)

FONT_DIR = "C:/Windows/Fonts/"
def font(name, size):
    for n in name:
        try:
            return ImageFont.truetype(FONT_DIR + n, size)
        except Exception:
            continue
    return ImageFont.load_default()

f_prompt = font(["consola.ttf", "cour.ttf"], 20)
f_name = font(["consolab.ttf", "consola.ttf", "courbd.ttf"], 78)
f_sub = font(["consola.ttf", "cour.ttf"], 24)
f_small = font(["consola.ttf", "cour.ttf"], 18)

x0 = ax + AV + 70
d.text((x0, 118), "donkey@monkey:~$ whoami", font=f_prompt, fill=(120, 120, 135))
# blinking-cursor style block
d.rectangle([x0 + 262, 120, x0 + 272, 140], fill=ORANGE)

# name with tight tracking, slight orange gradient
name = "DONKEY MONKEY"
y = 154
for i, ch in enumerate(name):
    shade = 255 if i % 2 == 0 else 190
    col = (255, int(140 * (0.75 + 0.25 * (i / len(name)))), 0)
    d.text((x0, y), ch, font=f_name, fill=col)
    x0 += d.textlength(ch, font=f_name) + 1

d.line([(ax + AV + 70, 268), (ax + AV + 610, 268)], fill=(60, 60, 70), width=2)
d.text((ax + AV + 70, 284), "open source  ·  self-hosted  ·  autonomous agents", font=f_small, fill=(150, 150, 165))

# bottom hairline
d.line([(0, H - 4), (W, H - 4)], fill=(38, 38, 46))
# corner marks
for cx, cy, dx, dy in [(24, 24, 1, 1), (W - 24, 24, -1, 1), (24, H - 24, 1, -1), (W - 24, H - 24, -1, -1)]:
    d.line([(cx, cy), (cx + 26 * dx, cy)], fill=ORANGE, width=2)
    d.line([(cx, cy), (cx, cy + 26 * dy)], fill=ORANGE, width=2)

img.save(str(Path(__file__).resolve().parent.parent / "assets" / "banner-v2.png"), optimize=True)
print("banner ok", img.size)
