#!/usr/bin/env python3
"""Render entry.png for news-image-20261206 — V2, 'The World in One Day'.

V2 keeps every fact, number, card, ALSO item and DATE CHECK line of v1
exactly as documented in SOURCES.md, and rebuilds the design so that
EVERY card carries a real visual drawn from its own facts: a hospital
timeline, a circuit silhouette with the 456-456 tie bars, twin Atreju
podiums, a Knesset seat bar, Gambia poll bars, a Bitcoin sparkline
through the $50,000 line, a 50-seat dot grid, a 15-region grid, a
marathon route profile, a slalom slope, derby badges, a rallycross
loop and an AQI gauge.

Owner's V2 direction: stylish single palette (deep petrol, coral,
saffron, teal, plum on warm ivory, dark masthead band), and MORE
illustration — every grid card carries a big illustrated panel on
its right side (about a third of the card, most of its height), so
the page reads like a picture magazine, not a text newspaper. The
most striking verified number of each story is set large in its
panel. Layout: masthead, six-figure numbers strip, lead card with
a scene panel, twelve grid cards with illustration panels, world
map with numbered pins beside ALSO ON SUNDAY, DATE CHECK footer.
The map is drawn on its own layer and pasted in, so no polygon can
ever paint outside the map box. Deterministic: no clock, no random.
"""
import hashlib
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024
MX = 20

PAPER = (250, 246, 238)
INK = (14, 42, 54)
PETROL2 = (22, 62, 76)
VERMILION = (216, 59, 36)
TEAL = (13, 116, 104)
GOLD = (224, 152, 32)
PLUM = (94, 58, 120)
CREAM_TXT = (250, 246, 238)
LIGHT_TXT = (196, 222, 218)
CARD_BG = (255, 255, 255)
CARD_LINE = (216, 207, 192)
MUTED = (90, 100, 112)
BODY = (40, 48, 58)
MAP_SEA = (15, 47, 61)
MAP_LAND = (230, 217, 188)
MAP_LAND_LINE = (201, 185, 143)
BAND = (240, 243, 240)
BAND_LINE = (216, 207, 192)
ACCENTS = [TEAL, VERMILION, GOLD, PLUM]
TINTS = [(232, 243, 240), (252, 236, 230), (252, 243, 226), (240, 234, 246)]


def font(name, size):
    table = {
        "display": ["/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf",
                    "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"],
        "serif_b": ["/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"],
        "serif": ["/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"],
        "sans_b": ["/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"],
        "sans": ["/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"],
        "sans_i": ["/usr/share/fonts/truetype/noto/NotoSans-Italic.ttf",
                   "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"],
    }
    for path in table[name]:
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
F_BIG = font("serif_b", 13)
F_LBL = font("sans_b", 8)
F_LBL7 = font("sans_b", 7)
F_TXT8 = font("sans", 8)

NUMBERS = [
    ("58", "LAPS · ABU DHABI GP"),
    ("27", "YEARS · BOLSONARO SENTENCE"),
    ("61", "SEATS · KNESSET MAJORITY"),
    ("227,642", "VOTERS · N. CYPRUS"),
    ("$43,168", "BITCOIN · EARLY SUNDAY"),
    ("15", "REGIONS · PERU RUNOFFS"),
]

# Card texts are v1's, word for word (see SOURCES.md).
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
     "First pole for Hadjar; the title fight is dead level.",
     "TODAY"),
    (3, "EUROPE · POLITICS",
     "Le Pen meets Meloni in Rome",
     "Marine Le Pen takes the stage at the Atreju festival in Rome's Circus Maximus — introduced "
     "by Giorgia Meloni — after morning talks with Meloni and Matteo Salvini.",
     "Le Pen leads France's 2027 polls; the right aligns.",
     "TODAY"),
    (4, "MIDDLE EAST · POLITICS",
     "Israel: Eisenkot's midnight deadline",
     "Gadi Eisenkot must tell President Herzog by midnight whether he has formed a government — no "
     "extension. His bloc holds 48 of 120 Knesset seats; 61 are needed.",
     "A government — or another deadlock — is decided.",
     "TODAY"),
    (5, "AFRICA · POLITICS",
     "Gambia counts: results due tonight",
     "Gambians voted on Saturday in a seven-way presidential race; results are expected on Sunday "
     "night. A November poll gave Barrow 37.9% against Darboe's 24.2%.",
     "Barrow seeks a third term, after 2016 and 2021 wins.",
     "TODAY"),
    (6, "MARKETS · CRYPTO",
     "Bitcoin's slide runs into Sunday",
     "Bitcoin trades near $43,168 early Sunday, down 3.7% on the day after breaking below $50,000 "
     "on Friday — its first time under that line since August 2024.",
     "A US post-quantum warning sparked the sell-off.",
     "CONFIRMED"),
    (7, "EUROPE · POLITICS",
     "Northern Cyprus goes to the polls",
     "Voters in Northern Cyprus elect a 50-seat assembly and local councils on Sunday — 227,642 "
     "registered voters, 998 polling stations open 08:00–18:00.",
     "It shapes the Turkish Cypriot side of the divide.",
     "TODAY"),
    (8, "SOUTH AMERICA · POLITICS",
     "Peru picks 15 governors",
     "Peru holds regional runoffs in 15 regions on Sunday, electing governors and vice-governors "
     "for 2027–2030 after no candidate won outright on 4 October.",
     "Regional budgets matter in a nation of 34 million.",
     "TODAY"),
    (9, "ASIA · SPORT",
     "Fukuoka and Naha run",
     "Japan runs two marathons on Sunday: Fukuoka (12:10 JST), where Hosoya chases a first win "
     "with a 2:05:58 personal best, and Naha (09:00 JST) over 42.195 km.",
     "Fukuoka is a proving ground for elite marathoners.",
     "TODAY"),
    (10, "NORTH AMERICA · SPORT",
     "Beaver Creek: giant slalom day",
     "The men's World Cup giant slalom runs at Beaver Creek on Sunday, a day after Raphael Haaser "
     "took a maiden super-G win in 1:09.76, 0.17s ahead of Marco Odermatt.",
     "Odermatt, the dominant force, chases a response.",
     "TODAY"),
    (11, "EUROPE · SPORT",
     "Derby Sunday across Europe",
     "Three derbies headline Sunday football: Tottenham–Arsenal (16:30 GMT), Newcastle–Sunderland "
     "(14:00) and Schalke–Dortmund (14:30) in the Revierderby.",
     "Three fierce local rivalries on one afternoon.",
     "TODAY"),
    (12, "ASIA · SPORT",
     "Jakarta hosts rallycross finale",
     "The inaugural FIA Rallycross World Cup wraps up at Ancol, Jakarta, on Sunday — 28 drivers "
     "from 12 nations, with Sébastien Loeb and Johan Kristoffersson headlining.",
     "The World Cup's first Southeast Asia stop.",
     "TODAY"),
    (13, "ASIA · ENVIRONMENT",
     "Delhi's toxic air persists",
     "Hazardous air hangs over Delhi into Sunday, with fog forecast through 10 December; the "
     "air-quality index hit 393 at Chandni Chowk on Saturday.",
     "Fog to 10 December keeps the smog in place.",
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

PINS = [
    (1, -15.79, -47.88, 0, 0),
    (2, 24.47, 54.60, 0, 0),
    (3, 41.90, 12.50, 0, 0),
    (4, 31.77, 35.21, -16, -8),
    (5, 13.45, -16.58, 0, 0),
    (7, 35.18, 33.38, 10, 28),
    (8, -12.05, -77.04, 0, 0),
    (9, 33.59, 130.40, 0, 0),
    (10, 39.60, -106.52, 0, 0),
    (11, 51.51, -0.13, 0, 0),
    (12, -6.21, 106.85, 0, 0),
    (13, 28.61, 77.21, 0, 0),
]

CHIP_FILL = {"CONFIRMED": TEAL, "TODAY": GOLD, "OFFICIAL": INK, "CLAIM": VERMILION}

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img, "RGBA")
WARN = []


def wrap(text, fnt, max_w):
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


def fit(text, fnt, max_w, max_lines, label):
    lines = wrap(text, fnt, max_w)
    if len(lines) > max_lines:
        WARN.append(f"{label}: {len(lines)} lines > {max_lines}")
        lines = lines[:max_lines]
        while lines and fnt.getlength(lines[-1] + " …") > max_w:
            lines[-1] = lines[-1].rsplit(" ", 1)[0]
        lines[-1] += " …"
    return lines


def center(y, text, fnt, fill, x0=MX, x1=W - MX):
    d.text(((x0 + x1 - fnt.getlength(text)) / 2, y), text, font=fnt, fill=fill)


def chip(x_right, y, status):
    fnt = font("sans_b", 9)
    w = int(fnt.getlength(status)) + 12
    d.rounded_rectangle([x_right - w, y, x_right, y + 14], radius=7,
                        fill=CHIP_FILL[status])
    d.text((x_right - w + 6, y + 2), status, font=fnt, fill=(255, 255, 255))


def badge(cx, cy, num, r=9):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=VERMILION)
    t = str(num)
    d.text((cx - F_PIN.getlength(t) / 2, cy - 6), t, font=F_PIN,
           fill=(255, 255, 255))


# ---- card visuals: big illustrative panels (px, py, pw=112, ph=78) --------
def v_f1(px, py):
    pts = [(6, 34), (16, 14), (36, 8), (48, 18), (70, 10), (88, 16),
           (96, 28), (76, 36), (54, 30), (40, 38), (20, 37)]
    pts = [(px + x, py + y) for x, y in pts]
    d.line(pts + [pts[0]], fill=INK, width=3)
    d.ellipse([px + 84, py + 12, px + 92, py + 20], fill=GOLD)
    d.text((px + 4, py + 44), "58 LAPS", font=F_BIG, fill=INK)
    for i, (lab, col) in enumerate([("RB", TEAL), ("MCL", VERMILION)]):
        yy = py + 62 + i * 9
        d.rectangle([px + 4, yy, px + 52, yy + 6], fill=col)
        d.text((px + 56, yy - 1), lab + " 456", font=F_LBL7, fill=BODY)


def v_podiums(px, py):
    for i, (name, col) in enumerate([("MELONI", TEAL), ("LE PEN", VERMILION)]):
        cx = px + 16 + i * 52
        d.polygon([(cx - 20, py + 66), (cx + 20, py + 66), (cx + 14, py + 50),
                   (cx - 14, py + 50)], fill=col)
        d.line([cx, py + 50, cx, py + 34], fill=INK, width=3)
        d.ellipse([cx - 7, py + 18, cx + 7, py + 32], fill=INK)
        d.line([cx, py + 38, cx - 14, py + 28], fill=INK, width=3)
        d.line([cx, py + 38, cx + 14, py + 28], fill=INK, width=3)
        d.text((cx - F_LBL7.getlength(name) / 2, py + 56), name, font=F_LBL7,
               fill=(255, 255, 255))
    d.text((px + 6, py + 2), "ATREJU · 16:00", font=F_LBL, fill=INK)


def v_knesset(px, py):
    rows = [("EISENKOT", 48, TEAL), ("NETANYAHU", 53, VERMILION),
            ("ARAB", 19, GOLD)]
    for i, (lab, seats, col) in enumerate(rows):
        yy = py + 6 + i * 16
        d.text((px + 2, yy), lab, font=F_LBL7, fill=BODY)
        d.rectangle([px + 2, yy + 8, px + 2 + seats * 1.5, yy + 14], fill=col)
        d.text((px + 6 + seats * 1.5, yy + 6), str(seats), font=F_LBL,
               fill=INK)
    d.text((px + 2, py + 56), "NEEDS 61", font=F_BIG, fill=VERMILION)
    d.text((px + 66, py + 58), "OF 120", font=F_LBL, fill=MUTED)


def v_gambia(px, py):
    for i, (name, val, col) in enumerate([("BARROW", 37.9, TEAL),
                                          ("DARBOE", 24.2, GOLD)]):
        cx = px + 14 + i * 48
        bh = val * 1.0
        d.rectangle([cx, py + 52 - bh, cx + 30, py + 52], fill=col)
        t = f"{val}%"
        d.text((cx + 15 - F_LBL.getlength(t) / 2, py + 52 - bh - 12), t,
               font=F_LBL, fill=INK)
        d.text((cx + 15 - F_LBL7.getlength(name) / 2, py + 55), name,
               font=F_LBL7, fill=BODY)
    d.text((px + 2, py + 66), "RESULTS TONIGHT", font=F_LBL7, fill=VERMILION)


def v_bitcoin(px, py):
    gy = py + 18
    for xx in range(px + 2, px + 108, 6):
        d.line([xx, gy, xx + 3, gy], fill=VERMILION, width=1)
    d.text((px + 2, py + 8), "$50K — BROKE FRI", font=F_LBL7, fill=VERMILION)
    pts = [(4, 26), (22, 28), (40, 24), (58, 34), (76, 33), (94, 44),
           (104, 50)]
    pts = [(px + x, py + y) for x, y in pts]
    d.line(pts, fill=INK, width=3)
    ex, ey = pts[-1]
    d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=VERMILION)
    d.text((px + 2, py + 58), "$43,168", font=font("serif_b", 16), fill=VERMILION)
    d.text((px + 74, py + 62), "-3.7%", font=F_LBL, fill=BODY)


def v_seats(px, py):
    for r in range(5):
        for c in range(10):
            cx = px + 8 + c * 9.6
            cy = py + 4 + r * 8.6
            d.ellipse([cx, cy, cx + 5.6, cy + 5.6], fill=TEAL)
    d.text((px + 2, py + 50), "227,642", font=font("serif_b", 16), fill=INK)
    d.text((px + 2, py + 68), "VOTERS · 50 SEATS", font=F_LBL7, fill=MUTED)


def v_peru(px, py):
    for r in range(3):
        for c in range(5):
            x0 = px + 8 + c * 19
            y0 = py + 6 + r * 15
            d.rounded_rectangle([x0, y0, x0 + 15, y0 + 11], radius=2,
                                fill=GOLD if (r + c) % 2 else TEAL)
    d.text((px + 2, py + 54), "15 REGIONS", font=F_BIG, fill=INK)
    d.text((px + 2, py + 68), "RUNOFFS · 2027–2030", font=F_LBL7, fill=MUTED)


def v_marathon(px, py):
    pts = []
    for i in range(25):
        x = 4 + i * 4.3
        y = 30 - 16 * math.sin(i / 24 * math.pi) + (i % 5) * 0.8
        pts.append((px + x, py + y))
    d.line(pts, fill=TEAL, width=3)
    d.ellipse([px + 2, py + 27, px + 9, py + 34], fill=INK)
    ex = pts[-1]
    d.ellipse([ex[0] - 3, ex[1] - 3, ex[0] + 4, ex[1] + 4], fill=VERMILION)
    d.text((px + 2, py + 44), "42.195 KM", font=font("serif_b", 15), fill=INK)
    d.text((px + 2, py + 62), "NAHA 09:00", font=F_LBL7, fill=BODY)
    d.text((px + 2, py + 70), "FUKUOKA 12:10", font=F_LBL7, fill=BODY)


def v_slope(px, py):
    d.line([px + 4, py + 6, px + 106, py + 52], fill=INK, width=3)
    for i, gx in enumerate([28, 56, 84]):
        gy = py + 6 + (gx - 4) / 102 * 46
        col = VERMILION if i % 2 == 0 else TEAL
        d.line([gx + px - 6, gy - 12, gx + px - 6, gy + 2], fill=col, width=3)
        d.polygon([(gx + px - 6, gy - 12), (gx + px + 4, gy - 8),
                   (gx + px - 6, gy - 4)], fill=col)
    d.ellipse([px + 88, py + 40, px + 96, py + 48], fill=GOLD)
    d.text((px + 2, py + 58), "GIANT SLALOM", font=F_BIG, fill=INK)
    d.text((px + 2, py + 72), "SAT: HAASER 1:09.76", font=F_LBL7, fill=MUTED)


def v_derbies(px, py):
    games = [("TOT – ARS", "16:30", TEAL), ("NEW – SUN", "14:00", VERMILION),
             ("S04 – BVB", "14:30", PLUM)]
    for i, (teams, tm, col) in enumerate(games):
        yy = py + 4 + i * 24
        d.rounded_rectangle([px + 2, yy, px + 108, yy + 20], radius=10, fill=col)
        s = f"{teams} · {tm}"
        d.text((px + 55 - F_LBL.getlength(s) / 2, yy + 5), s, font=F_LBL,
               fill=(255, 255, 255))


def v_rally(px, py):
    pts = [(10, 30), (22, 10), (46, 6), (62, 16), (84, 8), (100, 16),
           (104, 32), (84, 42), (58, 36), (42, 44), (24, 42)]
    pts = [(px + x, py + y) for x, y in pts]
    d.line(pts + [pts[0]], fill=VERMILION, width=3)
    d.ellipse([px + 92, py + 10, px + 100, py + 18], fill=GOLD)
    d.text((px + 2, py + 50), "28 DRIVERS", font=F_BIG, fill=INK)
    d.text((px + 2, py + 66), "12 NATIONS · ANCOL", font=F_LBL7, fill=MUTED)


def v_aqi(px, py):
    cols = [(52, 160, 90), (240, 200, 60), (235, 130, 40), (200, 64, 42),
            (128, 30, 50)]
    gx0, gx1 = px + 4, px + 106
    for i, col in enumerate(cols):
        d.rectangle([gx0 + i * (gx1 - gx0) / 5, py + 26,
                     gx0 + (i + 1) * (gx1 - gx0) / 5, py + 40], fill=col)
    mx_ = gx0 + 393 / 500 * (gx1 - gx0)
    d.polygon([(mx_ - 5, py + 16), (mx_ + 5, py + 16), (mx_, py + 24)], fill=INK)
    d.line([mx_, py + 24, mx_, py + 42], fill=INK, width=2)
    d.text((px + 2, py + 44), "393", font=font("serif_b", 20), fill=VERMILION)
    d.text((px + 52, py + 52), "AQI · SAT", font=F_LBL, fill=BODY)
    d.text((px + 2, py + 66), "CHANDNI CHOWK", font=F_LBL7, fill=MUTED)


VISUALS = {2: v_f1, 3: v_podiums, 4: v_knesset, 5: v_gambia, 6: v_bitcoin,
           7: v_seats, 8: v_peru, 9: v_marathon, 10: v_slope, 11: v_derbies,
           12: v_rally, 13: v_aqi}


# ---- lead visual: Bolsonaro hospital timeline (panel coords) --------------
def lead_scene(sx, sy, sw, sh):
    d.rounded_rectangle([sx, sy, sx + sw, sy + sh], radius=4, fill=BAND,
                        outline=BAND_LINE)
    ly = sy + 40
    d.line([sx + 14, ly, sx + sw - 14, ly], fill=INK, width=2)
    nodes = [(0.12, "20 NOV", "HOSPITALISED", TEAL),
             (0.52, "SAT", "DISCHARGED", VERMILION),
             (0.86, "NOW", "HOUSE ARREST", INK)]
    for frac, when, what, col in nodes:
        nx = sx + 14 + frac * (sw - 28)
        d.ellipse([nx - 5, ly - 5, nx + 5, ly + 5], fill=col)
        wx = min(max(nx - F_LBL.getlength(when) / 2, sx + 8), sx + sw - 8 - F_LBL.getlength(when))
        d.text((wx, ly - 22), when, font=F_LBL, fill=col)
        tx = min(max(nx - F_LBL7.getlength(what) / 2, sx + 8), sx + sw - 8 - F_LBL7.getlength(what))
        d.text((tx, ly + 10), what, font=F_LBL7, fill=BODY)
    d.text((sx + 12, sy + 6), "BRASÍLIA — INTESTINAL OBSTRUCTION TREATED",
           font=F_LBL, fill=MUTED)
    d.text((sx + sw - 12 - F_BIG.getlength("27-YEAR SENTENCE"), sy + sh - 22),
           "27-YEAR SENTENCE", font=F_BIG, fill=VERMILION)


# ---- map layer ---------------------------------------------------------------
def build_map(mw, mh):
    layer = Image.new("RGB", (mw, mh), MAP_SEA)
    ld = ImageDraw.Draw(layer)
    lat_top, lat_bot = 75.0, -55.0

    def proj(lon, lat):
        return ((lon + 180.0) / 360.0 * mw,
                (lat_top - lat) / (lat_top - lat_bot) * mh)

    with open(os.path.join(HERE, "world.geo.json"), encoding="utf-8") as fh:
        geo = json.load(fh)

    def draw_ring(ring):
        runs, cur, prev_x = [], [], None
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
            ld.polygon(run, fill=MAP_LAND, outline=MAP_LAND_LINE)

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

    for num, lat, lon, nx, ny in PINS:
        x, y = proj(lon, lat)
        px, py = x + nx, y + ny
        if (nx, ny) != (0, 0):
            ld.line([(x, y), (px, py)], fill=(255, 255, 255), width=1)
            ld.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(255, 255, 255))
        ld.ellipse([px - 8, py - 8, px + 8, py + 8], fill=VERMILION)
        t = str(num)
        ld.text((px - F_PIN.getlength(t) / 2, py - 6), t, font=F_PIN,
                fill=(255, 255, 255))
    return layer


# ---- page --------------------------------------------------------------------
def main():
    # masthead: dark petrol band, cream display type, coral rule
    d.rectangle([0, 0, W, 104], fill=INK)
    d.rectangle([0, 104, W, 108], fill=VERMILION)
    kc = font("sans_b", 13)
    d.text(((W - kc.getlength("THE WORLD IN ONE DAY")) / 2, 6),
           "THE WORLD IN ONE DAY", font=kc, fill=GOLD)
    cm = (W - F_MAST.getlength("SUNDAY 6 DECEMBER 2026")) / 2
    d.text((cm, 22), "SUNDAY 6 DECEMBER 2026", font=F_MAST, fill=CREAM_TXT)
    center(80, "BOLSONARO LEAVES HOSPITAL  ·  F1 FINALE AT YAS MARINA  ·  "
               "LE PEN MEETS MELONI IN ROME", font("sans_b", 12), LIGHT_TXT)

    # numbers strip: dark band, gold figures
    n = len(NUMBERS)
    bw = (W - 2 * MX - (n - 1) * 8) // n
    d.rounded_rectangle([MX, 114, W - MX, 154], radius=6, fill=PETROL2)
    for i, (val, lbl) in enumerate(NUMBERS):
        x0 = MX + 6 + i * (bw + 8)
        center(117, val, F_NUM, GOLD if i % 2 == 0 else CREAM_TXT, x0, x0 + bw)
        center(140, lbl, F_NUMLBL, LIGHT_TXT, x0, x0 + bw)

    # lead card 1: text left, big scene panel right
    num, tag, head, deck, why, status = CARDS[0]
    lx, ly, lw, lh = MX, 160, W - 2 * MX, 100
    d.rectangle([lx, ly, lx + lw, ly + lh], fill=CARD_BG, outline=CARD_LINE)
    d.rectangle([lx, ly, lx + lw, ly + 4], fill=VERMILION)
    badge(lx + 20, ly + 20, num, r=13)
    d.text((lx + 40, ly + 9), tag, font=font("sans_b", 10), fill=MUTED)
    chip(lx + 600, ly + 9, status)
    d.text((lx + 40, ly + 21), head, font=F_HEAD1, fill=INK)
    yy = ly + 45
    for ln in fit(deck, F_DECK1, 566, 3, "card 1 deck"):
        d.text((lx + 10, yy), ln, font=F_DECK1, fill=BODY)
        yy += 14
    wl = fit("Why it matters: " + why, F_WHY1, 566, 1, "card 1 why")
    d.text((lx + 10, ly + 84), wl[0], font=F_WHY1, fill=TEAL)
    lead_scene(lx + 622, ly + 8, 346, 84)

    # grid cards 2-13: text left, big illustration panel right
    gx, gy = MX, 266
    gw = (W - 2 * MX - 16) // 3
    gh, gap = 126, 5
    for i in range(1, 13):
        num, tag, head, deck, why, status = CARDS[i]
        idx = i - 1
        col, row = idx % 3, idx // 3
        x0 = gx + col * (gw + 8)
        y0 = gy + row * (gh + gap)
        accent = ACCENTS[(num - 2) % 4]
        tint = TINTS[(num - 2) % 4]
        d.rectangle([x0, y0, x0 + gw, y0 + gh], fill=CARD_BG, outline=CARD_LINE)
        d.rectangle([x0, y0, x0 + gw, y0 + 4], fill=accent)
        badge(x0 + 17, y0 + 16, num, r=9)
        d.text((x0 + 32, y0 + 7), tag, font=F_TAG, fill=MUTED)
        chip(x0 + gw - 8, y0 + 7, status)
        hl = fit(head, F_HEAD, gw - 16, 2, f"card {num} head")
        for j, ln in enumerate(hl):
            d.text((x0 + 8, y0 + 25 + j * 16), ln, font=F_HEAD, fill=INK)
        yy = y0 + 44 + (len(hl) - 1) * 16
        max_deck = 5 if len(hl) == 1 else 4
        for ln in fit(deck, F_DECK, 186, max_deck, f"card {num} deck"):
            d.text((x0 + 8, yy), ln, font=F_DECK, fill=BODY)
            yy += 11
        # illustration panel: right side, most of the card height
        px, py, pw, ph = x0 + gw - 122, y0 + 42, 114, 78
        d.rounded_rectangle([px, py, px + pw, py + ph], radius=5, fill=tint,
                            outline=BAND_LINE)
        VISUALS[num](px + 1, py + 1)
        wl = fit("Why: " + why, F_WHY, 186, 2, f"card {num} why")
        wy = y0 + gh - 3 - len(wl) * 10
        for ln in wl:
            d.text((x0 + 8, wy), ln, font=F_WHY, fill=TEAL)
            wy += 10

    # map + ALSO
    sec_y = 795
    d.text((MX, sec_y), "WHERE IT HAPPENED", font=F_SECT, fill=INK)
    d.text((MX + 520, sec_y), "ALSO ON SUNDAY", font=F_SECT, fill=INK)
    map_w, map_h = 480, 100
    img.paste(build_map(map_w, map_h), (MX, sec_y + 18))
    d.rectangle([MX, sec_y + 18, MX + map_w, sec_y + 18 + map_h],
                outline=CARD_LINE)
    d.text((MX, sec_y + 121), "Numbers match the cards  ·  6 · Bitcoin trades worldwide",
           font=F_MAPCAP, fill=MUTED)
    ax, ay = MX + 520, sec_y + 20
    for place, text_ in ALSO:
        d.text((ax, ay), place + " — ", font=F_ALSO_B, fill=INK)
        tw = F_ALSO_B.getlength(place + " — ")
        d.text((ax + tw, ay), text_, font=F_ALSO, fill=BODY)
        ay += 11.3

    # DATE CHECK footer
    fy = 930
    d.line([(MX, fy), (W - MX, fy)], fill=INK, width=2)
    d.text((MX, fy + 5), "DATE CHECK — LEFT OUT ON PURPOSE", font=F_FOOT_T,
           fill=VERMILION)
    yy = fy + 22
    for ln in fit(DATE_CHECK, F_FOOT, W - 2 * MX, 3, "date check"):
        d.text((MX, yy), ln, font=F_FOOT, fill=BODY)
        yy += 12
    d.text((MX, yy + 2), LEGEND, font=F_LEGEND, fill=MUTED)
    d.text((MX, yy + 16), "THE WORLD IN ONE DAY  ·  SUNDAY 6 DECEMBER 2026  ·  "
                          "SOURCES: SEE SOURCES.md", font=font("sans_b", 9),
           fill=MUTED)

    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    sha = hashlib.sha256(open(out, "rb").read()).hexdigest()
    print(f"entry.png: {size} bytes, sha256 {sha}")
    print("warnings:", WARN if WARN else "none")
    if size > 1_048_576:
        print("WARNING: over 1 MiB", file=sys.stderr)
    return out


if __name__ == "__main__":
    main()
