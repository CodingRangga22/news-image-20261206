#!/usr/bin/env python3
"""THE WORLD IN ONE PAGE - frame template for the Sunday 6 December 2026 edition.

Frame-first build: every story below is DUMMY placeholder text at maximum
plausible length, so the geometry is stress-tested before any real news
exists. The content phase replaces DUMMY_CARDS / DUMMY_INDEX / DUMMY_STATS /
DUMMY_TIMELINE and the scene painter, nothing else.

Design language (locked by Ardi across the 5 Dec edition's fix rounds):
1024x1024 canvas, black masthead, red accent #cc0000, near-white cream page,
white cards, cream support blocks with a red left bar, antique map with red
pins bottom-left, aligned index table bottom-right, black footer with a
real-chip legend. Fonts: Noto Serif (display/headlines/stats) + Liberation
Sans (body/anchor/index).
"""
import sys
import os
import math
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 24
CW = W - 2 * MARGIN
BG = "#faf7f0"
BOXFILL = "#ffffff"
CARDLINE = "#e0dacb"
INK = "#000000"
MUTED = "#404348"  # sharpened at Ardi's order: small grey texts darker
ACCENT = "#cc0000"
CREAM = "#f4efe4"
SUPBLOCK = "#f0ead9"
RULE = "#b9b09a"
STATDIV = "#d5cfbc"
CHIP_COLORS = {"OFFICIAL": "#1f6fd0", "CONFIRMED": "#178a4c",
               "REPORTED": "#ff1a1a", "CLAIM": "#c07f10"}  # brighter set,
# colours reassigned at Ardi's order: official blue, confirmed
# green, reported red, claim ochre
FOOT_H = 44  # widened at Ardi's order so the DATE CHECK text clears its box
NAVY = "#0e2a47"
GOLD = "#f2c14e"  # brightened at Ardi's order (was #d9a94a)

SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SERIFCOND = "/usr/share/fonts/truetype/noto/NotoSerif-CondensedBold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANSB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
HEAVY = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def F(path, size):
    return ImageFont.truetype(path, size)

class Canvas:
    """Draw wrapper that records true ink boxes and hard-fails on collisions
    or on text coming within 12px of any canvas edge."""
    def __init__(self):
        self.img = Image.new("RGB", (W, H), BG)
        self.d = ImageDraw.Draw(self.img)
        self.ink = []  # (x0, y0, x1, y1, what)

    def text(self, xy, s, font, fill, what="", anchor="la", band=False):
        x, y = xy
        self.d.text((x, y), s, font=font, fill=fill, anchor=anchor)
        box = self.d.textbbox((x, y), s, font=font, anchor=anchor)
        self.ink.append((*box, what or s[:24], band))
        return box

    def check(self):
        bad = []
        for (x0, y0, x1, y1, what, band) in self.ink:
            if band:
                continue
            if x0 < 12 or y0 < 12 or x1 > W - 12 or y1 > H - 12:
                bad.append(f"EDGE {what} {x0},{y0},{x1},{y1}")
        n = len(self.ink)
        for i in range(n):
            ax0, ay0, ax1, ay1, aw, _b1 = self.ink[i]
            for j in range(i + 1, n):
                bx0, by0, bx1, by1, bw, _b2 = self.ink[j]
                if ax0 < bx1 and bx0 < ax1 and ay0 < by1 and by0 < ay1:
                    bad.append(f"OVERLAP {aw} x {bw}")
        if bad:
            raise SystemExit("VALIDATOR FAIL:\n" + "\n".join(bad[:20]))

def tw(font, s):
    return font.getbbox(s)[2] - font.getbbox(s)[0]

def wrap(font, s, width):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if tw(font, t) <= width or not cur:
            cur = t
        else:
            lines.append(cur); cur = w_
    if cur:
        lines.append(cur)
    return lines

# ---------------------------------------------------------------- dummy data
DUMMY_TIMELINE = [
    ("04:30 IST", "Dummy strike"), ("07:15 GMT", "Dummy polls open"),
    ("09:40 JST", "Dummy quake"), ("11:05 CET", "Dummy summit"),
    ("12:50 AST", "Dummy tanker"), ("14:20 EET", "Dummy toll update"),
    ("15:45 AWST", "Dummy rescue"), ("17:10 CT", "Dummy verdict"),
    ("19:30 ART", "Dummy rally"), ("21:55 CET", "Dummy speech"),
]
DUMMY_STATS = [
    ("2,000 kg", "1", "of explosives in the Reko Diq car bomb"),
    ("6", "2", "killed in the Gaza City strike"),
    ("15,000", "12", "sq km in the new MH370 search area"),
    ("823", "8", "crossed the Channel on Saturday"),
    ("49.9%", "11", "Barrow's share, 34 of 53 declared"),
    ("5", "3", "tankers Iran claims ablaze in Hormuz"),
]
HOOK_FIRST = "2,000 kg car bomb at Reko Diq"  # the day's most explosive story; drawn red
HOOKS_REST = "Hamas chief killed in Gaza \u00b7 Iran claims tankers ablaze"

# place, category, badge, headline, support, anchor, chip, palette,
# why (cards 1-3), scene kind. Content filled 6 Dec evening from
# the three research streams; every figure carries its chain.
DUMMY_CARDS = [
    ("Reko Diq", "ATTACK", "2,000 KG BOMB", "2,000 kg car bomb hit Reko Diq, ministers say",
     "Bugti revealed the bomb's size on Sunday; 23 workers were seized in Saturday's attack, 19 freed.",
     "6 Dec \u00b7 Reuters", "CONFIRMED", ("#6b5a3e", "#a8894f"),
     "One of the world's largest undeveloped copper-gold deposits.", "mine"),
    ("Gaza City", "WAR", "CHIEF KILLED", "Strike kills Hamas armed-wing chief in Gaza City",
     "Israel said Sbeih died in an overnight strike; health officials said six were killed in all, two children.",
     "6 Dec \u00b7 Reuters", "CONFIRMED", ("#7a4a3a", "#c96f4a"),
     "He was the fifth chief of the wing killed since October 2023.", "city"),
    ("Hormuz", "MIDDLE EAST", "5 SHIPS", "Iran claims five oil tankers ablaze in Hormuz",
     "IRGC says the ships ran crude on unauthorised routes; an Indian tanker was hit off Fujairah, crew safe.",
     "6 Dec \u00b7 Al Jazeera", "CLAIM", ("#274b5c", "#c96f2e"),
     "A fifth of the world's oil moves through the strait.", "tanker"),
    ("Vatican", "UKRAINE", "POPE CONDEMNS", "Pope condemns attacks on civilians",
     "At his Sunday Angelus he also sought urgent aid for Gaza's flood-hit displaced.",
     "6 Dec \u00b7 Reuters", "CONFIRMED", ("#4a3a5d", "#7a5da8"),
     "Leo renewed his call for an end to Russia's war on Ukraine.", "dove"),
    ("Tokyo", "ECONOMY", "1.5% PLAN", "BOJ plans 1.5% rate, highest since 1995",
     "Kyodo: rise set for 17-18 Dec, after 1% and 1.25% moves.",
     "6 Dec \u00b7 Kyodo", "REPORTED", ("#3e6b6b", "#4fa8a0"), "", "chart"),
    ("Baidoa", "WAR", "DAWN BATTLE", "Heavy fighting erupts in Baidoa",
     "Dawn battle; each side blames the other. Vast IDP camps.",
     "6 Dec \u00b7 Reuters", "REPORTED", ("#7a3e2e", "#c95f3a"), "", "fighting"),
    ("Plateau", "VIOLENCE", "TOLL 80", "Plateau toll rises to 80, say officials",
     "Governor bans night bikes, fuel in cans; relief ordered.",
     "6 Dec \u00b7 Reuters", "REPORTED", ("#59382e", "#9e5f4a"), "", "village"),
    ("Dover", "MIGRATION", "823 ARRIVE", "823 cross Channel in a day, 2026's highest",
     "Home Office: year's highest day; 25,109 arrivals in 2026.",
     "6 Dec \u00b7 Sky News", "CONFIRMED", ("#2e5d50", "#3a9e83"), "", "boat"),
    ("Beirut", "UNREST", "80+ HURT", "Aoun urges calm after Beirut clashes",
     "PM said Saturday at least 80 security staff had been hurt.",
     "6 Dec \u00b7 Reuters", "CONFIRMED", ("#5d4a6b", "#8a6ba8"), "", "protest"),
    ("Senkaku", "DIPLOMACY", "22ND ENTRY", "China expels Japan boat near islands",
     "Kyodo: 22nd entry this year; second day in a row.",
     "6 Dec \u00b7 Reuters", "CONFIRMED", ("#3a4a6b", "#5773a8"), "", "boats"),
    ("Banjul", "ELECTION", "COUNTING", "Barrow leads Gambia count on 49.9%",
     "34 of 53 constituencies in by 10 GMT; Darboe on 27.9%.",
     "6 Dec \u00b7 IEC tally", "REPORTED", ("#6b5a2e", "#a8893a"), "", "ballot"),
    ("Indian Ocean", "AVIATION", "SEARCH ON", "MH370 search resumes in the Indian Ocean",
     "Ocean Infinity is back; $70m only if the wreck is found.",
     "6 Dec \u00b7 Reuters", "REPORTED", ("#2e4a6b", "#3a7ca8"), "", "search"),
    ("DR Congo", "HEALTH", "2 KILLED", "WHO: two Ebola supply workers killed",
     "Tedros announced it Sunday; WHO's 2 Dec toll was 6,209.",
     "6 Dec \u00b7 Reuters", "CONFIRMED", ("#3e5d3a", "#5f9e57"), "", "health"),
]

# place, label, source, status - audited one by one 6 Dec
DUMMY_INDEX = [
    ("Wellington", "Recounts leave Luxon bloc one short", "Reuters", "OFFICIAL"),
    ("Ladakh", "Congress wins five of eight hill councils", "HT", "OFFICIAL"),
    ("Melbourne", "Niemann wins Australian Open in play-off", "ABC", "OFFICIAL"),
    ("South Africa", "Transnet force majeure after cyber hit", "Reuters", "OFFICIAL"),
    ("New Delhi", "Rahul named ODI vice-captain", "PTI", "OFFICIAL"),
    ("Narooma", "Surfer killed by shark off NSW coast", "Reuters", "CONFIRMED"),
    ("Bellarine", "Two dead as charter boat capsizes", "ABC", "CONFIRMED"),
    ("Sydney", "Thousands mark a year since Bondi attack", "BBC", "CONFIRMED"),
    ("Adelaide", "Heatwave pushes state to mid-40s", "Guardian", "CONFIRMED"),
    ("Canberra", "Meta cut 1.5m underage accounts", "ABC", "CONFIRMED"),
    ("Abu Dhabi", "Antonelli champion as Verstappen wins", "Crash.net", "CONFIRMED"),
    ("Tver", "Ukraine drones strike factory in Russia", "Reuters", "REPORTED"),
    ("Washington", "Schumer to retire in 2028, NYT says", "Reuters", "REPORTED"),
    ("Pyongyang", "Kim hails biggest year with China", "Reuters", "REPORTED"),
    ("Gulf", "Gulf markets slip on Houthi clashes", "Reuters", "REPORTED"),
    ("Doha", "Guterres: Israel prolongs instability", "TBS", "REPORTED"),
    ("Rome", "Meloni and Le Pen meet to mend ties", "Reuters", "REPORTED"),
    ("Kyiv", "Heat plant hit; districts lose power", "Kyiv24", "REPORTED"),
    ("Gaza", "Storms flood 103,630 tents, office says", "MENAFN", "REPORTED"),
    ("Manabi", "El Nino floods kill at least one", "Al Jazeera", "REPORTED"),
]
LAND_SPANS = [
    (0, 11, 14), (0, 16, 17), (0, 21, 24), (0, 40, 43), (0, 47, 50),
    (0, 54, 57),
    (1, 1, 6), (1, 8, 16), (1, 21, 24), (1, 31, 33), (1, 35, 59),
    (2, 1, 7), (2, 7, 17), (2, 22, 23), (2, 27, 27), (2, 31, 34),
    (2, 35, 59),
    (3, 7, 17), (3, 29, 35), (3, 36, 59),
    (4, 8, 18), (4, 29, 36), (4, 37, 53),
    (5, 9, 18), (5, 30, 36), (5, 37, 50), (5, 51, 53),
    (6, 9, 18), (6, 29, 34), (6, 35, 38), (6, 39, 46), (6, 47, 51),
    (7, 9, 17), (7, 28, 34), (7, 35, 38), (7, 39, 42), (7, 43, 45),
    (7, 46, 51), (7, 52, 53),
    (8, 10, 16), (8, 27, 36), (8, 37, 40), (8, 41, 44), (8, 45, 47),
    (8, 48, 50),
    (9, 10, 15), (9, 27, 37), (9, 41, 44), (9, 45, 48),
    (10, 13, 15), (10, 27, 37), (10, 42, 44), (10, 45, 48), (10, 50, 50),
    (11, 14, 16), (11, 27, 37), (11, 45, 48), (11, 49, 52),
    (12, 16, 20), (12, 29, 36), (12, 46, 48), (12, 49, 54),
    (13, 16, 21), (13, 29, 36), (13, 50, 55),
    (14, 17, 22), (14, 30, 35), (14, 51, 56),
    (15, 17, 22), (15, 30, 35),
    (16, 17, 22), (16, 30, 35), (16, 37, 37), (16, 48, 55),
    (17, 17, 21), (17, 30, 34), (17, 48, 55),
    (18, 18, 21), (18, 30, 34), (18, 48, 54),
    (19, 18, 21), (19, 31, 33), (19, 49, 53), (19, 58, 58),
    (20, 18, 20), (20, 31, 32), (20, 58, 59),
    (21, 18, 20), (21, 58, 59),
    (22, 18, 19),
    (23, 18, 19),
]

REGION_TALLY = [("Europe", 9), ("Mid. East", 8), ("E. Asia", 6),
                ("Oceania", 4), ("Latin Am.", 3), ("SE Asia", 2),
                ("Africa", 2), ("S. Asia", 1), ("N. America", 2)]
REGION_SHORT = {"Europe": "Europe", "Mid. East": "Mid. East",
                "E. Asia": "E. Asia", "Oceania": "Oceania",
                "Latin Am.": "Latin Am.", "SE Asia": "SE Asia",
                "Africa": "Africa", "S. Asia": "S. Asia",
                "N. America": "N. America"}
# lon, lat for the 13 dummy card places (pin projection check)
REGION_SHORT = {"Europe": "Europe", "Mid. East": "Mid. East",
                "E. Asia": "E. Asia", "Oceania": "Oceania",
                "Latin Am.": "Latin Am.", "SE Asia": "SE Asia",
                "Africa": "Africa", "S. Asia": "S. Asia",
                "N. America": "N. America"}
# lon, lat for the 13 dummy card places (pin projection check)
PINS = [(62.0, 28.9), (30.5, 50.4), (34.3, 31.5), (56.3, 26.5),
        (29.0, 2.0), (95.0, -35.0), (139.7, 35.7), (43.6, 3.1),
        (9.9, 9.9), (1.3, 51.1), (35.5, 33.9), (123.5, 25.7),
        (-16.6, 13.5)]

PINS = [(62.0, 28.9), (30.5, 50.4), (34.3, 31.5), (56.3, 26.5),
        (29.0, 2.0), (95.0, -35.0), (139.7, 35.7), (43.6, 3.1),
        (9.9, 9.9), (1.3, 51.1), (35.5, 33.9), (123.5, 25.7),
        (-16.6, 13.5)]

PINS = [(62.0, 28.9), (34.3, 31.5), (56.3, 26.5), (12.45, 41.9),
        (139.7, 35.7), (43.6, 3.1), (9.9, 9.9), (1.3, 51.1),
        (35.5, 33.9), (123.5, 25.7), (-16.6, 13.5), (95.0, -35.0),
        (29.0, 2.0)]
PIN_NUDGE = {5: (6, -8), 6: (10, 8), 7: (5, 8), 8: (-14, -10),
             10: (10, -3), 12: (-8, 8), 13: (6, 4), 14: (3, 7),
             15: (3, -8), 16: (-10, -8), 18: (13, -5), 19: (5, -11),
             20: (6, 10), 21: (12, 2), 22: (-17, 2), 23: (-11, 8),
             25: (-4, -14), 27: (-8, -6), 31: (12, -6), 33: (-8, -12)}
# lon, lat for the 20 index stories, in their numbered order
# (14-33, the status-sorted order of DUMMY_INDEX): every index
# story now gets a map pin too (Ardi's order)
INDEX_COORDS = [(174.8, -41.3), (77.6, 34.2), (145.0, -37.8),
                (28.0, -26.2), (77.2, 28.6), (150.1, -36.2),
                (144.6, -38.1), (151.2, -33.9), (138.6, -34.9),
                (149.1, -35.3), (54.4, 24.5), (35.9, 56.9),
                (-77.0, 38.9), (125.8, 39.0), (50.8, 26.0),
                (51.5, 25.3), (12.5, 41.9), (30.5, 50.4),
                (34.3, 31.5), (-80.4, -1.0)]
def chip_tag(cv, x, y, word, size=9):
    f = F(HEAVY, size)
    wdt = tw(f, word) + 8
    cv.d.rectangle([x, y, x + wdt, y + size + 5], fill=CHIP_COLORS[word])
    cv.text((x + 4, y + 2), word, f, "#ffffff", what="chip " + word, band=True)
    return wdt

def masthead(cv):
    d = cv.d
    d.rectangle([0, 0, W, 30], fill=NAVY)
    cv.text((MARGIN, 7), "THE WORLD IN ONE PAGE", F(SANSB, 14), GOLD,
            what="strap", band=True)
    # fuller strap line (Ardi's order 22:46 WIB, modelled on the live
    # leader's strap): the dated promise + Sunday/time-zone coverage
    strap_rest = "\u00b7 EVERY ITEM DATED \u00b7 NEWS OF SUNDAY, FROM EVERY TIME ZONE"
    cv.text((MARGIN + tw(F(SANSB, 14), "THE WORLD IN ONE PAGE") + 10, 8),
            strap_rest, F(SANSB, 12), CREAM, what="strap2", band=True)
    cv.text((MARGIN, 16), "Sunday 6 December 2026", F(SERIFCOND, 60), NAVY,
            what="date")
    # coverage proof beside the date (Ardi's orders 22:44-22:48 WIB):
    # the three counts BIGGER, inside one bordered box where the old
    # red box stood; big number with its caption below it
    # coverage box: solid red, white text, beside the last hook word;
    # stacked cone - 33 on top, DATED STORIES under it, then the
    # smaller 9 REGIONS - 13 SCENES row (Ardi's layout). The box
    # starts at x=684: the date's ink ends at 674, never covered.
    d.rounded_rectangle([817, 33, W - MARGIN, 116], radius=12, fill=ACCENT)
    cxb = 909  # ink centre of the stack (segment bearings shift it)
    cv.text((cxb, 24), "33", F(SERIF, 40), "#ffffff", what="covnum",
            anchor="ma")
    cv.text((cxb, 74), "DATED STORIES", F(SANSB, 11), "#ffffff",
            what="covcap", anchor="ma")
    seg = [("9", F(SERIF, 20), 89), (" REGIONS", F(SANSB, 10), 95),
           ("  \u00b7  ", F(SANSB, 10), 95), ("13", F(SERIF, 20), 89),
           (" SCENES", F(SANSB, 10), 95)]
    tot = sum(tw(f, t) for t, f, _ in seg)
    xs = cxb - tot // 2
    for t, f, yy in seg:
        cv.text((xs, yy), t, f, "#ffffff", what="covrow")
        xs += tw(f, t)
    fh_ = F(SERIFCOND, 16)
    cv.text((MARGIN, 94), HOOK_FIRST, fh_, ACCENT, what="hook1")
    cv.text((MARGIN + tw(fh_, HOOK_FIRST), 94), " · " + HOOKS_REST, fh_,
            NAVY, what="hooks")
    d.rectangle([0, 120, W, 122], fill="#101216")
    return 128

def stats(cv, y):
    d = cv.d
    # label block, clear of the timeline band below (Ardi)
    # label block widened and its text eased down a size: at
    # 92 wide / HEAVY 13 the words sat 2px from the box edges
    # (Ardi: masih mepet kotak)
    d.rectangle([MARGIN, y + 2, MARGIN + 100, y + 48], fill=ACCENT)
    cv.text((MARGIN + 50, y + 10), "SUNDAY", F(HEAVY, 12), "#ffffff",
            what="stlab", anchor="ma")
    cv.text((MARGIN + 50, y + 26), "IN NUMBERS", F(HEAVY, 12), "#ffffff",
            what="stlab2", anchor="ma")
    start = MARGIN + 110
    for i, (val, ref, cap) in enumerate(DUMMY_STATS):
        sx = start + i * 144
        col = CHIP_COLORS[DUMMY_CARDS[int(ref) - 1][6]]
        # number + ref centred in its column (Ardi: rata tengah);
        # the caption lines centre under the number as one block
        vf, rf = F(SERIF, 24), F(SANSB, 11)
        gw = tw(vf, val) + 3 + tw(rf, ref)
        nx = sx + (134 - gw) // 2
        cv.text((nx, y), val, vf, col, what="statval")
        cv.text((nx + tw(vf, val) + 3, y), ref, rf, ACCENT,
                what="statref")
        # captions at the maximum size that still holds 2 lines
        # (Ardi): SANSB 12, pitch 12, inside the 134 column
        cf = F(SANSB, 12)
        for j, ln in enumerate(wrap(cf, cap, 124)):
            cv.text((sx + (134 - tw(cf, ln)) // 2, y + 30 + j * 12),
                    ln, cf, "#2f3237", what="statcap")
        if i:
            d.line([sx - 10, y + 4, sx - 10, y + 53], fill=STATDIV,
                   width=1)
    d.line([MARGIN, y + 56, W - MARGIN, y + 56], fill=RULE, width=1)
    return y + 56


def timeline(cv, y):
    # navy UTC band below the numbers box; text enlarged and bolded
    # for clarity (Ardi)
    d = cv.d
    # band slimmed (Ardi) and the gaps between the four entries
    # made exactly equal (Ardi): entry widths measured, the
    # leftover space split into three identical gaps
    d.rectangle([MARGIN, y, W - MARGIN, y + 20], fill=NAVY)
    cv.text((MARGIN + 10, y + 4), "SUNDAY IN UTC", F(SANSB, 13), GOLD,
            what="tllabel")
    tl = [("01:30", "Baidoa battle erupts"),
          ("10:00", "Gambia: 34 of 53 declared"),
          ("11:00", "Pope's Angelus in Rome"),
          ("13:00", "F1 finale starts")]
    ft = F(SANSB, 13)
    lx = MARGIN + 10 + tw(ft, "SUNDAY IN UTC") + 18
    widths = [tw(ft, tm) + 6 + tw(ft, lab) for tm, lab in tl]
    gap = (W - MARGIN - lx - sum(widths)) // 3
    sx = lx
    for (tm, lab), wdt_ in zip(tl, widths):
        cv.text((sx, y + 4), tm, ft, GOLD, what="tltime")
        cv.text((sx + tw(ft, tm) + 6, y + 4), lab, ft, "#ffffff",
                what="tllab")
        sx += wdt_ + gap
    return y + 20

def scene(cv, x, y, wdt, hgt, pal, seed, kind="mine", badge_w=0):
    """Per-story scene in a flat motion-graphic style: filled
    silhouettes, layered tones, one red highlight. Instant-read
    rule (Ardi): a glance at the picture alone must name the
    story. Keep-out rule (Ardi): the art itself leaves the
    top-right corner empty - nothing but the background gradient
    may sit under the red fact badge (badge_w is passed in so
    scenes can respect the exact badge rectangle)."""
    d = cv.d
    a, b = pal
    ca = tuple(int(a[k:k + 2], 16) for k in (1, 3, 5))
    cb = tuple(int(b[k:k + 2], 16) for k in (1, 3, 5))
    for i in range(hgt):
        t = i / max(1, hgt - 1)
        mix = tuple(round(ca[k] + (cb[k] - ca[k]) * t) for k in range(3))
        d.line([x, y + i, x + wdt, y + i], fill=mix)
    INK = "#f4efe4"
    DARK = '#%02x%02x%02x' % tuple(int(c * 0.45) for c in ca)
    MID = '#%02x%02x%02x' % tuple(int((ca[k] + cb[k]) / 2 * 0.8)
                                  for k in range(3))
    gy = y + hgt - 10  # ground line
    L = x + wdt * 0.08   # subject left anchor
    # big panels: the picture spreads to fill its box (Ardi);
    # small panels keep the left-weighted composition
    W_ = wdt * (0.84 if hgt >= 80 else 0.60)
    H_ = hgt * 0.66      # subject height budget
    top = gy - H_
    if kind == "mine":  # derrick + terraced pit + truck + blast
        tx = L + W_ * 0.30
        for j in range(4):
            yy2 = gy - 4 - j * 6
            d.line([L - 6 + j * 9, yy2, L + W_ + 44 - j * 4, yy2],
                   fill=INK, width=2)
        d.line([tx - 17, gy, tx, top], fill=INK, width=3)
        d.line([tx + 17, gy, tx, top], fill=INK, width=3)
        for f_ in (0.3, 0.55, 0.8):
            yy2 = gy - H_ * f_
            hw = 17 * (1 - f_) + 3
            d.line([tx - hw, yy2, tx + hw, yy2], fill=INK, width=2)
        d.line([tx - 13, gy - H_ * 0.3, tx + 8, gy - H_ * 0.55],
               fill=INK, width=1)
        d.line([tx + 13, gy - H_ * 0.3, tx - 8, gy - H_ * 0.55],
               fill=INK, width=1)
        d.ellipse([tx - 4, top - 2, tx + 4, top + 6], outline=INK, width=2)
        d.line([tx, top + 6, tx, top + 14], fill=INK, width=2)
        d.rectangle([tx - 5, top + 14, tx + 5, top + 21], outline=INK, width=2)
        d.rectangle([L - 8, gy - 12, L + 16, gy - 4], outline=INK, width=2)
        d.polygon([(L + 16, gy - 4), (L + 16, gy - 10), (L + 24, gy - 10),
                   (L + 27, gy - 4)], outline=INK, width=2)
        d.ellipse([L - 3, gy - 5, L + 4, gy + 2], fill=INK)
        d.ellipse([L + 17, gy - 5, L + 24, gy + 2], fill=INK)
        for gx in (2, 9):
            d.line([L - 8 + gx, gy - 12, L - 14 + gx, gy - 17],
                   fill=INK, width=2)
        bx, by = L + W_ * 0.86, gy - 13
        for dx, dy in ((0, -8), (6, -5), (8, 0), (6, 5), (0, 8),
                       (-6, 5), (-8, 0), (-6, -5)):
            d.line([bx, by, bx + dx, by + dy], fill=ACCENT, width=2)
        d.ellipse([bx - 2, by - 2, bx + 2, by + 2], fill=ACCENT)
    elif kind == "city":  # skyline, one tower hit, smoke plume
        for fx, fh_ in ((0.00, 0.52), (0.16, 0.78), (0.34, 0.62),
                        (0.50, 0.88), (0.68, 0.58)):
            bx = L + W_ * fx; bw2 = W_ * 0.15
            d.rectangle([bx, gy - H_ * fh_, bx + bw2, gy], fill=DARK)
            for wy in range(int(gy - H_ * fh_) + 5, gy - 6, 9):
                for wx in (bx + 3, bx + bw2 - 6):
                    d.rectangle([wx, wy, wx + 3, wy + 4], fill=INK)
        bx, by = L + W_ * 0.575, gy - H_ * 0.88
        for dx, dy in ((0, -9), (7, -6), (10, 0), (7, 6), (3, 9),
                       (-4, 7), (-9, 2), (-6, -6)):
            d.line([bx, by, bx + dx, by + dy], fill=ACCENT, width=2)
        d.ellipse([bx - 3, by - 3, bx + 3, by + 3], fill=ACCENT)
        for sx, sy, sr in ((0.58, 0.95, 7), (0.63, 1.02, 9), (0.68, 1.08, 10)):
            cx2 = L + W_ * sx; cy2 = gy - H_ * sy
            d.ellipse([cx2 - sr, cy2 - sr * 0.6, cx2 + sr, cy2 + sr * 0.6],
                      fill=MID)
    elif kind == "dove":  # St Peter's dome + a dove in front
        r = min(W_ * 0.28, H_ * 0.48)
        dx0 = L + W_ * 0.28
        d.pieslice([dx0 - r, gy - 2 * r, dx0 + r, gy], 180, 360, fill=DARK)
        d.rectangle([dx0 - 3, gy - 2 * r - 7, dx0 + 3, gy - 2 * r + 1],
                    fill=DARK)
        d.line([dx0, gy - 2 * r - 13, dx0, gy - 2 * r - 5], fill=INK, width=2)
        d.line([dx0 - 3, gy - 2 * r - 10, dx0 + 3, gy - 2 * r - 10],
               fill=INK, width=2)
        d.rectangle([L - 6, gy - 3, L + W_ * 0.62, gy], fill=DARK)
        ex = L + W_ * 0.40; ey = gy - H_ * 0.22
        d.polygon([(ex + 2, ey + 2), (ex - W_ * 0.08, ey + 10),
                   (ex + W_ * 0.04, ey + 12)], fill=INK)
        d.ellipse([ex, ey - 11, ex + W_ * 0.27, ey + 11], fill=INK)
        d.ellipse([ex + W_ * 0.23, ey - 19, ex + W_ * 0.31, ey - 5],
                  fill=INK)
        d.polygon([(ex + W_ * 0.31, ey - 14), (ex + W_ * 0.36, ey - 11),
                   (ex + W_ * 0.31, ey - 8)], fill=ACCENT)
        d.polygon([(ex + W_ * 0.04, ey - 6), (ex + W_ * 0.16, ey - 16),
                   (ex + W_ * 0.20, ey - 2), (ex + W_ * 0.09, ey + 4)],
                  fill=DARK)
        d.ellipse([ex + W_ * 0.26, ey - 15, ex + W_ * 0.28, ey - 13],
                  fill=DARK)
        d.line([L + W_ * 0.10, gy - 5, L + W_ * 0.72, gy - 1],
               fill=INK, width=2)
    elif kind == "search":  # airliner silhouette, sonar, search ring
        px0, py0 = L, top + 3
        d.ellipse([px0, py0 + 5, px0 + W_ * 0.52, py0 + 13], fill=INK)
        d.polygon([(px0 + W_ * 0.16, py0 + 8), (px0 + W_ * 0.30, py0 + 20),
                   (px0 + W_ * 0.40, py0 + 20), (px0 + W_ * 0.34, py0 + 8)],
                  fill=INK)
        d.polygon([(px0 + 2, py0 + 6), (px0 - 4, py0 - 2),
                   (px0 + 6, py0 - 1), (px0 + 10, py0 + 6)], fill=INK)
        d.polygon([(px0 + W_ * 0.50, py0 + 6), (px0 + W_ * 0.58, py0 - 1),
                   (px0 + W_ * 0.56, py0 + 7)], fill=INK)
        for rr in (10, 18, 26):
            d.arc([px0 + W_ * 0.22 - rr, py0 + 16 - rr // 2,
                   px0 + W_ * 0.22 + rr, py0 + 16 + rr], 20, 160,
                  fill=INK, width=2)
        cx2, cy2, rr = L + W_ * 0.52, gy - 12, 12
        for a0 in range(0, 360, 45):
            d.arc([cx2 - rr, cy2 - rr, cx2 + rr, cy2 + rr],
                  a0 + 8, a0 + 34, fill=INK, width=2)
        d.line([cx2 - 4, cy2, cx2 + 4, cy2], fill=ACCENT, width=2)
        d.line([cx2, cy2 - 4, cx2, cy2 + 4], fill=ACCENT, width=2)
        for wy in (gy - 4, gy + 2):
            for wx in range(int(L - 4), int(L + W_ + 30), 16):
                d.arc([wx, wy - 3, wx + 9, wy + 3], 180, 360,
                      fill=INK, width=1)
    elif kind == "chart":  # rising bars, arrow, yen coins
        bx0 = L + 2
        d.line([bx0, top + 4, bx0, gy], fill=INK, width=2)
        d.line([bx0, gy, L + W_ + 26, gy], fill=INK, width=2)
        for i, fh_ in enumerate((0.30, 0.48, 0.68, 0.92)):
            bx = bx0 + 8 + i * (W_ * 0.21)
            d.rectangle([bx, gy - H_ * fh_, bx + W_ * 0.15, gy], fill=INK)
        pts = [(bx0 + 10, gy - H_ * 0.38), (bx0 + W_ * 0.30, gy - H_ * 0.55),
               (bx0 + W_ * 0.52, gy - H_ * 0.72), (bx0 + W_ * 0.78, gy - H_ * 1.0)]
        for i in range(3):
            d.line([pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]],
                   fill=ACCENT, width=3)
        ax, ay = pts[-1]
        d.polygon([(ax, ay), (ax - 10, ay + 1), (ax - 3, ay + 8)], fill=ACCENT)
        for cx2, cy2 in ((bx0 + 16, top + 8), (bx0 + 40, top + 3)):
            d.ellipse([cx2 - 8, cy2 - 8, cx2 + 8, cy2 + 8], outline=INK, width=2)
            cv.text((cx2, cy2 + 1), "\u00a5", F(SANSB, 11), INK,
                    what="yen", anchor="mm")
    elif kind == "fighting":  # blocks, smoke plume, muzzle flash
        for fx, fh_, fw_ in ((0.0, 0.55, 0.20), (0.24, 0.75, 0.22),
                             (0.50, 0.45, 0.18)):
            bx = L + W_ * fx
            d.rectangle([bx, gy - H_ * fh_, bx + W_ * fw_, gy], fill=DARK)
            for wy in range(int(gy - H_ * fh_) + 4, gy - 5, 8):
                d.rectangle([bx + 3, wy, bx + 6, wy + 3], fill=INK)
        for sx, sy, sr in ((0.30, 0.82, 6), (0.38, 0.92, 8),
                           (0.48, 1.0, 10), (0.58, 1.06, 8)):
            cx2 = L + W_ * sx; cy2 = gy - H_ * sy
            d.ellipse([cx2 - sr, cy2 - sr * 0.62, cx2 + sr, cy2 + sr * 0.62],
                      fill=MID)
        fx2, fy2 = L + W_ * 0.80, gy - 10
        for dx, dy in ((0, -6), (5, -3), (6, 0), (5, 3), (0, 6),
                       (-5, 3), (-6, 0), (-5, -3)):
            d.line([fx2, fy2, fx2 + dx, fy2 + dy], fill=ACCENT, width=2)
        d.line([L + W_ * 0.68, gy - 6, fx2 - 8, fy2 + 2], fill=ACCENT, width=1)
    elif kind == "village":  # two houses, smoke, tree, sun
        d.ellipse([L - 2, top + 1, L + 12, top + 15], fill=MID)
        for hx, hw_, hh_ in ((0.02, 0.30, 0.52), (0.42, 0.34, 0.66)):
            bx = L + W_ * hx
            d.rectangle([bx, gy - H_ * hh_, bx + W_ * hw_, gy], fill=DARK)
            d.polygon([(bx - 3, gy - H_ * hh_),
                       (bx + W_ * hw_ / 2, gy - H_ * hh_ - 10),
                       (bx + W_ * hw_ + 3, gy - H_ * hh_)], fill=INK)
            d.rectangle([bx + W_ * hw_ * 0.4, gy - 12,
                         bx + W_ * hw_ * 0.6, gy], fill=INK)
        for sx, sy, sr in ((0.66, 0.78, 4), (0.71, 0.88, 6), (0.77, 0.97, 7)):
            cx2 = L + W_ * sx; cy2 = gy - H_ * sy
            d.ellipse([cx2 - sr, cy2 - sr * 0.6, cx2 + sr, cy2 + sr * 0.6],
                      fill=MID)
        tx = L + W_ * 0.92
        d.line([tx, gy, tx, gy - 12], fill=INK, width=2)
        d.ellipse([tx - 9, gy - 26, tx + 9, gy - 10], fill=DARK)
    elif kind == "boat":  # boat full of passengers, cliff, waves
        d.polygon([(x + wdt - 44, gy + 2), (x + wdt - 40, gy - H_ * 0.52),
                   (x + wdt - 18, gy - H_ * 0.40), (x + wdt - 6, gy - H_ * 0.46),
                   (x + wdt - 2, gy + 2)], fill=MID)
        hx = L - 2
        d.polygon([(hx, gy - 12), (hx + W_ * 0.78, gy - 12),
                   (hx + W_ * 0.68, gy - 2), (hx + W_ * 0.10, gy - 2)],
                  fill=INK)
        d.rectangle([hx + W_ * 0.30, gy - 19, hx + W_ * 0.48, gy - 12],
                    fill=INK)
        for i in range(5):
            px2 = hx + 8 + i * (W_ * 0.13)
            d.ellipse([px2, gy - 22, px2 + 7, gy - 15], fill=DARK)
            d.rectangle([px2 + 1, gy - 15, px2 + 6, gy - 12], fill=DARK)
        for wy in (gy - 1, gy + 4):
            for wx in range(int(L - 6), int(L + W_ + 26), 15):
                d.arc([wx, wy - 3, wx + 9, wy + 3], 180, 360,
                      fill=INK, width=1)
    elif kind == "protest":  # banner + two rows of crowd + fist
        bx = L
        d.rectangle([bx, top + 2, bx + W_ * 0.62, top + 15], fill=INK)
        d.line([bx + 5, top + 8, bx + W_ * 0.62 - 5, top + 8],
               fill=ACCENT, width=3)
        d.line([bx + 4, top + 15, bx + 4, gy - 16], fill=INK, width=2)
        d.line([bx + W_ * 0.62 - 4, top + 15, bx + W_ * 0.62 - 4, gy - 16],
               fill=INK, width=2)
        for row, (cy2, rr) in enumerate(((gy - 24, 5), (gy - 12, 6))):
            off = 6 if row == 0 else 0
            for i in range(6):
                cx2 = L + off + i * (W_ * 0.17)
                d.ellipse([cx2 - rr, cy2 - rr, cx2 + rr, cy2 + rr], fill=INK)
                d.pieslice([cx2 - rr - 2, cy2 + rr - 4, cx2 + rr + 2,
                            cy2 + rr + 8], 180, 360, fill=INK)
        fx2 = L + W_ * 0.80
        d.line([fx2, gy - 8, fx2, gy - 22], fill=INK, width=3)
        d.ellipse([fx2 - 3, gy - 28, fx2 + 4, gy - 21], fill=INK)
    elif kind == "boats":  # island + two patrol boats + flag
        d.arc([L + W_ * 0.16, gy - 24, L + W_ * 0.60, gy + 6],
              180, 360, fill=DARK, width=3)
        d.ellipse([L + W_ * 0.30, gy - 27, L + W_ * 0.46, gy - 19], fill=DARK)
        for hx in (0.0, W_ * 0.60):
            bx = L + hx
            d.polygon([(bx, gy - 8), (bx + 30, gy - 8), (bx + 25, gy - 1),
                       (bx + 5, gy - 1)], fill=INK)
            d.rectangle([bx + 10, gy - 13, bx + 19, gy - 8], fill=INK)
            d.line([bx + 24, gy - 8, bx + 24, gy - 18], fill=INK, width=2)
            d.line([bx + 6, gy + 1, bx + 26, gy + 1], fill=INK, width=1)
        d.polygon([(L + 24, gy - 18), (L + 31, gy - 16), (L + 24, gy - 14)],
                  fill=ACCENT)
        for wx in range(int(L - 4), int(L + W_ + 30), 15):
            d.arc([wx, gy + 3 - 3, wx + 9, gy + 3 + 3], 180, 360,
                  fill=INK, width=1)
    elif kind == "ballot":  # box, checked paper going in, voters
        bx = L + 2
        d.rectangle([bx, gy - 24, bx + W_ * 0.60, gy], fill=DARK)
        d.rectangle([bx, gy - 24, bx + W_ * 0.60, gy - 17], outline=INK, width=2)
        d.line([bx + 8, gy - 20, bx + W_ * 0.60 - 8, gy - 20],
               fill=INK, width=3)
        px_, py_ = bx + W_ * 0.16, top + 1
        d.rectangle([px_, py_, px_ + 20, py_ + 24], fill=INK)
        d.line([px_ + 4, py_ + 12, px_ + 8, py_ + 17], fill=ACCENT, width=2)
        d.line([px_ + 8, py_ + 17, px_ + 16, py_ + 6], fill=ACCENT, width=2)
        d.rectangle([px_ + 24, py_ + 5, px_ + 40, py_ + 24], outline=INK, width=2)
        for i in range(3):
            cx2 = L + W_ * 0.74 + i * 13
            d.ellipse([cx2, gy - 16, cx2 + 7, gy - 9], fill=INK)
            d.arc([cx2 - 2, gy - 10, cx2 + 9, gy + 1], 180, 360,
                  fill=INK, width=2)
    elif kind == "pylon":  # tower, wires, house with a lit window
        tx = L + W_ * 0.34
        d.line([tx - 14, gy, tx - 3, top + 5], fill=INK, width=2)
        d.line([tx + 14, gy, tx + 3, top + 5], fill=INK, width=2)
        d.line([tx - 10, gy - H_ * 0.45, tx + 10, gy - H_ * 0.45],
               fill=INK, width=2)
        d.line([tx - 8, gy - H_ * 0.72, tx + 8, gy - H_ * 0.72],
               fill=INK, width=1)
        d.line([tx - 19, top + 5, tx + 19, top + 5], fill=INK, width=2)
        d.line([tx - 16, top + 13, tx + 16, top + 13], fill=INK, width=2)
        d.line([tx - 19, top + 5, tx - 30, top + 12], fill=INK, width=1)
        d.line([tx + 19, top + 5, tx + 34, top + 11], fill=INK, width=1)
        for ix in (-19, -10, 10, 19):
            d.ellipse([tx + ix - 2, top + 5, tx + ix + 2, top + 9], fill=INK)
        hx = L + W_ * 0.62
        d.rectangle([hx, gy - 16, hx + 26, gy], fill=DARK)
        d.polygon([(hx - 3, gy - 16), (hx + 13, gy - 25), (hx + 29, gy - 16)],
                  fill=INK)
        d.rectangle([hx + 9, gy - 11, hx + 17, gy - 4], fill=GOLD)
        d.ellipse([L - 4, top + 1, L + 9, top + 14], fill=MID)
    elif kind == "health":  # ring + red cross + virus motes
        cx2, cy2 = L + W_ * 0.34, gy - H_ * 0.48
        rr = min(W_ * 0.24, H_ * 0.44)
        d.ellipse([cx2 - rr, cy2 - rr, cx2 + rr, cy2 + rr], outline=INK, width=3)
        d.rectangle([cx2 - 4, cy2 - rr + 6, cx2 + 4, cy2 + rr - 6], fill=ACCENT)
        d.rectangle([cx2 - rr + 6, cy2 - 4, cx2 + rr - 6, cy2 + 4], fill=ACCENT)
        for vx, vy, vr in ((L + 2, top + 2, 6), (L + W_ * 0.66, gy - 14, 7),
                           (L + W_ * 0.74, top + 8, 5)):
            d.ellipse([vx, vy, vx + 2 * vr, vy + 2 * vr], outline=INK, width=2)
            for a_ in range(0, 360, 60):
                ex2 = vx + vr + (vr + 3) * math.cos(math.radians(a_))
                ey2 = vy + vr + (vr + 3) * math.sin(math.radians(a_))
                d.line([vx + vr, vy + vr, ex2, ey2], fill=INK, width=1)
    elif kind == "race":  # F1 car + chequered finish banner
        # rear wing: fin + plane at the back (left)
        d.rectangle([L + 4, gy - 32, L + 9, gy - 12], fill=DARK)
        d.rectangle([L - 2, gy - 36, L + 22, gy - 31], fill=DARK)
        # engine-cover fin sweeping down to the cockpit
        d.polygon([L + 12, gy - 15, L + 30, gy - 27, L + 42, gy - 15],
                  fill=DARK)
        # low body + nose cone to the right
        d.rectangle([L + 8, gy - 16, L + W_ * 0.60, gy - 7], fill=INK)
        d.polygon([L + W_ * 0.60, gy - 13, L + W_ * 0.80, gy - 8,
                   L + W_ * 0.80, gy - 7, L + W_ * 0.60, gy - 7], fill=INK)
        d.rectangle([L + 10, gy - 12, L + W_ * 0.58, gy - 10], fill=ACCENT)
        # halo over the cockpit
        d.arc([L + 32, gy - 26, L + 50, gy - 12], start=180, end=360,
              fill=INK, width=2)
        # wheels with pale hubs
        for wx, wr in ((L + 17, 8), (L + W_ * 0.68, 6)):
            d.ellipse([wx - wr, gy - 7 - wr, wx + wr, gy - 7 + wr],
                      fill=DARK)
            d.ellipse([wx - 2, gy - 9, wx + 2, gy - 5], fill=CREAM)
        # chequered finish banner, low at the front, clear of the badge
        fx = L + W_ * 0.84
        d.line([fx, gy - 26, fx, gy], fill=INK, width=2)
        for r_ in range(2):
            for c_ in range(3):
                if (r_ + c_) % 2 == 0:
                    d.rectangle([fx + 2 + c_ * 4, gy - 26 + r_ * 4,
                                 fx + 6 + c_ * 4, gy - 22 + r_ * 4],
                                fill=INK)
    elif kind == "tanker":  # tanker on water, flames over the deck
        # hull, tapered at the bow (right)
        d.polygon([L, gy - 14, L + W_ * 0.62, gy - 14, L + W_ * 0.56, gy - 4,
                   L + 6, gy - 4], fill=INK)
        d.rectangle([L + 4, gy - 20, L + W_ * 0.58, gy - 14], fill=DARK)
        # three tank domes along the deck
        for dx0 in (0.05, 0.20, 0.35):
            d.ellipse([L + W_ * dx0, gy - 28, L + W_ * (dx0 + 0.12),
                       gy - 18], fill=MID, outline=INK, width=1)
        # bridge tower aft (right end of the deck)
        d.rectangle([L + W_ * 0.50, gy - 38, L + W_ * 0.58, gy - 20],
                    fill=INK)
        for wx in range(3):
            d.rectangle([L + W_ * 0.515 + wx * 5, gy - 34,
                         L + W_ * 0.515 + wx * 5 + 3, gy - 31], fill=CREAM)
        # flames over the mid deck with pale cores
        for fx0, fh_ in ((0.24, 16), (0.38, 12)):
            cx2 = L + W_ * fx0
            d.polygon([cx2 - 6, gy - 26, cx2, gy - 26 - fh_, cx2 + 6,
                       gy - 26], fill=ACCENT)
            d.polygon([cx2 - 2.5, gy - 26, cx2, gy - 26 - fh_ * 0.55,
                       cx2 + 2.5, gy - 26], fill=CREAM)
        # smoke dots drifting up-right
        for sx, sy, sr in ((0.46, -46, 4), (0.52, -52, 5), (0.59, -57, 6)):
            d.ellipse([L + W_ * sx - sr, gy + sy - sr, L + W_ * sx + sr,
                       gy + sy + sr], fill=MID)
        # open-water ticks to the right of the bow
        for wx, wy in ((0.70, -8), (0.80, -4), (0.88, -9)):
            d.line([L + W_ * wx, gy + wy, L + W_ * (wx + 0.06), gy + wy],
                   fill=MID, width=2)
    d.line([x, y + hgt - 6, x + wdt, y + hgt - 6], fill="#101216", width=3)

def place_tag(cv, x, y, place, big):
    f = F(SANSB, 10 if big else 9)
    label = place.upper()
    wdt = tw(f, label) + 8
    cv.d.rectangle([x, y, x + wdt, y + (10 if big else 9) + 4], fill=ACCENT)
    cv.text((x + 4, y + 2), label, f, "#ffffff", what="tag " + place)

def card(cv, x, y, wdt, st, num, panel_h, big, pin_h=None):
    place, cat, badge, head, sup, anchor, chip, pal, why, kind = st
    d = cv.d
    # cards 1-3: picture flush with the card top, no white band
    # above it (Ardi)
    tgap = 0
    py = y + tgap
    fb0 = F(HEAVY, 10 if big else 9)
    scene(cv, x, py, wdt, panel_h, pal, num, kind,
          badge_w=tw(fb0, badge) + 10)
    d.rectangle([x, py, x + wdt, py + panel_h], outline="#7a7263", width=1)
    # number disc, top-left on the scene: background = the card's
    # own status colour (Ardi's order, superseding the red/navy
    # split), white numeral
    r = 12 if big else 10
    ccx, ccy = x + 8 + r, py + 8 + r
    d.ellipse([ccx - r, ccy - r, ccx + r, ccy + r],
              fill=CHIP_COLORS[chip], outline=CREAM, width=1)
    cv.text((ccx, ccy + 1), str(num), F(HEAVY, 13 if big else 11), "#ffffff",
            what="num", anchor="mm")
    # red fact badge, top-right on the scene (winner pattern)
    fb = F(HEAVY, 10 if big else 9)
    bw_ = tw(fb, badge) + 10
    bx_ = x + wdt - 8 - bw_
    bh_ = (10 if big else 9) + 6
    if not os.environ.get("NO_BADGE"):
        d.rectangle([bx_, py + 8, bx_ + bw_, py + 8 + bh_], fill=ACCENT)
        cv.text((bx_ + 5, py + 10), badge, fb, "#ffffff", what="badge " + badge)
    # kicker: PLACE · CATEGORY in red
    cy = py + panel_h + 3
    cv.text((x + 8, cy), f"{place.upper()} · {cat}", F(SANSB, 11 if big else 10),
            ACCENT, what="kicker")
    cy += 14 if big else 13
    # headline: big serif, no prefix (number is the circle, place the kicker)
    fh = F(SERIF, 18 if big else 15)
    fhc = F(SERIFCOND, 18 if big else 15)
    lh_h = 21 if big else 18
    text_w = wdt - 16
    lines = wrap(fh, head, text_w)
    font_h = fh
    if len(lines) > 2:
        lines = wrap(fhc, head, text_w); font_h = fhc
    if len(lines) > 2:
        raise SystemExit(f"headline >2 lines: {head}")
    for i, ln in enumerate(lines):
        cv.text((x + 8, cy + i * lh_h), ln, font_h, INK, what="head " + head)
    cy += 2 * lh_h + 2  # fixed two-line headline zone
    # support: plain text, no block (winner pattern)
    fs = F(SANS, 12)
    slines = wrap(fs, sup, text_w)
    if len(slines) > 3:
        raise SystemExit(f"support >3 lines: {sup}")
    for i, ln in enumerate(slines):
        cv.text((x + 8, cy + i * 15), ln, fs, INK, what="sup")
    cy += len(slines) * 15 + 3
    if big:
        # WHY IT MATTERS, cards 1-3 only (Ardi's analysis point 4),
        # on a cream block with a red bar at its left (Ardi's order)
        d.rectangle([x + 8, cy - 2, x + wdt - 8, cy + 30], fill=CREAM)
        d.rectangle([x + 8, cy - 2, x + 11, cy + 30], fill=ACCENT)
        fw_ = F(SANSB, 12)
        lab = "WHY IT MATTERS: "
        lw_ = tw(fw_, lab)
        cv.text((x + 17, cy), lab, fw_, ACCENT, what="why label")
        widths = [text_w - 9 - lw_, text_w - 9]
        wlines, cur = [], ""
        for wd in why.split():
            lim = widths[min(len(wlines), 1)]
            trial = (cur + " " + wd).strip()
            if cur and tw(fs, trial) > lim:
                wlines.append(cur)
                cur = wd
            else:
                cur = trial
        if cur:
            wlines.append(cur)
        if len(wlines) > 2:
            raise SystemExit(f"why >2 lines: {why}")
        for i, ln in enumerate(wlines):
            xx = x + 17 + (lw_ if i == 0 else 0)
            cv.text((xx, cy + i * 15), ln, fs, INK, what="why")
        cy += 2 * 15 + 3
    # meta line: date + source at left, status chip at the right end of
    # the line (winner pattern; Ardi's analysis points 2 and 9).
    # When the row height is known, the meta line is pinned to the
    # card's bottom edge so every chip in the row sits on one line.
    if pin_h is not None:
        cy = y + pin_h - 18
    fch = F(HEAVY, 9)
    chw = tw(fch, chip) + 8
    if tw(F(SANSB, 11), anchor) > wdt - chw - 24:
        raise SystemExit(f"anchor crowds chip: {anchor}")
    # the "6 Dec - source" line sharpened at Ardi's order: bold,
    # near-black, so the small dating line reads clearly
    cv.text((x + 8, cy), anchor, F(SANSB, 11), "#26282c", what="anchor")
    cx_ = x + wdt - 8 - chw
    d.rectangle([cx_, cy - 1, cx_ + chw, cy + 13], fill=CHIP_COLORS[chip])
    cv.text((cx_ + 4, cy + 1), chip, fch, "#ffffff", what="chip " + chip)
    cy += 14 + 4
    return cy - y

# filled landmass outlines (lon, lat), simplified coastlines
# drawn as solid shapes in the manner of the leader's map
# (Ardi's order: no dot grid, no boxy cells, realistic land)
LAND_POLYS = [
    # North and Central America
    [(-168, 66), (-162, 60), (-156, 58), (-150, 59), (-143, 65),
     (-140, 70), (-130, 70), (-120, 69), (-110, 68), (-100, 69),
     (-95, 69), (-90, 68), (-85, 66), (-82, 65), (-85, 62),
     (-90, 60), (-92, 58), (-94, 56), (-90, 53), (-86, 51),
     (-82, 49), (-79, 47), (-76, 44), (-71, 44), (-66, 44),
     (-61, 45), (-56, 47), (-53, 48), (-56, 50), (-61, 50),
     (-65, 47), (-67, 45), (-69, 43), (-70, 41), (-72, 40),
     (-74, 39), (-75, 37), (-76, 35), (-75, 32), (-79, 33),
     (-80, 31), (-81, 28), (-80, 25), (-82, 27), (-84, 29),
     (-87, 30), (-89, 29), (-92, 29), (-95, 29), (-97, 27),
     (-97, 24), (-94, 19), (-91, 19), (-87, 15), (-84, 12),
     (-80, 9), (-78, 8), (-82, 10), (-86, 13), (-90, 14),
     (-94, 16), (-98, 17), (-102, 19), (-105, 22), (-108, 25),
     (-111, 28), (-113, 31), (-116, 33), (-119, 34), (-121, 36),
     (-123, 39), (-124, 43), (-124, 47), (-126, 49), (-130, 53),
     (-134, 56), (-139, 59), (-146, 60), (-152, 58), (-157, 56),
     (-161, 58), (-164, 60)],
    # Greenland
    [(-45, 60), (-40, 62), (-32, 68), (-22, 70), (-20, 73),
     (-26, 76), (-38, 77), (-50, 76), (-57, 72), (-54, 67),
     (-52, 63)],
    # South America
    [(-77, 7), (-75, 10), (-72, 12), (-68, 11), (-64, 10),
     (-60, 8), (-55, 6), (-51, 4), (-50, 1), (-44, -2),
     (-38, -5), (-35, -8), (-37, -11), (-39, -13), (-40, -20),
     (-42, -23), (-48, -26), (-52, -32), (-56, -35), (-58, -38),
     (-62, -39), (-65, -41), (-65, -44), (-67, -47), (-67, -50),
     (-68, -52), (-68, -55), (-70, -54), (-72, -50), (-73, -45),
     (-73, -40), (-72, -35), (-71, -30), (-70, -25), (-70, -20),
     (-72, -18), (-75, -15), (-77, -12), (-79, -8), (-80, -5),
     (-80, -1), (-79, 2), (-77, 4)],
    # Africa
    [(-6, 35), (3, 37), (10, 37), (11, 34), (19, 32), (25, 32),
     (30, 31), (32, 31), (34, 28), (36, 24), (38, 21), (39, 18),
     (40, 15), (43, 12), (44, 11), (48, 11), (51, 12), (51, 10),
     (46, 5), (42, -2), (40, -8), (40, -15), (38, -20), (36, -25),
     (33, -29), (30, -31), (27, -33), (20, -35), (17, -33),
     (15, -28), (13, -20), (12, -15), (13, -10), (10, -5),
     (9, 0), (9, 4), (4, 6), (-2, 5), (-8, 5), (-13, 8),
     (-17, 12), (-17, 15), (-16, 19), (-16, 24), (-15, 28),
     (-13, 31), (-9, 33)],
    # Madagascar
    [(44, -16), (47, -14), (49, -16), (50, -19), (48, -23),
     (46, -25), (44, -24), (43, -20), (43, -17)],
    # Eurasia
    [(-9, 43), (-2, 44), (-1, 46), (-2, 48), (0, 49), (2, 51),
     (5, 53), (8, 55), (8, 57), (10, 58), (12, 56), (18, 56),
     (20, 55), (21, 58), (24, 59), (28, 60), (30, 60), (28, 65),
     (32, 67), (40, 68), (50, 69), (60, 70), (70, 71), (80, 72),
     (90, 73), (100, 74), (110, 74), (120, 73), (130, 72),
     (140, 72), (150, 71), (160, 70), (170, 67), (178, 66),
     (178, 64), (170, 62), (162, 60), (160, 55), (156, 52),
     (150, 50), (142, 48), (140, 44), (138, 40), (135, 35),
     (132, 33), (129, 32), (126, 34), (122, 31), (120, 28),
     (118, 25), (114, 22), (110, 20), (108, 16), (107, 12),
     (106, 9), (103, 7), (100, 6), (98, 9), (97, 14), (95, 16),
     (92, 16), (90, 21), (88, 22), (86, 20), (84, 18), (80, 15),
     (78, 8), (76, 10), (73, 16), (70, 20), (68, 23), (66, 25),
     (61, 25), (57, 26), (56, 27), (52, 28), (50, 29), (48, 30),
     (50, 27), (52, 25), (54, 24), (56, 24), (58, 23), (59, 22),
     (57, 19), (55, 17), (53, 16), (52, 15), (49, 14), (45, 12),
     (43, 12), (42, 15), (40, 18), (38, 21), (36, 24), (35, 28),
     (34, 29), (34, 31), (36, 34), (36, 36), (33, 36), (30, 36),
     (27, 37), (27, 40), (23, 40), (22, 38), (19, 40), (15, 38),
     (12, 38), (10, 37), (8, 38), (3, 39), (0, 39), (-1, 38),
     (-2, 37), (-2, 36), (-5, 36), (-9, 37), (-9, 39)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 55), (-3, 57), (-1, 58), (0, 54),
     (1, 52), (1, 51), (-2, 50)],
    # Japan
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 36),
     (140, 37), (141, 39), (141, 41), (140, 43), (142, 44),
     (143, 43), (141, 42), (140, 40), (139, 38), (137, 35),
     (135, 34), (133, 34), (131, 32)],
    # Sumatra, Borneo, Java, Sulawesi, New Guinea, Philippines
    [(95, 5), (98, 3), (100, 0), (102, -2), (104, -4), (106, -6),
     (104, -5), (101, -3), (99, 1), (96, 4)],
    [(109, 1), (111, 2), (114, 3), (117, 5), (119, 2), (117, -1),
     (115, -3), (112, -3), (110, -1)],
    [(106, -6), (110, -7), (114, -8), (114, -9), (108, -8),
     (106, -7)],
    [(119, 0), (120, 1), (121, 0), (120, -2), (119, -1)],
    [(131, -1), (136, -2), (141, -3), (146, -5), (150, -8),
     (147, -8), (142, -6), (137, -4), (132, -2)],
    [(120, 18), (121, 16), (122, 14), (121, 12), (120, 14),
     (120, 16)],
    # Australia
    [(114, -22), (113, -26), (115, -31), (118, -34), (122, -34),
     (126, -32), (129, -32), (132, -32), (135, -35), (137, -35),
     (139, -37), (141, -38), (144, -38), (147, -38), (150, -37),
     (153, -31), (153, -27), (151, -24), (149, -20), (146, -19),
     (143, -15), (142, -11), (142, -13), (141, -17), (140, -18),
     (136, -15), (135, -12), (132, -11), (130, -12), (126, -14),
     (122, -17), (118, -20)],
    # New Zealand
    [(173, -35), (175, -37), (177, -38), (176, -39), (174, -41),
     (173, -39), (172, -37)],
    [(167, -45), (169, -44), (171, -43), (173, -42), (172, -44),
     (170, -45), (168, -46)],
]
LAND_FILL = "#dbc69c"
LAND_EDGE = "#b89b62"

def draw_map(cv, x, y, wdt, hgt, dark=False):
    d = cv.d

    def proj(lon, lat):
        return (x + (lon + 180) / 360 * wdt,
                y + (78 - lat) / 132 * hgt)
    for poly in LAND_POLYS:
        d.polygon([proj(lon, lat) for lon, lat in poly],
                  fill=LAND_FILL, outline=LAND_EDGE, width=1)
    # all 33 stories: cards 1-13, then the index stories 14-33 in
    # their numbered order (Ardi: every index item joins the map)
    pts = {}
    for i, (lon, lat) in enumerate(PINS):
        pts[i + 1] = (lon, lat, DUMMY_CARDS[i][6])
    for i, (lon, lat) in enumerate(INDEX_COORDS):
        pts[i + 14] = (lon, lat, DUMMY_INDEX[i][3])
    merged = {1, 2, 3, 4, 9, 24, 28, 29, 30, 32}
    pol = "#ffffff" if dark else CREAM
    for num in sorted(pts):
        if num in merged:
            continue
        lon, lat, chip = pts[num]
        px, py = proj(lon, lat)
        dx, dy = PIN_NUDGE.get(num, (0, 0))
        px, py = px + dx, py + dy
        d.ellipse([px - 6, py - 6, px + 6, py + 6],
                  fill=CHIP_COLORS[chip], outline=pol, width=1)
        cv.text((px, py + 1), str(num), F(HEAVY, 8), "#ffffff",
                what="pin", anchor="mm")
    # pins that stack share one navy pill with the combined
    # numbers in brackets (Ardi): Gaza/Beirut (2,9,32), Rome
    # (4,30), and the Gulf cluster (1,3,24,28,29)
    pills = [((2, 9, 32), (34.7, 32.3), (0, 0)),
             ((4, 30), (12.5, 41.9), (-6, -5)),
             ((1, 3, 24, 28, 29), (55.0, 26.2), (3, 9))]
    for nums, (lon, lat), (dx, dy) in pills:
        px, py = proj(lon, lat)
        px, py = px + dx, py + dy
        label = "(" + ",".join(str(n) for n in nums) + ")"
        f = F(HEAVY, 8)
        pw_ = tw(f, label) + 10
        d.rounded_rectangle([px - pw_ / 2, py - 6.5, px + pw_ / 2,
                             py + 6.5], radius=6, fill=NAVY,
                            outline=pol, width=1)
        cv.text((px, py + 1), label, f, "#ffffff", what="pill",
                anchor="mm")

def draw_zoom_inset(cv, top):
    # MIDDLE EAST ZOOM inset (Ardi, modelled on the leader's
    # example): the Gulf-Levant cluster enlarged in a small box.
    # It sits at the map panel's bottom-left: the panel's right
    # side is where the Australia pins themselves live. Inside
    # the zoom the stack resolves: only the two Gaza stories,
    # the same point even zoomed, keep a combined (2,32) pill.
    d = cv.d
    x0, y0 = MARGIN + 4, top + 100
    x1, y1 = MARGIN + 118, top + 156
    # the zoomed land is rendered on its own layer (the same
    # filled outlines as the main map, clipped to the box), then
    # pasted in; the red MIDDLE EAST ZOOM tag sits in the box's
    # top-left corner, as in the leader's example
    ix, iy = x0 + 3, y0 + 13
    iw, ih = (x1 - x0 - 6), (y1 - y0 - 15)

    def zp(lon, lat):
        return (ix + (lon - 27) / 40 * iw, iy + (43 - lat) / 24 * ih)
    layer = Image.new("RGB", (x1 - x0, y1 - y0), "#ffffff")
    ld = ImageDraw.Draw(layer)
    for poly in LAND_POLYS:
        ld.polygon([(px - x0, py - y0) for px, py in
                    (zp(lon, lat) for lon, lat in poly)],
                   fill=LAND_FILL, outline=LAND_EDGE, width=1)
    cv.img.paste(layer, (x0, y0))
    d.rectangle([x0, y0, x1, y1], outline="#7a7263")
    tag_w = tw(F(HEAVY, 8), "MIDDLE EAST ZOOM") + 8
    d.rectangle([x0, y0, x0 + tag_w, y0 + 11], fill=ACCENT)
    cv.text((x0 + 4, y0 + 2), "MIDDLE EAST ZOOM", F(HEAVY, 8),
            "#ffffff", what="zoomlabel")
    # (num, lon, lat, status, nudge) - the eight Middle East
    # stories: cards 1, 2, 3, 9 and index 24, 28, 29, 32
    items = [(1, 62.0, 28.9, "CONFIRMED", (4, 3)),
             (3, 56.3, 26.5, "CLAIM", (9, -8)),
             (9, 35.5, 33.9, "CONFIRMED", (13, -8)),
             (24, 54.4, 24.5, "CONFIRMED", (5, -7)),
             (28, 50.8, 26.0, "REPORTED", (-7, -6)),
             (29, 51.5, 25.3, "REPORTED", (2, 4))]
    for num, lon, lat, chip, (dx, dy) in items:
        zx, zy = zp(lon, lat)
        zx, zy = zx + dx, zy + dy
        d.ellipse([zx - 4, zy - 4, zx + 4, zy + 4],
                  fill=CHIP_COLORS[chip], outline="#ffffff", width=1)
        cv.text((zx, zy + 1), str(num), F(HEAVY, 7), "#ffffff",
                what="zoopin", anchor="mm")
    gx, gy = zp(34.3, 31.5)
    gx, gy = gx - 3, gy - 1
    f = F(HEAVY, 7)
    label = "(2,32)"
    pw_ = tw(f, label) + 8
    d.rounded_rectangle([gx - pw_ / 2, gy - 6, gx + pw_ / 2, gy + 6],
                        radius=5, fill=NAVY, outline="#ffffff", width=1)
    cv.text((gx, gy + 1), label, f, "#ffffff", what="zoompill",
            anchor="mm")

def bottom_block(cv, y, box_h):
    d = cv.d
    # map panel: white box, navy title strip on top (Ardi's order)
    d.rectangle([MARGIN, y, 268, y + box_h], fill="#ffffff",
                outline="#7a7263")
    d.rectangle([MARGIN, y, 268, y + 24], fill=NAVY)
    cv.text((32, y + 6), "THE DAY ON THE MAP", F(SANSB, 12), CREAM,
            what="maptitle")
    draw_map(cv, 32, y + 30, 228, box_h - 52, dark=True)
    draw_zoom_inset(cv, y)
    cv.text((32, y + box_h - 18), "Pins match stories 1-33 - 9 regions",
            F(SANSB, 10), MUTED, what="mapcap")
    # index panel: white box, navy title strip on top
    d.rectangle([276, y, W - MARGIN, y + box_h], fill="#ffffff",
                outline="#7a7263")
    d.rectangle([276, y, W - MARGIN, y + 24], fill=NAVY)
    cv.text((288, y + 6), "ALSO ON SUNDAY 6 DECEMBER 2026", F(SANSB, 12),
            CREAM, what="brieftitle")
    note = "20 MORE STORIES - ALL SOURCED"
    cv.text((W - MARGIN - 12 - tw(F(SANSB, 12), note), y + 6), note,
            F(SANSB, 12), GOLD, what="briefnote")
    # divider line between the two index columns (Ardi's order),
    # centred in the gutter: 4px clear of text on both sides
    d.line([638, y + 28, 638, y + box_h - 2], fill=STATDIV, width=1)
    fp, fl, fs2 = F(SANSB, 11), F(SANS, 11), F(SANSB, 10)
    # aligned sub-columns (Ardi's order): places in their own
    # column, headlines all starting at one x, sources right-aligned
    # index sorted by status group (Ardi's order): OFFICIAL,
    # CONFIRMED, REPORTED, CLAIM - the legend order; stable, so
    # the editorial order inside each colour is preserved. The
    # items carry running numbers 14-33 (after the 13 cards), each
    # number in its item's status colour (Ardi's order)
    rank = {"OFFICIAL": 0, "CONFIRMED": 1, "REPORTED": 2, "CLAIM": 3}
    ordered = sorted(DUMMY_INDEX, key=lambda it: rank.get(it[3], 4))
    for col in range(2):
        half = (len(ordered) + 1) // 2
        items = ordered[col * half:(col + 1) * half] if col == 0 else ordered[half:]
        colx = 288 + col * 357
        colw = 343
        pw = max(tw(fp, p) for p, _l, _s, _c in items) + 6
        # index line spacing at the maximum the taller box allows
        # (Ardi): spread the items over the full panel height, but
        # keep a real clearance reserve so the first and last lines
        # never crowd the title strip or the bottom border
        pitch = (box_h - 24 - 11 - 12) // max(1, len(items) - 1)
        zone = box_h - 24 - (pitch * (len(items) - 1) + 11)
        for j, (place, label, srct, chip) in enumerate(items):
            yy = y + 24 + zone // 2 + j * pitch
            # place colour = the item's status colour (Ardi's audit
            # order): CONFIRMED green, OFFICIAL blue, REPORTED red,
            # CLAIM ochre - the CHIP_COLORS set
            pcol = CHIP_COLORS.get(chip, ACCENT)
            num = str(ordered.index((place, label, srct, chip)) + 14)
            cv.text((colx, yy), num, fp, pcol, what="bnum")
            cv.text((colx + 18, yy), place, fp, pcol, what="bplace")
            hx = colx + 18 + pw
            cv.text((hx, yy), label, fl, INK, what="blabel")
            sx = colx + colw - tw(fs2, srct)
            if hx + tw(fl, label) > sx - 8:
                raise SystemExit("brief item crowds source: " + label)
            cv.text((sx, yy + 1), srct, fs2, MUTED, what="bsrc")

def footer(cv):
    # PROVISIONAL compact footer (64px): the final simple footer design is
    # discussed later with Ardi; this version only holds the space.
    d = cv.d
    fy = H - FOOT_H
    d.rectangle([0, fy, W, H], fill=CREAM)
    # separator line between the DATE CHECK row and the legend row
    d.line([0, fy + 24, W, fy + 24], fill=RULE, width=1)
    # DATE CHECK line (Ardi's footer order, replacing the dateline):
    # the label in red, then the day's excluded date traps with
    # their real dates - filled with real traps in the content phase
    lab = "DATE CHECK - NOT 6 DECEMBER: "
    # two more verified Saturday traps added at Ardi's order
    # (Chelsea 3-0 and Inter 4-4, both played Sat 5 Dec and cut
    # from the index in the v2 audit for exactly that reason);
    # the older labels are compressed so the line still fits
    traps = ("Fort Hood (5 Dec) - Fujian fire (5 Dec) - "
             "German embassy, Kyiv (2 Dec) - Bolton sentenced (4 Dec) - "
             "Chelsea 3-0 (5 Dec) - Inter 4-4 (5 Dec)")
    if MARGIN + 8 + tw(F(SANSB, 11), lab) + tw(F(SANSB, 11), traps) > W - MARGIN - 8:
        raise SystemExit("date check line too wide")
    # the DATE CHECK line sits in its own red box (Ardi's order):
    # pale pink fill, near white (Ardi), and the box's left and
    # right edges aligned straight with the panels above it
    # (x = MARGIN .. W - MARGIN, Ardi)
    total_w = tw(F(SANSB, 11), lab) + tw(F(SANS, 11), traps)
    d.rectangle([MARGIN, fy + 2, W - MARGIN, fy + 21],
                fill="#fdeeee", outline=ACCENT, width=2)
    cv.text((MARGIN + 8, fy + 6), lab, F(SANSB, 11), ACCENT,
            what="datecheck", band=True)
    cv.text((MARGIN + 8 + tw(F(SANSB, 11), lab), fy + 6), traps,
            F(SANSB, 11), NAVY, what="datecheck list", band=True)
    defs = [("OFFICIAL", "official act"), ("CONFIRMED", "2+ outlets"),
            ("REPORTED", "one outlet"), ("CLAIM", "one side's claim")]
    x = MARGIN
    ly = fy + 27
    for word, dfn in defs:
        x += chip_tag(cv, x, ly, word, size=9) + 6
        cv.text((x, ly + 1), "= " + dfn, F(SANSB, 11), NAVY,
                what="legend", band=True)
        x += tw(F(SANSB, 11), "= " + dfn) + 22

def build(plan, out):
    cv = Canvas()
    y = masthead(cv)
    y = stats(cv, y)
    y += 4
    y = timeline(cv, y)
    fy = H - FOOT_H
    box_h = 170
    box_top = fy - 8 - box_h
    y += 4  # the space sits OUTSIDE the card boxes, tightened (Ardi)
    cards_top = y
    if plan == "A":
        rows = [(DUMMY_CARDS[0:3], 92, True), (DUMMY_CARDS[3:8], 64, False),
                (DUMMY_CARDS[8:13], 64, False)]
        num = 1
        for items, ph, big in rows:
            n = len(items)
            gap = 8
            # per-column widths: spread the division remainder over
            # the first columns so EVERY row's right edge lands
            # exactly on x=1000 (Ardi caught rows 2-3 ending 4px
            # short: cards 8 and 13 misaligned with card 3)
            total = CW - gap * (n - 1)
            base = total // n
            rem = total - base * n
            widths = [base + 1] * rem + [base] * (n - rem)
            # measure row height with a dry pass on a scratch canvas
            scratch = Canvas()
            heights = [card(scratch, 0, 0, widths[i], st, num + i,
                            77 if big else ph, big)
                       for i, st in enumerate(items)]
            row_h = max(heights)
            xx = MARGIN
            for i, st in enumerate(items):
                wdt = widths[i]
                # white card box, no shadow (Ardi's order)
                cv.d.rectangle([xx, y, xx + wdt, y + row_h], fill="#ffffff")
                xx += wdt + gap
            xx = MARGIN
            for i, st in enumerate(items):
                wdt = widths[i]
                card(cv, xx, y, wdt, st, num, 77 if big else ph, big,
                     pin_h=row_h)
                # redraw the box border over the scene's top edges
                cv.d.rectangle([xx, y, xx + wdt, y + row_h],
                               outline="#7a7263", width=1)
                xx += wdt + gap
                num += 1
            y += row_h + 4  # inter-row gap widened (Ardi: rows too tight)
        y -= 3
    else:  # plan B: hero card 1 full width, then 2, then 5 + 5
        num = 1
        st = DUMMY_CARDS[0]
        scratch = Canvas()
        hh = card(scratch, 0, 0, CW, st, 1, 118, True)
        card(cv, MARGIN, y, CW, st, 1, 118, True)
        cv.d.rectangle([MARGIN, y, MARGIN + CW, y + hh], outline=CARDLINE)
        y += hh + 5
        num = 2
        for items, ph, big in [(DUMMY_CARDS[1:3], 56, False),
                               (DUMMY_CARDS[3:8], 68, False),
                               (DUMMY_CARDS[8:13], 68, False)]:
            n = len(items)
            gap = 8
            wdt = (CW - gap * (n - 1)) // n
            scratch = Canvas()
            heights = [card(scratch, 0, 0, wdt, s2, num + i, ph, big)
                       for i, s2 in enumerate(items)]
            row_h = max(heights)
            xx = MARGIN
            for i, s2 in enumerate(items):
                card(cv, xx, y, wdt, s2, num + i, ph, big)
                cv.d.rectangle([xx, y, xx + wdt, y + row_h],
                               outline=CARDLINE, width=1)
                xx += wdt + gap
            num += n
            y += row_h + 2
        y -= 3
    limit = H - FOOT_H - 3  # 3px clear of the footer: block at max height
    if y > limit:
        raise SystemExit(f"cards overflow: end {y} > limit {limit}")
    block_top = y + 4  # bottom block maximised (Ardi): 4px clear of the cards, never touching
    bottom_block(cv, block_top, limit - block_top)
    footer(cv)
    cv.check()
    cv.img.save(out)
    print("built", out, "cards end at", y, "block top", block_top)

if __name__ == "__main__":
    build("A", "entry.png")
    import os, shutil
    if os.path.isdir("/output"):
        shutil.copyfile("entry.png", "/output/entry.png")
