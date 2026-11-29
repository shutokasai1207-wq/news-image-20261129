#!/usr/bin/env python3
"""Draw the front page of 'The World in One Page' for Sunday 29 November 2026.

A single 1024x1024 PNG, drawn from scratch with Pillow. No network, no
timestamps, no randomness: running this script twice writes identical bytes.
"""

from PIL import Image, ImageDraw, ImageFont

PAGE = 1024
MARGIN = 34
CONTENT = PAGE - 2 * MARGIN  # 956

PAPER = (247, 243, 234)
INK = (17, 17, 17)
SOFT_INK = (58, 54, 48)
RED = (139, 26, 26)
RULE = (30, 30, 30)
FAINT = (150, 142, 128)

FONT_DIR = "/usr/share/fonts/truetype/liberation/"
SERIF = FONT_DIR + "LiberationSerif-Regular.ttf"
SERIF_BOLD = FONT_DIR + "LiberationSerif-Bold.ttf"
SERIF_ITALIC = FONT_DIR + "LiberationSerif-Italic.ttf"
SANS = FONT_DIR + "LiberationSans-Regular.ttf"
SANS_BOLD = FONT_DIR + "LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit inside width."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        current = ""
        for word in words:
            trial = word if not current else current + " " + word
            if draw.textlength(trial, font=fnt) <= width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
    return lines


def draw_wrapped(draw, text, fnt, x, y, width, fill=INK, leading=None, align="left"):
    """Draw wrapped text; returns the y just below the last line."""
    if leading is None:
        leading = int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, width):
        if align == "center":
            lx = x + (width - draw.textlength(line, font=fnt)) / 2
        else:
            lx = x
        draw.text((lx, y), line, font=fnt, fill=fill)
        y += leading
    return y


def text_height(draw, text, fnt, width, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.28)
    return len(wrap(draw, text, fnt, width)) * leading


def rule(draw, x0, y, x1, width=1, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def spaced(draw, text, fnt, cx, y, fill=SOFT_INK):
    """Draw small caps with wide letter spacing, centred on cx."""
    gap = 3
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + gap * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += w + gap


# ---------------------------------------------------------------------------
# The day's news, checked against at least two sources each on 29 Nov 2026.
# ---------------------------------------------------------------------------

LEAD = {
    "kicker": "THE GULF  —  WAR AT SEA",
    "headline": "TWO MORE TANKERS HIT MINES\nAS HORMUZ STAYS SHUT",
    "standfirst": (
        "Revolutionary Guard says two vessels exploded and burned on "
        "unauthorised routes; 300 ships lie stranded in the Gulf"
    ),
    "body": (
        "Two oil tankers exploded and caught fire in the Strait of Hormuz "
        "on Saturday after striking naval mines, Iran's Revolutionary Guard "
        "navy said, as Tehran vowed the waterway \u201cwill never open\u201d "
        "until its demands are met. One tanker was hit near Khasab port in "
        "Oman; the other blew up east of the strait on what the Guard called "
        "an unauthorised route.\n"
        "Washington dismissed Tehran's account as a \u201cfabricated lie\u201d "
        "and said American forces control the strait. Shipping data show "
        "about 300 vessels and 6,000 crew stranded in the Gulf, with tanker "
        "transits down to a fraction of their normal rate."
    ),
    "caption": (
        "Smoke over the Strait of Hormuz, where two tankers struck mines "
        "on Saturday. — Illustration"
    ),
}

SUPPORTING_TOP = [
    {
        "kicker": "TAIWAN VOTES",
        "headline": "KMT holds on as DPP doubles its haul",
        "body": (
            "The Kuomintang won 11 of Taiwan's 22 mayor and magistrate "
            "races on Saturday, down from 14 in 2022, as the ruling DPP "
            "doubled its tally to 10. Taipei mayor Chiang Wan-an won a "
            "second term, but the DPP seized Taichung, the island's "
            "second city, after eight years of KMT rule."
        ),
    },
    {
        "kicker": "SPAIN VOTES",
        "headline": "Spain goes to the polls in snap election",
        "body": (
            "More than 38.7 million Spaniards vote today in a snap general "
            "election called by Pedro S\u00e1nchez after parliament "
            "rejected his housing decrees. Final polls put the conservative "
            "PP narrowly ahead of the Socialists, but short of a majority "
            "without the far-right Vox."
        ),
    },
    {
        "kicker": "AFGHANISTAN",
        "headline": "Blast by school kills 10, wounds 110",
        "body": (
            "An explosion beside a school in Asadabad, Kunar, killed 10 "
            "people and wounded 110 more on Saturday, most of them "
            "children. Officials blamed negligence at a neighbouring depot "
            "storing mining explosives; classrooms collapsed and the "
            "wounded were carried to hospital two to a bed."
        ),
    },
]

SUPPORTING_BOTTOM = [
    {
        "kicker": "CALIFORNIA",
        "headline": "5.0 quake rattles Los Angeles",
        "body": (
            "A magnitude 5.0 earthquake struck off Manhattan Beach on "
            "Saturday morning, the largest to hit the Los Angeles area "
            "since 2014. Dozens of aftershocks followed, including a 4.5, "
            "and the Manhattan Beach pier was closed. No major damage or "
            "injuries were reported."
        ),
    },
    {
        "kicker": "ISRAEL",
        "headline": "Netanyahu offers rival first turn as premier",
        "body": (
            "Benjamin Netanyahu has offered former military chief Gadi "
            "Eisenkot the first turn as prime minister in a proposed "
            "national unity government, in talks aimed at ending Israel's "
            "political deadlock. Eisenkot invited Netanyahu to accelerated "
            "negotiations on Saturday night."
        ),
    },
]

BRIEFS = [
    ("NEW ZEALAND",
     "Final count leaves Luxon one seat short of a majority; centrist "
     "newcomer Qiulae Wong, 38, becomes kingmaker."),
    ("STORM",
     "More than 160,000 homes were still without power on the US East "
     "Coast on Saturday after the Thanksgiving storm; three states "
     "declared emergencies."),
    ("PARADE",
     "The 100th Macy's Thanksgiving Day Parade stepped off in New York "
     "on Saturday, two days late after its first-ever postponement."),
    ("DAVIS CUP",
     "Spain beat Britain 2-0 in Bologna to reach the Davis Cup final, "
     "with Carlos Alcaraz winning in straight sets."),
    ("FOOTBALL",
     "Brentford thrashed Manchester United 4-0 at Old Trafford in "
     "Mauricio Pochettino's first home game in charge."),
    ("CYBER",
     "Hackers breached the US Air Force's flagship Cloud One computing "
     "platform, Reuters reported; critical systems were not affected."),
    ("CHESS",
     "Defending champion D Gukesh drew Game 4 with Javokhir Sindarov in "
     "Geneva, leaving the World Championship level at 2-2."),
    ("HOCKEY",
     "India beat China 3-1 in Bhopal to win a record fourth Women's "
     "Asian Champions Trophy."),
    ("MADRID",
     "Real Madrid lost 2-1 at home to Alaves, with Jude Bellingham sent "
     "off late for diving to win a penalty."),
    ("RIYADH",
     "A Houthi strike on Riyadh airport killed 12 people and injured "
     "more than 300, as Saudi and Yemeni forces traded blows."),
]


# ---------------------------------------------------------------------------
# Illustration: the Strait of Hormuz at dusk — flat, newspaper style.
# ---------------------------------------------------------------------------

def draw_strait(draw, x, y, w, h):
    sky = (232, 222, 200)
    sun_c = (196, 110, 58)
    far = (122, 128, 112)
    sea = (38, 74, 88)
    sea_dark = (28, 56, 68)
    hull = (24, 24, 26)
    smoke = (96, 92, 86)
    smoke_light = (140, 134, 124)

    draw.rectangle([x, y, x + w, y + h], fill=sky)
    horizon = y + int(h * 0.52)
    # Sun, low over the strait, clear of the smoke.
    sx = x + int(w * 0.84)
    sy = y + int(h * 0.28)
    r = int(h * 0.13)
    draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=sun_c)
    # Distant headlands on both sides.
    draw.polygon([(x, horizon), (x + int(w * 0.30), y + int(h * 0.34)),
                  (x + int(w * 0.42), horizon)], fill=far)
    draw.polygon([(x + w, horizon), (x + int(w * 0.78), y + int(h * 0.40)),
                  (x + int(w * 0.62), horizon)], fill=far)
    # Sea.
    draw.rectangle([x, horizon, x + w, y + h], fill=sea)
    sea_depth = (y + h) - horizon
    for i in range(5):
        wy = horizon + 8 + i * int((sea_depth - 16) / 5)
        draw.line([(x + 6, wy), (x + w - 6, wy)], fill=sea_dark, width=2)
    # Two tankers, one listing, both smoking.
    def tanker(tx, ty, tw, th, tilt):
        draw.polygon([(tx, ty + th), (tx + tw, ty + th),
                      (tx + tw, ty + int(th * 0.55)),
                      (tx + int(tw * 0.82), ty + int(th * 0.55)),
                      (tx + int(tw * 0.82), ty),
                      (tx + int(tw * 0.62), ty),
                      (tx + int(tw * 0.62), ty + int(th * 0.55)),
                      (tx, ty + int(th * 0.55))], fill=hull)
        draw.line([(tx, ty + th), (tx + tw, ty + th)], fill=(200, 60, 40), width=3)
    tanker(x + int(w * 0.08), horizon - 26, int(w * 0.34), 30, 0)
    tanker(x + int(w * 0.55), horizon - 20, int(w * 0.30), 26, 0)
    # Smoke columns rising from both ships: small, tight puffs.
    for cx, cy, s in [(x + int(w * 0.20), horizon - 28, 1.0),
                      (x + int(w * 0.68), horizon - 22, 0.9)]:
        for j, (dx, dy, rr) in enumerate([(-8, -4, 8), (2, -14, 10),
                                          (-4, -26, 11)]):
            rr = int(rr * s)
            col = smoke_light if j % 2 else smoke
            draw.ellipse([cx + dx - rr, cy + dy - rr,
                          cx + dx + rr, cy + dy + rr], fill=col)
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=2)


# ---------------------------------------------------------------------------
# Page furniture: masthead, dateline, lead story.
# ---------------------------------------------------------------------------

def draw_masthead(draw):
    y = 14
    spaced(draw, "EST. MMXXVI  ·  ONE PAGE, THE WHOLE WORLD",
           font(SANS, 11), PAGE // 2, y)
    y += 26
    name = font(SERIF_BOLD, 62)
    draw.text(((PAGE - draw.textlength("THE WORLD IN ONE PAGE", font=name)) / 2,
               y), "THE WORLD IN ONE PAGE", font=name, fill=INK)
    y += 80
    rule(draw, MARGIN, y, PAGE - MARGIN, width=3)
    rule(draw, MARGIN, y + 5, PAGE - MARGIN, width=1)
    y += 14
    small = font(SANS_BOLD, 13)
    draw.text((MARGIN, y), "SUNDAY, 29 NOVEMBER 2026", font=small, fill=INK)
    mid = "THE WORLD'S NEWS — IN FULL"
    draw.text(((PAGE - draw.textlength(mid, font=small)) / 2, y), mid,
              font=small, fill=SOFT_INK)
    right = "No. 29"
    draw.text((PAGE - MARGIN - draw.textlength(right, font=small), y),
              right, font=small, fill=INK)
    y += 22
    rule(draw, MARGIN, y, PAGE - MARGIN, width=1)
    return y + 12


def draw_lead(draw, y):
    x0, x1 = MARGIN, PAGE - MARGIN
    kick = font(SANS_BOLD, 13)
    draw.text((x0, y), LEAD["kicker"], font=kick, fill=RED)
    y += 22
    head = font(SERIF_BOLD, 38)
    for line in LEAD["headline"].split("\n"):
        draw.text(((PAGE - draw.textlength(line, font=head)) / 2, y),
                  line, font=head, fill=INK)
        y += 46
    y += 2
    deck = font(SERIF_ITALIC, 15)
    y = draw_wrapped(draw, LEAD["standfirst"], deck, x0 + 60, y,
                     CONTENT - 120, fill=SOFT_INK, leading=20, align="center")
    y += 6
    rule(draw, x0 + 220, y, x1 - 220, width=1, fill=FAINT)
    y += 10
    # Body on the left, illustration on the right.
    text_w = 520
    ill_x = x0 + text_w + 24
    ill_w = x1 - ill_x
    ill_h = 168
    body = font(SERIF, 14)
    body_end = draw_wrapped(draw, LEAD["body"], body, x0, y, text_w,
                            leading=19)
    draw_strait(draw, ill_x, y + 2, ill_w, ill_h)
    cap = font(SERIF_ITALIC, 11)
    cap_end = draw_wrapped(draw, LEAD["caption"], cap, ill_x, y + ill_h + 6,
                           ill_w, fill=SOFT_INK, leading=13)
    return max(body_end, cap_end) + 8


# ---------------------------------------------------------------------------
# Supporting stories and the briefs column.
# ---------------------------------------------------------------------------

def draw_story(draw, x, y, w, story, head_size, body_size):
    kick = font(SANS_BOLD, 11)
    draw.text((x, y), story["kicker"], font=kick, fill=RED)
    y += 18
    head = font(SERIF_BOLD, head_size)
    y = draw_wrapped(draw, story["headline"], head, x, y, w,
                     leading=head_size + 4)
    y += 3
    body = font(SERIF, body_size)
    y = draw_wrapped(draw, story["body"], body, x, y, w,
                     leading=int(body_size * 1.32))
    return y


def draw_supporting(draw, y):
    x0 = MARGIN
    gap = 14
    col_w = (CONTENT - 2 * gap) // 3
    tops = []
    for i, story in enumerate(SUPPORTING_TOP):
        x = x0 + i * (col_w + gap)
        end = draw_story(draw, x, y, col_w, story, 18, 11)
        tops.append(end)
    y = max(tops) + 10
    rule(draw, MARGIN, y, PAGE - MARGIN, width=1, fill=FAINT)
    y += 10
    col_w2 = (CONTENT - gap) // 2
    bottoms = []
    for i, story in enumerate(SUPPORTING_BOTTOM):
        x = x0 + i * (col_w2 + gap)
        end = draw_story(draw, x, y, col_w2, story, 20, 12)
        bottoms.append(end)
    return max(bottoms) + 8


def draw_briefs(draw, y):
    head = font(SANS_BOLD, 13)
    draw.text((MARGIN, y), "IN BRIEF", font=head, fill=INK)
    right = "FROM THE WIRES"
    draw.text((PAGE - MARGIN - draw.textlength(right, font=head), y),
              right, font=head, fill=SOFT_INK)
    y += 20
    rule(draw, MARGIN, y, PAGE - MARGIN, width=2)
    y += 10
    gap = 24
    col_w = (CONTENT - gap) // 2
    body = font(SERIF, 11)
    half = (len(BRIEFS) + 1) // 2
    columns = [BRIEFS[:half], BRIEFS[half:]]
    ends = []
    for ci, column in enumerate(columns):
        x = MARGIN + ci * (col_w + gap)
        cy = y
        for kicker, text in column:
            kick = font(SANS_BOLD, 11)
            kw = draw.textlength(kicker + " — ", font=kick)
            draw.text((x, cy), kicker + " — ", font=kick, fill=RED)
            cy = draw_wrapped(draw, text, body, x + kw, cy, col_w - kw,
                              leading=14)
            cy += 4
        ends.append(cy)
    return max(ends)


def draw_footer(draw, y):
    rule(draw, MARGIN, y, PAGE - MARGIN, width=1)
    y += 8
    foot = font(SANS, 10)
    line = ("THE WORLD IN ONE PAGE  ·  COMPILED FROM WIRE REPORTS  ·  "
            "SUNDAY 29 NOVEMBER 2026")
    draw.text(((PAGE - draw.textlength(line, font=foot)) / 2, y), line,
              font=foot, fill=SOFT_INK)
    return y + 16


def main():
    image = Image.new("RGB", (PAGE, PAGE), PAPER)
    draw = ImageDraw.Draw(image)
    y = draw_masthead(draw)
    y = draw_lead(draw, y)
    rule(draw, MARGIN, y, PAGE - MARGIN, width=1)
    y = draw_supporting(draw, y + 12)
    rule(draw, MARGIN, y, PAGE - MARGIN, width=1)
    y = draw_briefs(draw, y + 10)
    end = draw_footer(draw, y + 6)
    if end > PAGE - 6:
        raise SystemExit(f"page overflow: content ends at y={end}")
    image.save("entry.png", format="PNG")
    print(f"wrote entry.png ({PAGE}x{PAGE}), content ends at y={end}")


if __name__ == "__main__":
    main()
