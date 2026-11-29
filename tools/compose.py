"""Composes entry.png from the illustrated 3x3 sheet (tools/art/sheet.png) plus typography.
Usage: python tools/compose.py [sheet.png]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent
FD = ROOT / "fonts"
def f(name, size): return ImageFont.truetype(str(FD / name), size)

W = H = 1024
INK = (13, 16, 26)
AMBER = (255, 184, 64)
CREAM = (244, 238, 226)
MUTED = (178, 184, 200)

sheet = Image.open(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else ROOT / "art" / "sheet.png").convert("RGB")

# ---- detect the 3x3 cells from the cream gutters the sheet was drawn with ----
import numpy as np
arr = np.asarray(sheet).astype(int)
light = arr.min(axis=2) > 205
def spans(profile):
    gut = profile > 0.6
    out, start = [], None
    for i, g in enumerate(list(gut) + [True]):
        if not g and start is None: start = i
        if g and start is not None:
            if i - start > 40: out.append((start + 3, i - 3))
            start = None
    return out
rows, cols = spans(light.mean(axis=1)), spans(light.mean(axis=0))
assert len(rows) == 3 and len(cols) == 3, (rows, cols)
cells = [sheet.crop((c0, r0, c1, r1)) for r0, r1 in rows for c0, c1 in cols]

stories = [
    ("SPAIN", "Snap-election eve", "Campaign closes; Spain votes Sunday"),
    ("AFGHANISTAN", "School blast in Kunar", "Students killed, about 100 injured"),
    ("GAZA", "Medics killed", "Strike kills two MSF staff at clinic"),
    ("STRAIT OF HORMUZ", "Tanker hits a mine", "Fire at sea as US blockade of Iran holds"),
    ("UKRAINE · RUSSIA", "Drone war escalates", "Russia claims 1,246 downed in one night"),
    ("TAIWAN", "Local elections", "Opposition KMT keeps Taipei"),
    ("OIL", "Brent near $96", "Mideast tension lifts crude before OPEC+"),
    ("UGANDA", "Ebola vaccine trial", "First mRNA Ebola shot goes into arms"),
    ("UNITED STATES", "Holiday storm", "Thanksgiving storm cuts power to thousands"),
]

img = Image.new("RGB", (W, H), INK)
d = ImageDraw.Draw(img)

# ---- masthead ----
M = 26
d.text((M, 30), "SATURDAY", font=f("GeistMono-Bold.ttf", 15), fill=AMBER, anchor="ls")
d.text((W - M, 30), "28 · 11 · 2026", font=f("GeistMono-Bold.ttf", 15), fill=AMBER, anchor="rs")
d.line([(M, 40), (W - M, 40)], fill=(60, 66, 84), width=1)
d.text((W // 2, 116), "THE WORLD IN ONE DAY", font=f("BigShoulders-Bold.ttf", 72), fill=CREAM, anchor="ms")
d.text((W // 2, 145), "nine windows on a single Saturday", font=f("InstrumentSerif-Italic.ttf", 24), fill=MUTED, anchor="ms")

# ---- grid ----
TOP, BOT, G = 164, 990, 9
pw = (W - 2 * M - 2 * G) // 3
ph = (BOT - TOP - 2 * G) // 3

FOCUS = {0: 0.15, 2: 0.6}  # horizontal crop focus per panel (0 = left, 1 = right)
def cover(im, w, h, fx=0.5):
    iw, ih = im.size
    s = max(w / iw, h / ih)
    im = im.resize((round(iw * s), round(ih * s)), Image.LANCZOS)
    x, y = round((im.width - w) * fx), (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))

grad = Image.new("L", (1, ph))
for y in range(ph):
    t = max(0.0, (y - ph * 0.42) / (ph * 0.58))
    grad.putpixel((0, y), int(235 * t ** 1.3))
grad = grad.resize((pw, ph))

mask = Image.new("L", (pw, ph), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=10, fill=255)

f_idx, f_head, f_body = f("GeistMono-Bold.ttf", 12), f("InstrumentSans-Bold.ttf", 23), f("InstrumentSans-Regular.ttf", 14)

def fit(text, font, maxw):
    if d.textlength(text, font=font) <= maxw: return text
    while d.textlength(text + "…", font=font) > maxw: text = text[:-1]
    return text + "…"

for i, (cell, (tag, head, body)) in enumerate(zip(cells, stories)):
    x0 = M + (i % 3) * (pw + G); y0 = TOP + (i // 3) * (ph + G)
    tile = cover(cell, pw, ph, FOCUS.get(i, 0.5))
    shade = Image.new("RGB", (pw, ph), INK)
    tile = Image.composite(shade, tile, grad)
    td = ImageDraw.Draw(tile)
    # index chip
    chip = f"{i + 1:02d}  {tag}"
    cw = td.textlength(chip, font=f_idx) + 18
    td.rounded_rectangle([10, 10, 10 + cw, 32], radius=11, fill=INK)
    td.text((19, 21), chip, font=f_idx, fill=AMBER, anchor="lm")
    td.text((14, ph - 36), fit(head, f_head, pw - 28), font=f_head, fill="white", anchor="ls")
    td.text((14, ph - 14), fit(body, f_body, pw - 28), font=f_body, fill=(214, 218, 228), anchor="ls")
    img.paste(tile, (x0, y0), mask)

# ---- footer ----
foot = "ALSO  ·  Brazil's Lula picks Trabuco as finance minister  ·  Biggest US bank failure since 2024  ·  Myanmar school airstrike"
d.text((W // 2, 1011), foot, font=f("GeistMono-Regular.ttf", 11), fill=MUTED, anchor="mm")

out = ROOT.parent / "entry.png"
import imagequant  # pip install imagequant; keeps the PNG under the 1 MiB limit
img = imagequant.quantize_pil_image(img.convert("RGBA"), dithering_level=1.0, max_colors=256)
img.save(out, optimize=True)
print(out, out.stat().st_size, "bytes")
