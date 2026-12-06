#!/usr/bin/env python3
"""Render entry.png for news-image-20261206 — 'The World in One Day'.

Fresh design for this edition (authored in-session, 2026-12-06):
  palette  warm cream paper, deep ink navy, vermilion, teal, gold
  type     Noto Serif Display (masthead) / Noto Serif (headlines) / Noto Sans (body)
  layout   masthead + numbers strip + 13 cards + world map / ALSO + DATE CHECK footer
The world map is drawn on its own layer image and pasted into place, so no
polygon point can ever draw outside the map area (draw.polygon is not clipped
to any rect). Deterministic: no timestamps, no randomness.
"""
import hashlib
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024
MX = 20  # side margin

# ---- palette ---------------------------------------------------------------
PAPER = (246, 241, 231)
INK = (20, 38, 58)
VERMILION = (200, 64, 42)
TEAL = (23, 104, 92)
GOLD = (185, 138, 31)
CARD_BG = (255, 255, 255)
CARD_LINE = (216, 207, 192)
MUTED = (90, 100, 112)
MAP_SEA = (15, 47, 61)
MAP_LAND = (230, 217, 188)
MAP_LAND_LINE = (201, 185, 143)
NUM_BG = (255, 255, 255)

# ---- fonts -----------------------------------------------------------------
def font(name, size):
    candidates = {
        "display": ["/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf",
                    "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"],
        "serif_b": ["/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"],
        "serif": ["/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"],
        "sans_b": ["/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"],
        "sans": ["/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"],
        "sans_i": ["/usr/share/fonts/truetype/noto/NotoSans-Italic.ttf",
                   "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"],
    }
    for path in candidates[name]:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    raise FileNotFoundError(name)

F_MAST = font("display", 52)
F_KICK = font("sans_b", 13)
F_SUB = font("sans", 11)
F_NUM = font("serif_b", 21)
F_NUMLBL = font("sans_b", 8)
F_TAG = font("sans_b", 9)
F_HEAD = font("serif_b", 14)
F_HEAD1 = font("serif_b", 19)
F_DECK = font("sans", 10)
F_DECK1 = font("sans", 12)
F_WHY = font("sans_i", 9)
F_WHY1 = font("sans_i", 11)
F_SECT = font("sans_b", 13)
F_ALSO = font("sans", 11)
F_ALSO_B = font("sans_b", 11)
F_FOOT = font("sans", 11)
F_FOOT_T = font("sans_b", 12)
F_LEGEND = font("sans", 10)
F_PIN = font("sans_b", 9)
F_MAPCAP = font("sans_i", 10)

# ---- content ---------------------------------------------------------------
NUMBERS = [
    ("58", "LAPS · ABU DHABI GP"),
    ("27", "YEARS · BOLSONARO SENTENCE"),
    ("61", "SEATS · KNESSET MAJORITY"),
    ("227,642", "VOTERS · N. CYPRUS"),
    ("$43,168", "BITCOIN · EARLY SUNDAY"),
    ("15", "REGIONS · PERU RUNOFFS"),
]

# (num, tag, headline, deck, why, status)
CARDS = [
    (1, "SOUTH AMERICA · POLITICS",
     "Bolsonaro leaves hospital — back to house arrest",
     "Former president Jair Bolsonaro, 71, is discharged in Brasília on Saturday after treatment "
     "for an intestinal obstruction. He continues recovery at home while serving a 27-year sentence "
     "for plotting a coup — first reported by Reuters on Sunday.",
     "A test of whether Brazil's institutions hold a former president to account.",
     "CONFIRMED"),
    (2, "MIDDLE EAST · F1",
     "F1 finale: Hadjar's pole, a 456–456 tie",
     "Isack Hadjar starts from a maiden pole at Yas Marina in the finale — 58 laps, 306.183 km. "
     "Red Bull and McLaren are tied 456–456 for third in the constructors' table.",
     "A first-time polesitter, a dead-heat title fight and the season's last race.",
     "TODAY"),
    (3, "EUROPE · POLITICS",
     "Le Pen meets Meloni in Rome",
     "Marine Le Pen takes the stage at the Atreju festival in Rome's Circus Maximus — introduced "
     "by Giorgia Meloni — after morning talks with Meloni and Matteo Salvini.",
     "Europe's hard-right leaders meet as Le Pen leads polls for France's 2027 race.",
     "TODAY"),
    (4, "MIDDLE EAST · POLITICS",
     "Israel: Eisenkot's midnight deadline",
     "Gadi Eisenkot must tell President Herzog by midnight whether he has formed a government — no "
     "extension. His bloc holds 48 of 120 Knesset seats; 61 are needed.",
     "The outcome decides whether Israel gets a government or another deadlock.",
     "TODAY"),
    (5, "AFRICA · POLITICS",
     "Gambia counts: results due tonight",
     "Gambians voted on Saturday in a seven-way presidential race; results are expected on Sunday "
     "night. A November poll gave Barrow 37.9% against Darboe's 24.2%.",
     "The incumbent is seeking a third term after winning in 2016 and 2021.",
     "TODAY"),
    (6, "MARKETS · CRYPTO",
     "Bitcoin's slide runs into Sunday",
     "Bitcoin trades near $43,168 early Sunday, down 3.7% on the day after breaking below $50,000 "
     "on Friday — its first time under that line since August 2024.",
     "The sell-off followed a US warning on post-quantum risks to crypto.",
     "CONFIRMED"),
    (7, "EUROPE · POLITICS",
     "Northern Cyprus goes to the polls",
     "Voters in Northern Cyprus elect a 50-seat assembly and local councils on Sunday — 227,642 "
     "registered voters, 998 polling stations open 08:00–18:00.",
     "The assembly shapes the Turkish Cypriot side in the island's long division.",
     "TODAY"),
    (8, "SOUTH AMERICA · POLITICS",
     "Peru picks 15 governors",
     "Peru holds regional runoffs in 15 regions on Sunday, electing governors and vice-governors "
     "for 2027–2030 after no candidate won outright on 4 October.",
     "Regional governments control big budgets in a country of 34 million.",
     "TODAY"),
    (9, "ASIA · SPORT",
     "Fukuoka and Naha run",
     "Japan runs two marathons on Sunday: Fukuoka (12:10 JST), where Hosoya chases a first win "
     "with a 2:05:58 personal best, and Naha (09:00 JST) over 42.195 km.",
     "Fukuoka is one of the world's fastest courses and a proving ground.",
     "TODAY"),
    (10, "NORTH AMERICA · SPORT",
     "Beaver Creek: giant slalom day",
     "The men's World Cup giant slalom runs at Beaver Creek on Sunday, a day after Raphael Haaser "
     "took a maiden super-G win in 1:09.76, 0.17s ahead of Marco Odermatt.",
     "Odermatt, the sport's dominant force, is chasing a response.",
     "TODAY"),
    (11, "EUROPE · SPORT",
     "Derby Sunday across Europe",
     "Three derbies headline Sunday football: Tottenham–Arsenal (16:30 GMT), Newcastle–Sunderland "
     "(14:00) and Schalke–Dortmund (14:30) in the Revierderby.",
     "Three of Europe's fiercest local rivalries land on one afternoon.",
     "TODAY"),
    (12, "ASIA · SPORT",
     "Jakarta hosts rallycross finale",
     "The inaugural FIA Rallycross World Cup wraps up at Ancol, Jakarta, on Sunday — 28 drivers "
     "from 12 nations, with Sébastien Loeb and Johan Kristoffersson headlining.",
     "The world cup's first visit to Southeast Asia puts Jakarta on the map.",
     "TODAY"),
    (13, "ASIA · ENVIRONMENT",
     "Delhi's toxic air persists",
     "Hazardous air hangs over Delhi into Sunday, with fog forecast through 10 December; the "
     "air-quality index hit 393 at Chandni Chowk on Saturday.",
     "Fog is forecast to linger until 10 December, keeping the smog in place.",
     "TODAY"),
]

ALSO = [
    ("Thailand", "Sa Kaeo District 3 MP by-election."),
    ("India", "Ladakh hill-council vote count (voting 4 Dec)."),
    ("South Korea", "Top court ends a 49-year ban on foreigners' political activity."),
    ("United States", "Shutdown talks continue; funding runs out Fri 11 Dec."),
    ("Spain", "Athletic Bilbao–Real Madrid, LaLiga, 15:15."),
    ("Italy", "AC Milan–Parma, Serie A, 19:45."),
    ("England", "Everton–Fulham, Premier League, 14:00."),
    ("United States", "NFL Week 14 Sunday slate."),
    ("Abu Dhabi", "F2 season finale at Yas Marina."),
    ("Vatican", "Pope Leo XIV leads the Sunday Angelus."),
]

DATE_CHECK = (
    "Fort Hood execution (5 Dec) · Fujian tunnel fire, 26 dead (4 Dec) · Reko Diq attack (4–5 Dec) · "
    "F-16 down, Strait of Hormuz (5 Dec) · Riyadh missile intercepted (5 Dec) · Zaporizhzhia ceasefire "
    "begins (5 Dec) · MI6: 600,000 Russian troops killed — speech (5 Dec) · Bitcoin under $50,000 — "
    "the break was Fri 4 Dec (Sunday slide is card 6) · Billie Holiday pardon (4 Dec) · OneWeb launch "
    "slipped to Mon 7 Dec · Gambia voted Sat, results Sun (card 5) · Seoul record rain (5 Dec)"
)

LEGEND = ("CHIPS:  CONFIRMED = reported by 2+ outlets  ·  TODAY = scheduled for Sunday  ·  "
          "OFFICIAL = government or court record  ·  CLAIM = one side, unverified")

# map pins: (card num, name, lat, lon, nudge_x, nudge_y)
PINS = [
    (1, "Brasília", -15.79, -47.88, 0, 0),
    (2, "Abu Dhabi", 24.47, 54.60, 0, 0),
    (3, "Rome", 41.90, 12.50, 0, 0),
    (4, "Jerusalem", 31.77, 35.21, 0, 0),
    (5, "Banjul", 13.45, -16.58, 0, 0),
    (7, "Nicosia", 35.18, 33.38, 8, 26),
    (8, "Lima", -12.05, -77.04, 0, 0),
    (9, "Fukuoka", 33.59, 130.40, 0, 0),
    (10, "Beaver Creek", 39.60, -106.52, 0, 0),
    (11, "London", 51.51, -0.13, 0, 0),
    (12, "Jakarta", -6.21, 106.85, 0, 0),
    (13, "New Delhi", 28.61, 77.21, 0, 0),
]

CHIP_FILL = {"CONFIRMED": TEAL, "TODAY": GOLD, "OFFICIAL": INK, "CLAIM": VERMILION}

# ---- helpers -----------------------------------------------------------------
def wrap(text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(text, fnt, max_w, max_lines, label):
    lines = wrap(text, fnt, max_w)
    if len(lines) > max_lines:
        print(f"WARNING {label}: {len(lines)} lines, truncating to {max_lines}", file=sys.stderr)
        lines = lines[:max_lines]
        # trim last line with ellipsis until it fits
        while lines and fnt.getlength(lines[-1] + " …") > max_w:
            lines[-1] = lines[-1].rsplit(" ", 1)[0]
        lines[-1] = lines[-1] + " …"
    return lines


def center(draw, y, text, fnt, fill, x0=MX, x1=W - MX):
    w = fnt.getlength(text)
    draw.text(((x0 + x1 - w) / 2, y), text, font=fnt, fill=fill)


def chip(draw, x_right, y, status):
    fnt = font("sans_b", 9)
    label = status
    tw = fnt.getlength(label)
    w, h = int(tw) + 12, 14
    x0 = x_right - w
    draw.rounded_rectangle([x0, y, x_right, y + h], radius=7, fill=CHIP_FILL[status])
    draw.text((x0 + 6, y + 2), label, font=fnt, fill=(255, 255, 255))
    return x0


def draw_badge(draw, cx, cy, num, r=9):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=VERMILION)
    t = str(num)
    tw = F_PIN.getlength(t)
    draw.text((cx - tw / 2, cy - 6), t, font=F_PIN, fill=(255, 255, 255))


# ---- map layer ---------------------------------------------------------------
def build_map(mw, mh):
    """Draw the world on its own layer (clipped to the layer by construction)."""
    layer = Image.new("RGB", (mw, mh), MAP_SEA)
    d = ImageDraw.Draw(layer)
    lat_top, lat_bot = 75.0, -55.0

    def proj(lon, lat):
        x = (lon + 180.0) / 360.0 * mw
        y = (lat_top - lat) / (lat_top - lat_bot) * mh
        return x, y

    # graticule
    for lon in range(-150, 181, 30):
        x = (lon + 180.0) / 360.0 * mw
        d.line([(x, 0), (x, mh)], fill=(255, 255, 255, 255), width=1)
    for lat in range(-30, 76, 30):
        y = (lat_top - lat) / (lat_top - lat_bot) * mh
        d.line([(0, y), (mw, y)], fill=(255, 255, 255, 255), width=1)
    # dim the graticule by overdrawing a translucent sea tint
    tint = Image.new("RGB", (mw, mh), MAP_SEA)
    layer = Image.blend(layer, tint, 0.75)
    d = ImageDraw.Draw(layer)

    with open(os.path.join(HERE, "world.geo.json"), encoding="utf-8") as fh:
        geo = json.load(fh)

    def draw_ring(ring):
        # split a ring into runs where consecutive projected x-jumps stay small,
        # so antimeridian-crossing polygons do not streak across the map
        runs, cur = [], []
        prev_x = None
        for lon, lat in ring:
            x, y = proj(lon, lat)
            if prev_x is not None and abs(x - prev_x) > mw / 2:
                if len(cur) >= 3:
                    runs.append(cur)
                cur = []
            cur.append((x, y))
            prev_x = x
        if len(cur) >= 3:
            runs.append(cur)
        for run in runs:
            d.polygon(run, fill=MAP_LAND, outline=MAP_LAND_LINE)

    for feat in geo["features"]:
        geom = feat["geometry"]
        if geom is None:
            continue
        if geom["type"] == "Polygon":
            for ring in geom["coordinates"]:
                draw_ring(ring)
        elif geom["type"] == "MultiPolygon":
            for poly in geom["coordinates"]:
                for ring in poly:
                    draw_ring(ring)

    for num, _name, lat, lon, nx, ny in PINS:
        x, y = proj(lon, lat)
        px, py = x + nx, y + ny
        if (nx, ny) != (0, 0):
            d.line([(x, y), (px, py)], fill=(255, 255, 255), width=1)
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(255, 255, 255))
        draw_badge(d, int(px), int(py), num, r=8)
    return layer


# ---- main render -------------------------------------------------------------
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    warnings = []

    # masthead: 4 .. 104
    center(d, 6, "THE WORLD IN ONE DAY", F_KICK, VERMILION)
    center(d, 24, "SUNDAY 6 DECEMBER 2026", F_MAST, INK)
    center(d, 82, "BOLSONARO LEAVES HOSPITAL  ·  F1 FINALE AT YAS MARINA  ·  LE PEN MEETS MELONI IN ROME",
           font("sans_b", 12), TEAL)
    center(d, 96, "23 STORIES FROM AROUND THE WORLD  ·  VERIFIED AGAINST WIRE ORIGINALS",
           F_SUB, MUTED)
    d.line([(MX, 110), (W - MX, 110)], fill=INK, width=2)

    # numbers strip: 114 .. 156
    n = len(NUMBERS)
    bw = (W - 2 * MX - (n - 1) * 8) // n
    for i, (val, lbl) in enumerate(NUMBERS):
        x0 = MX + i * (bw + 8)
        d.rectangle([x0, 114, x0 + bw, 156], fill=NUM_BG, outline=CARD_LINE)
        center(d, 117, val, F_NUM, VERMILION if i % 2 == 0 else INK, x0, x0 + bw)
        center(d, 140, lbl, F_NUMLBL, MUTED, x0, x0 + bw)

    # cards: 160 .. 664
    card_top = 160
    card1_h = 78
    gap = 6
    rows = 6
    row_h = (664 - card_top - card1_h - gap - (rows - 1) * 5) // rows  # 65
    col_w = (W - 2 * MX - 8) // 2

    def draw_card(x0, y0, w, h, num, tag, headline, deck, why, status, top=False):
        d.rectangle([x0, y0, x0 + w, y0 + h], fill=CARD_BG, outline=CARD_LINE)
        pad = 8
        if top:
            draw_badge(d, x0 + pad + 12, y0 + 16, num, r=13)
            d.text((x0 + pad + 30, y0 + 5), tag, font=font("sans_b", 10), fill=MUTED)
            chip(d, x0 + w - pad, y0 + 5, status)
            d.text((x0 + pad + 30, y0 + 17), headline, font=F_HEAD1, fill=INK)
            lines = fit_lines(deck, F_DECK1, w - pad - 30 - pad, 2, f"card {num} deck")
            yy = y0 + 39
            for ln in lines:
                d.text((x0 + pad + 30, yy), ln, font=F_DECK1, fill=(40, 48, 58))
                yy += 13
            d.text((x0 + pad + 30, y0 + 65), "Why it matters: " + why, font=F_WHY1, fill=TEAL)
        else:
            draw_badge(d, x0 + pad + 9, y0 + 11, num, r=9)
            d.text((x0 + pad + 24, y0 + 4), tag, font=F_TAG, fill=MUTED)
            chip(d, x0 + w - pad, y0 + 4, status)
            d.text((x0 + pad, y0 + 16), headline, font=F_HEAD, fill=INK)
            lines = fit_lines(deck, F_DECK, w - 2 * pad, 2, f"card {num} deck")
            yy = y0 + 31
            for ln in lines:
                d.text((x0 + pad, yy), ln, font=F_DECK, fill=(40, 48, 58))
                yy += 11
            why_lines = fit_lines("Why it matters: " + why, F_WHY, w - 2 * pad, 1, f"card {num} why")
            d.text((x0 + pad, y0 + 54), why_lines[0], font=F_WHY, fill=TEAL)

    c = CARDS[0]
    draw_card(MX, card_top, W - 2 * MX, card1_h, *c, top=True)
    y = card_top + card1_h + gap
    for i in range(1, 13):
        row, col = divmod(i - 1, 2)
        x0 = MX + col * (col_w + 8)
        y0 = y + row * (row_h + 5)
        draw_card(x0, y0, col_w, row_h, *CARDS[i])

    # map + ALSO: 668 .. 868
    map_w, map_h = 480, 168
    map_x, map_y = MX, 688
    d.text((MX, 668), "WHERE IT HAPPENED", font=F_SECT, fill=INK)
    d.text((MX + 520, 668), "ALSO ON SUNDAY", font=F_SECT, fill=INK)
    layer = build_map(map_w, map_h)
    img.paste(layer, (map_x, map_y))
    d.rectangle([map_x, map_y, map_x + map_w, map_y + map_h], outline=CARD_LINE)
    d.text((MX, 860), "Numbers match the cards  ·  6 · Bitcoin trades worldwide",
           font=F_MAPCAP, fill=MUTED)

    ax = MX + 520
    ay = 688
    for place, text in ALSO:
        d.text((ax, ay), place + " — ", font=F_ALSO_B, fill=INK)
        tw = F_ALSO_B.getlength(place + " — ")
        d.text((ax + tw, ay), text, font=F_ALSO, fill=(40, 48, 58))
        ay += 17
    d.line([(ax, ay + 2), (W - MX, ay + 2)], fill=CARD_LINE, width=1)

    # DATE CHECK footer: 874 .. 1004
    d.line([(MX, 874), (W - MX, 874)], fill=INK, width=2)
    d.text((MX, 882), "DATE CHECK — LEFT OUT ON PURPOSE", font=F_FOOT_T, fill=VERMILION)
    lines = fit_lines(DATE_CHECK, F_FOOT, W - 2 * MX, 6, "date check")
    yy = 900
    for ln in lines:
        d.text((MX, yy), ln, font=F_FOOT, fill=(40, 48, 58))
        yy += 13
    d.text((MX, 966), LEGEND, font=F_LEGEND, fill=MUTED)
    d.text((MX, 984), "THE WORLD IN ONE DAY  ·  SUNDAY 6 DECEMBER 2026  ·  SOURCES: SEE SOURCES.md",
           font=font("sans_b", 9), fill=MUTED)

    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    sha = hashlib.sha256(open(out, "rb").read()).hexdigest()
    print(f"entry.png: {size} bytes, sha256 {sha}")
    print(f"layout: masthead 4-110, numbers 114-156, cards 160-664 "
          f"(card1 {card1_h}px, rows {row_h}px), map/also 668-868, footer 874-1004")
    if size > 1_048_576:
        print("WARNING: over 1 MiB", file=sys.stderr)
    return out


if __name__ == "__main__":
    main()
