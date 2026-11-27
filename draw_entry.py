#!/usr/bin/env python3
"""Draw the news-image-20261126 entry: a one-page front page summing up
Thursday 26 November 2026 in one image. Written from scratch in this session.
Deterministic: same input -> same PNG bytes. Run: python3 draw_entry.py
Writes entry.png (1024x1024) next to this script."""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W = H = 1024
MX = 32
CW = 960  # content width

PAPER = (244, 246, 242)
INK = (21, 34, 46)
RED = (166, 25, 46)
SLATE = (76, 91, 104)
RULE = (180, 190, 194)
CARD = (255, 255, 255)
CARD_LINE = (205, 212, 215)
TILE = (232, 237, 234)
TILE_LINE = (190, 198, 200)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


F_MAST = font(SERIF, 52)
F_DATE = font(SANS_B, 28)
F_SUB = font(SANS, 16)
F_TAG = font(SANS_B, 13)
F_HERO_HEAD = font(SANS_B, 31)
F_HERO_BODY = font(SANS, 16)
F_MAP_TITLE = font(SANS_B, 12)
F_TILE_NAME = font(SANS_B, 9)
F_TILE_N = font(SANS_B, 18)
F_CARD_TAG = font(SANS_B, 11)
F_CARD_HEAD = font(SANS_B, 15)
F_CARD_DET = font(SANS, 12)
F_SEC = font(SANS_B, 19)
F_STRIP_B = font(SANS_B, 15)
F_STRIP = font(SANS, 15)
F_FOOT = font(SANS, 12)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def trunc(draw, text, fnt, width):
    if draw.textlength(text, font=fnt) <= width:
        return text
    while text and draw.textlength(text + "…", font=fnt) > width:
        text = text[:-1]
    return text + "…"


def centre(draw, y, text, fnt, fill):
    draw.text((W / 2, y), text, font=fnt, fill=fill, anchor="ma")


# ---------------------------------------------------------------- stories
# (region, headline, detail) — 12 cards, all dated 26 November 2026.
CARDS = [
    ("MIDDLE EAST", "Houthi strike hits Saudi refinery at Jazan",
     "Missile over Riyadh intercepted"),
    ("EUROPE", "EU budget summit ends a day early, no deal",
     "No budget deal; retry in December"),
    ("OCEANIA", "New Zealand final result: Luxon coalition 65 of 130",
     "One seat short of a majority"),
    ("N. AMERICA", "Thanksgiving storm cuts power to 980,000 homes",
     "Worst in four eastern states"),
    ("MIDDLE EAST", "Cairo tanker fire kills 31; driver, 21, held",
     "Prosecutors detain the driver"),
    ("MIDDLE EAST", "Israeli strikes kill 8–10 in Gaza despite ceasefire",
     "Deaths reported as truce holds"),
    ("EUROPE", "Russia fires missiles and 113 drones at Ukraine",
     "Zelenskyy warns of more strikes"),
    ("S. AMERICA", "Argentina bans printing money for spending",
     "Lower house votes 141–0"),
    ("EUROPE", "Cyberattack hits AFP; AFP Forum taken offline",
     "News agency struck overnight"),
    ("MARKETS", "Dow Jones passes 50,000 for the first time",
     "Stocks rally in Asia and Europe"),
    ("N. AMERICA", "US announces new tariffs on Brazilian goods",
     "Including 10% on aircraft"),
    ("E. ASIA", "Shenzhou-24 carries first Pakistani astronaut",
     "Crew heads for Tiangong station"),
]

# (place, text, region) — 23 one-liners, all dated 26 November 2026.
STRIP = [
    ("Guinea-Bissau", "junta delays the election to 2028", "Africa"),
    ("Myanmar", "rejects part of the ICJ Rohingya ruling", "S.E. Asia"),
    ("North Korea", "Kim tours nuclear plant, vows more arms", "E. Asia"),
    ("South Korea", "Bank of Korea raises rates to 3.25%", "E. Asia"),
    ("Spain", "Hernández de Cos picked as next ECB chief", "Europe"),
    ("Space", "FCC approves SpaceX plan for 1 million satellites", "Space"),
    ("Space", "ESA photographs stadium-sized DART crater", "Space"),
    ("NFL", "Bears beat Lions 39–35 on Thanksgiving", "N. America"),
    ("NFL", "Eagles rally past Cowboys 39–38", "N. America"),
    ("Music", "Andy Taylor of Duran Duran dies at 65", "Europe"),
    ("Mumbai", "marks 18 years since the 26/11 attacks", "S. Asia"),
    ("Spain", "Abrego Garcia lands after US case dropped", "Europe"),
    ("Europe", "five countries buy 430 CV90 combat vehicles", "Europe"),
    ("Bangkok", "refinery blast injures 9", "S.E. Asia"),
    ("Congo", "Ebola passes 12,000 cases, 5,900 deaths", "Africa"),
    ("Kyiv", "Russia has lost 1.6m troops, Kyiv claims", "Europe"),
    ("Shanghai", "shares jump 3.7% in the Asia rally", "E. Asia"),
    ("New York", "Macy's parade moves to Saturday", "N. America"),
    ("US", "2,000+ flights delayed in the Thanksgiving storm", "N. America"),
    ("New Jersey", "declares an emergency as the storm hits", "N. America"),
    ("Brussels", "EU leaders to try again at a December summit", "Europe"),
    ("Iran", 'Trump: "the war ends whenever I want"', "Middle East"),
    ("Britain", "two charged over burglary at royal home", "Europe"),
]

HERO_BODY = (
    "A drone hit a military site in Kuwait, killing two Italian technicians "
    "working on air defences. Italy and Kuwait blame Iran. Tehran denies it "
    "and offers a joint inquiry."
)

# Region tile cartogram: (label, col, row, col_span, count computed below)
TILES = [
    ("N AMERICA", 0, 0, 2),
    ("EUROPE", 2, 0, 1),
    ("MID EAST", 3, 0, 1),
    ("E ASIA", 4, 0, 2),
    ("S AMERICA", 0, 1, 2),
    ("AFRICA", 2, 1, 1),
    ("S ASIA", 3, 1, 1),
    ("SE ASIA", 4, 1, 1),
    ("OCEANIA", 5, 1, 1),
    ("SPACE", 2, 2, 2),
]
REGION_KEY = {
    "N AMERICA": "N. America", "S AMERICA": "S. America", "EUROPE": "Europe",
    "AFRICA": "Africa", "MID EAST": "Middle East", "S ASIA": "S. Asia",
    "SE ASIA": "S.E. Asia", "E ASIA": "E. Asia", "OCEANIA": "Oceania",
    "SPACE": "Space",
}


def region_counts():
    counts = {k: 0 for k in REGION_KEY.values()}
    counts["Middle East"] += 1  # hero: Kuwait
    for region, _h, _d in CARDS:
        key = {"MIDDLE EAST": "Middle East", "EUROPE": "Europe",
               "OCEANIA": "Oceania", "N. AMERICA": "N. America",
               "S. AMERICA": "S. America", "MARKETS": "N. America",
               "E. ASIA": "E. Asia"}[region]
        counts[key] += 1
    for _p, _t, region in STRIP:
        counts[region] += 1
    return counts


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    centre(d, 26, "THE WORLD IN ONE DAY", F_MAST, INK)
    centre(d, 92, "Thursday, 26 November 2026", F_DATE, RED)
    centre(d, 126, "36 dated stories  ·  10 regions  ·  14 fields", F_SUB, SLATE)
    d.line([(MX, 148), (MX + CW, 148)], fill=INK, width=2)
    d.line([(MX, 152), (MX + CW, 152)], fill=RULE, width=1)

    # ---- hero: left text, right region cartogram
    hero_y = 162
    d.text((MX, hero_y), "MIDDLE EAST — THE DAY'S BIGGEST STORY", font=F_TAG, fill=RED)
    head = wrap(d, "Drone strike in Kuwait kills two Italian technicians",
                F_HERO_HEAD, 620)
    y = hero_y + 24
    for line in head:
        d.text((MX, y), line, font=F_HERO_HEAD, fill=INK)
        y += 36
    y += 4
    for line in wrap(d, HERO_BODY, F_HERO_BODY, 620):
        d.text((MX, y), line, font=F_HERO_BODY, fill=INK)
        y += 21

    # cartogram panel
    px0, py0 = 676, 158
    d.text((px0, py0), "WHERE IT HAPPENED", font=F_MAP_TITLE, fill=INK)
    counts = region_counts()
    tw, th, gap = 49, 42, 4
    for label, col, row, span in TILES:
        x0 = px0 + col * (tw + gap)
        y0 = py0 + 20 + row * (th + gap)
        x1 = x0 + span * tw + (span - 1) * gap
        d.rectangle([x0, y0, x1, y0 + th], fill=TILE, outline=TILE_LINE, width=1)
        key = REGION_KEY[label]
        n = counts[key]
        name = label if span > 1 else label
        nw = d.textlength(name, font=F_TILE_NAME)
        d.text((x0 + (x1 - x0) / 2, y0 + 4), name, font=F_TILE_NAME,
               fill=INK, anchor="ma")
        d.text((x0 + (x1 - x0) / 2, y0 + 17), str(n), font=F_TILE_N,
               fill=RED, anchor="ma")
    d.text((px0, py0 + 20 + 3 * th + 2 * gap + 2),
           "Stories per region — 36 in all", font=F_FOOT, fill=SLATE)

    # ---- cards grid: 4 x 3
    d.line([(MX, 344), (MX + CW, 344)], fill=RULE, width=1)
    cw, ch, cg = 232, 80, 10
    for i, (region, headline, detail) in enumerate(CARDS):
        col, row = i % 4, i // 4
        x0 = MX + col * (cw + cg) + (1 if col else 0)
        y0 = 354 + row * (ch + 8)
        d.rectangle([x0, y0, x0 + cw, y0 + ch], fill=CARD, outline=CARD_LINE, width=1)
        d.text((x0 + 8, y0 + 7), region, font=F_CARD_TAG, fill=RED)
        lines = wrap(d, headline, F_CARD_HEAD, cw - 16)[:2]
        yy = y0 + 23
        for line in lines:
            d.text((x0 + 8, yy), line, font=F_CARD_HEAD, fill=INK)
            yy += 18
        d.text((x0 + 8, y0 + 61), trunc(d, detail, F_CARD_DET, cw - 16),
               font=F_CARD_DET, fill=SLATE)

    # ---- also today strip
    d.line([(MX, 618), (MX + CW, 618)], fill=RULE, width=1)
    d.text((MX, 628), "ALSO TODAY — 26 NOVEMBER 2026", font=F_SEC, fill=INK)
    col_w = 470
    for i, (place, text, _region) in enumerate(STRIP):
        col = 0 if i < 12 else 1
        row = i if i < 12 else i - 12
        x0 = MX + col * (col_w + 20)
        y0 = 660 + row * 25
        bullet = "•  "
        bw = d.textlength(bullet, font=F_STRIP_B)
        d.text((x0, y0), bullet, font=F_STRIP_B, fill=RED)
        prefix = place + " — "
        pw = d.textlength(prefix, font=F_STRIP_B)
        d.text((x0 + bw, y0), prefix, font=F_STRIP_B, fill=INK)
        rest = trunc(d, text, F_STRIP, col_w - bw - pw)
        d.text((x0 + bw + pw, y0), rest, font=F_STRIP, fill=INK)

    # ---- footer
    d.line([(MX, 962), (MX + CW, 962)], fill=RULE, width=1)
    centre(d, 970, "Every story above is dated 26 November 2026 — reported that day, in any time zone.",
           F_FOOT, SLATE)
    centre(d, 988, "Fields: conflict · politics · disaster · markets · technology · space · weather · health · sport · law · energy · defence · diplomacy · culture",
           F_FOOT, SLATE)

    img.save(OUT, format="PNG")
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
