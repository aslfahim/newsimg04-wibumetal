#!/usr/bin/env python3
"""Render the news-image-20261204 entry: a post-office stamp sheet.

Design: FIRST CLASS — THE WORLD BY POST. A collector's sheet of 40
perforated postage stamps (5 x 8), one story per stamp, each with a
country, a denomination (the story's key number) and a region tag,
under a masthead naming FRIDAY 4 DECEMBER 2026, with airmail borders
and a large cancellation postmark across the sheet.

Deterministic: fixed seed, fixed fonts, no timestamps in the PNG.
Run: python3 gen_image.py  ->  writes entry.png (1024x1024) next to
this file.
"""

import math
import random
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = "entry.png"

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

PAPER = (246, 239, 220)
INK = (26, 26, 26)
NAVY = (31, 58, 95)
RED = (138, 31, 31)
AIR_RED = (178, 44, 44)
AIR_BLUE = (38, 84, 138)

# region -> (fill, accent)
REGIONS = {
    "EUROPE": ((207, 223, 239), (31, 78, 121)),
    "AMERICAS": ((247, 220, 200), (138, 75, 31)),
    "MIDDLE EAST": ((234, 223, 194), (122, 92, 20)),
    "ASIA": ((215, 232, 203), (47, 93, 35)),
    "AFRICA": ((242, 210, 210), (122, 31, 31)),
    "OCEANIA": ((216, 216, 240), (58, 58, 122)),
    "TECH": ((226, 226, 226), (51, 51, 51)),
}

# (region, country, denomination, headline)
STORIES = [
    ("EUROPE", "UKRAINE", "13", "Kyiv mourns 13 killed in Russian strikes; mall hit"),
    ("EUROPE", "GERMANY", "IRIS-T", "Berlin summons envoy, pledges more IRIS-T missiles"),
    ("EUROPE", "EUROPE", "30,000", "EU agrees pool of 30,000 asylum relocations"),
    ("EUROPE", "SERBIA", "27 DEC", "Vucic party to boycott 27 Dec presidential vote"),
    ("EUROPE", "ESTONIA", "2027", "Estonia shuts Russia border over sabotage plots"),
    ("EUROPE", "FRANCE", "HOT", "France records its hottest year ever in 2026"),
    ("EUROPE", "EUROPE", "23", "Gaia maps Milky Way; 23 dormant black holes found"),
    ("EUROPE", "ENGLAND", "CS", "Manchester arena evacuated in suspected CS spray"),
    ("AMERICAS", "VENEZUELA", "2 YRS", "Gonzalez returns from exile, greeted by Machado"),
    ("AMERICAS", "USA", "XL", "Trump signs permitting overhaul, touts Keystone XL"),
    ("AMERICAS", "URUGUAY", "MILEI", "Mercosur summit: Milei takes chair amid Brazil row"),
    ("AMERICAS", "MEXICO", "13", "Mexico arrests 13 officials in cartel-link probe"),
    ("AMERICAS", "USA", "BOLTON", "Ex-adviser John Bolton due to be sentenced"),
    ("AMERICAS", "CUBA", "WRECK", "Cubans scavenge goods from sunken cargo ship"),
    ("AMERICAS", "SPORT", "2-1", "Newcastle beat Man Utd 2-1; Barca beat Atletico 2-1"),
    ("AMERICAS", "USA", "TIGER", "Tiger Woods returns at Hero World Challenge"),
    ("MIDDLE EAST", "IRAN", "MINES", "Iran says more tankers hit mines in Hormuz strait"),
    ("MIDDLE EAST", "GAZA", "500", "500 troops to deploy to Gaza stabilisation force"),
    ("MIDDLE EAST", "SAUDI ARABIA", "HOUTHI", "Saudis shoot down Houthi missile at naval base"),
    ("MIDDLE EAST", "ISRAEL", "BACK", "Flydubai resumes flights to Israel after 2 months"),
    ("MIDDLE EAST", "ISRAEL", "6 MPs", "Six MPs defect as bid to oust Netanyahu revives"),
    ("ASIA", "INDIA", "6%", "India hikes repo rate half a point to 6%"),
    ("ASIA", "NORTH KOREA", "XI", "Kim returns by train after state visit to China"),
    ("ASIA", "PHILIPPINES", "STAND", "Sara Duterte takes the stand in Manila"),
    ("ASIA", "JAPAN", "62,000", "Nikkei tops 62,000, then turns lower"),
    ("ASIA", "HONG KONG", "GUILTY", "Abby Choi murder: ex-husband and in-laws guilty"),
    ("ASIA", "CHESS", "5-3", "World title Game 9: Sindarov leads 5-3"),
    ("ASIA", "NEPAL", "5,366", "Nepal flood toll reaches 5,366 dead"),
    ("ASIA", "INDIA", "33%", "Lok Sabha passes 33% women's reservation bills"),
    ("ASIA", "OIL", "$92.94", "Brent falls $2.39 to $92.94; WTI $84.36"),
    ("AFRICA", "UGANDA", "KAMPALA", "Kampala bids farewell to singer Chameleone"),
    ("AFRICA", "AFRICA", "CAF", "Hakimi and Chawinga are Africa's Players of 2026"),
    ("AFRICA", "AFRICA", "RETURN", "Young Africans less likely to emigrate, study finds"),
    ("AFRICA", "NIGERIA", "98", "Nigeria promotes 98 senior army officers"),
    ("AFRICA", "GHANA", "SUMMIT", "Ex-president Kenyatta joins Ghana Africa summit"),
    ("OCEANIA", "AUSTRALIA", "HEAT", "Sydney's first big heatwave of the season"),
    ("OCEANIA", "AUSTRALIA", "MISLED", "Woolworths discounts misled shoppers, watchdog finds"),
    ("OCEANIA", "PACIFIC", "RECORD", "Strongest El Nino on record to peak, UN warns"),
    ("TECH", "USA", "SENATE", "Nvidia's Huang grilled in first televised Senate hearing"),
    ("TECH", "MARKETS", "4-YR", "Bitcoin suffers sharpest daily sell-off in four years"),
]

assert len(STORIES) == 40, len(STORIES)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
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


def airmail_stripe(draw, y0, h=16):
    """Red/blue diagonal airmail border stripe across the full width."""
    step = 24
    for x in range(-h, W + h, step):
        draw.polygon([(x, y0), (x + 12, y0), (x + 12 - h, y0 + h),
                      (x - h, y0 + h)], fill=AIR_RED)
        draw.polygon([(x + 12, y0), (x + 24, y0), (x + 24 - h, y0 + h),
                      (x + 12 - h, y0 + h)], fill=AIR_BLUE)
    draw.rectangle([0, y0, W - 1, y0], fill=(255, 255, 255))
    draw.rectangle([0, y0 + h - 1, W - 1, y0 + h - 1], fill=(255, 255, 255))


def draw_stamp(draw, x, y, w, h, region, country, denom, headline, fonts):
    fill, accent = REGIONS[region]
    f_region, f_country, f_head, f_denom = fonts
    # stamp body
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=fill, outline=accent, width=1)
    # perforation: paper-coloured holes punched along the edges
    r = 3
    for px in range(x + 6, x + w - 4, 9):
        draw.ellipse([px - r, y - r, px + r, y + r], fill=PAPER)
        draw.ellipse([px - r, y + h - 1 - r, px + r, y + h - 1 + r], fill=PAPER)
    for py in range(y + 6, y + h - 4, 9):
        draw.ellipse([x - r, py - r, x + r, py + r], fill=PAPER)
        draw.ellipse([x + w - 1 - r, py - r, x + w - 1 + r, py + r], fill=PAPER)
    # denomination pill, top right
    dw = int(draw.textlength(denom, font=f_denom)) + 12
    draw.rounded_rectangle([x + w - 6 - dw, y + 5, x + w - 6, y + 21],
                           radius=7, fill=(255, 255, 255), outline=accent, width=1)
    draw.text((x + w - 6 - dw / 2, y + 6), denom, font=f_denom,
              fill=accent, anchor="ma")
    # region tag, top left
    draw.text((x + 8, y + 6), region, font=f_region, fill=accent)
    # country
    draw.text((x + 8, y + 23), country, font=f_country, fill=INK)
    # headline, up to 3 lines
    lines = wrap(draw, headline, f_head, w - 16)[:3]
    ly = y + 42
    for line in lines:
        draw.text((x + 8, ly), line, font=f_head, fill=INK)
        ly += 15


def draw_postmark(base):
    """Large semi-transparent cancellation postmark across the sheet."""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    cx, cy = 512, 572
    col = (31, 58, 95, 62)
    d.ellipse([cx - 178, cy - 178, cx + 178, cy + 178], outline=col, width=6)
    d.ellipse([cx - 138, cy - 138, cx + 138, cy + 138], outline=col, width=3)
    # circular text: FIRST CLASS * WORLD POST * 4 DEC 2026 *
    ring_text = "FIRST CLASS  *  WORLD POST  *  4 DEC 2026  *  "
    f_ring = font(SANS_B, 26)
    n = len(ring_text)
    for i, ch in enumerate(ring_text):
        ang = -90 + i * (360.0 / n)
        rad = math.radians(ang)
        px = cx + 158 * math.cos(rad)
        py = cy + 158 * math.sin(rad)
        glyph = Image.new("RGBA", (40, 40), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glyph)
        gd.text((20, 20), ch, font=f_ring, fill=(31, 58, 95, 75), anchor="mm")
        glyph = glyph.rotate(-(ang + 90), resample=Image.BICUBIC, center=(20, 20))
        ov.alpha_composite(glyph, (int(px - 20), int(py - 20)))
    # centre text
    f_big = font(SERIF, 46)
    f_small = font(SANS_B, 24)
    d.text((cx, cy - 26), "4 DEC", font=f_big, fill=(31, 58, 95, 70), anchor="mm")
    d.text((cx, cy + 22), "2026", font=f_small, fill=(31, 58, 95, 70), anchor="mm")
    # wavy cancellation lines through the circle
    for k, yoff in enumerate((-52, 0, 52)):
        pts = []
        for xx in range(cx - 178, cx + 179, 6):
            yy = cy + yoff + 7 * math.sin((xx - cx) / 34.0 + k)
            pts.append((xx, yy))
        d.line(pts, fill=(31, 58, 95, 55), width=3)
    return Image.alpha_composite(base.convert("RGBA"), ov).convert("RGB")


def main():
    rng = random.Random(20261204)
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    # paper speckle
    for _ in range(2600):
        x = rng.randrange(W)
        y = rng.randrange(H)
        v = rng.choice([(232, 222, 198), (250, 244, 230)])
        draw.point((x, y), fill=v)

    airmail_stripe(draw, 0)
    airmail_stripe(draw, H - 16)

    # masthead
    f_title = font(SERIF, 60)
    f_sub = font(SANS_B, 21)
    draw.text((W // 2, 30), "FIRST CLASS", font=f_title, fill=RED, anchor="ma")
    # letterspaced subtitle
    sub = "T H E   W O R L D   B Y   P O S T"
    draw.text((W // 2, 96), sub, font=f_sub, fill=NAVY, anchor="ma")

    # date band
    draw.rectangle([16, 124, W - 17, 156], fill=NAVY)
    f_date = font(SANS_B, 24)
    draw.text((W // 2, 130), "FRIDAY  4  DECEMBER  2026", font=f_date,
              fill=(255, 255, 255), anchor="ma")
    f_note = font(SANS_B, 13)
    draw.text((W // 2, 162), "40 STORIES  •  6 CONTINENTS  •  ALL REPORTED ON THIS DAY",
              font=f_note, fill=NAVY, anchor="ma")

    # stamp grid: 5 cols x 8 rows
    fonts = (font(SANS_B, 10), font(SANS_B, 13),
             font(SANS, 12), font(SANS_B, 11))
    gx, gy = 16, 182
    sw, sh = 192, 92
    gapx, gapy = 8, 4
    for i, (region, country, denom, headline) in enumerate(STORIES):
        col, row = i % 5, i // 5
        x = gx + col * (sw + gapx)
        y = gy + row * (sh + gapy)
        draw_stamp(draw, x, y, sw, sh, region, country, denom, headline, fonts)

    # footer
    f_foot = font(SANS, 11)
    draw.text((W // 2, 954), "Postmarked 4 DEC 2026  —  every story reported Friday 4 December 2026",
              font=f_foot, fill=NAVY, anchor="ma")
    draw.text((W // 2, 972), "Sources: Reuters  •  AP  •  BBC  •  The Guardian  •  The Hindu BusinessLine",
              font=f_foot, fill=(90, 90, 90), anchor="ma")

    img = draw_postmark(img)
    img.save(OUT, format="PNG")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
