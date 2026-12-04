"""Draw the front page for Thursday 3 December 2026.

A flat editorial newspaper front page, 1024x1024, drawn with Pillow only.
No network, no randomness: running it twice writes identical bytes.

Run: python3 draw_frontpage.py  -> writes entry.png next to this file.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 244, 235)
INK = (24, 24, 24)
NAVY = (19, 32, 60)
GOLD = (198, 160, 38)
RED = (178, 31, 43)
SKY = (158, 186, 208)
STEEL = (112, 120, 130)
DARK = (70, 74, 82)
CREAM = (233, 227, 211)
ORANGE = (214, 110, 40)
SMOKE = (120, 122, 126)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def shrink_to_fit(path, text, max_w, start, floor=10):
    """Largest size at or below start whose text fits max_w."""
    size = start
    while size > floor:
        f = font(path, size)
        if f.getlength(text) <= max_w:
            return f
        size -= 1
    return font(path, floor)


def wrap_lines(text, f, max_w):
    """Word-wrap text to lines that each fit max_w at font f."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if f.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, lines, x, y, f, fill, leading):
    for line in lines:
        d.text((x, y), line, font=f, fill=fill)
        y += leading
    return y


def kicker(d, x, y, label, color=RED):
    f = font(SANS_B, 15)
    d.text((x, y), label, font=f, fill=color)
    return y + 22


def panel(d, x0, y0, x1, y1, outline=NAVY, width=2):
    d.rectangle([x0, y0, x1, y1], outline=outline, width=width)


def kyiv_scene(d, x0, y0, x1, y1):
    """Stylised mall facade after the strike: smoke, fire, rescue."""
    d.rectangle([x0, y0, x1, y1], fill=SKY)
    # Distant skyline.
    d.rectangle([x0 + 30, y0 + 120, x0 + 120, y0 + 230], fill=(140, 152, 164))
    d.rectangle([x0 + 440, y0 + 100, x0 + 520, y0 + 230], fill=(140, 152, 164))
    # Smoke plume rising from the damaged centre.
    cx = (x0 + x1) // 2
    for i, (dx, dy, r) in enumerate([(0, 0, 46), (-28, -38, 38), (26, -70, 34),
                                    (-8, -104, 30), (16, -132, 24)]):
        shade = 120 - i * 6
        d.ellipse([cx + dx - r, y0 + 150 + dy - r, cx + dx + r,
                   y0 + 150 + dy + r], fill=(shade, shade + 2, shade + 4))
    # Mall block.
    d.rectangle([x0 + 14, y0 + 190, x1 - 14, y1 - 34], fill=STEEL)
    d.rectangle([x0 + 14, y0 + 190, x1 - 14, y0 + 202], fill=DARK)
    # Shopfront windows: most lit, a few dark and broken.
    for row in range(2):
        for col in range(9):
            wx = x0 + 34 + col * 58
            wy = y0 + 216 + row * 44
            lit = (col, row) not in [(4, 0), (5, 0), (4, 1)]
            d.rectangle([wx, wy, wx + 44, wy + 30],
                        fill=(232, 214, 150) if lit else (30, 30, 34))
            if not lit:
                d.line([wx, wy, wx + 44, wy + 30], fill=(200, 200, 200), width=2)
                d.line([wx + 44, wy, wx, wy + 30], fill=(200, 200, 200), width=2)
    # Fire glow at the damaged centre.
    d.ellipse([cx - 52, y0 + 196, cx + 52, y0 + 268], fill=ORANGE)
    d.ellipse([cx - 30, y0 + 214, cx + 30, y0 + 268], fill=(232, 60, 40))
    d.ellipse([cx - 14, y0 + 232, cx + 14, y0 + 268], fill=(250, 210, 90))
    # Street and rescue figures.
    d.rectangle([x0, y1 - 34, x1, y1], fill=(52, 54, 60))
    d.rectangle([x0 + 24, y1 - 30, x0 + 120, y1 - 6], fill=(240, 240, 238))
    d.rectangle([x0 + 24, y1 - 30, x0 + 120, y1 - 20], fill=RED)
    for px, col in [(180, (240, 200, 40)), (212, (240, 130, 40)),
                    (244, (240, 200, 40)), (420, (240, 200, 40))]:
        d.ellipse([x0 + px, y1 - 28, x0 + px + 9, y1 - 19], fill=(232, 190, 160))
        d.rectangle([x0 + px - 2, y1 - 19, x0 + px + 11, y1 - 2], fill=col)
    # Metro sign: Obolon is a metro hub.
    d.rectangle([x1 - 52, y1 - 32, x1 - 18, y1 - 4], fill=NAVY)
    d.text((x1 - 44, y1 - 32), "M", font=font(SANS_B, 20), fill=(255, 255, 255))


def thermometer(d, x, y, h=150):
    """Red thermometer beside a small globe."""
    d.rectangle([x + 8, y, x + 26, y + h - 26], fill=(226, 226, 220),
                outline=NAVY, width=2)
    d.rectangle([x + 12, y + 52, x + 22, y + h - 30], fill=RED)
    d.ellipse([x - 2, y + h - 40, x + 36, y + h - 2], fill=RED)
    d.ellipse([x + 8, y + h - 32, x + 26, y + h - 14], fill=(240, 120, 110))
    for i in range(5):
        ty = y + 12 + i * 18
        d.line([x + 26, ty, x + 36, ty], fill=NAVY, width=2)
    # Globe.
    gx, gy, gr = x + 78, y + 52, 42
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(70, 130, 180))
    d.ellipse([gx - 26, gy - 34, gx + 2, gy - 6], fill=(90, 170, 90))
    d.ellipse([gx - 6, gy + 4, gx + 30, gy + 34], fill=(90, 170, 90))
    d.ellipse([gx + 8, gy - 40, gx + 34, gy - 18], fill=(120, 190, 110))


def parliament(d, x, y):
    """Parliament dome with columns and a tricolour strip."""
    d.polygon([(x + 8, y + 66), (x + 8, y + 34), (x + 58, y + 6),
               (x + 108, y + 34), (x + 108, y + 66)], fill=(214, 178, 90))
    d.rectangle([x + 52, y - 6, x + 64, y + 10], fill=GOLD)
    for i in range(5):
        cx = x + 14 + i * 20
        d.rectangle([cx, y + 70, cx + 10, y + 108], fill=(210, 204, 188),
                    outline=NAVY, width=1)
    d.rectangle([x + 4, y + 108, x + 112, y + 116], fill=NAVY)
    for i, col in enumerate([(230, 130, 40), (240, 240, 235), (30, 140, 70)]):
        d.rectangle([x + 4, y + 122 + i * 9, x + 112, y + 130 + i * 9], fill=col)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 28  # side margin

    # ---- Masthead -------------------------------------------------------
    name = font(SERIF_B, 54)
    d.text(((W - name.getlength("THE WORLD IN ONE PAGE")) / 2, 12),
           "THE WORLD IN ONE PAGE", font=name, fill=NAVY)
    d.line([MX, 82, W - MX, 82], fill=NAVY, width=2)
    small = font(SANS_B, 16)
    d.text((MX, 88), "THURSDAY 3 DECEMBER 2026", font=small, fill=INK)
    mid = "WORLD NEWS IN ONE IMAGE"
    d.text(((W - small.getlength(mid)) / 2, 88), mid, font=small, fill=RED)
    right = "18 STORIES"
    d.text((W - MX - small.getlength(right), 88), right, font=small, fill=INK)
    d.line([MX, 108, W - MX, 108], fill=NAVY, width=3)
    d.line([MX, 112, W - MX, 112], fill=GOLD, width=1)

    # ---- Lead: Kyiv ------------------------------------------------------
    LY0, LY1 = 120, 464
    panel(d, MX, LY0, W - MX, LY1)
    ax0, ay0, ax1, ay1 = MX + 4, LY0 + 4, MX + 580, LY1 - 4
    kyiv_scene(d, ax0, ay0, ax1, ay1)
    tx = MX + 596
    tw = W - MX - tx - 12
    y = kicker(d, tx, LY0 + 16, "KYIV  •  WAR")
    head_f = shrink_to_fit(SERIF_B, "KYIV MALL,", tw, 40)
    head_size = head_f.size
    y = draw_lines(d, ["DRONE HITS", "KYIV MALL,", "4 KILLED"], tx, y,
                   font(SERIF_B, head_size), INK, head_size + 4)
    y += 6
    d.line([tx, y, tx + 64, y], fill=RED, width=4)
    y += 10
    deck = font(SANS, 18)
    deck_lines = wrap_lines(
        "A Russian drone struck the Oasis mall in Obolon minutes after an "
        "all-clear. 30+ were hurt in Kyiv.", deck, tw)
    y = draw_lines(d, deck_lines, tx, y, deck, INK, 23)
    y += 8
    deck2 = font(SANS, 16)
    y = draw_lines(d, wrap_lines(
        "The third straight day of daytime strikes on the capital.",
        deck2, tw), tx, y, deck2, (90, 90, 90), 20)
    y += 8
    fact = font(SANS_B, 17)
    d.text((tx, y), "4 killed  •  30+ hurt", font=fact, fill=RED)

    # ---- Row 2: climate + India -----------------------------------------
    RY0, RY1 = 472, 692
    # Climate, left half.
    panel(d, MX, RY0, 500, RY1)
    y = kicker(d, MX + 14, RY0 + 12, "WORLD  •  CLIMATE")
    thermometer(d, MX + 18, RY0 + 48)
    cx = MX + 178
    cw = 500 - cx - 14
    head = shrink_to_fit(SERIF_B, "NOVEMBER PAST 2°C", cw, 29)
    d.text((cx, y + 4), "NOVEMBER PAST 2°C", font=head, fill=INK)
    d.text((cx, y + 40), "FOR FIRST TIME", font=head, fill=INK)
    dy = y + 82
    dy = draw_lines(d, wrap_lines(
        "November averaged 2.05°C above pre-industrial levels — the first "
        "month ever past 2°C, preliminary Copernicus data.",
        font(SANS, 16), cw), cx, dy, font(SANS, 16), INK, 22)
    # India, right half.
    panel(d, 524, RY0, W - MX, RY1)
    y = kicker(d, 524 + 14, RY0 + 12, "ASIA  •  PARLIAMENT")
    parliament(d, 524 + 18, RY0 + 52)
    ix = 524 + 152
    iw = W - MX - ix - 14
    head = shrink_to_fit(SERIF_B, "INDIA VOTES 850-SEAT", iw, 29)
    d.text((ix, y + 4), "INDIA VOTES 850-SEAT", font=head, fill=INK)
    d.text((ix, y + 40), "HOUSE", font=head, fill=INK)
    dy = y + 82
    dy = draw_lines(d, wrap_lines(
        "Upper house votes 177–65 to let the Lok Sabha grow to 850 seats "
        "before the 2029 elections; states must still ratify.",
        font(SANS, 16), iw), ix, dy, font(SANS, 16), INK, 22)

    # ---- Row 3: jobs, Nvidia, Nepal --------------------------------------
    TY0, TY1 = 700, 868
    thirds = [(MX, 332), (360, 664), (692, W - MX)]
    stories = [
        ("AMERICAS  •  ECONOMY", "CLAIMS LOWEST SINCE 1969",
         "Weekly jobless claims fall to 181,000 — a surprisingly tight "
         "labour market."),
        ("AMERICAS  •  TECH", "HUANG: CHIPS SMUGGLED TO CHINA",
         "Nvidia chief tells the US Senate he believes chips reach China; "
         "vows a probe."),
        ("ASIA  •  DISASTER", "NEPAL LISTS 3,915 MISSING AS DEAD",
         "August glacier floods; 3,292 Nepalis and 623 foreigners."),
    ]
    for (x0, x1), (kick, head_text, deck_text) in zip(thirds, stories):
        panel(d, x0, TY0, x1, TY1)
        d.line([x0 + 2, TY0 + 2, x1 - 2, TY0 + 2], fill=GOLD, width=4)
        y = kicker(d, x0 + 12, TY0 + 12, kick)
        hw = x1 - x0 - 24
        size = 26
        while size > 17:
            f = font(SERIF_B, size)
            if len(wrap_lines(head_text, f, hw)) <= 2:
                break
            size -= 1
        f = font(SERIF_B, size)
        y = draw_lines(d, wrap_lines(head_text, f, hw), x0 + 12, y, f, INK,
                       size + 6)
        y += 6
        draw_lines(d, wrap_lines(deck_text, font(SANS, 15), hw),
                   x0 + 12, y, font(SANS, 15), INK, 20)

    # ---- Also strip -------------------------------------------------------
    SY0, SY1 = 876, 952
    d.rectangle([MX, SY0, W - MX, SY1], fill=NAVY)
    also = font(SANS_B, 15)
    ax = MX + 12
    d.text((ax, SY0 + 8), "ALSO:", font=also, fill=GOLD)
    ax += also.getlength("ALSO:") + 10
    body = font(SANS, 15)
    items = ("Gaza storm floods 67 camps  •  Kim ends China visit  •  "
             "1,700+ flee DR Congo  •  Clipper Earth flyby  •  Strongest "
             "El Niño since 1950 forecast  •  Riyadh debris, 4 hurt  •  "
             "Meta faulted on scam ads  •  Epstein Act II passes  •  "
             "Nobel chair ousted  •  EU curbs Russian visas  •  M5.3 quake "
             "off Mackay  •  Brazil security law")
    aw = W - MX - ax - 12
    draw_lines(d, wrap_lines(items, body, aw), ax, SY0 + 8, body,
               (255, 255, 255), 19)

    # ---- Footer ------------------------------------------------------------
    foot = font(SANS, 14)
    line1 = "Sources: AP, Reuters, ABC, Copernicus, UPI — as reported 3 December 2026"
    d.text(((W - foot.getlength(line1)) / 2, 962), line1, font=foot,
           fill=(90, 90, 90))
    line2 = "Drawn entirely from 3 December reports."
    d.text(((W - foot.getlength(line2)) / 2, 984), line2, font=foot,
           fill=(90, 90, 90))

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG")
    print("wrote %s (%dx%d)" % (out, W, H))


if __name__ == "__main__":
    main()
