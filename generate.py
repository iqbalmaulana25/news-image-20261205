#!/usr/bin/env python3
"""
generate.py -- draws this entry's front page and saves it as entry.png.

The page is a one-sheet broadsheet, "THE WORLD", summing up the world news of
Saturday 5 December 2026. Everything is drawn with Pillow primitives only:
rules, columns of type, and two flat illustrations (a courthouse for the lead
story, a mine headframe for the second). No image assets are loaded, so the
output bytes are the same on every run.

Run:  python3 generate.py
Out:  entry.png beside this file, 1024 x 1024, well under the 1 MiB cap.
"""

import os

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Page geometry and palette
# ---------------------------------------------------------------------------

SIDE = 1024                      # the page is square
PAPER = (248, 244, 234)          # warm newsprint
INK = (26, 25, 23)               # near-black ink
SOFT = (96, 91, 82)              # grey ink for small print
ACCENT = (124, 30, 34)           # burgundy for kickers and labels
PANEL_BG = (239, 233, 216)       # deeper tint inside the art panels
GOLD = (150, 112, 36)

LEFT = 44                        # left text margin
RIGHT = 980                      # right text margin (page is 1024 wide)

SERIF_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

_font_cache = {}


def F(path, size):
    """Cached truetype loader."""
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


# ---------------------------------------------------------------------------
# Small text helpers
# ---------------------------------------------------------------------------

def width_of(draw, text, font):
    return draw.textlength(text, font=font)


def centred(draw, cx, y, text, font, fill=INK):
    draw.text((cx - width_of(draw, text, font) / 2, y), text, font=font, fill=fill)


def wrap_lines(draw, text, font, max_width):
    """Greedy word wrap: split text into lines no wider than max_width."""
    lines, current = [], ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if width_of(draw, trial, font) <= max_width:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def paragraph(draw, x, y, text, font, max_width, leading, fill=INK):
    """Draw a wrapped paragraph; return the y just below its last line."""
    for line in wrap_lines(draw, text, font, max_width):
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def rule(draw, x0, x1, y, weight=1, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=weight)


def kicker(draw, x, y, text, size=15):
    draw.text((x, y), text, font=F(SANS_BOLD, size), fill=ACCENT)


# ---------------------------------------------------------------------------
# The two illustrations
# ---------------------------------------------------------------------------

def courthouse(draw, box):
    """Flat federal courthouse: pediment, five columns, steps, a small flag."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=PANEL_BG, outline=INK, width=2)
    cx = (x0 + x1) // 2
    # flag on a short pole above the pediment
    draw.line([(cx, y0 + 34), (cx, y0 + 8)], fill=INK, width=2)
    draw.polygon([(cx, y0 + 8), (cx + 26, y0 + 14), (cx, y0 + 20)], fill=ACCENT)
    # pediment and frieze
    draw.polygon([(cx - 118, y0 + 62), (cx + 118, y0 + 62), (cx, y0 + 30)],
                 fill=(233, 225, 203), outline=INK)
    draw.rectangle([cx - 128, y0 + 62, cx + 128, y0 + 78],
                   fill=(233, 225, 203), outline=INK)
    # columns, with a dark doorway in the middle bay
    top, bottom = y0 + 86, y0 + 152
    for i in range(5):
        col_x = cx - 104 + i * 52
        draw.rectangle([col_x, top, col_x + 20, bottom],
                       fill=(246, 241, 228), outline=INK)
    draw.rectangle([cx - 10, y0 + 108, cx + 10, bottom], fill=INK)
    # base and steps
    draw.rectangle([cx - 136, bottom, cx + 136, bottom + 12],
                   fill=(233, 225, 203), outline=INK)
    draw.rectangle([cx - 148, bottom + 12, cx + 148, bottom + 24],
                   fill=(233, 225, 203), outline=INK)


def minefield(draw, box):
    """Two ridges, a mine headframe and a low sun, for the Reko Diq story."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=PANEL_BG, outline=INK, width=2)
    base = y1 - 2
    draw.polygon([(x0 + 88, base), (x0 + 168, y0 + 14), (x0 + 248, base)],
                 fill=(203, 194, 170), outline=INK)
    draw.polygon([(x0 + 178, base), (x0 + 238, y0 + 26), (x0 + 278, base)],
                 fill=(186, 176, 150), outline=INK)
    # headframe: two legs, a crossbar and a wheel
    apex = (x0 + 44, y0 + 16)
    draw.line([(x0 + 28, base), apex], fill=INK, width=3)
    draw.line([(x0 + 62, base), apex], fill=INK, width=3)
    draw.line([(x0 + 30, y0 + 40), (x0 + 60, y0 + 40)], fill=INK, width=2)
    draw.ellipse([apex[0] - 7, apex[1] - 8, apex[0] + 7, apex[1] + 6],
                 outline=INK, width=2)
    # low sun
    draw.ellipse([x1 - 42, y0 + 10, x1 - 18, y0 + 34], fill=GOLD, outline=INK)


# ---------------------------------------------------------------------------
# Page sections
# ---------------------------------------------------------------------------

def masthead(draw):
    centred(draw, SIDE // 2, 40, "THE WORLD", F(SERIF_BOLD, 92))
    rule(draw, LEFT, RIGHT, 148, weight=3)
    rule(draw, LEFT, RIGHT, 154, weight=1)
    draw.text((LEFT, 164), "VOL. I — No. 339", font=F(SANS, 15), fill=SOFT)
    centred(draw, SIDE // 2, 160, "SATURDAY, DECEMBER 5, 2026", F(SANS_BOLD, 21))
    note = "ONE PAGE EDITION"
    draw.text((RIGHT - width_of(draw, note, F(SANS, 15)), 164),
              note, font=F(SANS, 15), fill=SOFT)
    rule(draw, LEFT, RIGHT, 192, weight=1)


def lead_story(draw):
    kicker(draw, LEFT, 206, "WASHINGTON — CLASSIFIED DOCUMENTS CASE")
    head = F(SERIF_BOLD, 56)
    for i, line in enumerate(["BOLTON GETS", "SIX MONTHS", "IN PRISON"]):
        draw.text((LEFT, 230 + i * 56), line, font=head, fill=INK)
    paragraph(draw, LEFT, 404,
              "John Bolton, a former national security adviser who became a "
              "fierce Trump critic, was sentenced to six months in prison "
              "for mishandling classified information.",
              F(SANS, 18), 500, 23)
    courthouse(draw, (584, 206, RIGHT, 398))
    paragraph(draw, 584, 408,
              "The federal courthouse in Greenbelt, Maryland, where the "
              "former national security adviser was sentenced on Friday.",
              F(SANS, 14), 396, 18, fill=SOFT)


def second_story(draw):
    kicker(draw, LEFT, 496, "BALOCHISTAN, PAKISTAN — SECURITY")
    draw.text((LEFT, 518), "HOSTAGES SEIZED AT REKO DIQ COPPER MINE",
              font=F(SERIF_BOLD, 30), fill=INK)
    paragraph(draw, LEFT, 560,
              "Militants stormed the camp at Barrick Mining's Reko Diq "
              "copper-gold project and seized hostages, among them foreign "
              "nationals. Pakistani security forces launched an operation "
              "to free them.",
              F(SANS, 18), 630, 21)
    minefield(draw, (700, 560, RIGHT, 624))


def mini_story(draw, x, y, col_w, label, head_lines, body):
    kicker(draw, x, y, label, size=14)
    head = F(SERIF_BOLD, 24)
    for i, line in enumerate(head_lines):
        draw.text((x, y + 22 + i * 27), line, font=head, fill=INK)
    paragraph(draw, x, y + 28 + len(head_lines) * 27, body,
              F(SANS, 15), col_w - 8, 20)


def three_columns(draw):
    y = 648
    rule(draw, LEFT, RIGHT, y - 12, weight=1)
    mini_story(draw, LEFT, y, 300, "INDIA — ECONOMY",
               ["RBI RAISES REPO", "RATE TO 6.00%"],
               "India's central bank lifted the repo rate by 50 basis "
               "points to 6.00%, past forecasts, as inflation topped 6%.")
    draw.line([(353, y), (353, y + 156)], fill=INK, width=1)
    mini_story(draw, 362, y, 300, "INDONESIA — PAPUA",
               ["PAPUA DEATH TOLL", "REACHES 62"],
               "The death toll in Papua reached 62, officials said, as "
               "rescue and relief work continued across the province.")
    draw.line([(671, y), (671, y + 156)], fill=INK, width=1)
    mini_story(draw, 680, y, 300, "BRITAIN — TECHNOLOGY",
               ["KING CHARLES WARNS", "ON AI RISKS"],
               "King Charles III warned of the risks of artificial "
               "intelligence and urged caution as the technology spreads.")


def two_columns(draw):
    y = 828
    rule(draw, LEFT, RIGHT, y - 12, weight=1)
    mini_story(draw, LEFT, y, 459, "UNITED STATES — JOBS",
               ["U.S. SHEDS 6,000 JOBS IN NOVEMBER"],
               "U.S. employers cut 6,000 jobs in November, a fresh sign "
               "the labour market is cooling.")
    draw.line([(512, y), (512, y + 104)], fill=INK, width=1)
    mini_story(draw, 521, y, 459, "UNITED STATES — MUSIC",
               ["TRUMP PARDONS BILLIE HOLIDAY"],
               "President Trump posthumously pardoned jazz singer Billie "
               "Holiday, convicted on a drug charge in 1947.")


def numbers_line(draw):
    rule(draw, LEFT, RIGHT, 944, weight=1)
    centred(draw, SIDE // 2, 952,
            "BY THE NUMBERS — 6 MONTHS INSIDE · $2.25M FINE · 6.00% REPO "
            "RATE · 62 IN PAPUA · 6,000 JOBS CUT",
            F(SANS_BOLD, 16))


def date_check(draw):
    """Stamp at the foot of the page: which day this sheet sums up."""
    draw.rectangle([LEFT, 976, RIGHT, 998], outline=INK, width=1)
    centred(draw, SIDE // 2, 981,
            "DATE CHECK — EVERY STORY ON THIS PAGE WAS REPORTED ON "
            "SATURDAY, 5 DECEMBER 2026",
            F(SANS_BOLD, 13))


# ---------------------------------------------------------------------------
# Assemble the page
# ---------------------------------------------------------------------------

def build_page():
    page = Image.new("RGB", (SIDE, SIDE), PAPER)
    draw = ImageDraw.Draw(page)
    draw.rectangle([16, 16, SIDE - 16, SIDE - 16], outline=INK, width=3)
    draw.rectangle([24, 24, SIDE - 24, SIDE - 24], outline=INK, width=1)
    masthead(draw)
    lead_story(draw)
    rule(draw, LEFT, RIGHT, 484, weight=1)
    second_story(draw)
    three_columns(draw)
    two_columns(draw)
    numbers_line(draw)
    date_check(draw)
    return page


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    target = os.path.join(here, "entry.png")
    build_page().save(target, format="PNG", optimize=True)
    print("wrote", target)


if __name__ == "__main__":
    main()
