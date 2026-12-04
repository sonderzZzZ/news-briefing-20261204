#!/usr/bin/env python3
"""Render a 1024x1024 world-news briefing for Friday 4 December 2026.

Facts are limited to what was reported by named officials or major news
services as of Friday 4 December 2026. Event dates are stated in the text
so Thursday's reports are not presented as Friday events.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = Path(__file__).resolve().parent / "entry.png"

FONT_DIR = Path("/usr/share/fonts/truetype/sand-box/google")
NEWSREADER = FONT_DIR / "Newsreader/Newsreader-VariableFont_opsz,wght.ttf"
FRANKLIN = FONT_DIR / "Libre Franklin/LibreFranklin-VariableFont_wght.ttf"
FRANKLIN_ITALIC = FONT_DIR / "Libre Franklin/LibreFranklin-Italic-VariableFont_wght.ttf"

PAPER = (246, 241, 232, 255)
INK = (20, 18, 16, 255)
MUTED = (88, 82, 72, 255)
CRIMSON = (163, 28, 23, 255)
RULE = (20, 18, 16, 255)
HAIR = (180, 172, 160, 255)
CARD = (255, 252, 246, 255)


def font(path: Path, size: int, *, weight: int = 400, opsz: float | None = None) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(path), size=size)
    try:
        axes = f.get_variation_axes()
    except OSError:
        return f
    names = [a["name"] for a in axes]
    values = []
    for a in axes:
        name, default, mn, mx = a["name"], a["default"], a["minimum"], a["maximum"]
        if name in ("wght", "Weight"):
            values.append(max(mn, min(mx, float(weight))))
        elif name in ("opsz", "Optical Size") and opsz is not None:
            values.append(max(mn, min(mx, float(opsz))))
        else:
            values.append(default)
    if values:
        f.set_variation_by_axes(values)
    return f


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur: list[str] = []
    for word in words:
        trial = " ".join(cur + [word])
        if cur and draw.textlength(trial, font=fnt) > max_width:
            lines.append(" ".join(cur))
            cur = [word]
        else:
            cur.append(word)
    if cur:
        lines.append(" ".join(cur))
    return lines


def text_h(draw: ImageDraw.ImageDraw, lines: list[str], fnt: ImageFont.FreeTypeFont, spacing: int) -> int:
    if not lines:
        return 0
    h = 0
    for i, line in enumerate(lines):
        box = draw.textbbox((0, 0), line, font=fnt)
        h += box[3] - box[1]
        if i < len(lines) - 1:
            h += spacing
    return h


def draw_lines(
    draw: ImageDraw.ImageDraw,
    lines: list[str],
    x: int,
    y: int,
    fnt: ImageFont.FreeTypeFont,
    fill,
    spacing: int,
    *,
    anchor: str = "lt",
) -> int:
    cy = y
    for i, line in enumerate(lines):
        draw.text((x, cy), line, font=fnt, fill=fill, anchor=anchor)
        box = draw.textbbox((0, 0), line, font=fnt)
        cy += (box[3] - box[1]) + (spacing if i < len(lines) - 1 else 0)
    return cy


def main() -> None:
    img = Image.new("RGBA", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    margin = 48
    inner = W - 2 * margin

    f_kicker = font(FRANKLIN, 18, weight=700)
    f_date = font(NEWSREADER, 64, weight=650, opsz=72)
    f_sub = font(FRANKLIN, 18, weight=500)
    f_lead_kicker = font(FRANKLIN, 16, weight=700)
    f_lead = font(NEWSREADER, 42, weight=650, opsz=48)
    f_deck = font(FRANKLIN, 21, weight=430)
    f_card_kicker = font(FRANKLIN, 14, weight=700)
    f_card_hed = font(NEWSREADER, 26, weight=600, opsz=30)
    f_also_kicker = font(FRANKLIN, 15, weight=700)
    f_also = font(FRANKLIN, 21, weight=500)
    f_foot = font(FRANKLIN, 15, weight=500)

    # Top rules and masthead
    d.rectangle((margin, 28, W - margin, 34), fill=CRIMSON)
    d.text((margin, 48), "WORLD NEWS BRIEFING", font=f_kicker, fill=CRIMSON)
    d.text((W - margin, 48), "FRIDAY", font=f_kicker, fill=INK, anchor="rt")

    date_y = 86
    d.text((margin, date_y), "4 December 2026", font=f_date, fill=INK)
    d.text((margin, 164), "The day's world news, as reported", font=f_sub, fill=MUTED)
    d.rectangle((margin, 196, W - margin, 199), fill=RULE)

    # Lead story
    lead_kicker = "KYIV  ·  UKRAINE"
    lead_hed = "Kyiv holds a day of mourning after a Russian strike on a shopping centre"
    lead_deck = (
        "A strike on Thursday hit a mall in the Obolon district, killing at least four people. "
        "Officials said at least five were killed and dozens injured in attacks on the capital. "
        "Mayor Vitali Klitschko declared Friday a day of mourning."
    )
    y = 220
    d.text((margin, y), lead_kicker, font=f_lead_kicker, fill=CRIMSON)
    y = 246
    hed_lines = wrap(d, lead_hed, f_lead, inner)
    y = draw_lines(d, hed_lines, margin, y, f_lead, INK, 6)
    y += 14
    deck_lines = wrap(d, lead_deck, f_deck, inner)
    y = draw_lines(d, deck_lines, margin, y, f_deck, INK, 6)

    y += 22
    d.rectangle((margin, y, W - margin, y + 2), fill=RULE)
    y += 20

    # Four secondary stories in a 2x2 grid
    cards = [
        (
            "GAZA  ·  MIDDLE EAST",
            "About 500 troops could deploy to Gaza within 60 days, the U.S. general leading an international force said Thursday.",
        ),
        (
            "CLIMATE  ·  GLOBAL",
            "The strongest El Niño on record will peak in December–January, the World Meteorological Organization said Thursday, with effects lasting into 2027. U.N. Secretary-General António Guterres called it a “planetary pressure cooker.”",
        ),
        (
            "NEPAL  ·  SOUTH ASIA",
            "Nepal declared 3,915 people missing in August’s Bhotekoshi disaster to be dead — 3,292 Nepalis and 623 foreigners from 19 countries.",
        ),
        (
            "PAPUA  ·  INDONESIA",
            "Dozens have been killed in Indonesia’s Papua region after independence-anniversary protests. Police in Wamena reported 36 dead.",
        ),
    ]

    gap = 20
    col_w = (inner - gap) // 2
    # Measure card heights for a balanced grid
    card_content = []
    for kicker, body in cards:
        body_lines = wrap(d, body, f_card_hed, col_w - 8)
        h = 22 + text_h(d, body_lines, f_card_hed, 5)
        card_content.append((kicker, body_lines, h))

    row1_h = max(card_content[0][2], card_content[1][2])
    row2_h = max(card_content[2][2], card_content[3][2])

    positions = [
        (margin, y),
        (margin + col_w + gap, y),
        (margin, y + row1_h + 18),
        (margin + col_w + gap, y + row1_h + 18),
    ]
    for (cx, cy), (kicker, body_lines, _) in zip(positions, card_content):
        d.text((cx, cy), kicker, font=f_card_kicker, fill=CRIMSON)
        draw_lines(d, body_lines, cx, cy + 22, f_card_hed, INK, 5)

    grid_bottom = y + row1_h + 18 + row2_h
    # Mid vertical rule between columns, clipped to the grid
    mid_x = margin + col_w + gap // 2
    d.line((mid_x, y - 4, mid_x, grid_bottom), fill=HAIR, width=1)
    d.line((margin, y + row1_h + 8, W - margin, y + row1_h + 8), fill=HAIR, width=1)

    y = grid_bottom + 20
    d.rectangle((margin, y, W - margin, y + 2), fill=RULE)
    y += 16

    d.text((margin, y), "ALSO REPORTED", font=f_also_kicker, fill=CRIMSON)
    y += 22
    also = [
        "Senate lawmakers questioned Nvidia CEO Jensen Huang over AI chips and China.",
        "Debris from an intercepted Houthi missile wounded four people at an office tower in Riyadh.",
        "The U.N. warned of famine risk in the Horn of Africa and appealed for $2.8 billion in aid.",
    ]
    for item in also:
        lines = wrap(d, "•  " + item, f_also, inner)
        y = draw_lines(d, lines, margin, y, f_also, INK, 3)
        y += 8

    # Footer
    d.rectangle((margin, H - 52, W - margin, H - 50), fill=CRIMSON)
    foot = "Figures as reported by officials and news services  ·  Friday 4 December 2026"
    d.text((W // 2, H - 32), foot, font=f_foot, fill=MUTED, anchor="mt")

    # Flatten to RGB for a compact, deterministic PNG
    rgb = Image.new("RGB", (W, H), PAPER[:3])
    rgb.paste(img, mask=img.split()[-1])
    rgb.save(OUT, format="PNG", optimize=True, compress_level=9)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes, {rgb.size[0]}x{rgb.size[1]})")


if __name__ == "__main__":
    main()
