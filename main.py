#!/usr/bin/env python3
"""news-image-20261205 — one image summing up Saturday 5 December 2026.

Draws a cream broadsheet front page in the winner format: red kicker and
giant serif date title, a UTC timeline strip, three numbered hero stories,
twelve numbered cards, a world map with numbered pins, two columns of
further headlines, a DATE CHECK box of older news left out on purpose, and
a sources footer. All story text is drawn at run time from the data below;
scene pictures come from assets/ next to this file.

Runs with no network and writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR).
If Pillow is unavailable it falls back to copying the pre-rendered
assets/entry.jpg to the same path (a JPEG is accepted under the .png name).
The output is deterministic: same files, same bytes, every run.
"""

import os
import shutil

try:
    from PIL import Image, ImageDraw, ImageFont
    HAVE_PIL = True
except Exception:  # pragma: no cover - sandbox without Pillow
    HAVE_PIL = False

BASE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

CREAM = (247, 241, 222)
PAPER2 = (236, 225, 195)
INK = (26, 26, 26)
GREY = (90, 83, 72)
RED = (163, 22, 33)
DARKRED = (127, 16, 24)
HAIR = (185, 171, 138)
TINT = (236, 226, 194)
DCFILL = (247, 227, 216)
NAVY = (24, 32, 64)

# ---------------------------------------------------------------- data

KICKER = "THE WORLD'S NEWS OF ONE DAY"
COUNTLINE = "15 STORIES  \u00b7  7 REGIONS  \u00b7  14 FIELDS"
TITLE = "Saturday 5 December 2026"
SUBLINE = ("ALL FROM THIS SATURDAY \u2014 EVERY STORY HAPPENED, OR WAS FIRST "
           "REPORTED, ON 5 DECEMBER 2026")

TIMELINE = [
    ("01:33", "Kyiv attack reported"),
    ("02:04", "NASA: Artemis II result"),
    ("02:47", "Papua toll hits 62"),
    ("08:00", "Gambia polls open"),
    ("12:30", "Chelsea v Liverpool"),
    ("17:00", "Gambia polls close"),
    ("19:00", "Fort Hood firing squad"),
]

HEROES = [
    dict(num=1, img="hero-f16.jpg",
         kicker="MIDDLE EAST \u2014 IRAN WAR",
         head="F-16 down off Oman; drone boat saves pilot",
         sub="Pentagon: likely an Iranian missile. Pilot safe.",
         src="CNN \u00b7 WSJ \u00b7 Reuters \u00b7 AP"),
    dict(num=2, img="hero-btc.jpg",
         kicker="GLOBAL \u2014 MARKETS",
         head="Bitcoin crashes below $50,000",
         sub="First time since Aug 2024; fear index at 4, lowest ever.",
         src="WSJ \u00b7 Investopedia \u00b7 NY Post"),
    dict(num=3, img="hero-orion.jpg",
         kicker="SPACE \u2014 SCIENCE",
         head="Orion's trackers: 12 teams followed it round the Moon",
         sub="NASA: 12 of 34 groups tracked it all the way round.",
         src="NASA"),
]

# num, kicker, headline, tag, source, scene (generated jpg or drawn key)
CARDS = [
    dict(num=4, kicker="EUROPE \u2014 UKRAINE WAR",
         head="Russian missiles hit Kyiv again; 2 dead, 12 hurt",
         tag="CONFIRMED", src="Reuters", img="card-kyiv.jpg"),
    dict(num=5, kicker="EUROPE \u2014 RUSSIA",
         head="Blast kills 5 at Sarov nuclear-weapons site",
         tag="CONFIRMED", src="WSJ \u00b7 CNN", img="card-sarov.jpg"),
    dict(num=6, kicker="MIDDLE EAST \u2014 DEFENCE",
         head="Riyadh downs Houthi ballistic missile",
         tag="CONFIRMED", src="Reuters", img="card-riyadh.jpg"),
    dict(num=7, kicker="ASIA \u2014 UNREST",
         head="Papua toll hits 62 as riots spread",
         tag="CONFIRMED", src="AP \u00b7 Amnesty", img="card-papua.jpg"),
    dict(num=8, kicker="AFRICA \u2014 ELECTION",
         head="Gambia votes; Barrow seeks third term",
         tag="REPORTED", src="IEC", img="card-gambia.jpg"),
    dict(num=9, kicker="N. AMERICA \u2014 JUSTICE",
         head="Fort Hood firing squad set for 1 p.m. today",
         tag="CONFIRMED", src="Reuters", img="card-forthood.jpg"),
    dict(num=10, kicker="N. AMERICA \u2014 ECONOMY",
         head="Payrolls fall 6,000; Dow slides 396",
         tag="CONFIRMED", src="BLS \u00b7 Reuters", scene="payrolls"),
    dict(num=11, kicker="N. AMERICA \u2014 TECH",
         head="OpenAI revenue miss sinks chip stocks",
         tag="REPORTED", src="WSJ", scene="chip"),
    dict(num=12, kicker="S. AMERICA \u2014 POLITICS",
         head="Gonz\u00e1lez returns to Venezuela from exile",
         tag="CONFIRMED", src="Guardian \u00b7 BBC", scene="venezuela"),
    dict(num=13, kicker="GLOBAL \u2014 CLIMATE",
         head="COP31: \u2018tangible progress\u2019 despite no deal",
         tag="REPORTED", src="Anadolu", scene="globe"),
    dict(num=14, kicker="EUROPE \u2014 SPORT",
         head="City end winless run; Newcastle sink United",
         tag="CONFIRMED", src="Premier League", scene="football"),
    dict(num=15, kicker="OCEANIA \u2014 SPORT",
         head="Australia v New Zealand for Oceania U15 crowns",
         tag="CONFIRMED", src="FIBA", scene="basketball"),
]

# story number -> (x, y) fraction of the map picture
PINS = [
    (1, 0.675, 0.363), (4, 0.585, 0.185), (5, 0.635, 0.105),
    (6, 0.630, 0.450), (7, 0.855, 0.654), (8, 0.472, 0.533),
    (9, 0.215, 0.460), (10, 0.245, 0.339), (12, 0.315, 0.605),
    (13, 0.615, 0.275), (14, 0.520, 0.081), (15, 0.905, 0.930),
]

DATECHECK = [
    "NSA post-quantum warning \u2014 Wed 2 Dec",
    "Riyadh cruise missile, debris injures 4 \u2014 Thu 3 Dec",
    "Kamchatka M6.8 quake \u2014 Fri 28 Nov",
    "COP31 ends with no main deal \u2014 Sun 22 Nov",
    "Artemis III Moon landing scrapped \u2014 Oct 23",
    "Papua dormitory arson, Kendari \u2014 Tue 1 Dec",
    "F-15E downed over Iran \u2014 Apr 2026",
]
NOTYET = ("Not yet:  Gambia results, due Sun 6 Dec  \u00b7  "
          "Fed decision, due Wed 9 Dec")

LIST_A_HEAD = "AMERICAS \u00b7 AFRICA \u00b7 MIDDLE EAST"
LIST_B_HEAD = "EUROPE \u00b7 ASIA \u00b7 MARKETS"
LIST_A = [
    "Nvidia probes Huang over \u201cI do not recall\u201d \u00d7130",
    "Michigan sentiment jumps to 55.7",
    "Gold rebounds to $3,688 as yields fall",
    "DoorDash says AI used to hack customer data",
    "Venezuela seeks \u201camicable\u201d creditor deal",
    "Citgo sale fight: Gold Reserve bids $12.1bn",
    "Lula presses Mercosur unity in Montevideo",
    "Brazil economy shrinks 0.4% as rates bite",
]
LIST_B = [
    "Kyiv declares day of mourning",
    "Zelensky awaits Pentagon interceptor approval",
    "80+ drones hit Nizhny Novgorod overnight",
    "UK: Burnham says Brexit promise failed",
    "Japan: M4.0 quake off Fukushima, no tsunami",
    "Fear & Greed Index hits 4, lowest ever",
    "Standard Chartered cuts BTC forecast to $60,000",
    "NASA\u2013Italy to share Moon base plans Dec 8",
]
MARKETS = ("Dow 50,760.79  -0.77%  \u00b7  S&P -1.47%  \u00b7  Nasdaq -2.37%  "
           "\u00b7  Gold $3,688  \u00b7  10-yr 5.04%  \u00b7  BTC ~$48,500")

FOOTER = ("Every story here happened, or was first reported, on Saturday "
          "5 December 2026; claims are attributed.  Sources: Reuters, AP, "
          "WSJ, CNN, BLS, NASA, FIBA and others.")


# ---------------------------------------------------------------- fonts

def _load(name, size):
    path = os.path.join(BASE, "assets", "fonts", name)
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def serif(size):
    return _load("LiberationSerif-Bold.ttf", size)


def sans(size):
    return _load("DejaVuSans.ttf", size)


def sansb(size):
    return _load("DejaVuSans-Bold.ttf", size)


# ---------------------------------------------------------------- helpers

def wrap(draw, text, font, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(draw, text, make_font, width, max_lines, start, minimum):
    """Largest font size (start down to minimum) fitting max_lines."""
    for size in range(start, minimum - 1, -1):
        font = make_font(size)
        lines = wrap(draw, text, font, width)
        if len(lines) <= max_lines:
            return font, lines
    font = make_font(minimum)
    return font, wrap(draw, text, font, width)


def badge(draw, x, y, num, r=11):
    draw.ellipse([x - r, y - r, x + r, y + r], fill=RED,
                 outline=(255, 255, 255), width=1)
    f = sansb(13 if num < 10 else 11)
    s = str(num)
    tw = draw.textlength(s, font=f)
    draw.text((x - tw / 2, y - 7 if num < 10 else y - 6), s,
              font=f, fill=(255, 255, 255))


def paste_asset(img, name, box):
    path = os.path.join(BASE, "assets", name)
    pic = Image.open(path).convert("RGB")
    bw, bh = box[2] - box[0], box[3] - box[1]
    ar_t = bw / bh
    w, h = pic.size
    if w / h > ar_t:  # too wide: crop sides
        nw = int(h * ar_t)
        x0 = (w - nw) // 2
        pic = pic.crop((x0, 0, x0 + nw, h))
    elif w / h < ar_t:  # too tall: crop top/bottom
        nh = int(w / ar_t)
        y0 = (h - nh) // 2
        pic = pic.crop((0, y0, w, y0 + nh))
    pic = pic.resize((bw, bh), Image.LANCZOS)
    img.paste(pic, (box[0], box[1]))
    d = ImageDraw.Draw(img)
    d.rectangle(box, outline=HAIR, width=1)
    return d


# ------------------------------------------------------- drawn mini scenes
# Each draws a small flat editorial scene at 2x, then shrinks to 157x70.

def mini_scene(key):
    w, h = 314, 140
    im = Image.new("RGB", (w, h), CREAM)
    d = ImageDraw.Draw(im)
    if key == "payrolls":
        d.rectangle([0, 0, w, h], fill=(232, 222, 190))
        for gy in (30, 65, 100):
            d.line([(14, gy), (w - 14, gy)], fill=(200, 186, 150), width=2)
        bars = [118, 104, 96, 78, 66, 52, 40, 30]
        bw = 26
        for i, bh in enumerate(bars):
            x0 = 22 + i * 34
            d.rectangle([x0, 128 - bh, x0 + bw, 128], fill=(163, 22, 33))
        d.line([(14, 34), (w - 14, 34)], fill=(90, 83, 72), width=3)
        d.ellipse([w - 52, 8, w - 30, 30], fill=(212, 175, 55),
                  outline=(120, 90, 20), width=2)
    elif key == "chip":
        d.rectangle([0, 0, w, h], fill=NAVY)
        for i in range(5):
            d.ellipse([28 + i * 52, 18, 52 + i * 52, 42], fill=(240, 200, 90))
        d.rounded_rectangle([92, 42, 222, 104], radius=10,
                            fill=(60, 72, 110), outline=(240, 200, 90), width=3)
        d.rounded_rectangle([122, 64, 192, 88], radius=4, fill=(240, 200, 90))
        for x in (104, 132, 160, 188, 210):
            d.line([(x, 42), (x, 26)], fill=(200, 200, 200), width=4)
            d.line([(x, 104), (x, 120)], fill=(200, 200, 200), width=4)
    elif key == "venezuela":
        d.rectangle([0, 0, w, 47], fill=(252, 209, 22))
        d.rectangle([0, 47, w, 94], fill=(0, 56, 147))
        d.rectangle([0, 94, w, 140], fill=(206, 17, 38))
        for i in range(8):
            x = 52 + i * 28
            y = 70 + (10 if i in (0, 7) else 0)
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 255, 255))
    elif key == "globe":
        d.rectangle([0, 0, w, h], fill=(28, 90, 96))
        d.ellipse([92, 8, 222, 138], fill=(120, 190, 200),
                  outline=(240, 240, 220), width=3)
        d.ellipse([112, 30, 168, 74], fill=(90, 160, 90))
        d.ellipse([168, 78, 208, 116], fill=(90, 160, 90))
        d.arc([92, 8, 222, 138], 20, 160, fill=(240, 240, 220), width=2)
        d.arc([92, 8, 222, 138], 200, 340, fill=(240, 240, 220), width=2)
        d.line([(92, 73), (222, 73)], fill=(240, 240, 220), width=2)
    elif key == "football":
        d.rectangle([0, 0, w, h], fill=(46, 125, 60))
        d.rectangle([16, 14, w - 16, h - 14], outline=(255, 255, 255), width=3)
        d.line([(w // 2, 14), (w // 2, h - 14)], fill=(255, 255, 255), width=3)
        d.ellipse([w // 2 - 24, h // 2 - 24, w // 2 + 24, h // 2 + 24],
                  outline=(255, 255, 255), width=3)
        d.ellipse([w - 92, h - 62, w - 52, h - 22], fill=(255, 255, 255),
                  outline=(30, 30, 30), width=2)
        d.polygon([(w - 72, h - 52), (w - 62, h - 52), (w - 67, h - 42)],
                  fill=(30, 30, 30))
    elif key == "basketball":
        d.rectangle([0, 0, w, h], fill=(214, 110, 44))
        d.rectangle([16, 14, w - 16, h - 14], outline=(255, 235, 210), width=3)
        d.ellipse([w // 2 - 26, 8, w // 2 + 26, 60], outline=(255, 235, 210),
                  width=3)
        d.ellipse([w - 96, h - 66, w - 48, h - 18], fill=(232, 130, 60),
                  outline=(120, 50, 10), width=2)
        d.arc([w - 96, h - 66, w - 48, h - 18], 10, 170,
              fill=(120, 50, 10), width=2)
        d.line([(w - 72, h - 66), (w - 72, h - 18)], fill=(120, 50, 10),
               width=2)
    return im.resize((157, 70), Image.LANCZOS)


# ---------------------------------------------------------------- build

def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    M = 14
    X1 = W - M

    # outer frame
    d.rectangle([6, 6, W - 7, H - 7], outline=DARKRED, width=2)

    # ---- kicker row
    d.text((M, 12), KICKER, font=sansb(19), fill=RED)
    cw = d.textlength(COUNTLINE, font=sansb(14))
    d.text((X1 - cw, 16), COUNTLINE, font=sansb(14), fill=INK)
    d.line([(M, 36), (X1, 36)], fill=INK, width=2)

    # ---- giant date title
    tf = serif(52)
    tw = d.textlength(TITLE, font=tf)
    d.text(((W - tw) / 2, 40), TITLE, font=tf, fill=INK)
    sf = sans(11)
    sw = d.textlength(SUBLINE, font=sf)
    d.text(((W - sw) / 2, 96), SUBLINE, font=sf, fill=GREY)

    # ---- timeline strip
    ty0, ty1 = 110, 142
    d.rectangle([M, ty0, X1, ty1], fill=TINT, outline=HAIR, width=1)
    d.text((M + 8, ty0 + 4), "THE DAY", font=sansb(12), fill=RED)
    d.text((M + 8, ty0 + 18), "IN UTC", font=sansb(12), fill=RED)
    ex0 = M + 92
    ecol = (X1 - ex0 - 6) // 7
    for i, (t, label) in enumerate(TIMELINE):
        x = ex0 + i * ecol + 4
        d.text((x, ty0 + 3), t, font=sansb(12), fill=RED)
        f, lines = fit(d, label, sans, ecol - 8, 1, 10, 9)
        d.text((x, ty0 + 18), lines[0], font=f, fill=INK)
    d.line([(M, ty1 + 4), (X1, ty1 + 4)], fill=INK, width=1)

    # ---- heroes
    hy0, hy1 = 150, 324
    hw = 322
    hx = [M, M + hw + 15, M + 2 * (hw + 15)]
    for hero, x in zip(HEROES, hx):
        paste_asset(img, hero["img"], (x, hy0, x + hw, hy0 + 104))
        d = ImageDraw.Draw(img)
        badge(d, x + 16, hy0 + 16, hero["num"], r=12)
        ty = hy0 + 110
        d.text((x, ty), hero["kicker"], font=sansb(11), fill=RED)
        f, lines = fit(d, hero["head"], serif, hw, 2, 16, 13)
        for j, ln in enumerate(lines):
            d.text((x, ty + 15 + j * 17), ln, font=f, fill=INK)
        sf, slines = fit(d, hero["sub"], sans, hw, 1, 11, 10)
        d.text((x, ty + 52), slines[0], font=sf, fill=GREY)
        d.text((x, ty + 66), hero["src"], font=sans(10),
               fill=GREY)

    # ---- twelve cards, two rows of six
    cy0 = 338
    ch = 130
    cgap = 6
    cw = 157
    cstep = 167
    for row in range(2):
        y0 = cy0 + row * (ch + cgap)
        for col in range(6):
            card = CARDS[row * 6 + col]
            x = M + col * cstep
            if "img" in card:
                paste_asset(img, card["img"], (x, y0, x + cw, y0 + 70))
            else:
                img.paste(mini_scene(card["scene"]), (x, y0))
                d = ImageDraw.Draw(img)
                d.rectangle([x, y0, x + cw - 1, y0 + 69], outline=HAIR,
                            width=1)
            d = ImageDraw.Draw(img)
            badge(d, x + 13, y0 + 13, card["num"], r=10)
            ty = y0 + 74
            d.text((x, ty), card["kicker"], font=sansb(9), fill=RED)
            f, lines = fit(d, card["head"], serif, cw, 2, 12, 10)
            for j, ln in enumerate(lines):
                d.text((x, ty + 12 + j * 14), ln, font=f, fill=INK)
            tagy = ty + 12 + 2 * 14 + 2
            tag = card["tag"]
            d.text((x, tagy), tag,
                   font=sansb(9), fill=RED if tag == "CONFIRMED" else INK)
            tw = d.textlength(tag + " ", font=sansb(9))
            d.text((x + tw, tagy), "\u2014 " + card["src"], font=sans(9),
                   fill=GREY)

    # ---- bottom section
    by0 = 606
    # left column: map + date check
    lx, lw = M, 494
    d.text((lx, by0), "WHERE IT HAPPENED", font=sansb(13), fill=INK)
    d.line([(lx, by0 + 18), (lx + lw, by0 + 18)], fill=INK, width=1)
    map_box = (lx, by0 + 24, lx + lw, by0 + 24 + 204)
    paste_asset(img, "map-world.jpg", map_box)
    d = ImageDraw.Draw(img)
    mx0, my0, mx1, my1 = map_box
    for num, fx, fy in PINS:
        px = mx0 + fx * (mx1 - mx0)
        py = my0 + fy * (my1 - my0)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        f = sansb(9 if num < 10 else 8)
        s = str(num)
        tw = d.textlength(s, font=f)
        d.text((px - tw / 2, py - 5), s, font=f, fill=(255, 255, 255))

    # date check box
    dy0, dy1 = by0 + 240, by0 + 380
    d.rectangle([lx, dy0, lx + lw, dy1], fill=DCFILL, outline=RED, width=2)
    d.text((lx + 10, dy0 + 7), "DATE CHECK \u2014 LEFT OUT ON PURPOSE",
           font=sansb(12), fill=RED)
    yy = dy0 + 26
    for item in DATECHECK:
        d.text((lx + 10, yy), "\u2014  " + item, font=sans(10), fill=INK)
        yy += 13
    d.text((lx + 10, yy + 2), NOTYET, font=sansb(10), fill=DARKRED)

    # right column: more headlines + markets
    rx, rw = 522, 488
    d.text((rx, by0), "ALSO ON SATURDAY", font=sansb(13), fill=INK)
    d.line([(rx, by0 + 18), (rx + rw, by0 + 18)], fill=INK, width=1)
    colw = 239
    for head, items, cx in ((LIST_A_HEAD, LIST_A, rx),
                            (LIST_B_HEAD, LIST_B, rx + colw + 10)):
        d.text((cx, by0 + 26), head, font=sansb(10), fill=RED)
        yy = by0 + 42
        for item in items:
            d.rectangle([cx, yy + 4, cx + 5, yy + 9], fill=RED)
            f, lines = fit(d, item, sans, colw - 12, 2, 11, 10)
            for j, ln in enumerate(lines):
                d.text((cx + 10, yy + j * 13), ln, font=f, fill=INK)
            yy += 2 * 13 + 6
    my = by0 + 42 + 8 * 32 + 8
    d.line([(rx, my), (rx + rw, my)], fill=HAIR, width=1)
    d.text((rx, my + 6), "MARKETS AT THE CLOSE", font=sansb(11), fill=RED)
    f, lines = fit(d, MARKETS, sans, rw, 2, 11, 10)
    for j, ln in enumerate(lines):
        d.text((rx, my + 22 + j * 13), ln, font=f, fill=INK)

    # ---- footer
    ff = sans(10)
    fw = d.textlength(FOOTER, font=ff)
    d.text(((W - fw) / 2, 994), FOOTER, font=ff, fill=GREY)
    return img


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    target = os.path.join(outdir, "entry.png")
    if HAVE_PIL:
        build().save(target, format="PNG", optimize=True)
    else:
        shutil.copyfile(os.path.join(BASE, "assets", "entry.jpg"), target)


if __name__ == "__main__":
    main()
