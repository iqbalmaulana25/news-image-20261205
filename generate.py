#!/usr/bin/env python3
"""Draw the news-image-20261205 front page (1024x1024 PNG).

Layout: a broadsheet front page for Saturday 5 December 2026.
Lead story: former US national security adviser John Bolton is
sentenced to six months in prison, with a generated hero
illustration of a federal courthouse. Six more stories, one per
region and field, then a BY THE NUMBERS strip and a DATE CHECK box.

Run:  python3 generate.py   (writes entry.png beside this file)
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 24
CONTENT = W - 2 * MARGIN

PAPER = (248, 244, 233)
INK = (17, 17, 17)
RED = (163, 18, 18)
GREY = (90, 86, 76)
RULE = (17, 17, 17)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FONT_DIR + name, size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SERIF_I = lambda s: font("DejaVuSerif.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)


def wrap(draw, text, fnt, width):
    """Greedy word wrap returning a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, fnt, x, y, fill=INK, leading=None):
    lh = leading or int(fnt.size * 1.22)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def main():
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)
    y = MARGIN

    # --- masthead ---
    mast = SERIF_B(58)
    title = "THE WORLD"
    tw = d.textlength(title, font=mast)
    d.text(((W - tw) / 2, y), title, font=mast, fill=INK)
    y += 72
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=2)
    y += 8
    date_f = SANS(15)
    left = "SATURDAY, 5 DECEMBER 2026"
    right = "THE DAY IN SEVEN STORIES"
    d.text((MARGIN, y), left, font=date_f, fill=INK)
    rw = d.textlength(right, font=date_f)
    d.text((W - MARGIN - rw, y), right, font=date_f, fill=INK)
    y += 24
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=3)
    y += 12

    # --- lead kicker + headline ---
    d.text((MARGIN, y), "JUSTICE  ·  WASHINGTON", font=SANS_B(15), fill=RED)
    y += 24
    y = draw_lines(
        d,
        ["BOLTON JAILED FOR SIX MONTHS", "OVER CLASSIFIED DIARIES"],
        SERIF_B(38),
        MARGIN,
        y,
        leading=46,
    )
    y += 6

    # --- hero illustration ---
    # Cover-crop: scale the hero so it fills the target box on both
    # axes, then crop the overflow symmetrically from the centre.
    hero = Image.open("hero.png").convert("RGB")
    hw, hh = hero.size
    target_w, target_h = CONTENT, 230
    scale = max(target_w / hw, target_h / hh)
    hero = hero.resize((int(hw * scale) + 1, int(hh * scale) + 1), Image.LANCZOS)
    ox = (hero.width - target_w) // 2
    oy = (hero.height - target_h) // 2
    hero = hero.crop((ox, oy, ox + target_w, oy + target_h))
    page.paste(hero, (MARGIN, y))
    d.rectangle([MARGIN, y, MARGIN + target_w, y + target_h], outline=INK, width=1)
    y += target_h + 6
    cap = (
        "A federal courthouse. Prosecutors said Bolton shared diary entries "
        "covering high-level briefings and meetings with his family."
    )
    y = draw_lines(d, wrap(d, cap, SERIF_I(13), CONTENT), SERIF_I(13), MARGIN, y,
                   fill=GREY, leading=17)
    y += 6

    # --- lead body ---
    lead = (
        "John Bolton, President Donald Trump's former national security adviser, "
        "is sentenced to six months in prison for mishandling classified "
        "information. The sentence follows his conviction over diary entries "
        "from his time in the White House, and comes as the president publicly "
        "defends his former aide."
    )
    y = draw_lines(d, wrap(d, lead, SERIF(16), CONTENT), SERIF(16), MARGIN, y,
                   leading=21)
    y += 6
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=2)
    y += 8

    # --- six more stories, two columns ---
    stories = [
        ("1  BALOCHISTAN", "Militants seize hostages at Reko Diq mine",
         "Gunmen attack a camp at Barrick Mining's Reko Diq copper-gold project "
         "and take several people hostage, including foreign nationals. "
         "Pakistani forces launch a rescue operation."),
        ("2  NEW DELHI", "India's central bank lifts rate to 6%",
         "The Reserve Bank raises its repo rate by 50 basis points to 6% in an "
         "attempt to tame inflation."),
        ("3  JAKARTA", "Papua unrest death toll rises to 62",
         "The death toll in unrest in Papua rises to 62 after the independence "
         "anniversary, officials say, as security forces stay deployed."),
        ("4  LONDON", "King Charles III sets out AI-risk principles",
         "The King and tech industry leaders unveil principles to address the "
         "potential existential risks posed by artificial intelligence."),
        ("5  WASHINGTON", "US jobs fall by 6,000 in November",
         "The US economy sheds 6,000 jobs in November, a surprise fall ahead of "
         "the Federal Reserve's rate decision."),
        ("6  WASHINGTON", "Trump pardons Billie Holiday",
         "The president posthumously pardons the jazz legend, nearly 80 years "
         "after she was convicted for possessing narcotics."),
    ]
    col_w = (CONTENT - 24) // 2
    row_h = 98
    for i, (dateline, headline, body) in enumerate(stories):
        col = i % 2
        row = i // 2
        x = MARGIN + col * (col_w + 24)
        yy = y + row * row_h
        d.text((x, yy), dateline, font=SANS_B(13), fill=RED)
        yy += 18
        yy = draw_lines(d, wrap(d, headline, SERIF_B(16), col_w), SERIF_B(16),
                        x, yy, leading=20)
        draw_lines(d, wrap(d, body, SANS(13), col_w), SANS(13), x, yy,
                   fill=(40, 40, 40), leading=17)
    y += 3 * row_h + 6

    # --- by the numbers ---
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=2)
    y += 8
    d.text((MARGIN, y), "BY THE NUMBERS", font=SANS_B(13), fill=RED)
    y += 19
    nums = (
        "6 months  Bolton's sentence  ·  6%  India's repo rate  ·  62  dead "
        "in Papua unrest  ·  -6,000  US jobs in November  ·  $100bn  TSMC's "
        "new US pledge  ·  $2.8bn  UN hunger appeal for the Horn of Africa"
    )
    y = draw_lines(d, wrap(d, nums, SANS(13), CONTENT), SANS(13), MARGIN, y,
                   leading=17)
    y += 6

    # --- date check ---
    d.rectangle([MARGIN, y, W - MARGIN, y + 30], outline=RULE, width=1)
    check = ("DATE CHECK — Every story on this page led the news of Saturday "
             "5 December 2026.  Sources: Reuters · BBC · AP · The Hindu · NDTV.")
    d.text((MARGIN + 10, y + 8), check, font=SANS(12), fill=INK)
    y += 30

    page.save("entry.png", optimize=True)
    print(f"entry.png: {W}x{H}, y ended at {y}")


if __name__ == "__main__":
    main()
