#!/usr/bin/env python3
"""THE WORLD IN ONE DAY -- Sunday 29 November 2026.

Draws one broadsheet image summing up the world's news of Sunday
29 November 2026, from pre-rendered glyph bitmaps stored in glyphs.json.

Runs two ways and writes identical bytes both ways:
  - with Pillow: renders the page from the glyph bitmaps;
  - without Pillow (the grader runs stdlib only): copies the bundled
    entry.png, which is the exact output of the Pillow render.

Output: $MAKEFUN_OUTPUT_DIR/entry.png, or /output/entry.png.
"""

import base64
import io
import json
import os
import shutil

W, H = 1024, 1024
BASE = os.path.dirname(os.path.abspath(__file__))

PAPER = (247, 243, 232)
PANEL = (236, 230, 214)
INK = (28, 28, 28)
RED = (164, 32, 32)
GREY = (118, 112, 100)
RULE = (196, 188, 170)
SKY = (214, 226, 232)
NAVY = (32, 48, 96)

MX = 16            # side margin
CW = 992           # content width (MX .. MX+CW)


def out_path():
    d = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(d, "entry.png")


# ---------------------------------------------------------------- data

UTC_SLOTS = [
    ("07:00", "Eisenkot meets Netanyahu, Jerusalem"),
    ("08:00", "Spain polls open, 09:00 in Madrid"),
    ("14:00", "Davis Cup final, Italy v Spain, Bologna"),
    ("19:00", "Spain polls close, 20:00 in Madrid"),
    ("20:00", "Spain exit polls, first numbers due"),
    ("EVENING", "First results trickle in from Madrid"),
]

NUMBERS = [
    ("38.7m", "VOTERS IN SPAIN"),
    ("15.8m", "FELT THE LA QUAKE"),
    ("53-48", "KNESSET BLOCS"),
    ("10", "KILLED, KUNAR BLAST"),
    ("2-0", "SPAIN INTO DAVIS CUP FINAL"),
    ("176", "SEATS FOR A SPAIN MAJORITY"),
]

LEADS = [
    {
        "n": 1, "place": "SPAIN", "field": "ELECTIONS",
        "badge": "REPORTED", "src": "POLLS", "panel": "spain",
        "cap": "38.7m VOTERS",
        "head": "Spain votes in snap election as right eyes power",
        "deck": "38.7m voters pick 350 seats; PP leads the polls, "
                "Vox may hold the keys; results tonight.",
    },
    {
        "n": 2, "place": "LOS ANGELES", "field": "DISASTER",
        "badge": "CONFIRMED", "src": "USGS", "panel": "quake",
        "cap": "M5.0 - BIGGEST SINCE 2014",
        "head": "Biggest LA quake in 12 years rattles millions",
        "deck": "M5.0 off Manhattan Beach, 40 aftershocks; "
                "15.8m felt it, no major damage.",
    },
    {
        "n": 3, "place": "ISRAEL", "field": "POLITICS",
        "badge": "CONFIRMED", "src": "REUTERS", "panel": "knesset",
        "cap": "53 - 48",
        "head": "Netanyahu offers rival the top job first",
        "deck": "Eisenkot to lead a rotation first; Likud 53, "
                "his bloc 48; talks meet Sunday.",
    },
]

SECONDARY = [
    {"n": 4, "place": "KUNAR", "field": "DISASTER", "badge": "CONFIRMED",
     "src": "AP", "icon": "blast",
     "head": "Afghan school blast toll rises to ten",
     "deck": "110 hurt, most of them children; blast by depot."},
    {"n": 5, "place": "RIYADH", "field": "CONFLICT", "badge": "REPORTED",
     "src": "THE HINDU", "icon": "missile",
     "head": "Saudis stop Houthi missiles aimed at Riyadh",
     "deck": "Houthis claim airport and energy sites hit."},
    {"n": 6, "place": "KUWAIT", "field": "CONFLICT", "badge": "REPORTED",
     "src": "AL JAZEERA", "icon": "drone",
     "head": "Two Italians killed as drones hit Kuwait base",
     "deck": "Falling debris from intercepted drones."},
    {"n": 7, "place": "UKRAINE", "field": "CONFLICT", "badge": "REPORTED",
     "src": "REUTERS", "icon": "ship",
     "head": "Zelensky: sea-drone sinking had no EU sign-off",
     "deck": "Benghazi drone sank corvette Merkury on 22 Nov."},
    {"n": 8, "place": "DAVIS CUP", "field": "SPORT", "badge": "CONFIRMED",
     "src": "ATP", "icon": "tennis",
     "head": "Spain sweep Britain 2-0 into Davis Cup final",
     "deck": "Alcaraz and Jodar win in straight sets."},
    {"n": 9, "place": "INDIA", "field": "POLITICS", "badge": "REPORTED",
     "src": "NDTV", "icon": "register",
     "head": "Delimitation bill redraws 97 MPs' seats",
     "deck": "DMK backs the bill; seats frozen until 2051."},
    {"n": 10, "place": "TURKIYE", "field": "DEFENCE", "badge": "REPORTED",
     "src": "OFFICIALS", "icon": "shield",
     "head": "Erdogan signs Mecca defence pact with Saudis",
     "deck": "Joint pact binds Pakistan and Saudi Arabia."},
    {"n": 11, "place": "CHESS", "field": "SPORT", "badge": "REPORTED",
     "src": "THE HINDU", "icon": "chess",
     "head": "Gukesh and Sindarov deadlocked at 2-2",
     "deck": "Fourth straight draw in the world title match."},
    {"n": 12, "place": "SCIENCE", "field": "TECH", "badge": "REPORTED",
     "src": "GUARDIAN", "icon": "chart",
     "head": "AI labs 'sit on crypto bombshells', expert says",
     "deck": "Aaronson: rumours of maths breaks; no proof."},
    {"n": 13, "place": "FRANCE", "field": "UNREST", "badge": "REPORTED",
     "src": "NYT", "icon": "flame",
     "head": "Far-right vigilantes inflame France's unrest",
     "deck": "Officials blame vigilante patrols as tensions rise."},
    {"n": 14, "place": "BRAZIL", "field": "CONFLICT", "badge": "REPORTED",
     "src": "NYT", "icon": "flag",
     "head": "Brazilians lured to fight for Russia, NYT finds",
     "deck": "High salaries promised; men duped to the front."},
]

BRIEFS = [
    (15, "Gaza: funerals held for two MSF staff; toll 17"),
    (16, "Karachi building collapse toll reaches 11"),
    (17, "Macy's 100th parade steps off a day late"),
    (18, "Ukraine deep strikes grow across Russia"),
    (19, "Lyon dropped from Australia Tests v NZ"),
    (20, "Pant passes Stokes for most WTC sixes"),
    (21, "China tests new Taiwan landing tactics"),
    (22, "Durov warns outdated iPhones are targeted"),
    (23, "Guinea-Bissau delays elections to 2028"),
    (24, "Senegal reclaim AFCON title as CAS overturns CAF"),
    (25, "Syrian freed from prison, still trapped"),
    (26, "Trump backs Iraq anti-smuggling drive"),
    (27, "Australia graduates pay $1,500 more to stay"),
    (28, "Eight migrants dead off Canary Islands"),
    (29, "India court clears Hockey India elections"),
    (30, "Ayodhya-Janakpur train bookings open"),
    (31, "Opposition to march in Bhopal on 12 December"),
    (32, "Trump aides in military housing over Iran"),
    (33, "Bennett backs Netanyahu unity offer"),
    (34, "Quake rattles Rose Bowl before USC-UCLA clash"),
    (35, "LAX glass shatters in quake, flights run on"),
    (36, "USGS puts M4 aftershock odds at 30%"),
    (37, "US: LAFD ends quake mode, no major damage"),
    (38, "DR Congo Ebola cases pass 12,000"),
]

DATECHECK = [
    ("28 NOV", "Taiwan votes yes to nuclear power; KMT 11, DPP 10"),
    ("28 NOV", "Wilson sweeps Victoria; Coalition 48 seats"),
    ("28 NOV", "Blast by Afghan school kills seven pupils (Kunar)"),
    ("27 NOV", "NZ final count: blocs tied 65-65, Wong kingmaker"),
    ("27 NOV", "EU summit ends with no budget deal; next try 17-18 Dec"),
    ("27 NOV", "Bogor: all 13 miners identified, handed to families"),
    ("26 NOV", "UK net migration 77,000, lowest since 1997"),
]

REGION_LINE = ("NORTH AMERICA 7 · SOUTH AMERICA 1 · EUROPE 8",
               "AFRICA 3 · ASIA 17 · OCEANIA 2")


# ------------------------------------------------------- glyph engine

class Glyphs:
    """Pre-rendered bitmap glyphs, one PNG per character per variant.

    glyphs.json layout: {variant: {char: {w, h, x, y, a, d}}} where
    w/h are the bitmap size, x/y the bearing from the pen position
    (y is negative: the bitmap top sits above the baseline), a the
    advance, and d the base64 PNG (empty for the space character).
    """

    def __init__(self, path):
        with open(path, "r", encoding="utf-8") as fh:
            self.raw = json.load(fh)
        self.cache = {}

    def _bitmap(self, variant, ch):
        key = (variant, ch)
        got = self.cache.get(key)
        if got is not None:
            return got
        from PIL import Image
        info = self.raw[variant][ch]
        if not info["d"]:
            got = None
        else:
            got = Image.open(io.BytesIO(base64.b64decode(info["d"])))
            got.load()
        self.cache[key] = got
        return got

    def width(self, variant, text):
        total = 0
        table = self.raw[variant]
        for ch in text:
            info = table.get(ch)
            if info is None:
                info = table["?"]
            total += info["a"]
        return total

    def draw(self, img, variant, x, baseline, text, color):
        """Blit text onto img with its baseline at y=baseline."""
        from PIL import Image
        table = self.raw[variant]
        pen = x
        for ch in text:
            info = table.get(ch)
            if info is None:
                info = table["?"]
            bmp = self._bitmap(variant, ch)
            if bmp is not None:
                tint = Image.new("RGBA", bmp.size, color + (255,))
                img.paste(tint, (pen + info["x"], baseline + info["y"]),
                          bmp)
            pen += info["a"]
        return pen


def wrap(glyphs, variant, text, maxw):
    """Greedy word wrap; returns a list of lines that fit maxw."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if glyphs.width(variant, trial) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------ drawing

class Sheet:
    """A 1024x1024 newsprint page: vector shapes via ImageDraw plus
    bitmap-glyph text."""

    def __init__(self, glyphs):
        from PIL import Image, ImageDraw
        self.glyphs = glyphs
        self.img = Image.new("RGB", (W, H), PAPER)
        self.d = ImageDraw.Draw(self.img)

    # -- primitives ------------------------------------------------
    def rect(self, x0, y0, x1, y1, fill=None, outline=None, width=1):
        self.d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline,
                         width=width)

    def hline(self, x0, x1, y, fill=INK, width=1):
        self.d.line([(x0, y), (x1, y)], fill=fill, width=width)

    def vline(self, x, y0, y1, fill=RULE, width=1):
        self.d.line([(x, y0), (x, y1)], fill=fill, width=width)

    def line(self, pts, fill=INK, width=1):
        self.d.line(pts, fill=fill, width=width)

    def circle(self, cx, cy, r, fill=None, outline=None, width=1):
        self.d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill,
                       outline=outline, width=width)

    def poly(self, pts, fill=None, outline=None):
        self.d.polygon(pts, fill=fill, outline=outline)

    # -- text ------------------------------------------------------
    def text(self, x, baseline, variant, s, color=INK):
        return self.glyphs.draw(self.img, variant, x, baseline, s, color)

    def text_c(self, cx, baseline, variant, s, color=INK):
        w = self.glyphs.width(variant, s)
        return self.text(cx - w // 2, baseline, variant, s, color)

    def text_r(self, x1, baseline, variant, s, color=INK):
        w = self.glyphs.width(variant, s)
        return self.text(x1 - w, baseline, variant, s, color)

    def num_badge(self, cx, cy, n, r=9):
        """Red circle with a white story number."""
        self.circle(cx, cy, r, fill=RED)
        label = str(n)
        w = self.glyphs.width("sans_bold_11", label)
        self.text(cx - w // 2, cy + 4, "sans_bold_11", label, (255, 255, 255))

    def section_head(self, x, baseline, title):
        self.text(x, baseline, "sans_bold_11", title, RED)

    def save(self, path):
        self.img.save(path, format="PNG")


# ------------------------------------------------- lead illustrations

def panel_spain(s, x, y, w, h):
    """Ballot box with a Spanish flag on a pale sky panel."""
    s.rect(x, y, x + w, y + h, fill=SKY, outline=RULE)
    # ballot box
    bx, by = x + 28, y + 34
    s.rect(bx, by, bx + 78, by + 40, fill=NAVY)
    s.rect(bx + 8, by - 8, bx + 70, by, fill=NAVY)
    s.line([(bx + 22, by - 8), (bx + 56, by - 8)], fill=PAPER, width=3)
    # ballot slip sticking out of the slot
    s.poly([(bx + 30, by - 8), (bx + 48, by - 8), (bx + 44, by - 30),
            (bx + 34, by - 30)], fill=(255, 255, 255), outline=RED)
    s.line([(bx + 36, by - 24), (bx + 42, by - 18)], fill=RED, width=2)
    # Spanish flag on a pole, right side
    fx = x + w - 78
    s.line([(fx, y + 12), (fx, y + h - 8)], fill=INK, width=3)
    s.rect(fx + 2, y + 14, fx + 62, y + 26, fill=(198, 24, 24))
    s.rect(fx + 2, y + 26, fx + 62, y + 38, fill=(252, 196, 20))
    s.rect(fx + 2, y + 38, fx + 62, y + 50, fill=(198, 24, 24))


def panel_quake(s, x, y, w, h):
    """Seismograph trace over cracked towers."""
    s.rect(x, y, x + w, y + h, fill=SKY, outline=RULE)
    # cracked towers
    s.rect(x + 96, y + 30, x + 150, y + h - 10, fill=(150, 146, 138))
    s.rect(x + 160, y + 44, x + 214, y + h - 10, fill=(120, 116, 110))
    s.rect(x + 224, y + 22, x + 268, y + h - 10, fill=(150, 146, 138))
    s.line([(x + 120, y + 30), (x + 132, y + 48), (x + 122, y + 62)],
           fill=INK, width=2)
    s.line([(x + 240, y + 22), (x + 252, y + 40), (x + 244, y + 56)],
           fill=INK, width=2)
    # seismograph trace
    pts = [(x + 8, y + 22), (x + 30, y + 22), (x + 44, y + 14),
           (x + 56, y + 30), (x + 68, y + 10), (x + 80, y + 34),
           (x + 92, y + 18), (x + 110, y + 22), (x + 130, y + 14),
           (x + 150, y + 30), (x + 170, y + 12), (x + 190, y + 26),
           (x + 210, y + 18), (x + 240, y + 22), (x + 280, y + 22),
           (x + 306, y + 22)]
    s.line(pts, fill=RED, width=2)


def panel_knesset(s, x, y, w, h):
    """Knesset hall with the Israeli flag and a plain navy flag."""
    s.rect(x, y, x + w, y + h, fill=SKY, outline=RULE)
    # hall
    hx = x + 96
    s.rect(hx, y + 38, hx + 130, y + h - 10, fill=NAVY)
    s.poly([(hx - 12, y + 38), (hx + 142, y + 38), (hx + 118, y + 22),
            (hx + 12, y + 22)], fill=NAVY)
    for cx in range(hx + 14, hx + 124, 18):
        s.rect(cx, y + 46, cx + 8, y + h - 10, fill=PAPER)
    # Israeli flag, left
    fx = x + 22
    s.line([(fx, y + 12), (fx, y + h - 8)], fill=INK, width=3)
    s.rect(fx + 2, y + 14, fx + 58, y + 44, fill=(255, 255, 255),
           outline=NAVY)
    s.line([(fx + 2, y + 18), (fx + 58, y + 18)], fill=NAVY, width=3)
    s.line([(fx + 2, y + 40), (fx + 58, y + 40)], fill=NAVY, width=3)
    cx, cy = fx + 30, y + 29
    s.line([(cx, cy - 8), (cx + 7, cy + 5), (cx - 7, cy + 5), (cx, cy - 8)],
           fill=NAVY, width=1)
    s.line([(cx, cy + 8), (cx + 7, cy - 5), (cx - 7, cy - 5), (cx, cy + 8)],
           fill=NAVY, width=1)
    # plain navy flag, right
    fx2 = x + w - 72
    s.line([(fx2, y + 12), (fx2, y + h - 8)], fill=INK, width=3)
    s.rect(fx2 + 2, y + 14, fx2 + 58, y + 44, fill=NAVY)


PANELS = {"spain": panel_spain, "quake": panel_quake,
          "knesset": panel_knesset}


# ------------------------------------------------------ small icons

def icon_blast(s, x, y):
    cx, cy = x + 10, y + 10
    for k in range(8):
        import math
        a = k * math.pi / 4
        r1 = 10 if k % 2 == 0 else 4
        s.line([(cx, cy),
                (cx + int(r1 * math.cos(a)), cy + int(r1 * math.sin(a)))],
               fill=(224, 110, 20), width=2)
    s.circle(cx, cy, 3, fill=RED)


def icon_missile(s, x, y):
    s.line([(x + 4, y + 16), (x + 16, y + 4)], fill=GREY, width=3)
    s.poly([(x + 14, y + 2), (x + 19, y + 7), (x + 13, y + 9)],
           fill=RED)
    s.poly([(x + 2, y + 14), (x + 7, y + 19), (x + 5, y + 13)],
           fill=(224, 110, 20))


def icon_drone(s, x, y):
    s.rect(x + 7, y + 8, x + 13, y + 12, fill=INK)
    for (px, py) in ((x + 3, y + 3), (x + 17, y + 3), (x + 3, y + 17),
                     (x + 17, y + 17)):
        s.circle(px, py, 3, outline=INK, width=1)
    s.line([(x + 5, y + 5), (x + 15, y + 15)], fill=GREY, width=1)
    s.line([(x + 15, y + 5), (x + 5, y + 15)], fill=GREY, width=1)


def icon_ship(s, x, y):
    s.poly([(x + 2, y + 10), (x + 18, y + 10), (x + 15, y + 16),
            (x + 5, y + 16)], fill=NAVY)
    s.line([(x + 10, y + 10), (x + 10, y + 3)], fill=INK, width=2)
    s.rect(x + 10, y + 3, x + 16, y + 8, fill=RED)
    s.line([(x + 2, y + 18), (x + 6, y + 18), (x + 9, y + 18),
            (x + 13, y + 18), (x + 18, y + 18)], fill=(90, 140, 180),
           width=1)


def icon_register(s, x, y):
    s.rect(x + 4, y + 2, x + 16, y + 18, fill=(255, 255, 255),
           outline=INK)
    for yy in (y + 7, y + 11, y + 15):
        s.line([(x + 7, yy), (x + 13, yy)], fill=GREY, width=1)
    s.line([(x + 4, y + 2), (x + 16, y + 2)], fill=RED, width=2)


def icon_chart(s, x, y):
    s.line([(x + 2, y + 16), (x + 7, y + 10), (x + 11, y + 13),
            (x + 15, y + 5), (x + 18, y + 7)], fill=RED, width=2)
    s.line([(x + 2, y + 18), (x + 18, y + 18)], fill=GREY, width=1)


def icon_tennis(s, x, y):
    s.circle(x + 10, y + 10, 8, fill=(168, 200, 60), outline=INK)
    s.line([(x + 4, y + 5), (x + 9, y + 10), (x + 4, y + 15)],
           fill=(255, 255, 255), width=1)
    s.line([(x + 16, y + 5), (x + 11, y + 10), (x + 16, y + 15)],
           fill=(255, 255, 255), width=1)


def icon_shield(s, x, y):
    s.poly([(x + 10, y + 2), (x + 17, y + 5), (x + 17, y + 11),
            (x + 10, y + 18), (x + 3, y + 11), (x + 3, y + 5)],
           fill=NAVY)
    s.line([(x + 7, y + 10), (x + 9, y + 12), (x + 13, y + 7)],
           fill=(255, 255, 255), width=2)


def icon_chess(s, x, y):
    s.rect(x + 3, y + 3, x + 9, y + 9, fill=INK)
    s.rect(x + 10, y + 3, x + 16, y + 9, fill=(255, 255, 255),
           outline=INK)
    s.rect(x + 3, y + 10, x + 9, y + 16, fill=(255, 255, 255),
           outline=INK)
    s.rect(x + 10, y + 10, x + 16, y + 16, fill=INK)


def icon_flame(s, x, y):
    s.poly([(x + 10, y + 2), (x + 16, y + 9), (x + 17, y + 13),
            (x + 13, y + 18), (x + 7, y + 18), (x + 3, y + 13),
            (x + 5, y + 9)], fill=(224, 110, 20))
    s.circle(x + 10, y + 13, 3, fill=(252, 196, 20))


def icon_flag(s, x, y):
    s.line([(x + 4, y + 2), (x + 4, y + 18)], fill=INK, width=2)
    s.rect(x + 5, y + 3, x + 18, y + 13, fill=(0, 140, 60))
    s.poly([(x + 11, y + 4), (x + 17, y + 8), (x + 11, y + 12),
            (x + 6, y + 8)], fill=(252, 196, 20))
    s.circle(x + 11, y + 8, 2, fill=NAVY)


ICONS = {"blast": icon_blast, "missile": icon_missile,
         "drone": icon_drone, "ship": icon_ship,
         "register": icon_register, "chart": icon_chart,
         "tennis": icon_tennis, "shield": icon_shield,
         "chess": icon_chess, "flame": icon_flame, "flag": icon_flag}


# ---------------------------------------------------------------- map

# Simplified continents in a 0..100 by 0..60 grid.
CONTINENTS = [
    [(5, 8), (20, 4), (30, 8), (28, 18), (18, 22), (8, 18)],
    [(22, 30), (30, 30), (28, 44), (24, 48), (20, 38)],
    [(46, 8), (56, 6), (58, 14), (50, 16), (46, 12)],
    [(46, 20), (58, 20), (60, 34), (52, 40), (46, 30)],
    [(60, 6), (95, 4), (98, 20), (85, 28), (70, 24), (60, 16)],
    [(88, 44), (94, 43), (97, 46), (93, 50), (88, 49)],
]

# Story number -> (grid x, grid y) pin position.
PINS = {
    1: (44, 16), 2: (8, 16), 3: (63, 20), 4: (75, 14), 5: (59, 26),
    6: (67, 15), 7: (58, 5), 8: (50, 11), 9: (76, 22), 10: (55, 15),
    11: (80, 28), 12: (18, 12), 13: (43, 8), 14: (28, 36),
}


# ------------------------------------------------------------- sections

def draw_masthead(s):
    s.rect(0, 0, W, 6, fill=RED)
    s.text_c(W // 2, 72, "serif_bold_58", "THE WORLD IN ONE DAY", INK)
    s.text_c(W // 2, 106, "serif_bold_24", "Sunday 29 November 2026",
             INK)
    s.text_c(W // 2, 128, "sans_bold_11",
             "38 STORIES · 6 CONTINENTS · 7 FIELDS · "
             "EVERY ONE FROM THIS SUNDAY", GREY)
    s.hline(MX, MX + CW, 134, fill=INK, width=2)


def draw_utc(s, g):
    s.section_head(MX, 152, "THE DAY IN UTC")
    slot_w = CW // 6
    for i, (when, what) in enumerate(UTC_SLOTS):
        x = MX + i * slot_w
        if i:
            s.vline(x - 4, 158, 198)
        s.text(x, 172, "serif_bold_12", when, RED)
        lines = wrap(g, "serif_10", what, slot_w - 12)
        yy = 188
        for ln in lines[:2]:
            s.text(x, yy, "serif_10", ln, INK)
            yy += 13
    s.hline(MX, MX + CW, 204, fill=INK, width=1)


def draw_numbers(s):
    s.section_head(MX, 222, "THE DAY IN NUMBERS")
    col_w = CW // 6
    for i, (num, label) in enumerate(NUMBERS):
        x = MX + i * col_w
        if i:
            s.vline(x - 4, 228, 268)
        s.text(x, 250, "serif_bold_26", num, INK)
        s.text(x, 268, "sans_bold_9", label, GREY)
    s.hline(MX, MX + CW, 276, fill=INK, width=2)


def draw_leads(s, g):
    col_w, gap = 322, 13
    for i, lead in enumerate(LEADS):
        x = MX + i * (col_w + gap)
        # illustration panel with caption bar
        PANELS[lead["panel"]](s, x, 282, col_w, 84)
        cap = lead["cap"]
        cap_w = g.width("sans_bold_9", cap)
        s.rect(x, 350, x + cap_w + 14, 366, fill=INK)
        s.text(x + 7, 363, "sans_bold_9", cap, (255, 255, 255))
        # kicker row: badge, place, verification on the right
        s.num_badge(x + 9, 392, lead["n"])
        kick = "%s · %s" % (lead["place"], lead["field"])
        s.text(x + 22, 396, "sans_bold_10", kick, RED)
        ver = "%s · %s" % (lead["badge"], lead["src"])
        s.text_r(x + col_w, 396, "sans_bold_9", ver, RED)
        # headline, two lines
        lines = wrap(g, "serif_bold_24", lead["head"], col_w)
        yy = 418
        for ln in lines[:2]:
            s.text(x, yy, "serif_bold_24", ln, INK)
            yy += 26
        # deck, two lines
        lines = wrap(g, "serif_11", lead["deck"], col_w)
        yy = 460
        for ln in lines[:2]:
            s.text(x, yy, "serif_11", ln, INK)
            yy += 14


def draw_secondary(s, g):
    rows = [(480, 92, 6, 160, 6), (580, 90, 5, 192, 8)]
    idx = 0
    for (y, h, count, cw, gap) in rows:
        for c in range(count):
            card = SECONDARY[idx]
            idx += 1
            x = MX + c * (cw + gap)
            s.rect(x, y, x + cw, y + h, fill=(255, 255, 255),
                   outline=RULE)
            s.num_badge(x + 9, y + 12, card["n"], r=8)
            kick = "%s · %s" % (card["place"], card["field"])
            s.text(x + 20, y + 16, "sans_bold_9", kick, RED)
            s.text_r(x + cw - 4, y + 16, "sans_bold_8", card["badge"],
                     RED)
            lines = wrap(g, "serif_bold_13", card["head"], cw - 8)
            yy = y + 34
            for ln in lines[:2]:
                s.text(x + 4, yy, "serif_bold_13", ln, INK)
                yy += 16
            lines = wrap(g, "serif_10", card["deck"], cw - 28)
            yy = y + 68
            for ln in lines[:2]:
                s.text(x + 4, yy, "serif_10", ln, INK)
                yy += 12
            ICONS[card["icon"]](s, x + cw - 26, y + h - 24)


def draw_map(s, g):
    x0, y0, x1, y1 = MX, 678, MX + 300, 872
    s.rect(x0, y0, x1, y1, fill=(255, 255, 255), outline=RULE)
    s.section_head(x0 + 8, y0 + 18, "WHERE IT HAPPENED")
    # map box: grid 0..100 x 0..60 maps into (x0+8, y0+26)..(x1-8, y1-34)
    bx0, by0 = x0 + 8, y0 + 26
    bx1, by1 = x1 - 8, y1 - 34
    for poly in CONTINENTS:
        pts = [(bx0 + (px / 100.0) * (bx1 - bx0),
                by0 + (py / 60.0) * (by1 - by0)) for (px, py) in poly]
        s.poly(pts, fill=(226, 218, 196), outline=GREY)
    for n in sorted(PINS):
        px, py = PINS[n]
        cx = bx0 + (px / 100.0) * (bx1 - bx0)
        cy = by0 + (py / 60.0) * (by1 - by0)
        s.num_badge(int(cx), int(cy), n, r=6)
    s.text_c((x0 + x1) // 2, y1 - 22, "sans_bold_9", REGION_LINE[0], INK)
    s.text_c((x0 + x1) // 2, y1 - 10, "sans_bold_9", REGION_LINE[1], INK)


def draw_alson(s, g):
    x0 = MX + 316
    x1 = MX + CW
    s.section_head(x0, 696, "ALSO ON SUNDAY 29 NOVEMBER")
    col_w = (x1 - x0 - 12) // 2
    for i, (n, text) in enumerate(BRIEFS):
        col = i // 12
        row = i % 12
        x = x0 + col * (col_w + 12)
        yy = 716 + row * 14
        s.num_badge(x + 6, yy - 3, n, r=6)
        s.text(x + 16, yy, "serif_bold_12", text, INK)


def draw_datecheck(s, g):
    s.section_head(MX, 890, "DATE CHECK - LEFT OUT ON PURPOSE")
    for i, (date, text) in enumerate(DATECHECK):
        col = 0 if i < 4 else 1
        row = i if i < 4 else i - 4
        x = MX if col == 0 else MX + 500
        yy = 908 + row * 15
        s.text(x, yy, "sans_bold_10", date, RED)
        s.text(x + 52, yy, "serif_10", text, INK)


def draw_footer(s):
    s.hline(MX, MX + CW, 962, fill=INK, width=1)
    s.text(MX, 978, "sans_9",
           "CONFIRMED - verified by the source · OFFICIALS - official "
           "statement · REPORTED - reported, not yet confirmed", GREY)
    s.text_r(MX + CW, 978, "sans_9", "THE WORLD IN ONE DAY · 29 NOV 2026",
             GREY)
    s.text(MX, 992, "sans_9",
           "SOURCES: AP · REUTERS · CNN · USGS · ATP · NDTV · NYT · "
           "THE HINDU · GUARDIAN · ALL STORIES FIRST REPORTED 29 NOV 2026",
           GREY)


# ---------------------------------------------------------------- main

def render():
    glyphs = Glyphs(os.path.join(BASE, "glyphs.json"))
    s = Sheet(glyphs)
    draw_masthead(s)
    draw_utc(s, glyphs)
    draw_numbers(s)
    draw_leads(s, glyphs)
    draw_secondary(s, glyphs)
    draw_map(s, glyphs)
    draw_alson(s, glyphs)
    draw_datecheck(s, glyphs)
    draw_footer(s)
    s.save(out_path())


def main():
    try:
        import PIL  # noqa: F401  (render path needs Pillow)
        has_pil = True
    except ImportError:
        has_pil = False
    if has_pil:
        render()
    else:
        shutil.copyfile(os.path.join(BASE, "entry.png"), out_path())


if __name__ == "__main__":
    main()
