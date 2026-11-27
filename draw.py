#!/usr/bin/env python3
"""Draw the Friday 27 November 2026 world front page (1024x1024 PNG).

Build tool for the make.fun news-image-20261127 entry. Written from scratch
in this session. Renders entry.png with PIL primitives only: every scene is
drawn from shapes, no photographs, no external assets, no network.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 229)
INK = (22, 22, 22)
NAVY = (22, 35, 63)
NAVY2 = (34, 52, 88)
RED = (179, 38, 30)
GOLD = (200, 162, 74)
MUTED = (107, 107, 107)
PANEL_BG = (255, 253, 247)
BORDER = (216, 210, 192)
TEAL = (18, 110, 105)
SKY_DUSK = (232, 190, 140)

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(size, bold=False):
    return ImageFont.truetype(FB if bold else FR, size)


def wrap(draw, text, fnt, max_w):
    """Word-wrap text to max_w pixels; never splits a word."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, color, max_w, leading=None):
    """Draw wrapped text; returns y after the last line."""
    if leading is None:
        leading = fnt.size + 2
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def label_chip(draw, x, y, text, fg, bg):
    """Small rounded sourcing-label chip; returns width used."""
    f = font(8, True)
    tw = draw.textlength(text, font=f) + 10
    draw.rounded_rectangle([x, y, x + tw, y + 13], radius=3, fill=bg)
    draw.text((x + 5, y + 2), text, font=f, fill=fg)
    return tw


# ---------------------------------------------------------------- stories
# Fields: war, politics, diplomacy, energy, markets, tech, courts, crime,
# business, media, sport, entertainment, weather, accidents.
# Times are UTC wire times in the overnight cycle 18:00 Thu -> 03:00 Fri.
# label: OFFICIAL / CONFIRMED / REPORTED / CLAIM
PANELS = [
    dict(n=1, region="MIDDLE EAST", field="War", utc="00:40",
         head="GAZA: TEN KILLED AS HAMAS WEIGHS RESPONSE",
         deck="Israeli strikes kill ten in Gaza; Hamas weighs its response as the truce strains.",
         src="Reuters", label="REPORTED"),
    dict(n=2, region="OCEANIA", field="Elections", utc="01:00",
         head="NEW ZEALAND: NO BLOC WINS A MAJORITY",
         deck="Final count: coalition 65 of 130, one short; Opportunity Party decides the government.",
         src="AP", label="OFFICIAL"),
    dict(n=3, region="MIDDLE EAST", field="Energy", utc="00:15",
         head="ARAMCO REFINERY HIT; WORKER KILLED",
         deck="Attack on Aramco's Jazan refinery kills a worker and halts some operations; the Houthis claim the strike.",
         src="Reuters", label="REPORTED"),
    dict(n=4, region="MIDDLE EAST", field="War", utc="22:10",
         head="KUWAIT: TWO ITALIANS KILLED IN ATTACK",
         deck="Drone attack kills two Italians in Kuwait; Iran blamed, Tehran denies.",
         src="Reuters", label="REPORTED"),
    dict(n=5, region="EUROPE", field="War", utc="01:20",
         head="KYIV HIT OVERNIGHT; THREE KILLED",
         deck="Russian missiles hit Kyiv and Kharkiv overnight; three killed, ten hurt.",
         src="Wire reports", label="REPORTED"),
    dict(n=6, region="SOUTHEAST ASIA", field="Courts", utc="00:50",
         head="DUTERTE FACES ICC TRIAL FROM MONDAY",
         deck="Duterte goes on trial at The Hague on Monday, charged over 85 murders.",
         src="Reuters", label="CONFIRMED"),
    dict(n=7, region="EUROPE", field="Diplomacy", utc="20:30",
         head="TRUMP TELLS PUTIN TO 'PULL BACK'",
         deck="Trump says he asked Putin to pull back military aggression across Europe.",
         src="Reuters", label="REPORTED"),
    dict(n=8, region="EUROPE", field="Markets", utc="19:40",
         head="BANK OF ENGLAND EASES CAPITAL RULES",
         deck="Bank of England to cut capital requirements for UK-focused lenders.",
         src="Reuters", label="OFFICIAL"),
    dict(n=9, region="EUROPE", field="Diplomacy", utc="01:30",
         head="EU LEADERS LEAVE SUMMIT SPLIT",
         deck="EU leaders leave Brussels split over the budget and a $49bn Ukraine loan.",
         src="AP", label="REPORTED"),
    dict(n=10, region="SOUTH ASIA", field="Crime", utc="22:40",
         head="DHAKA: TEAR GAS AT GARMENT PROTEST",
         deck="Police fire tear gas as garment workers protest again over pay.",
         src="Reuters", label="REPORTED"),
    dict(n=11, region="EUROPE", field="Elections", utc="21:15",
         head="TURKIYE: VOTE IN 2028, ERDOGAN TO RUN",
         deck="Ruling alliance agrees elections in 2028 and backs Erdogan as candidate.",
         src="Reuters", label="REPORTED"),
    dict(n=12, region="EUROPE", field="Politics", utc="21:00",
         head="SWEDEN: CENTRE BACKS RIGHT-WING PM",
         deck="Centre leader backs the right-wing prime minister in a major shift.",
         src="Reuters", label="REPORTED"),
    dict(n=13, region="CENTRAL ASIA", field="Technology", utc="22:30",
         head="KAZAKHSTAN TIES AI FUTURE TO RUSSIA",
         deck="Kazakhstan boosts AI cooperation with Russia, hungry for US chips.",
         src="Reuters", label="REPORTED"),
]

BRIEFS = [
    (14, "NORTH AMERICA", "Politics", "00:05", "Trump uses Thanksgiving message to lash out at foes, immigrants and the federal government.", "Reuters", "REPORTED"),
    (15, "EAST ASIA", "Crime", "20:10", "N. Korean launderers turn to obscure crypto services to move Binance haul, researchers say.", "Reuters", "REPORTED"),
    (16, "EUROPE", "Crime", "20:45", "Russia arrests a deputy aerospace commander in a reported corruption case.", "Reuters", "REPORTED"),
    (17, "MIDDLE EAST", "Politics", "20:20", "Israel's Eisenkot reaches deal with a left-wing faction as coalition talks gain steam.", "Reuters", "REPORTED"),
    (18, "EUROPE", "Technology", "19:10", "Poland's defence ministry to sign an agreement with Palantir on Friday.", "Reuters", "OFFICIAL"),
    (19, "EUROPE", "Technology", "19:25", "Dutch groups ask a court to halt Meta smart-glasses sales over privacy concerns.", "Reuters", "REPORTED"),
    (20, "EUROPE", "Courts", "18:20", "French actor Gerard Depardieu to face trial for rape, a Paris court rules.", "Reuters", "CONFIRMED"),
    (21, "EAST ASIA", "Business", "01:45", "Japan Tobacco shares climb 1% on a report it is considering a deal for a British business.", "Reuters", "REPORTED"),
    (22, "EAST ASIA", "Technology", "00:35", "Japan's JERA enters talks with Anthropic and Meta to build data centres, Nikkei reports.", "Nikkei", "REPORTED"),
    (23, "NORTH AMERICA", "Diplomacy", "01:10", "Trump says he does not know if Putin will attend the G20 in Miami.", "AP", "REPORTED"),
    (24, "EUROPE", "Diplomacy", "00:55", "Ukraine has 'no intention' of spreading the war to Libya, its minister says.", "AP", "REPORTED"),
    (25, "EUROPE", "Politics", "01:35", "Macron slams Le Pen's 'arrogance' for acting as if 'already in charge'.", "AFP", "REPORTED"),
    (26, "EUROPE", "Politics", "02:00", "Pro-monarchist Iran activists disrupt a Paris event.", "AFP", "REPORTED"),
    (27, "EUROPE", "Diplomacy", "01:50", "EU leaders aim for a budget deal before the end of the year, Merz says.", "AP", "REPORTED"),
    (28, "EUROPE", "Courts", "21:30", "Man found guilty of attempted murder of 14 people, including 10 on a London-bound train.", "AP", "CONFIRMED"),
    (29, "NORTH AMERICA", "Sport", "21:45", "Major League Baseball sues its players' union ahead of a lockout.", "AP", "CONFIRMED"),
    (30, "NORTH AMERICA", "Media", "23:15", "Judge blocks the FCC from an early review of ABC's broadcast licence.", "AP", "CONFIRMED"),
    (31, "NORTH AMERICA", "Accidents", "19:55", "Plane crash off the Mississippi coast kills a family of six on a fishing trip.", "AP", "CONFIRMED"),
    (32, "OCEANIA", "Politics", "02:20", "Australia's gas reservation laws pass; parliament rises for the year.", "Australian press", "OFFICIAL"),
    (33, "NORTH AMERICA", "Markets", "02:40", "US futures rise into Black Friday; S&P futures up 0.32% in thin holiday trade.", "Wire reports", "REPORTED"),
    (34, "MIDDLE EAST", "Energy", "02:30", "Brent crude $96.57, up 2.1% on Hormuz tension; OPEC+ ministers meet Sunday.", "Wire reports", "REPORTED"),
    (35, "LATIN AMERICA", "Markets", "22:00", "Argentina bans its central bank from printing money for the government.", "AP", "CONFIRMED"),
    (36, "EUROPE", "War", "01:05", "Ukrainian long-range strikes are spreading across the globe, a monitor says.", "AP", "REPORTED"),
    (37, "EUROPE", "Technology", "02:10", "Temu pledges fairer prices in the EU.", "Wire reports", "REPORTED"),
    (38, "EUROPE", "Politics", "02:25", "Mayors urge the EU to fund housing.", "Wire reports", "REPORTED"),
    (39, "MIDDLE EAST", "Business", "23:40", "World Investment Forum opens in Qatar as investment gaps widen.", "Wire reports", "REPORTED"),
    (40, "AFRICA", "War", "23:55", "Algeria approves troop deployment to Niger, its first foreign mission since 1973.", "Wire reports", "REPORTED"),
    (41, "NORTH AMERICA", "Entertainment", "20:00", "Jay-Z to headline the 2027 Super Bowl halftime show.", "Wire reports", "REPORTED"),
    (42, "EUROPE", "Courts", "19:35", "Two men charged in the UK with helping Iran after the RAF Fairford incident.", "Wire reports", "REPORTED"),
    (43, "EAST ASIA", "War", "20:55", "North Korean artillery deployment fuels concern along the South Korean border.", "Wire reports", "REPORTED"),
    (44, "NORTH AMERICA", "Weather", "02:45", "Bomb cyclone brings blizzards to the US Midwest before turning east.", "AP", "REPORTED"),
    (45, "EUROPE", "Sport", "02:35", "Freigang out of the World Cup.", "Wire reports", "REPORTED"),
    (46, "EUROPE", "Politics", "02:05", "Hundreds gather for an anti-racism rally after a deadly shooting in a Paris suburb.", "Wire reports", "REPORTED"),
]

DATE_CHECK = [
    ("COP31 collapse", "Sun 22 Nov"),
    ("Cairo tanker fire, 31 killed", "Wed 25 Nov"),
    ("US tariff hike on China, EU, Brazil", "Wed 25 Nov"),
    ("SpaceX cleared for 1m satellites", "Wed 25 Nov"),
    ("Savasleyka airbase strike, 5 jets hit", "Wed 25 Nov"),
    ("Kim orders wider tactical-nuclear deployment", "Thu 26 Nov"),
    ("Iran tanker mine claims off Khasab", "Thu 26 Nov"),
    ("Ebola passes 12,000 cases in DR Congo", "Thu 26 Nov"),
    ("De Cos chosen as next ECB president", "Thu 26 Nov"),
    ("Democrats clinch 259 House seats", "Tue 24 Nov"),
]

TICKER = ("S&P FUT 7,228 +0.32%   NASDAQ 26,196 +0.41%   "
          "BRENT $96.57 +2.1%   WTI $84.84 +1.4%   GOLD $3,566 -0.63%   "
          "BTC $60,820 +3.2%   NIKKEI 57,499 +0.86%")

TIMELINE = [
    ("18:20", "Depardieu ruling"),
    ("20:30", "Trump to Putin"),
    ("22:10", "Kuwait attack"),
    ("01:00", "NZ count"),
    ("02:40", "Black Friday futures"),
]


# ---------------------------------------------------------------- scenes
def sun(d, x, y, r, color=(232, 180, 60)):
    d.ellipse([x - r, y - r, x + r, y + r], fill=color)


def burst(d, cx, cy, r, color=(240, 160, 40)):
    pts = []
    for i in range(12):
        a = math.pi * 2 * i / 12
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=color)
    d.ellipse([cx - r * 0.35, cy - r * 0.35, cx + r * 0.35, cy + r * 0.35],
              fill=(255, 230, 150))


def building(d, x, y, w, h, color, win=(255, 220, 120)):
    x, y, w, h = int(x), int(y), int(w), int(h)
    d.rectangle([x, y, x + w, y + h], fill=color)
    for wy in range(y + 8, y + h - 6, 14):
        for wx in range(x + 6, x + w - 6, 12):
            d.rectangle([wx, wy, wx + 5, wy + 7], fill=win)


def flag_us(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(178, 34, 52))
    for i in range(1, 7, 2):
        d.rectangle([x, y + h * i / 7, x + w, y + h * (i + 1) / 7], fill=(255, 255, 255))
    d.rectangle([x, y, x + w * 0.42, y + h * 0.55], fill=(30, 50, 110))
    for r in range(3):
        for c in range(4):
            d.ellipse([x + 4 + c * 9, y + 3 + r * 7, x + 8 + c * 9, y + 7 + r * 7],
                      fill=(255, 255, 255))


def flag_ru(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h / 3], fill=(255, 255, 255))
    d.rectangle([x, y + h / 3, x + w, y + 2 * h / 3], fill=(0, 60, 180))
    d.rectangle([x, y + 2 * h / 3, x + w, y + h], fill=(200, 30, 30))


def flag_nz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(20, 40, 110))
    d.rectangle([x, y, x + w * 0.5, y + h * 0.5], fill=(180, 30, 30))
    d.rectangle([x, y, x + w * 0.5, y + h * 0.5], outline=(255, 255, 255), width=2)
    d.line([x, y + h * 0.25, x + w * 0.5, y + h * 0.25], fill=(255, 255, 255), width=2)
    d.line([x + w * 0.25, y, x + w * 0.25, y + h * 0.5], fill=(255, 255, 255), width=2)
    for sx, sy in [(0.75, 0.25), (0.85, 0.5), (0.72, 0.72), (0.88, 0.78)]:
        d.ellipse([x + w * sx - 2, y + h * sy - 2, x + w * sx + 2, y + h * sy + 2],
                  fill=(255, 255, 255))


def stars_circle(d, cx, cy, r, n=12):
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n
        d.ellipse([cx + r * math.cos(a) - 2, cy + r * math.sin(a) - 2,
                   cx + r * math.cos(a) + 2, cy + r * math.sin(a) + 2],
                  fill=(255, 215, 0))


def person(d, x, y, h, color):
    d.ellipse([x - 3, y, x + 3, y + 6], fill=color)
    d.line([x, y + 6, x, y + h * 0.55], fill=color, width=4)
    d.line([x, y + h * 0.55, x - 4, y + h], fill=color, width=3)
    d.line([x, y + h * 0.55, x + 4, y + h], fill=color, width=3)
    d.line([x - 5, y + 10, x + 5, y + 10], fill=color, width=3)


def draw_scene(d, n, x, y, w, h):
    """Drawn scene n inside box (x, y, w, h). Flat vector style."""
    if n == 1:  # Gaza: dusk, damaged towers, smoke, rescue lights
        d.rectangle([x, y, x + w, y + h], fill=(52, 48, 66))
        d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(38, 34, 50))
        sun(d, x + w * 0.78, y + h * 0.30, 13, (230, 140, 70))
        for bx, bw, bh in [(0.05, 0.20, 0.55), (0.30, 0.16, 0.72), (0.50, 0.22, 0.48),
                           (0.75, 0.18, 0.62)]:
            building(d, x + w * bx, y + h - h * bh, w * bw, h * bh, (24, 22, 34),
                     win=(255, 200, 90))
        d.polygon([(x + w * 0.30, y + h * 0.28), (x + w * 0.34, y + h * 0.28),
                   (x + w * 0.36, y + h * 0.05), (x + w * 0.32, y + h * 0.05)],
                  fill=(120, 120, 130))
        d.polygon([(x + w * 0.32, y + h * 0.16), (x + w * 0.40, y + h * 0.22),
                   (x + w * 0.44, y + h * 0.10), (x + w * 0.36, y + h * 0.06)],
                  fill=(150, 150, 160))
        for sx, sy, sr in [(0.62, 0.30, 9), (0.66, 0.20, 12), (0.70, 0.12, 8)]:
            d.ellipse([x + w * sx - sr, y + h * sy - sr, x + w * sx + sr,
                       y + h * sy + sr], fill=(90, 88, 100))
        burst(d, x + w * 0.14, y + h * 0.42, 10)
    elif n == 2:  # NZ: beehive parliament + ballot box + flag
        d.rectangle([x, y, x + w, y + h], fill=(28, 90, 110))
        d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(20, 70, 60))
        d.rectangle([x + w * 0.08, y + h * 0.30, x + w * 0.42, y + h * 0.62],
                    fill=(240, 235, 220))
        d.ellipse([x + w * 0.10, y + h * 0.12, x + w * 0.40, y + h * 0.38],
                  fill=(240, 235, 220))
        for i in range(4):
            d.rectangle([x + w * (0.12 + i * 0.08), y + h * 0.42,
                         x + w * (0.16 + i * 0.08), y + h * 0.58], fill=(28, 90, 110))
        flag_nz(d, x + w * 0.62, y + h * 0.18, 44, 26)
        d.rectangle([x + w * 0.60, y + h * 0.50, x + w * 0.86, y + h * 0.62],
                    fill=(200, 60, 50))
        d.rectangle([x + w * 0.63, y + h * 0.44, x + w * 0.83, y + h * 0.52],
                    fill=(255, 255, 255), outline=(150, 150, 150))
        d.rectangle([x + w * 0.70, y + h * 0.46, x + w * 0.76, y + h * 0.50],
                    fill=(20, 40, 110))
        d.line([x + w * 0.66, y + h * 0.40, x + w * 0.80, y + h * 0.55],
               fill=(255, 255, 255), width=3)
    elif n == 3:  # Aramco: refinery towers, flame, smoke
        d.rectangle([x, y, x + w, y + h], fill=(30, 60, 80))
        sun(d, x + w * 0.80, y + h * 0.22, 12, (240, 200, 90))
        d.rectangle([x, y + h * 0.70, x + w, y + h], fill=(24, 40, 52))
        for tx, th in [(0.08, 0.45), (0.24, 0.60), (0.42, 0.50), (0.58, 0.65)]:
            d.rectangle([x + w * tx, y + h - h * th, x + w * tx + 12, y + h * 0.72],
                        fill=(120, 130, 140))
            d.rectangle([x + w * tx + 3, y + h - h * th - 12, x + w * tx + 9,
                         y + h - h * th], fill=(120, 130, 140))
        d.rectangle([x + w * 0.74, y + h * 0.42, x + w * 0.88, y + h * 0.72],
                    fill=(150, 160, 170))
        d.ellipse([x + w * 0.76, y + h * 0.34, x + w * 0.86, y + h * 0.46],
                  fill=(240, 150, 40))
        d.ellipse([x + w * 0.79, y + h * 0.38, x + w * 0.83, y + h * 0.44],
                  fill=(255, 220, 90))
        for sx, sy, sr in [(0.30, 0.18, 10), (0.34, 0.10, 13)]:
            d.ellipse([x + w * sx - sr, y + h * sy - sr, x + w * sx + sr,
                       y + h * sy + sr], fill=(70, 75, 85))
    elif n == 4:  # Kuwait: desert, radar dish, missile trail, burst
        d.rectangle([x, y, x + w, y + h], fill=(235, 205, 150))
        d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(205, 165, 105))
        sun(d, x + w * 0.82, y + h * 0.20, 14, (240, 190, 90))
        d.polygon([(x + w * 0.10, y + h * 0.62), (x + w * 0.22, y + h * 0.62),
                   (x + w * 0.16, y + h * 0.30)], fill=(120, 125, 135))
        d.ellipse([x + w * 0.10, y + h * 0.22, x + w * 0.24, y + h * 0.36],
                  fill=(230, 230, 230), outline=(120, 125, 135))
        d.line([x + w * 0.30, y + h * 0.10, x + w * 0.55, y + h * 0.34],
               fill=(120, 120, 120), width=3)
        d.polygon([(x + w * 0.52, y + h * 0.30), (x + w * 0.58, y + h * 0.36),
                   (x + w * 0.50, y + h * 0.40)], fill=(90, 90, 95))
        burst(d, x + w * 0.66, y + h * 0.48, 13)
        d.polygon([(x + w * 0.66, y + h * 0.48), (x + w * 0.80, y + h * 0.60),
                   (x + w * 0.72, y + h * 0.62)], fill=(200, 120, 40))
    elif n == 5:  # Kyiv: night skyline, missile streaks, bursts
        d.rectangle([x, y, x + w, y + h], fill=(16, 24, 52))
        for sx, sy in [(0.10, 0.12), (0.35, 0.08), (0.60, 0.15), (0.85, 0.10),
                       (0.50, 0.22), (0.75, 0.26)]:
            d.ellipse([x + w * sx, y + h * sy, x + w * sx + 2, y + h * sy + 2],
                      fill=(255, 255, 255))
        for bx, bw, bh in [(0.04, 0.18, 0.5), (0.26, 0.14, 0.68), (0.44, 0.20, 0.45),
                           (0.68, 0.16, 0.60), (0.86, 0.12, 0.42)]:
            building(d, x + w * bx, y + h - h * bh, w * bw, h * bh, (10, 14, 34),
                     win=(255, 210, 100))
        d.line([x + w * 0.15, y + h * 0.05, x + w * 0.45, y + h * 0.35],
               fill=(255, 200, 90), width=3)
        d.line([x + w * 0.55, y + h * 0.08, x + w * 0.75, y + h * 0.30],
               fill=(255, 200, 90), width=3)
        burst(d, x + w * 0.45, y + h * 0.38, 9)
        burst(d, x + w * 0.78, y + h * 0.32, 7)
    elif n == 6:  # Duterte: courthouse columns + scales
        d.rectangle([x, y, x + w, y + h], fill=(70, 90, 120))
        d.rectangle([x, y + h * 0.68, x + w, y + h], fill=(50, 65, 90))
        d.polygon([(x + w * 0.08, y + h * 0.34), (x + w * 0.50, y + h * 0.10),
                   (x + w * 0.92, y + h * 0.34)], fill=(235, 230, 215))
        for cx in [0.16, 0.34, 0.52, 0.70]:
            d.rectangle([x + w * cx, y + h * 0.36, x + w * cx + 8, y + h * 0.68],
                        fill=(235, 230, 215))
        d.rectangle([x + w * 0.08, y + h * 0.68, x + w * 0.92, y + h * 0.74],
                    fill=(235, 230, 215))
        d.line([x + w * 0.50, y + h * 0.40, x + w * 0.50, y + h * 0.62],
               fill=(255, 215, 0), width=3)
        d.line([x + w * 0.38, y + h * 0.42, x + w * 0.62, y + h * 0.42],
               fill=(255, 215, 0), width=3)
        d.polygon([(x + w * 0.36, y + h * 0.44), (x + w * 0.42, y + h * 0.44),
                   (x + w * 0.39, y + h * 0.52)], fill=(255, 215, 0))
        d.polygon([(x + w * 0.58, y + h * 0.44), (x + w * 0.64, y + h * 0.44),
                   (x + w * 0.61, y + h * 0.52)], fill=(255, 215, 0))
    elif n == 7:  # Trump-Putin: two flags, globe, desk
        d.rectangle([x, y, x + w, y + h], fill=(40, 60, 90))
        d.ellipse([x + w * 0.42, y + h * 0.08, x + w * 0.58, y + h * 0.34],
                  fill=(90, 150, 190))
        d.ellipse([x + w * 0.45, y + h * 0.12, x + w * 0.50, y + h * 0.20],
                  fill=(60, 160, 90))
        d.ellipse([x + w * 0.52, y + h * 0.22, x + w * 0.56, y + h * 0.30],
                  fill=(60, 160, 90))
        d.rectangle([x + w * 0.06, y + h * 0.52, x + w * 0.94, y + h * 0.60],
                    fill=(110, 70, 40))
        flag_us(d, x + w * 0.10, y + h * 0.18, 40, 24)
        flag_ru(d, x + w * 0.68, y + h * 0.18, 40, 24)
        d.rectangle([x + w * 0.10, y + h * 0.42, x + w * 0.12, y + h * 0.52],
                    fill=(150, 150, 150))
        d.rectangle([x + w * 0.68, y + h * 0.42, x + w * 0.70, y + h * 0.52],
                    fill=(150, 150, 150))
    elif n == 8:  # Bank of England: bank columns + pound + chart
        d.rectangle([x, y, x + w, y + h], fill=(24, 52, 84))
        d.polygon([(x + w * 0.10, y + h * 0.30), (x + w * 0.50, y + h * 0.08),
                   (x + w * 0.90, y + h * 0.30)], fill=(240, 235, 220))
        for cx in [0.16, 0.36, 0.56, 0.76]:
            d.rectangle([x + w * cx, y + h * 0.32, x + w * cx + 8, y + h * 0.62],
                        fill=(240, 235, 220))
        d.rectangle([x + w * 0.10, y + h * 0.62, x + w * 0.90, y + h * 0.68],
                    fill=(240, 235, 220))
        d.text((x + w * 0.52, y + h * 0.70), "£", font=font(26, True),
               fill=(255, 215, 0))
        d.line([x + w * 0.10, y + h * 0.92, x + w * 0.35, y + h * 0.80,
                x + w * 0.60, y + h * 0.86, x + w * 0.88, y + h * 0.72],
               fill=(90, 200, 120), width=3)
        d.polygon([(x + w * 0.88, y + h * 0.72), (x + w * 0.82, y + h * 0.72),
                   (x + w * 0.88, y + h * 0.80)], fill=(90, 200, 120))
    elif n == 9:  # EU summit: circle of stars + table
        d.rectangle([x, y, x + w, y + h], fill=(16, 44, 100))
        stars_circle(d, x + w * 0.50, y + h * 0.34, 26)
        d.ellipse([x + w * 0.46, y + h * 0.26, x + w * 0.54, y + h * 0.42],
                  fill=(255, 215, 0))
        d.rectangle([x + w * 0.12, y + h * 0.62, x + w * 0.88, y + h * 0.72],
                    fill=(120, 80, 40))
        for fx in [0.16, 0.36, 0.56, 0.76]:
            d.rectangle([x + w * fx, y + h * 0.50, x + w * fx + 12, y + h * 0.62],
                        fill=(220, 220, 220))
    elif n == 10:  # Bangladesh: factory + crowd + tear-gas cloud
        d.rectangle([x, y, x + w, y + h], fill=(220, 200, 160))
        d.rectangle([x + w * 0.06, y + h * 0.34, x + w * 0.60, y + h * 0.66],
                    fill=(150, 60, 50))
        d.rectangle([x + w * 0.12, y + h * 0.14, x + w * 0.18, y + h * 0.34],
                    fill=(150, 60, 50))
        for wy in range(6):
            d.rectangle([x + w * (0.10 + wy * 0.08), y + h * 0.42,
                         x + w * (0.14 + wy * 0.08), y + h * 0.52],
                        fill=(255, 220, 120))
        for i in range(5):
            person(d, x + w * (0.68 + i * 0.06), y + h * 0.72, 16,
                   (40, 40, 60))
        for sx, sy, sr in [(0.80, 0.30, 10), (0.86, 0.22, 13), (0.74, 0.20, 8)]:
            d.ellipse([x + w * sx - sr, y + h * sy - sr, x + w * sx + sr,
                       y + h * sy + sr], fill=(200, 200, 200))
    elif n == 11:  # Turkiye: dome + crescent flag + ballot box
        d.rectangle([x, y, x + w, y + h], fill=(190, 40, 40))
        d.ellipse([x + w * 0.30, y + h * 0.18, x + w * 0.70, y + h * 0.55],
                  fill=(240, 235, 220))
        d.rectangle([x + w * 0.28, y + h * 0.50, x + w * 0.72, y + h * 0.66],
                    fill=(240, 235, 220))
        d.ellipse([x + w * 0.44, y + h * 0.28, x + w * 0.56, y + h * 0.46],
                  fill=(190, 40, 40))
        d.ellipse([x + w * 0.47, y + h * 0.28, x + w * 0.56, y + h * 0.46],
                  fill=(240, 235, 220))
        d.polygon([(x + w * 0.56, y + h * 0.32), (x + w * 0.60, y + h * 0.38),
                   (x + w * 0.56, y + h * 0.42)], fill=(190, 40, 40))
        d.rectangle([x + w * 0.10, y + h * 0.70, x + w * 0.30, y + h * 0.86],
                    fill=(255, 255, 255), outline=(120, 120, 120))
        d.line([x + w * 0.14, y + h * 0.68, x + w * 0.24, y + h * 0.78],
               fill=(30, 120, 60), width=3)
    elif n == 12:  # Sweden: blue sky, yellow cross flag, parliament
        d.rectangle([x, y, x + w, y + h], fill=(30, 90, 160))
        d.rectangle([x + w * 0.08, y + h * 0.40, x + w * 0.92, y + h * 0.66],
                    fill=(240, 235, 220))
        d.polygon([(x + w * 0.08, y + h * 0.40), (x + w * 0.50, y + h * 0.18),
                   (x + w * 0.92, y + h * 0.40)], fill=(200, 60, 50))
        for cx in [0.16, 0.36, 0.56, 0.76]:
            d.rectangle([x + w * cx, y + h * 0.44, x + w * cx + 7, y + h * 0.64],
                        fill=(30, 90, 160))
        d.rectangle([x + w * 0.62, y + h * 0.72, x + w * 0.94, y + h * 0.92],
                    fill=(0, 90, 170))
        d.rectangle([x + w * 0.62, y + h * 0.80, x + w * 0.94, y + h * 0.84],
                    fill=(255, 210, 0))
        d.rectangle([x + w * 0.74, y + h * 0.72, x + w * 0.78, y + h * 0.92],
                    fill=(255, 210, 0))
    elif n == 13:  # Kazakhstan: steppe, satellite, circuit chip
        d.rectangle([x, y, x + w, y + h], fill=(20, 50, 90))
        for sx, sy in [(0.12, 0.10), (0.30, 0.16), (0.55, 0.08), (0.80, 0.14),
                       (0.90, 0.26)]:
            d.ellipse([x + w * sx, y + h * sy, x + w * sx + 2, y + h * sy + 2],
                      fill=(255, 255, 255))
        d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(90, 130, 70))
        d.rectangle([x + w * 0.55, y + h * 0.30, x + w * 0.75, y + h * 0.46],
                    fill=(200, 200, 210))
        d.line([x + w * 0.55, y + h * 0.38, x + w * 0.40, y + h * 0.38],
               fill=(200, 200, 210), width=4)
        d.line([x + w * 0.75, y + h * 0.38, x + w * 0.90, y + h * 0.38],
               fill=(200, 200, 210), width=4)
        for px, py in [(0.40, 0.30), (0.40, 0.46), (0.90, 0.30), (0.90, 0.46)]:
            d.rectangle([x + w * px - 4, y + h * py - 4, x + w * px + 4,
                         y + h * py + 4], fill=(90, 150, 220))
        d.rectangle([x + w * 0.08, y + h * 0.68, x + w * 0.30, y + h * 0.90],
                    fill=(30, 30, 40))
        d.rectangle([x + w * 0.12, y + h * 0.72, x + w * 0.26, y + h * 0.86],
                    fill=(60, 200, 120))
        d.line([x + w * 0.19, y + h * 0.72, x + w * 0.19, y + h * 0.86],
               fill=(30, 30, 40), width=2)
        d.line([x + w * 0.12, y + h * 0.79, x + w * 0.26, y + h * 0.79],
               fill=(30, 30, 40), width=2)


def draw_map(d, x, y, w, h):
    """Schematic world map with numbered pins 1-13."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 232, 240))
    d.rectangle([x, y, x + w, y + h], outline=BORDER)
    land = (150, 190, 140)
    # North America
    d.polygon([(x + w * 0.03, y + h * 0.30), (x + w * 0.10, y + h * 0.12),
               (x + w * 0.24, y + h * 0.10), (x + w * 0.28, y + h * 0.28),
               (x + w * 0.20, y + h * 0.42), (x + w * 0.12, y + h * 0.48),
               (x + w * 0.05, y + h * 0.42)], fill=land)
    # South America
    d.polygon([(x + w * 0.24, y + h * 0.52), (x + w * 0.30, y + h * 0.50),
               (x + w * 0.33, y + h * 0.62), (x + w * 0.30, y + h * 0.82),
               (x + w * 0.26, y + h * 0.78), (x + w * 0.23, y + h * 0.62)],
              fill=land)
    # Europe
    d.polygon([(x + w * 0.46, y + h * 0.14), (x + w * 0.52, y + h * 0.10),
               (x + w * 0.58, y + h * 0.16), (x + w * 0.56, y + h * 0.30),
               (x + w * 0.50, y + h * 0.34), (x + w * 0.45, y + h * 0.26)],
              fill=land)
    # Africa
    d.polygon([(x + w * 0.47, y + h * 0.38), (x + w * 0.55, y + h * 0.36),
               (x + w * 0.60, y + h * 0.44), (x + w * 0.58, y + h * 0.62),
               (x + w * 0.53, y + h * 0.72), (x + w * 0.49, y + h * 0.58)],
              fill=land)
    # Asia
    d.polygon([(x + w * 0.58, y + h * 0.10), (x + w * 0.72, y + h * 0.08),
               (x + w * 0.90, y + h * 0.12), (x + w * 0.94, y + h * 0.26),
               (x + w * 0.86, y + h * 0.40), (x + w * 0.78, y + h * 0.48),
               (x + w * 0.70, y + h * 0.44), (x + w * 0.62, y + h * 0.34),
               (x + w * 0.58, y + h * 0.22)], fill=land)
    # Oceania
    d.ellipse([x + w * 0.84, y + h * 0.62, x + w * 0.94, y + h * 0.76], fill=land)
    d.ellipse([x + w * 0.90, y + h * 0.78, x + w * 0.96, y + h * 0.88], fill=land)
    pins = {1: (0.57, 0.37), 2: (0.935, 0.82), 3: (0.625, 0.46),
            4: (0.60, 0.41), 5: (0.565, 0.185), 6: (0.855, 0.48),
            7: (0.20, 0.36), 8: (0.44, 0.16), 9: (0.485, 0.235),
            10: (0.735, 0.44), 11: (0.58, 0.29), 12: (0.52, 0.10),
            13: (0.665, 0.22)}
    f = font(6, True)
    for n, (px, py) in pins.items():
        cx, cy = x + w * px, y + h * py
        d.ellipse([cx - 5.5, cy - 5.5, cx + 5.5, cy + 5.5], fill=RED,
                  outline=(255, 255, 255))
        tw = d.textlength(str(n), font=f)
        d.text((cx - tw / 2, cy - 4), str(n), font=f, fill=(255, 255, 255))
    d.text((x + 4, y + h - 12), "Schematic map — pins 1-13",
           font=font(8), fill=MUTED)


# ---------------------------------------------------------------- layout
LABEL_BG = {"OFFICIAL": (18, 110, 105), "CONFIRMED": (30, 90, 160),
            "REPORTED": (120, 90, 20), "CLAIM": (150, 40, 40)}


SHORT_REGION = {"NORTH AMERICA": "N. AMERICA", "MIDDLE EAST": "MIDEAST",
                "SOUTH ASIA": "S. ASIA", "EAST ASIA": "E. ASIA",
                "SOUTHEAST ASIA": "SE ASIA", "CENTRAL ASIA": "C. ASIA",
                "LATIN AMERICA": "LATIN AM."}


def meta_line(d, x, y, story, fnt_size=8, plain=False):
    f = font(fnt_size)
    region = SHORT_REGION.get(story["region"], story["region"])
    txt = "%s  ·  %s  ·  %s UTC" % (region, story["src"], story["utc"])
    if plain:
        d.text((x, y), txt + "  ·  " + story["label"], font=f, fill=MUTED)
        return 0
    d.text((x, y), txt, font=f, fill=MUTED)
    return label_chip(d, x + d.textlength(txt, font=f) + 6, y - 1,
                      story["label"], (255, 255, 255),
                      LABEL_BG[story["label"]])


def region_counts():
    from collections import Counter
    c = Counter()
    for s in PANELS:
        c[s["region"]] += 1
    for b in BRIEFS:
        c[b[1]] += 1
    order = ["NORTH AMERICA", "EUROPE", "MIDDLE EAST", "AFRICA", "SOUTH ASIA",
             "EAST ASIA", "SOUTHEAST ASIA", "CENTRAL ASIA", "OCEANIA",
             "LATIN AMERICA"]
    return [(r, c[r]) for r in order if c[r] > 0]


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    warns = []

    # ---- masthead
    d.rectangle([0, 0, W, 54], fill=NAVY)
    d.text((12, 6), "THE WORLD IN ONE DAY", font=font(28, True), fill=(255, 255, 255))
    date_txt = "FRIDAY 27 NOVEMBER 2026"
    d.text((W - 12 - d.textlength(date_txt, font=font(18, True)), 12),
           date_txt, font=font(18, True), fill=GOLD)
    d.text((12, 38), "Morning edition  ·  Overnight wires 18:00 UTC Thu 26 Nov – 03:00 UTC Fri 27 Nov",
           font=font(10), fill=(200, 210, 230))
    nstories = len(PANELS) + len(BRIEFS)
    fields = sorted({s["field"] for s in PANELS} | {b[2] for b in BRIEFS})
    sub2 = "%d stories  ·  10 regions  ·  %d fields  ·  13 drawn scenes" % (
        nstories, len(fields))
    d.text((W - 12 - d.textlength(sub2, font=font(10, True)), 38), sub2,
           font=font(10, True), fill=(200, 210, 230))

    # ---- region bar
    rc = region_counts()
    bar = "   ".join("%s %d" % (r, n) for r, n in rc)
    d.text(((W - d.textlength(bar, font=font(10, True))) / 2, 58), bar,
           font=font(10, True), fill=NAVY)
    d.line([8, 76, W - 8, 76], fill=BORDER)

    # ---- 3 lead panels
    for i, s in enumerate(PANELS[:3]):
        x = 8 + i * 341
        y, w, h = 78, 333, 184
        d.rectangle([x, y, x + w, y + h], fill=PANEL_BG, outline=BORDER)
        draw_scene(d, s["n"], x + 2, y + 2, w - 4, 100)
        d.ellipse([x + 8, y + 8, x + 28, y + 28], fill=RED)
        nf = font(13, True)
        tw = d.textlength(str(s["n"]), font=nf)
        d.text((x + 18 - tw / 2, y + 12), str(s["n"]), font=nf,
               fill=(255, 255, 255))
        ty = y + 108
        ty = text_block(d, x + 6, ty, s["head"], font(15, True), INK, w - 12, 18)
        ty = text_block(d, x + 6, ty + 2, s["deck"], font(11), INK, w - 12, 14)
        meta_line(d, x + 6, y + h - 14, s, 8)

    # ---- panels 4-13, 5 x 2 grid
    for k, s in enumerate(PANELS[3:]):
        col, row = k % 5, k // 5
        x = 8 + col * 204
        y = 266 + row * 130
        w, h = 198, 126
        d.rectangle([x, y, x + w, y + h], fill=PANEL_BG, outline=BORDER)
        draw_scene(d, s["n"], x + 2, y + 2, w - 4, 56)
        d.ellipse([x + 6, y + 6, x + 22, y + 22], fill=RED)
        nf = font(10, True)
        tw = d.textlength(str(s["n"]), font=nf)
        d.text((x + 14 - tw / 2, y + 9), str(s["n"]), font=nf,
               fill=(255, 255, 255))
        ty = y + 62
        lines = wrap(d, s["head"], font(11, True), w - 10)
        if len(lines) > 2:
            warns.append("panel %d headline wraps to %d lines" % (s["n"], len(lines)))
        for line in lines[:2]:
            d.text((x + 5, ty), line, font=font(11, True), fill=INK)
            ty += 13
        lines = wrap(d, s["deck"], font(9), w - 10)
        if len(lines) > 2:
            warns.append("panel %d deck wraps to %d lines" % (s["n"], len(lines)))
        for line in lines[:2]:
            d.text((x + 5, ty), line, font=font(9), fill=INK)
            ty += 11
        meta_line(d, x + 5, y + h - 14, s, 7)

    # ---- briefs list 14-46
    d.text((8, 528), "THE DAY IN BRIEF", font=font(12, True), fill=NAVY)
    d.line([150, 536, W - 8, 536], fill=BORDER)
    cols = [(8, BRIEFS[:16]), (514, BRIEFS[16:])]
    for cx, items in cols:
        y = 546
        for (n, region, field, utc, deck, src, label) in items:
            nf = font(10, True)
            d.text((cx, y), "%d." % n, font=nf, fill=RED)
            dw = d.textlength(deck, font=font(9.5))
            if dw > 466:
                warns.append("brief %d deck too wide: %.0fpx" % (n, dw))
            d.text((cx + 26, y), deck, font=font(9.5), fill=INK)
            st = dict(n=n, region=region, field=field, utc=utc, src=src,
                      label=label)
            meta_line(d, cx + 26, y + 11, st, 7, plain=True)
            y += 19

    # ---- bottom band: map | timeline | date check
    by = 884
    d.rectangle([8, by, 336, 1000], fill=PANEL_BG, outline=BORDER)
    d.text((14, by + 4), "WHERE IT HAPPENED — PINS 1–13", font=font(9, True),
           fill=NAVY)
    draw_map(d, 14, by + 18, 316, 96)

    d.rectangle([344, by, 680, 1000], fill=PANEL_BG, outline=BORDER)
    d.text((350, by + 4), "OVERNIGHT WIRES — UTC TIMELINE", font=font(9, True),
           fill=NAVY)
    d.text((350, by + 16), "18:00 Thu 26 Nov  →  03:00 Fri 27 Nov",
           font=font(8), fill=MUTED)
    tx0, tx1, ty = 360, 664, by + 62
    d.line([tx0, ty, tx1, ty], fill=NAVY, width=2)
    total_min = 9 * 60
    for i, (t, what) in enumerate(TIMELINE):
        hh, mm = int(t[:2]), int(t[3:])
        mins = (hh - 18) * 60 + mm if hh >= 18 else (hh + 6) * 60 + mm
        px = tx0 + (tx1 - tx0) * mins / total_min
        d.ellipse([px - 3, ty - 3, px + 3, ty + 3], fill=RED)
        lab = "%s %s" % (t, what)
        above = (i % 2 == 0)
        ly = ty - 22 if above else ty + 8
        d.text((max(tx0 - 10, min(px - d.textlength(lab, font=font(8)) / 2,
                                   tx1 - d.textlength(lab, font=font(8)))),
                ly), lab, font=font(8), fill=INK)
        d.line([px, ty - 14 if above else ty + 3, px,
                ty - 5 if above else ty + 14], fill=MUTED)
    d.text((350, by + 96), "All 46 stories carry a UTC wire time and a sourcing label.",
           font=font(8), fill=MUTED)

    d.rectangle([688, by, 1016, 1000], fill=PANEL_BG, outline=BORDER)
    d.text((694, by + 4), "DATE CHECK — NOT TODAY'S NEWS", font=font(9, True),
           fill=RED)
    yy = by + 18
    for name, when in DATE_CHECK:
        d.text((694, yy), "×  %s — first reported %s" % (name, when),
               font=font(8.5), fill=INK)
        yy += 9.8

    # ---- markets ticker
    d.rectangle([0, 1004, W, H], fill=NAVY)
    d.text((8, 1008), "MARKETS  " + TICKER, font=font(10, True),
           fill=(255, 255, 255))

    img.save("entry.png", optimize=True)
    import os
    size = os.path.getsize("entry.png")
    print("stories=%d regions=%d fields=%d (%s)" % (
        nstories, len(rc), len(fields), ", ".join(fields)))
    print("bytes=%d  size=%s" % (size, img.size))
    for wmsg in warns:
        print("WARN:", wmsg)
    print("done")


if __name__ == "__main__":
    render()
