"""Builds entry.png: a dense, sourced one-page summary of world news on Saturday 28 November 2026.
Inputs: tools/art/sheet.png (3x3) and tools/art/sheet2.png (3x2) illustration sheets, fonts in tools/fonts.
Needs: Pillow, numpy, global-land-mask, imagequant.  Usage: python tools/front_page.py"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from global_land_mask import globe
import imagequant

ROOT = Path(__file__).resolve().parent
def F(name, size): return ImageFont.truetype(str(ROOT / "fonts" / name), size)

W = H = 1024
INK = (12, 15, 25)
PANEL = (22, 27, 41)
LINE = (52, 60, 82)
CREAM = (245, 239, 227)
MUTED = (160, 168, 188)
AMBER = (255, 184, 64)
TAG = {"C": ("CONFIRMED", (64, 196, 120)), "CL": ("CLAIM", (255, 168, 56)), "S": ("1 SOURCE", (96, 160, 255))}

serif = lambda s: F("InstrumentSerif-Regular.ttf", s)
serif_i = lambda s: F("InstrumentSerif-Italic.ttf", s)
sans = lambda s: F("InstrumentSans-Regular.ttf", s)
sans_b = lambda s: F("InstrumentSans-Bold.ttf", s)
mono = lambda s: F("GeistMono-Regular.ttf", s)
mono_b = lambda s: F("GeistMono-Bold.ttf", s)
cond = lambda s: F("BigShoulders-Bold.ttf", s)

img = Image.new("RGB", (W, H), INK)
d = ImageDraw.Draw(img)
M = 16

# ------------------------------------------------------------------ art cells
def cells_of(path, nrows, ncols):
    sheet = Image.open(path).convert("RGB")
    light = np.asarray(sheet).astype(int).min(axis=2) > 205
    def spans(profile, n):
        gut, out, start = profile > 0.6, [], None
        for i, g in enumerate(list(gut) + [True]):
            if not g and start is None: start = i
            if g and start is not None:
                if i - start > 40: out.append((start + 3, i - 3))
                start = None
        assert len(out) == n, out
        return out
    rows, cols = spans(light.mean(axis=1), nrows), spans(light.mean(axis=0), ncols)
    return [sheet.crop((c0, r0, c1, r1)) for r0, r1 in rows for c0, c1 in cols]

A = cells_of(ROOT / "art" / "sheet.png", 3, 3)    # spain, kunar, gaza, hormuz, drones, taiwan, oil, uganda, storm
B = cells_of(ROOT / "art" / "sheet2.png", 2, 3)   # victoria, falklands, myanmar, tirana, quake, parade

def cover(im, w, h, fx=0.5, fy=0.5):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = round((im.width - w) * fx), round((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))

def fit(dr, text, font, maxw):
    if dr.textlength(text, font=font) <= maxw: return text
    while dr.textlength(text + "…", font=font) > maxw: text = text[:-1]
    return text.rstrip() + "…"

def tag_chip(dr, x, y, kind, src, font=None, right=None):
    """Confidence chip + source; returns end x. y is the text middle."""
    font = font or mono_b(9)
    label, col = TAG[kind]
    w = dr.textlength(label, font=font) + 10
    if right is not None: x = right - w - dr.textlength("  " + src, font=mono(9))
    dr.rounded_rectangle([x, y - 7, x + w, y + 7], radius=3, fill=col)
    dr.text((x + 5, y), label, font=font, fill=INK, anchor="lm")
    dr.text((x + w + 5, y), src, font=mono(9), fill=MUTED, anchor="lm")
    return x + w + 5 + dr.textlength(src, font=mono(9))

# ------------------------------------------------------------------ masthead
d.text((M, 18), "THE WORLD ON ONE PAGE", font=mono_b(11), fill=AMBER, anchor="lm")
d.text((W - M, 18), "37 STORIES  ·  6 CONTINENTS  ·  ALL FIRST REPORTED SAT 28 NOV 2026", font=mono_b(11), fill=AMBER, anchor="rm")
d.line([(M, 29), (W - M, 29)], fill=LINE)
d.text((W // 2, 71), "Saturday, 28 November 2026", font=serif(52), fill=CREAM, anchor="ms")
d.text((W // 2, 94), "KMT holds Taipei  ·  Coalition takes Victoria  ·  a school blast in Kunar  ·  Russia claims 1,246 drones downed",
       font=serif_i(15), fill=MUTED, anchor="ms")

# ------------------------------------------------------------------ numbers strip
nums = [("88", "seats for Victoria's Coalition"), ("1,246", "drones Russia claims downed"),
        ("7–10", "dead in Kunar blast (tolls vary)"), ("18–3", "Falklands tribunal vote"),
        ("M5.0", "quake off S. California"), ("~3m", "Iranian rials per US dollar")]
ny0, ny1 = 103, 143
nw = (W - 2 * M) / len(nums)
for i, (n, cap) in enumerate(nums):
    x = M + i * nw
    if i: d.line([(x, ny0 + 4), (x, ny1 - 4)], fill=LINE)
    d.text((x + 10, ny0 + 20), n, font=cond(30), fill=AMBER, anchor="lm")
    nx = x + 16 + d.textlength(n, font=cond(30))
    words, l1 = cap.split(), ""
    while words and d.textlength((l1 + " " + words[0]).strip(), font=sans(11)) < nw - (nx - x) - 6:
        l1 = (l1 + " " + words.pop(0)).strip()
    d.text((nx, ny0 + 14), l1, font=sans(11), fill=CREAM, anchor="lm")
    d.text((nx, ny0 + 28), fit(d, " ".join(words), sans(11), nw - (nx - x) - 6), font=sans(11), fill=CREAM, anchor="lm")
d.line([(M, ny1 + 2), (W - M, ny1 + 2)], fill=LINE)

# ------------------------------------------------------------------ illustrated stories
G = 7
def panel(cell, box, n, region, head, detail, kind, src, size="L", fx=0.5, fy=0.5, why=""):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    tile = cover(cell, w, h, fx, fy)
    shade = Image.new("L", (1, h))
    start = {"L": 0.26, "M": 0.30, "S": 0.10}[size]
    for y in range(h):
        t = max(0.0, (y / h - start) / (1 - start))
        shade.putpixel((0, y), int(240 * min(1, t * 1.25) ** 1.2))
    tile = Image.composite(Image.new("RGB", (w, h), INK), tile, shade.resize((w, h)))
    td = ImageDraw.Draw(tile)
    chip = f"{n:02d}  {region}"
    cw = td.textlength(chip, font=mono_b(10)) + 14
    td.rounded_rectangle([7, 7, 7 + cw, 25], radius=9, fill=INK)
    td.text((14, 16), chip, font=mono_b(10), fill=AMBER, anchor="lm")
    hf, df = {"L": (sans_b(21), sans(12)), "M": (sans_b(16), sans(11)), "S": (sans_b(13), None)}[size]
    pad = 10
    if size == "S":
        td.text((pad, h - 40), fit(td, head, hf, w - 2 * pad), font=hf, fill="white", anchor="ls")
        td.text((pad, h - 25), fit(td, detail, sans(10), w - 2 * pad), font=sans(10), fill=(214, 219, 230), anchor="ls")
        tag_chip(td, pad, h - 11, kind, src)
    else:
        lines = [head] if td.textlength(head, font=hf) <= w - 2 * pad else None
        if lines is None:  # wrap headline to two lines
            words, a = head.split(), ""
            while words and td.textlength((a + " " + words[0]).strip(), font=hf) <= w - 2 * pad:
                a = (a + " " + words.pop(0)).strip()
            lines = [a, fit(td, " ".join(words), hf, w - 2 * pad)]
        lh = hf.size + 3
        base = h - 30 - (df.size + 4)
        for j, ln in enumerate(reversed(lines)):
            td.text((pad, base - j * lh), ln, font=hf, fill="white", anchor="ls")
        if why:
            wy = base - len(lines) * lh - 2
            td.text((pad, wy), "WHY IT MATTERS", font=mono_b(9), fill=AMBER, anchor="ls")
            wx = pad + td.textlength("WHY IT MATTERS", font=mono_b(9)) + 6
            td.text((wx, wy), fit(td, why, sans(11), w - pad - wx), font=sans(11), fill=(232, 226, 210), anchor="ls")
        td.text((pad, h - 28), fit(td, detail, df, w - 2 * pad), font=df, fill=(214, 219, 230), anchor="ls")
        tag_chip(td, pad, h - 13, kind, src)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=8, fill=255)
    img.paste(tile, (x0, y0), mask)

def row(y0, y1, n):
    w = (W - 2 * M - (n - 1) * G) / n
    return [(round(M + i * (w + G)), y0, round(M + i * (w + G) + w), y1) for i in range(n)]

ra, rb, rc = row(150, 360, 3), row(367, 503, 4), row(510, 600, 4)
panel(A[5], ra[0], 1, "TAIWAN · ELECTION", "KMT holds Taipei as Taiwan votes", "Mayor Chiang Wan-an re-elected; 22 localities voted", "C", "AP · Reuters", fx=0.35, why="Beijing rejected claims it meddled in the vote")
panel(A[1], ra[1], 2, "AFGHANISTAN · DISASTER", "Blast beside Kunar school kills students", "At least 7 dead, ~100 hurt (tolls vary by source)", "C", "Reuters · AJ · BBC", why="Officials blame a depot by the school")
panel(B[0], ra[2], 3, "AUSTRALIA · ELECTION", "Coalition wins Victoria, ends 12 years of Labor", "Coalition on 88 seats (45 needed); counting continues", "C", "ABC", fx=0.5, why="Labor had held the state since 2014")
panel(A[3], rb[0], 4, "STRAIT OF HORMUZ", "Tanker ablaze after mine strike", "Iran's account; not independently verified", "CL", "Al Jazeera", "M")
panel(A[2], rb[1], 5, "GAZA · WAR", "Strike kills two MSF staff", "Israel says the pair were Hamas members", "C", "MSF · BBC", "M", fx=0.65)
panel(A[4], rb[2], 6, "RUSSIA · UKRAINE", "Russia claims 1,246 drones downed", "Kyiv reports its first laser kill of a jet drone", "CL", "Euronews", "M", fx=0.7)
panel(B[1], rb[3], 7, "ARGENTINA · UK", "Tribunal rejects bid to halt Falklands oil", "18–3 vote; Buenos Aires vows to keep fighting", "C", "BBC · AP", "M")
panel(B[2], rc[0], 8, "MYANMAR", "Airstrike on wedding kills 21+", "Rights group: army hit a wedding venue", "CL", "rights group via AJ", "S")
panel(B[3], rc[1], 9, "ALBANIA", "Thousands rally against Rama", "Clashes with police on Independence Day", "C", "Reuters · Euronews", "S")
panel(B[4], rc[2], 10, "USA · CALIFORNIA", "M5.0 quake shakes SoCal coast", "Offshore; USGS preliminary, aftershocks", "C", "USGS", "S")
panel(B[5], rc[3], 11, "USA · NEW YORK", "Macy's 100th parade marches", "Storm-delayed from Thanksgiving Day", "C", "Guardian · AP", "S")

# ------------------------------------------------------------------ lower section
LY0, LY1 = 610, 992
left_w = 382
d.rounded_rectangle([M, LY0, M + left_w, LY1], radius=8, fill=PANEL)

# --- dot-matrix map (equirectangular, lat 75N..58S) with pins
mx0, my0, mw, mh = M + 10, LY0 + 26, left_w - 20, 150
LAT0, LAT1, LON0, LON1 = 75, -58, -170, 190
d.text((mx0, LY0 + 14), "WHERE IT HAPPENED", font=mono_b(10), fill=AMBER, anchor="lm")
d.text((M + left_w - 10, LY0 + 14), "numbered pins = stories 1–11", font=mono(9), fill=MUTED, anchor="rm")
step = 4
for py in range(0, mh, step):
    lat = LAT0 + (LAT1 - LAT0) * (py + 2) / mh
    for px in range(0, mw, step):
        lon = LON0 + (LON1 - LON0) * (px + 2) / mw
        lon_w = ((lon + 180) % 360) - 180
        if globe.is_land(lat, lon_w):
            d.ellipse([mx0 + px, my0 + py, mx0 + px + 2, my0 + py + 2], fill=(70, 82, 110))
def proj(lat, lon):
    if lon < LON0: lon += 360
    return mx0 + (lon - LON0) / (LON1 - LON0) * mw, my0 + (lat - LAT0) / (LAT1 - LAT0) * mh
minor = [(32.1, 34.8), (14.5, 42.5), (24.7, 46.7), (50.4, 30.5), (55.8, 37.6), (48.9, 2.35), (41.9, 12.5), (51.5, -0.1),
         (41.0, 29.0), (40.4, 49.9), (41.9, -93.4), (-2.2, -79.9), (35.7, 51.4), (42.8, -2.7), (51.5, -3.2), (51.2, 6.8),
         (25.3, 51.5), (40.4, -3.7), (37.4, -122.0), (-2.5, 28.9), (-25.7, 28.2)]
for la, lo in minor:
    x, y = proj(la, lo)
    d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(140, 150, 175))
pins = {1: (25.0, 121.6), 2: (34.9, 71.1), 3: (-37.8, 145.0), 4: (26.6, 56.3), 5: (31.5, 34.5), 6: (48.5, 35.0),
        7: (-51.7, -59.5), 8: (21.9, 95.9), 9: (41.3, 19.8), 10: (33.6, -118.3), 11: (40.8, -74.0)}
nudge = {4: (8, 7), 5: (-9, 5), 6: (4, -7), 9: (-6, -6), 2: (6, -4), 11: (6, -3), 10: (-6, 3)}
for n, (la, lo) in pins.items():
    x, y = proj(la, lo)
    dx, dy = nudge.get(n, (0, 0))
    d.line([(x, y), (x + dx, y + dy)], fill=AMBER)
    d.ellipse([x + dx - 7, y + dy - 7, x + dx + 7, y + dy + 7], fill=AMBER, outline=INK)
    d.text((x + dx, y + dy), str(n), font=mono_b(9), fill=INK, anchor="mm")
d.text((mx0, my0 + mh + 10), "small dots = stories 12–37", font=mono(9), fill=MUTED, anchor="lm")

# --- stories by region (all 37)
regions = [("EUR", 13, (96, 160, 255)), ("MIDEAST", 8, (255, 168, 56)), ("N.AM", 6, (64, 196, 120)),
           ("ASIA", 4, (236, 92, 120)), ("AFR", 2, (200, 140, 255)), ("LATAM", 2, (255, 214, 90)),
           ("OCE", 1, (80, 210, 220)), ("GLOBAL", 1, (170, 176, 196))]
assert sum(r[1] for r in regions) == 37
ry = my0 + mh + 26
d.text((mx0, ry), "37 STORIES BY REGION", font=mono_b(10), fill=AMBER, anchor="lm")
bx, bw = mx0, mw
for name, cnt, col in regions:
    sw = bw * cnt / 37
    d.rectangle([bx, ry + 9, bx + sw - 1, ry + 21], fill=col)
    if sw > 14: d.text((bx + sw / 2, ry + 15), str(cnt), font=mono_b(9), fill=INK, anchor="mm")
    bx += sw
lx = mx0
for name, cnt, col in regions:
    t = f"{name} {cnt}"
    d.ellipse([lx, ry + 29, lx + 6, ry + 35], fill=col)
    d.text((lx + 9, ry + 32), t, font=mono(8), fill=MUTED, anchor="lm")
    lx += d.textlength(t, font=mono(8)) + 15

# --- where reports disagree
by = my0 + mh + 70
d.line([(M + 10, by), (M + left_w - 10, by)], fill=LINE)
d.text((M + 10, by + 13), "WHERE REPORTS DISAGREE", font=mono_b(10), fill=AMBER, anchor="lm")
disputes = [("Kunar dead", "6 (AJ, early)  ·  7 (Reuters)  ·  10 (AJ, BBC, UPI)"),
            ("Kunar injured", "99 (Reuters)  ·  100+ (BBC)  ·  110 (AJ, UPI)"),
            ("Hormuz tanker", "Iran's navy (AJ) or the IRGC (others)"),
            ("Taiwan result", "KMT keeps Taipei; DPP has best showing in a decade"),
            ("Peru floods", "34 dead (AJ)  ·  no toll given (Euronews)")]
for j, (k, v) in enumerate(disputes):
    yy = by + 32 + j * 17
    d.text((M + 10, yy), k, font=sans_b(11), fill=CREAM, anchor="lm")
    d.text((M + 104, yy), fit(d, v, sans(11), left_w - 116), font=sans(11), fill=MUTED, anchor="lm")
ly = by + 32 + len(disputes) * 17 + 4
x = M + 10
for k in ("C", "CL", "S"):
    label, col = TAG[k]
    d.rounded_rectangle([x, ly - 7, x + d.textlength(label, font=mono_b(9)) + 10, ly + 7], radius=3, fill=col)
    d.text((x + 5, ly), label, font=mono_b(9), fill=INK, anchor="lm")
    x += d.textlength(label, font=mono_b(9)) + 16
    expl = {"C": "confirmed", "CL": "one side's claim", "S": "one outlet so far"}[k]
    d.text((x - 4, ly), expl, font=sans(9), fill=MUTED, anchor="lm")
    x += d.textlength(expl, font=sans(9)) + 8

# --- more stories, two columns
more = [
    ("ISRAEL", "Netanyahu offers Eisenkot first PM turn", "C", "NYT · AJ"),
    ("PALESTINE", "8 nations urge Palestinian vote by March", "C", "France24"),
    ("RED SEA", "Gunmen seize ship off Yemen, then free it", "C", "UKMTO"),
    ("SAUDI ARABIA", "Coalition says Houthi missile downed", "CL", "Reuters"),
    ("UKRAINE", "Decree bans reporting on strike damage", "C", "Kyiv Indep."),
    ("RUSSIA", "Air force deputy charged in bribery case", "C", "Euronews"),
    ("FRANCE", "Police search home of Le Pen aide", "C", "AP"),
    ("EUROPE", "Femicide marches; France counts 149", "C", "France24"),
    ("UK", "Cyberattack knocks DWP sites offline", "C", "Reuters · BBC"),
    ("TURKEY", "Halk TV owner: state destroyed channel", "CL", "BBC"),
    ("AZERBAIJAN", "Opposition leader Karimli: 1 year in jail", "C", "DW"),
    ("SPAIN", "Reflection day before Sunday's snap vote", "C", "election law"),
    ("IRAN", "Rial hits record ~3 million per dollar", "S", "Reuters"),
    ("DR CONGO", "Thousands flee South Kivu fighting", "C", "SABC"),
    ("SOUTH AFRICA", "Tributes to first female deputy president", "C", "SABC"),
    ("USA", "Biggest US bank failure since 2024", "C", "Reuters"),
    ("USA", "Air Force cloud platform breach reported", "CL", "CBS · Reuters"),
    ("USA", "EPA: no excess lead in Iowa water", "C", "Guardian"),
    ("PERU · ECUADOR", "El Niño floods: 34 dead", "S", "Al Jazeera"),
    ("GLOBAL", "Amazon workers strike in 20 countries", "S", "Euronews"),
    ("TECH", "OpenAI countersues Apple", "CL", "BBC · TechCrunch"),
    ("FOOTBALL", "Brentford 4–0 Manchester United", "C", "BBC"),
    ("FOOTBALL", "Alavés 2–1 Real Madrid; Bellingham off", "S", "Guardian"),
    ("RUGBY", "Wales 40–10 Japan", "C", "BBC"),
    ("BOXING", "Kabayel keeps WBC heavyweight title", "S", "BBC"),
    ("F1", "Antonelli fastest in last Qatar practice", "S", "Sky Sports"),
]
cx0 = M + left_w + 12
cw = (W - M - cx0 - 12) / 2
d.text((cx0, LY0 + 8), "ALSO ON SATURDAY  ·  STORIES 12–37", font=mono_b(10), fill=AMBER, anchor="lm")
rowh = (LY1 - LY0 - 22) / 13
for i, (region, head, kind, src) in enumerate(more):
    col, r = divmod(i, 13)
    x = cx0 + col * (cw + 12)
    y = LY0 + 22 + r * rowh
    d.text((x, y + 8), f"{i + 12}", font=mono_b(10), fill=AMBER, anchor="lm")
    d.text((x + 20, y + 8), region, font=mono_b(9), fill=MUTED, anchor="lm")
    d.text((x + 20, y + 21), fit(d, head, sans_b(12), cw - 22), font=sans_b(12), fill=CREAM, anchor="lm")
    label, colr = TAG[kind]
    tx = x + 24 + d.textlength(region, font=mono_b(9)) + 6
    d.ellipse([tx - 3, y + 5, tx + 3, y + 11], fill=colr)
    d.text((tx + 7, y + 8), src, font=mono(9), fill=(120, 128, 150), anchor="lm")
    if r:
        d.line([(x, y - 1), (x + cw, y - 1)], fill=(34, 40, 58))

# ------------------------------------------------------------------ footer
d.text((M, 1009), "DATE CHECK", font=mono_b(9), fill=AMBER, anchor="lm")
d.text((M + 72, 1009), "All 37 items first reported Sat 28 Nov 2026. Left out as other days' news: Brazil's finance pick, US blockade stop (27th); "
       "Spain's vote (29th). Markets closed.", font=mono(9), fill=MUTED, anchor="lm")

out = ROOT.parent / "entry.png"
q = imagequant.quantize_pil_image(img.convert("RGBA"), dithering_level=1.0, max_colors=256)
q.save(out, optimize=True)
print(out, out.stat().st_size, "bytes")
