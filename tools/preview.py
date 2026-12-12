"""يرسم البانر في صورة PNG بحجم تيرمنال معيّن: preview.py out.png COLS LINES"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import banner  # noqa: E402

CW, CH = 10, 20
BG = (13, 11, 20)
font = ImageFont.truetype("C:/Windows/Fonts/CascadiaMono.ttf", 16)

out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "preview.png"
cols = int(sys.argv[2]) if len(sys.argv) > 2 else 80
lines = int(sys.argv[3]) if len(sys.argv) > 3 else 30
kind, size = banner.layout(cols, lines)
w, h, rows = banner.dims(kind, size)
ox, oy = max(0, (cols - w) // 2), max(0, (lines - h) // 2)
img = Image.new("RGB", (cols * CW, lines * CH), BG)
d = ImageDraw.Draw(img)
for y, row in enumerate(rows):
    for x, (ch, fg, bg) in enumerate(row):
        X, Y = (x + ox) * CW, (y + oy) * CH
        if bg:
            d.rectangle([X, Y, X + CW - 1, Y + CH - 1], fill=bg)
        if ch == " " or not fg:
            continue
        if ch == "█":
            d.rectangle([X, Y, X + CW - 1, Y + CH - 1], fill=fg)
        elif ch == "▀":
            d.rectangle([X, Y, X + CW - 1, Y + CH // 2 - 1], fill=fg)
        elif ch == "▄":
            d.rectangle([X, Y + CH // 2, X + CW - 1, Y + CH - 1], fill=fg)
        else:
            d.text((X, Y + 1), ch, font=font, fill=fg)
img.save(out)
print(out, kind, size, img.size)
