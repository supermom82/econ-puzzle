#!/usr/bin/env python3
"""경제신문 낱말퍼즐 앱 아이콘 (무채색 + 주황·빨강·노랑 포인트)."""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "icons")
os.makedirs(OUT, exist_ok=True)

FONT_CANDIDATES = [
    "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf",
    "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
]
FONT = next((p for p in FONT_CANDIDATES if os.path.exists(p)), None)
if FONT is None:
    import glob
    c = glob.glob("/usr/share/fonts/**/*CJK*", recursive=True) + glob.glob("/usr/share/fonts/**/*Nanum*", recursive=True)
    FONT = c[0] if c else None
print("font:", FONT)

S = 512
INK = (34, 34, 34)        # #222222
PAPER = (246, 246, 246)   # #F6F6F6
WHITE = (255, 255, 255)
ORANGE = (249, 115, 22)   # #F97316
RED = (239, 68, 68)       # #EF4444
YELLOW = (250, 204, 21)   # #FACC15
YELLOW_D = (234, 179, 8)  # #EAB308
CHAR = (58, 58, 58)       # #3A3A3A


def draw_icon():
    img = Image.new("RGB", (S, S), INK)
    d = ImageDraw.Draw(img)

    # subtle inner frame in charcoal lighter tone
    d.rounded_rectangle([28, 28, S - 28, S - 28], radius=64, outline=CHAR, width=10)

    cell, gap = 112, 14
    total = cell * 3 + gap * 2
    ox = (S - total) // 2
    oy = (S - total) // 2

    # crossword-like 3x3 layout
    layout = [
        [(ORANGE, "가", WHITE), (WHITE, None, INK), (WHITE, None, INK)],
        [(WHITE, None, INK), (YELLOW, "세", INK), (WHITE, None, INK)],
        [(WHITE, None, INK), (CHAR, None, INK), (RED, None, INK)],
    ]
    # center yellow cell gets a slightly deeper outline
    for r in range(3):
        for c in range(3):
            x = ox + c * (cell + gap)
            y = oy + r * (cell + gap)
            fill, glyph, glyph_color = layout[r][c]
            d.rounded_rectangle([x, y, x + cell, y + cell], radius=18, fill=fill)
            if fill == WHITE:
                d.rounded_rectangle([x, y, x + cell, y + cell], radius=18, outline=(210, 210, 210), width=4)
            if fill == YELLOW:
                d.rounded_rectangle([x, y, x + cell, y + cell], radius=18, outline=YELLOW_D, width=6)
            if glyph:
                size = 72
                font = ImageFont.truetype(FONT, size) if FONT else ImageFont.load_default()
                l, t, rr, b = d.textbbox((0, 0), glyph, font=font)
                gx = x + (cell - (rr - l)) / 2 - l
                gy = y + (cell - (b - t)) / 2 - t
                d.text((gx, gy), glyph, font=font, fill=glyph_color)

    img.save(os.path.join(OUT, "icon-512.png"), "PNG", optimize=True)
    img.resize((192, 192), Image.LANCZOS).save(os.path.join(OUT, "icon-192.png"), "PNG", optimize=True)
    img.resize((180, 180), Image.LANCZOS).save(os.path.join(OUT, "apple-touch-icon.png"), "PNG", optimize=True)
    print("saved icons ->", OUT)


if __name__ == "__main__":
    draw_icon()
