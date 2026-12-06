#!/usr/bin/env python3
"""Draw the front page for Sunday 6 December 2026 world news.

One 1024x1024 PNG, drawn with PIL only: no photos, no network, no fonts
outside DejaVu. Output is deterministic: same input, same bytes.
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

PAPER = (247, 243, 234)
NAVY = (20, 33, 61)
NAVY_LIGHT = (31, 48, 84)
GOLD = (201, 162, 39)
GOLD_DARK = (176, 138, 24)
INK = (24, 24, 24)
GREY = (90, 90, 88)
CARD_BG = (255, 255, 255)
CARD_LINE = (205, 200, 188)
WHITE = (255, 255, 255)
RED = (178, 34, 34)
TEAL = (15, 118, 110)
BLUE = (30, 90, 168)
GREEN = (46, 125, 50)
PURPLE = (106, 62, 158)
ORANGE = (194, 92, 0)
BROWN = (121, 85, 46)
SLATE = (71, 85, 105)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_TITLE = font("DejaVuSans-Bold.ttf", 50)
F_DATE = font("DejaVuSans-Bold.ttf", 58)
F_KICKER = font("DejaVuSans-Bold.ttf", 14)
F_HEAD = font("DejaVuSans-Bold.ttf", 23)
F_SUB = font("DejaVuSans.ttf", 18)
F_TICK = font("DejaVuSans-Bold.ttf", 15)
F_TICK_BODY = font("DejaVuSans.ttf", 15)
F_SRC = font("DejaVuSans.ttf", 13)


def wrap(text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw, cx, y, text, fnt, fill):
    w = fnt.getlength(text)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)
    return y + fnt.size


# ---------------------------------------------------------------- motifs
def motif_target(d, x, y, s, c):
    cx, cy = x + s // 2, y + s // 2
    for r in (s // 2, s // 3, s // 6):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=4)
    d.line([cx - s // 2, cy, cx + s // 2, cy], fill=c, width=3)
    d.line([cx, cy - s // 2, cx, cy + s // 2], fill=c, width=3)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=c)


def motif_mine(d, x, y, s, c):
    # mountain + crossed pickaxe
    d.polygon([(x, y + s), (x + s // 2, y + s // 3), (x + s, y + s)], fill=c)
    d.polygon([(x + s // 4, y + s), (x + s // 2, y + s // 3 + 8),
               (x + 3 * s // 4, y + s)], fill=PAPER)
    d.line([x + 6, y + s - 8, x + s - 6, y + 8], fill=INK, width=4)
    d.line([x + 6, y + 8, x + s - 6, y + s - 8], fill=INK, width=4)


def motif_ship(d, x, y, s, c):
    d.polygon([(x, y + s // 2), (x + s, y + s // 2),
               (x + 5 * s // 6, y + 5 * s // 6), (x + s // 6, y + 5 * s // 6)],
              fill=c)
    d.rectangle([x + s // 2 - 3, y + s // 6, x + s // 2 + 3, y + s // 2], fill=c)
    d.line([x + s // 2, y + s // 6, x + s - 4, y + s // 3], fill=c, width=3)
    d.polygon([(x + s // 2, y + s // 6), (x + s - 4, y + s // 3),
               (x + s // 2, y + s // 3)], fill=RED)
    for i, wy in enumerate((y + s - 8, y + s - 2)):
        d.arc([x, wy - 6, x + s // 2, wy + 6], 0, 180, fill=BLUE, width=3)
        d.arc([x + s // 2, wy - 6, x + s, wy + 6], 0, 180, fill=BLUE, width=3)


def motif_shield(d, x, y, s, c):
    pts = [(x + s // 2, y), (x + s, y + s // 5), (x + s, y + s // 2),
           (x + s // 2, y + s), (x, y + s // 2), (x, y + s // 5)]
    d.polygon(pts, outline=c, width=4)
    d.text((x + s // 2 - 9, y + s // 4), "600", font=font("DejaVuSans-Bold.ttf", 15),
           fill=c)


def motif_globe(d, x, y, s, c):
    cx, cy = x + s // 2, y + s // 2
    r = s // 2 - 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=4)
    d.ellipse([cx - r // 2, cy - r, cx + r // 2, cy + r], outline=c, width=3)
    d.line([cx - r, cy, cx + r, cy], fill=c, width=3)
    d.arc([cx - r, cy - r // 2, cx + r, cy + r // 2], 0, 180, fill=c, width=3)
    d.arc([cx - r, cy - r // 2, cx + r, cy + r // 2], 180, 360, fill=c, width=3)


def motif_screen(d, x, y, s, c):
    d.rectangle([x, y + 4, x + s, y + 3 * s // 4], outline=c, width=4)
    d.line([x + s // 2 - 10, y + 3 * s // 4, x + s // 2 - 10, y + s - 6],
           fill=c, width=4)
    d.line([x + s // 2 - 18, y + s - 6, x + s // 2 + 18, y + s - 6],
           fill=c, width=4)
    d.polygon([(x + s // 2, y + 14), (x + s // 2 + 13, y + 40),
               (x + s // 2 - 13, y + 40)], fill=RED)
    d.text((x + s // 2 - 3, y + 24), "!", font=font("DejaVuSans-Bold.ttf", 16),
           fill=WHITE)


def motif_gavel(d, x, y, s, c):
    # gavel head, tilted 45 degrees, above a sounding block
    d.line([x + 8, y + 34, x + s - 8, y + 12], fill=c, width=13)
    d.line([x + 8, y + 34, x + s - 8, y + 12], fill=INK, width=2)
    d.line([x + s // 2 + 2, y + 26, x + s - 12, y + s - 14], fill=INK, width=5)
    d.rectangle([x + 6, y + s - 12, x + s - 6, y + s - 6], fill=INK)


def motif_megaphone(d, x, y, s, c):
    d.polygon([(x + 4, y + s // 2 - 8), (x + s - 8, y + 6),
               (x + s - 8, y + s - 6), (x + 4, y + s // 2 + 8)], fill=c)
    d.rectangle([x, y + s // 2 - 8, x + 10, y + s // 2 + 8], fill=INK)
    d.arc([x + s - 16, y + 4, x + s + 8, y + s - 4], 270, 90, fill=c, width=3)
    d.line([x + 14, y + s // 2 + 8, x + 22, y + s - 4], fill=INK, width=4)


MOTIFS = {
    "target": motif_target,
    "mine": motif_mine,
    "ship": motif_ship,
    "shield": motif_shield,
    "globe": motif_globe,
    "screen": motif_screen,
    "gavel": motif_gavel,
    "megaphone": motif_megaphone,
}

CARDS = [
    dict(kicker="UNITED STATES  ·  JUSTICE", color=RED, motif="target",
         head="FORT HOOD SHOOTER EXECUTED BY FIRING SQUAD",
         sub="Nidal Hasan, who killed 13 people in 2009, is put to death — "
             "the first U.S. military execution since 1961."),
    dict(kicker="PAKISTAN  ·  ATTACK", color=ORANGE, motif="mine",
         head="8 HOSTAGES KILLED IN MINE ATTACK",
         sub="Militants storm Barrick's Reko Diq mine in "
             "Balochistan; all 7 gunmen killed. Three dead are "
             "foreign staff."),
    dict(kicker="RED SEA  ·  ESCALATION", color=TEAL, motif="ship",
         head="SAUDI HITS BACK AS HOUTHIS THREATEN RIYADH",
         sub="“Decisive military response” after a Houthi missile hit a Red "
             "Sea port pier; Houthis warn Riyadh."),
    dict(kicker="UKRAINE  ·  DOHA FORUM", color=BLUE, motif="shield",
         head="MI6: 600,000+ RUSSIAN TROOPS KILLED",
         sub="Spy chief Metreweli: 1.6 million Russian casualties in all, "
             "50,000 a month; Russia took just 0.3% of Ukraine this year."),
    dict(kicker="QATAR  ·  DIPLOMACY", color=PURPLE, motif="globe",
         head="DOHA FORUM: 126 NATIONS TALK TRUST",
         sub="6,750 leaders gather for day two of the Doha Forum; the UN "
             "chief says the Strait of Hormuz could reopen."),
    dict(kicker="GREECE  ·  CYBER-ATTACK", color=SLATE, motif="screen",
         head="GREECE'S TAX WEBSITE KNOCKED OFFLINE",
         sub="Government systems hit by a cyber-attack; officials are "
             "investigating the extent and the origin of the hack."),
    dict(kicker="UNITED STATES  ·  COURTS", color=BROWN, motif="gavel",
         head="MANGIONE LAWYERS SEEK 25-YEAR MAXIMUM",
         sub="Luigi Mangione, who pleaded guilty to murdering a health-care "
             "CEO, tells the judge: “I am not a hero.”"),
    dict(kicker="LEBANON  ·  POLITICS", color=GREEN, motif="megaphone",
         head="HEZBOLLAH LAUNCHES POLITICAL MOVEMENT",
         sub="The group says it will defend its existence through politics "
             "after days of protests by its supporters."),
]

TICKER = [
    "Trump renames a California forest for John Wayne",
    "Jennifer Hudson sings for the Pope at the Vatican",
    "OpenAI & Anthropic flag flaws in internet cryptography",
    "China tested a satellite missile interceptor",
]


def draw_card(d, x, y, w, h, card):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=CARD_LINE, width=2)
    d.rectangle([x, y, x + w, y + 6], fill=card["color"])
    pad = 14
    tx = x + pad
    ty = y + 16
    d.text((tx, ty), card["kicker"], font=F_KICKER, fill=card["color"])
    ty += 24
    # motif top-right
    ms = 54
    MOTIFS[card["motif"]](d, x + w - ms - 12, y + 14, ms, card["color"])
    text_w = w - pad * 2 - ms - 8
    head_lines = wrap(card["head"], F_HEAD, text_w)
    for line in head_lines:
        d.text((tx, ty), line, font=F_HEAD, fill=INK)
        ty += 28
    ty += 4
    sub_lines = wrap(card["sub"], F_SUB, w - pad * 2)
    for line in sub_lines:
        d.text((tx, ty), line, font=F_SUB, fill=(60, 60, 60))
        ty += 23


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 152], fill=NAVY)
    d.rectangle([0, 152, W, 158], fill=GOLD)
    draw_centered(d, W // 2, 12, "THE WORLD IN ONE PICTURE", F_TITLE, WHITE)
    draw_centered(d, W // 2, 76, "SUNDAY 6 DECEMBER 2026", F_DATE, GOLD)
    d.line([16, 146, W - 16, 146], fill=GOLD_DARK, width=1)

    # ---- cards: 2 cols x 4 rows ----
    margin = 16
    gap = 8
    cw = (W - 2 * margin - gap) // 2
    ch = 180
    y0 = 170
    for i, card in enumerate(CARDS):
        cx = margin + (i % 2) * (cw + gap)
        cy = y0 + (i // 2) * (ch + gap)
        draw_card(d, cx, cy, cw, ch, card)

    # ---- ticker ----
    ty0 = y0 + 4 * ch + 3 * gap + 8  # 906
    d.rectangle([0, ty0, W, ty0 + 56], fill=NAVY_LIGHT)
    label = "ALSO TODAY  "
    lx = 16
    d.text((lx, ty0 + 18), label, font=F_TICK, fill=GOLD)
    lx += F_TICK.getlength(label)
    # join items with a gold dot; wrap to at most 2 lines
    body = "   •   ".join(TICKER)
    lines = wrap(body, F_TICK_BODY, W - lx - 16)
    assert len(lines) <= 2, f"ticker needs {len(lines)} lines"
    for j, line in enumerate(lines):
        d.text((lx, ty0 + 6 + j * 24), line, font=F_TICK_BODY, fill=WHITE)

    # ---- sources ----
    sy = ty0 + 56 + 8
    src = ("Sources: BBC · Reuters · AP · CNN · SCMP · WSJ  —  "
           "Sunday 6 December 2026")
    draw_centered(d, W // 2, sy, src, F_SRC, GREY)

    img.save(out_path, format="PNG", optimize=True)
    data = open(out_path, "rb").read()
    print(f"wrote {out_path}: {len(data)} bytes, "
          f"sha256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
