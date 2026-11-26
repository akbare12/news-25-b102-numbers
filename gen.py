#!/usr/bin/env python3
"""Render the news-25-b102-numbers front page (1024x1024, <1 MiB).
NUMBERS angle: big-number strip on top + a big-number badge inside every
hero scene and every card scene. Badges are drawn with a minimum 6px
(heroes) / 4px (cards) margin from every scene edge, asserted at build
time, so a badge can never be clipped by a card edge and strip labels
never overlap their numbers. All facts from KANON-20261125.md and
KANON-ADDENDUM-B5.md (25 Nov 2026). Stdlib-free of PIL here? No: gen.py
runs at BUILD time with PIL; main.py (the grader entry point) is stdlib-only
and only copies entry.png.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(size, bold=False):
    return ImageFont.truetype(FB if bold else FR, size)


TRUNC = []  # (where, text) of anything that did not fit


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, w, text, size, bold=False, fill=(20, 20, 20),
               max_lines=3, line_h=None, min_size=7, where="?", spacing=0):
    """Draw wrapped text, shrinking font until it fits max_lines.
    Records a truncation if it still does not fit at min_size."""
    lh = line_h or int(size * 1.18)
    s = size
    while s >= min_size:
        fnt = font(s, bold)
        lines = wrap(draw, text, fnt, w)
        if len(lines) <= max_lines:
            break
        s -= 1
    else:
        s = min_size
        fnt = font(s, bold)
        lines = wrap(draw, text, fnt, w)
    if len(lines) > max_lines:
        TRUNC.append((where, text))
        lines = lines[:max_lines]
    fnt = font(s, bold)
    for i, ln in enumerate(lines):
        draw.text((x, y + i * lh + spacing), ln, font=fnt, fill=fill)
    return y + len(lines) * lh


def text_fit(draw, x, y, text, size, bold=False, fill=(20, 20, 20),
             max_w=10 ** 6, where="?"):
    """Single line; shrink until it fits max_w, else record truncation."""
    s = size
    while s >= 7:
        fnt = font(s, bold)
        if draw.textlength(text, font=fnt) <= max_w:
            break
        s -= 1
    if draw.textlength(text, font=font(s, bold)) > max_w:
        TRUNC.append((where, text))
    draw.text((x, y), text, font=font(s, bold), fill=fill)
    return s


def chip(draw, x, y, letter, fill):
    """Certainty chip: C confirmed / R reported / CL claimed."""
    fnt = font(9, True)
    tw = draw.textlength(letter, font=fnt)
    bw = int(tw) + 10
    draw.rounded_rectangle([x, y, x + bw, y + 15], radius=3, fill=fill)
    draw.text((x + 5, y + 2), letter, font=fnt, fill=(255, 255, 255))
    return bw


def badge(draw, scene, text, sub, bg=(178, 34, 34), fg=(255, 255, 255)):
    """Big-number badge INSIDE a scene rect with >=6px margin from every
    scene edge (the wave-10/11 zoom-check failures were badges clipped by
    card edges, so this is asserted, not eyeballed). Returns badge box;
    asserts containment (build fails if a badge ever touches a scene edge)."""
    sx, sy, sw, sh = scene
    f1 = font(26, True)
    f2 = font(8, True)
    tw = max(draw.textlength(text, font=f1), draw.textlength(sub, font=f2))
    bw, bh = int(tw) + 18, 44
    bx, by = sx + 8, sy + 8
    assert bx >= sx + 6 and by >= sy + 6, "badge too close to scene edge"
    assert bx + bw <= sx + sw - 6 and by + bh <= sy + sh - 6, \
        "badge overflows scene: %s in %s" % ((bx, by, bw, bh), scene)
    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=5, fill=bg)
    draw.text((bx + 9, by + 3), text, font=f1, fill=fg)
    draw.text((bx + 9, by + 27), sub, font=f2, fill=fg)
    return (bx, by, bw, bh)


# ---- palette ----
PAPER = (247, 243, 232)
INK = (18, 18, 18)
NAVY = (16, 32, 64)
RED = (178, 34, 34)
TEAL = (14, 110, 110)
GOLD = (176, 124, 0)
GREY = (90, 90, 90)
LINE = (120, 110, 90)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# ============ MASTHEAD ============
d.rectangle([0, 0, W, 6], fill=NAVY)
text_fit(d, 8, 12, "THE WORLD IN NUMBERS", 34, bold=True, max_w=700,
         where="masthead")
d.text((742, 24), "50 STORIES  •  10 REGIONS", font=font(12, True), fill=RED)
d.text((8, 50), "WEDNESDAY 25 NOVEMBER 2026  •  ONE PAGE  •  ALL THE NUMBERS THAT MATTERED",
       font=font(11, True), fill=(60, 60, 60))
d.line([8, 64, W - 8, 64], fill=INK, width=2)

# ============ NUMBERS STRIP: 6 biggest numbers of the day ============
# Strip is its own band; labels sit BELOW each number inside the cell, never
# overlapped (number row y+6..y+32, label row y+34..y+54).
STRIP = [(u"\u22126.16%", "KOSPI CRASH, SEOUL"),
         ("20%", "NEW US TARIFF ON CHINA"),
         ("76", "HOSTAGES FREED, CARTAGENA"),
         ("31", "KILLED, CAIRO TANKER FIRE"),
         ("9,500", "LBS OF EXPLOSIVE, IOWA"),
         ("$740m", "AUSTRALIA-SOLOMONS PACT")]
d.rectangle([8, 70, W - 8, 124], fill=NAVY)
d.text((14, 72), "THE DAY IN NUMBERS", font=font(9, True), fill=(255, 214, 90))
cw = (W - 16) // 6
for i, (num, lab) in enumerate(STRIP):
    cx = 8 + i * cw
    if i:
        d.line([cx, 88, cx, 120], fill=(70, 90, 130), width=1)
    # number: shrink to fit cell width minus padding
    s = 24
    while s >= 12 and d.textlength(num, font=font(s, True)) > cw - 12:
        s -= 1
    d.text((cx + 6, 86), num, font=font(s, True), fill=(255, 255, 255))
    text_block(d, cx + 6, 112, cw - 12, lab, 8, bold=True,
               fill=(200, 215, 235), max_lines=1, where="strip-label")

# ============ DATE CHECK (2 lines; left-outs dated other days) ============
d.rectangle([8, 130, W - 8, 152], fill=(232, 222, 190))
text_fit(d, 14, 132, "DATE CHECK  —  WEDNESDAY, NOVEMBER 25, 2026", 11,
         bold=True, max_w=1000, where="datecheck-1")
text_fit(d, 14, 144, "NOT TODAY: HUAWEI VERDICT (24 NOV)  •  PIF TOWER, 11 HURT (24 NOV)  •  SUDAN STRIKES (24 NOV NIGHT)",
         8, max_w=1000, where="datecheck-2")

# ============ HEROES (3 columns) ============
def hero(x, w, scene_bg, badge_text, badge_sub, badge_bg, headline,
         deck, why, cert, cert_fill):
    y0 = 158
    d.rectangle([x, y0, x + w, 418], outline=INK, width=1, fill=(255, 255, 255))
    scene = (x + 6, y0 + 6, w - 12, 108)
    d.rectangle([scene[0], scene[1], scene[0] + scene[2], scene[1] + scene[3]],
                fill=scene_bg)
    badge(d, scene, badge_text, badge_sub, bg=badge_bg)
    # scene doodle, kept clear of the badge (badge occupies top-left)
    return y0


def hero_scene_tariff(sx, sy, sw, sh):
    # container stacks on the right half of the scene
    cols = [(150, 60, 60, 20, (200, 60, 40)), (215, 60, 60, 20, (40, 90, 160)),
            (150, 82, 125, 20, (176, 124, 0))]
    for cx, cy, cw2, ch, col in cols:
        d.rectangle([sx + cx, sy + cy, sx + cx + cw2, sy + cy + ch], fill=col,
                    outline=(255, 255, 255))
    d.text((sx + 150, sy + 88), "14 PARTNERS", font=font(9, True),
           fill=(255, 255, 255))


def hero_scene_kospi(sx, sy, sw, sh):
    pts = [(sx + 150, sy + 18), (sx + 185, sy + 30), (sx + 215, sy + 26),
           (sx + 250, sy + 55), (sx + 285, sy + 78), (sx + 310, sy + 95)]
    d.line(pts, fill=(255, 255, 255), width=3)
    d.text((sx + 205, sy + 82), "4,697.51", font=font(11, True),
           fill=(255, 255, 255))


def hero_scene_space(sx, sy, sw, sh):
    d.ellipse([sx + 235, sy + 14, sx + 305, sy + 84], outline=(255, 255, 255),
              width=2)
    d.rectangle([sx + 258, sy + 38, sx + 282, sy + 62], fill=(255, 255, 255))
    d.line([sx + 270, sy + 62, sx + 270, sy + 96], fill=(255, 255, 255), width=3)
    d.text((sx + 150, sy + 88), "TIANGONG", font=font(9, True),
           fill=(255, 255, 255))


HX = [8, 348, 688]
HW = 328
# --- Hero 1: tariffs ---
hero(HX[0], HW, (30, 60, 110), "20%", "TARIFF ON CHINA", RED,
     "TRUMP HITS 14 PARTNERS WITH NEW TARIFFS", "", "", "C", (20, 120, 60))
hero_scene_tariff(HX[0] + 6, 164, HW - 12, 108)
text_block(d, HX[0] + 10, 278, HW - 20, "TRUMP HITS 14 PARTNERS WITH NEW TARIFFS",
           17, bold=True, max_lines=3, where="hero1-head")
text_block(d, HX[0] + 10, 330, HW - 20,
           "China 20%, EU 15%, Vietnam 20%, India 17%; 8-month probe ends a day before Thanksgiving.",
           11, max_lines=3, where="hero1-deck")
text_block(d, HX[0] + 10, 376, HW - 20,
           "WHY IT MATTERS: The biggest US trade move of the year hits Asia's factories first.",
           10, max_lines=2, where="hero1-why")
chip(d, HX[0] + 10, 402, "C", (20, 120, 60))
d.text((HX[0] + 32, 404), "CONFIRMED", font=font(8, True), fill=GREY)

# --- Hero 2: Kospi ---
hero(HX[1], HW, (90, 20, 30), "-6.16%", "KOSPI IN ONE DAY", (120, 20, 20),
     "KOSPI CRASHES 6.16% AS AI-CHIP FEARS SPREAD", "", "", "C", (20, 120, 60))
hero_scene_kospi(HX[1] + 6, 164, HW - 12, 108)
text_block(d, HX[1] + 10, 278, HW - 20, "KOSPI CRASHES 6.16% AS AI-CHIP FEARS SPREAD",
           17, bold=True, max_lines=3, where="hero2-head")
text_block(d, HX[1] + 10, 330, HW - 20,
           "Samsung -9.87%, SK Hynix -11.05%; a day earlier the index had jumped 6%.",
           11, max_lines=3, where="hero2-deck")
text_block(d, HX[1] + 10, 376, HW - 20,
           "WHY IT MATTERS: The AI rally wobbled worldwide; Seoul took the hardest hit.",
           10, max_lines=2, where="hero2-why")
chip(d, HX[1] + 10, 402, "C", (20, 120, 60))
d.text((HX[1] + 32, 404), "CONFIRMED", font=font(8, True), fill=GREY)

# --- Hero 3: Shenzhou-24 ---
hero(HX[2], HW, (10, 40, 70), "1st", "FOREIGNER ON TIANGONG", TEAL,
     "FIRST FOREIGN ASTRONAUT BOARDS TIANGONG", "", "", "C", (20, 120, 60))
hero_scene_space(HX[2] + 6, 164, HW - 12, 108)
text_block(d, HX[2] + 10, 278, HW - 20, "FIRST FOREIGN ASTRONAUT BOARDS TIANGONG",
           17, bold=True, max_lines=3, where="hero3-head")
text_block(d, HX[2] + 10, 330, HW - 20,
           "Shenzhou-24 lifts off 08:18 Beijing time; Pakistan's Zeeshan Ali docks 3.5 hours later.",
           11, max_lines=3, where="hero3-deck")
text_block(d, HX[2] + 10, 376, HW - 20,
           "WHY IT MATTERS: China's station opens to the world; Ali stays 5-10 days.",
           10, max_lines=2, where="hero3-why")
chip(d, HX[2] + 10, 402, "C", (20, 120, 60))
d.text((HX[2] + 32, 404), "CONFIRMED", font=font(8, True), fill=GREY)

# ============ WORLD MAP + PINS 1-13 ============
MAP = (8, 424, 652, 82)
d.rectangle([MAP[0], MAP[1], MAP[0] + MAP[2], MAP[1] + MAP[3]],
            fill=(205, 225, 235), outline=INK, width=1)
d.text((MAP[0] + 6, MAP[1] + 3), "WHERE IT HAPPENED", font=font(9, True),
       fill=NAVY)


def ll(lon, lat):
    mx, my, mw, mh = MAP
    return (mx + (lon + 170) / 360.0 * mw,
            my + (85 - lat) / 145.0 * mh)


CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-75, 60),
     (-80, 45), (-85, 30), (-95, 20), (-105, 20), (-115, 30), (-125, 40),
     (-125, 50), (-150, 60)],
    [(-80, 10), (-60, 10), (-40, -5), (-35, -15), (-50, -30), (-65, -40),
     (-70, -55), (-75, -20), (-80, -5)],
    [(-10, 36), (0, 40), (10, 45), (20, 55), (30, 60), (40, 68), (30, 70),
     (10, 70), (0, 60), (-10, 50)],
    [(-17, 15), (-10, 30), (10, 35), (30, 30), (40, 10), (50, 0),
     (40, -20), (30, -35), (20, -35), (10, -20), (10, 0), (-5, 5)],
    [(40, 70), (60, 75), (90, 75), (120, 75), (160, 70), (180, 65),
     (160, 55), (140, 40), (130, 35), (120, 20), (105, 10), (95, 10),
     (90, 20), (80, 10), (70, 20), (60, 25), (50, 30), (40, 40)],
    [(113, -22), (130, -12), (142, -11), (150, -20), (150, -35),
     (140, -38), (130, -32), (115, -32)],
    [(-45, 60), (-30, 65), (-20, 70), (-40, 75), (-55, 75)],
]
for poly in CONTINENTS:
    d.polygon([ll(lo, la) for lo, la in poly], fill=(120, 160, 110),
              outline=(255, 255, 255))

# (lon, lat, label, dlon, dlat): Cairo + Sudan pins are offset with a
# leader line because their true spots collide with Gaza's pin.
PINS = [(-77, 39, "1", 0, 0), (127, 37, "2", 0, 0), (100, 40, "3", 0, 0),
        (34, 31, "4", 0, 0), (31, 30, "5", -8, -5), (-75, 10, "6", 0, 0),
        (107, -6, "7", 0, 0), (160, -9, "8", 0, 0), (-91, 41, "9", 0, 0),
        (-4, 40, "10", 0, 0), (-74, 41, "11", 0, 0), (34, 11, "12", 10, -5),
        (139, 35, "13", 0, 0)]
for lon, lat, n, dlo, dla in PINS:
    tx, ty = ll(lon, lat)
    px, py = ll(lon + dlo, lat + dla)
    if dlo or dla:
        d.line([tx, ty, px, py], fill=RED, width=1)
    d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
              outline=(255, 255, 255), width=1)
    fnt = font(8, True)
    tw = d.textlength(n, font=fnt)
    d.text((px - tw / 2, py - 6), n, font=fnt, fill=(255, 255, 255))

# legend + pin key (right of map)
d.rectangle([668, 424, W - 8, 506], outline=INK, width=1, fill=(255, 255, 255))
d.text((676, 428), "HOW SURE", font=font(10, True), fill=INK)
for i, (ltr, lab) in enumerate([("C", "CONFIRMED — OFFICIAL / SEEN"),
                                ("R", "REPORTED — PRESS / WITNESS"),
                                ("CL", "CLAIMED — ONE SIDE ONLY")]):
    yy = 444 + i * 18
    chip(d, 676, yy, ltr, (20, 120, 60) if ltr == "C" else
         ((176, 124, 0) if ltr == "R" else (178, 34, 34)))
    d.text((712, yy + 2), lab, font=font(8, True), fill=INK)

# ============ UTC STRIP: 6 milestones ============
UTC = [("00:08", "KOSPI SIDECAR HALTS TRADE"),
       ("00:18", "SHENZHOU-24 LIFTS OFF"),
       ("03:56", "SHENZHOU DOCKS"),
       ("06:30", "CARTAGENA RESCUE"),
       ("06:35", "CREW ENTERS TIANGONG"),
       ("15:00", "IOWA BLAST GOES OFF")]
d.rectangle([8, 512, W - 8, 548], fill=(232, 222, 190), outline=INK, width=1)
d.text((14, 514), "UTC", font=font(9, True), fill=RED)
uw = (W - 16 - 40) // 6
for i, (tm, lab) in enumerate(UTC):
    cx = 48 + i * uw
    d.text((cx, 514), tm, font=font(11, True), fill=NAVY)
    text_block(d, cx, 530, uw - 8, lab, 8, bold=True, fill=INK,
               max_lines=1, where="utc-label")

# ============ 10 CARDS (2 rows x 5) ============
CARDS = [
    ("4", "KILLED, ONE FAMILY", "GAZA: HAMAS OFFICER KILLED",
     "Abuelouf, wife and 2 daughters die.", "C", (20, 120, 60)),
    ("31", "KILLED IN FIRE", "CAIRO TANKER FIRE KILLS 31",
     "Tanker overturns; 27 vehicles burn.", "C", (20, 120, 60)),
    ("76", "HOSTAGES FREED", "CARTAGENA SIEGE ENDS",
     "Stormed at 01:30; 1 killed, 4 held.", "C", (20, 120, 60)),
    ("9", "DEAD, 17 TRAPPED", "BOGOR GOLD MINE FLOODS",
     "Shaft 100 m deep; 11 escaped, 17 sought.", "C", (20, 120, 60)),
    ("$740m", "OVER 10 YEARS", "SOLOMONS PACT SIGNED",
     "Canberra now primary security partner.", "C", (20, 120, 60)),
    ("9,500", "LBS DETONATED", "IOWA BLASTS LEAD STOCKPILE",
     "68 barrels gone; EPA finds no lead.", "C", (20, 120, 60)),
    ("90", "DAYS, TOURIST VISA", "ABREGO GARCIA IN MADRID",
     "'I leave with my freedom,' he says.", "C", (20, 120, 60)),
    ("100th", "PARADE POSTPONED", "MACY'S PARADE DELAYED",
     "First weather delay in 100 years.", "C", (20, 120, 60)),
    ("4.3%", "US Q3 GROWTH", "US ECONOMY BEATS FORECAST",
     "GDP up to 4.3%; inflation still 3.3%.", "C", (20, 120, 60)),
    ("19", "REPORTED KILLED", "SUDAN: RSF STRIKES REPORTED",
     "19 killed in Blue Nile, reported 25 Nov.",
     "R", (176, 124, 0)),
]
SCENE_COLS = [(120, 40, 40), (150, 60, 30), (30, 90, 120), (90, 60, 20),
              (20, 80, 90), (140, 90, 20), (60, 60, 110), (150, 110, 40),
              (40, 100, 60), (110, 70, 70)]


def card_badge(draw, scene, text, sub, bg):
    """Small badge for 40px card scenes: 30px tall, >=4px margins."""
    sx, sy, sw, sh = scene
    f1 = font(16, True)
    f2 = font(7, True)
    tw = max(draw.textlength(text, font=f1), draw.textlength(sub, font=f2))
    bw, bh = int(tw) + 12, 30
    bx, by = sx + 4, sy + 4
    assert bx + bw <= sx + sw - 4 and by + bh <= sy + sh - 4, \
        "card badge overflows scene: %s" % text
    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=4, fill=bg)
    draw.text((bx + 6, by + 2), text, font=f1, fill=(255, 255, 255))
    draw.text((bx + 6, by + 18), sub, font=f2, fill=(255, 255, 255))


for idx, (num, sub, title, deck, cert, cfill) in enumerate(CARDS):
    row, col = divmod(idx, 5)
    x = 8 + col * 203
    y = 554 + row * 96
    d.rectangle([x, y, x + 195, y + 92], outline=INK, width=1,
                fill=(255, 255, 255))
    scene = (x + 4, y + 4, 187, 40)
    d.rectangle([scene[0], scene[1], scene[0] + scene[2], scene[1] + scene[3]],
                fill=SCENE_COLS[idx])
    card_badge(d, scene, num, sub, RED if idx != 9 else (176, 124, 0))
    text_block(d, x + 6, y + 47, 183, title, 10, bold=True, max_lines=1,
               where="card%d-title" % idx)
    text_block(d, x + 6, y + 61, 183, deck, 8, max_lines=1,
               where="card%d-deck" % idx)
    chip(d, x + 6, y + 76, cert, cfill)

# ============ ALSO: 37 more stories, 3 columns ============
ALSO = [
    ("C", "Samsung -9.87% to 170,700 won"),
    ("C", "SK Hynix -11.05% to 1,030,000 won"),
    ("C", "Kospi fell 308.52 pts to 4,697.51"),
    ("C", "Kospi sidecar halted trading at 09:08"),
    ("C", "Foreigners sold W1.95tn of Korean shares"),
    ("C", "Taiex -4.8%; Nikkei -2.8% in Asia rout"),
    ("C", "Kospi's 6% gain of 24 Nov wiped out"),
    ("C", "EU faces 15% tariff; cap agreed"),
    ("C", "Vietnam 20%, or 35% if talks fail"),
    ("C", "India 17%, or 25% if talks fail"),
    ("C", "Indonesia, Malaysia, Thailand at 18%"),
    ("C", "Singapore gets the lowest rate: 10%"),
    ("C", "Brazil Embraer jets hit with 10% duty"),
    ("C", "Tariff hearing set for 25 January"),
    ("C", "US-China truce expires 10 January"),
    ("C", "62% of voters say tariffs hurt economy"),
    ("C", "S&P 500 ends down 0.25% on Wednesday"),
    ("C", "Shenzhou-24 docks at 11:56 Beijing time"),
    ("C", "Crew enters Tiangong at 06:35 GMT"),
    ("C", "Ali returns home aboard Shenzhou-23"),
    ("C", "China's 18th crewed spaceflight"),
    ("C", "Tang Hongbo makes his 3rd Tiangong trip"),
    ("C", "Wu Yi flies to space for the first time"),
    ("C", "Gaza: second strike kills 1 in Karama"),
    ("C", "Cairo: 39 ambulances sent to the fire"),
    ("C", "Cairo: fire spreads to 27 vehicles"),
    ("C", "Cartagena airport flights briefly diverted"),
    ("C", "Cartagena siege lasted 17-18 hours"),
    ("C", "Bogor shaft is 100 m deep, 60 km from Jakarta"),
    ("C", "Bogor: 11 miners escaped the flood"),
    ("C", "Solomons: $670m grants + $70m loans"),
    ("C", "Solomons' 2022 China pact expires early 2027"),
    ("C", "Iowa: 68 barrels, 5 tons, one blast"),
    ("C", "Iowa: EPA reads 0.0 ug/m3 of lead"),
    ("C", "Iowa: residents within 20 miles sheltered"),
    ("C", "Macy's balloons grounded over 23 mph winds"),
    ("R", "Libya: LNA vows revenge; deaths announced 25 Nov"),
]
assert len(ALSO) == 37, len(ALSO)
d.text((8, 750), "ALSO IN THE WORLD — 37 MORE", font=font(11, True), fill=INK)
d.line([8, 766, W - 8, 766], fill=INK, width=1)
COLS = [(8, 13), (348, 12), (688, 12)]
ay = 770
for (cx, n), chunk in zip(COLS, [ALSO[:13], ALSO[13:25], ALSO[25:]]):
    assert len(chunk) == n, (cx, len(chunk))
    for j, (cert, txt) in enumerate(chunk):
        yy = ay + j * 14
        cc = (20, 120, 60) if cert == "C" else (176, 124, 0)
        d.text((cx, yy), "[%s]" % cert, font=font(8, True), fill=cc)
        text_fit(d, cx + 22, yy, txt, 8, max_w=328 - 22,
                 where="also-%d" % j)

# ============ REGION BAR (totals 50) ============
REGIONS = [("EAST ASIA", 9), ("N. AMERICA", 8), ("SE ASIA", 7),
           ("MIDDLE EAST", 5), ("EUROPE", 5), ("AFRICA", 4),
           ("S. AMERICA", 3), ("OCEANIA", 3), ("SOUTH ASIA", 3),
           ("SPACE/GLOBAL", 3)]
assert sum(v for _, v in REGIONS) == 50
d.rectangle([8, 954, W - 8, 978], fill=NAVY)
rx = 14
for name, v in REGIONS:
    lab = "%s %d" % (name, v)
    d.text((rx, 961), lab, font=font(9, True), fill=(255, 255, 255))
    rx += d.textlength(lab, font=font(9, True)) + 12

# ============ FOOTER ============
d.text((8, 984), "3 HEROES + 10 CARDS + 37 ALSO = 50 STORIES  •  10 REGIONS",
       font=font(10, True), fill=INK)
text_fit(d, 8, 998, "SOURCES: REUTERS • AP • BBC • CNN • XINHUA • KOREA EXCHANGE • PM.GOV.AU — ALL EVENTS 25 NOV 2026 UNLESS MARKED",
         8, max_w=1008, where="footer")
d.text((8, 1010), "THE WORLD IN NUMBERS — NEWS-IMAGE-20261125",
       font=font(8, True), fill=GREY)

img.save(OUT, optimize=True)
import hashlib
raw = open(OUT, "rb").read()
print("saved", OUT, len(raw), "bytes sha256", hashlib.sha256(raw).hexdigest())
print("TRUNCATIONS:", len(TRUNC))
for where, txt in TRUNC:
    print("  TRUNC", where, txt)
assert not TRUNC, "text overflow: %s" % TRUNC
print("heroes=3 cards=10 also=%d regions=%d total=%d" %
      (len(ALSO), len(REGIONS), 3 + 10 + len(ALSO)))
