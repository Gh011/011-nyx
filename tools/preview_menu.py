"""يرسم القائمة في PNG بتحليل أكواد ANSI: preview_menu.py out.png SELECTED COLS LINES
(الأحرف العربية تطلع معكوسة في الصورة فقط، بسبب اتجاهها، وفي التيرمنال تطلع صح)"""
import re
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import banner  # noqa: E402
import menu  # noqa: E402
import theme as T  # noqa: E402

CW, CH = 11, 24
mono = ImageFont.truetype("C:/Windows/Fonts/CascadiaMono.ttf", 18)
arab = ImageFont.truetype("C:/Windows/Fonts/tahoma.ttf", 17)

out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "menu.png"
sel = int(sys.argv[2]) if len(sys.argv) > 2 else 0
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 92
lines = int(sys.argv[4]) if len(sys.argv) > 4 else 30

frame = menu.render(sel, cols, lines)   # القائمة لحالها
img = Image.new("RGB", (cols * CW, lines * CH), T.BG)
d = ImageDraw.Draw(img)

SGR = re.compile(r"\x1b\[([0-9;]*)m")


def is_arabic(ch):
    return "\u0600" <= ch <= "\u06ff" or "\ufb50" <= ch <= "\ufeff"


y = 0
for raw in frame:
    raw = raw.replace("\x1b[2J", "").replace("\x1b[H", "")
    x = 0
    fg, bg, bold = T.WHITE, None, False
    pos = 0
    for m in SGR.finditer(raw):
        seg = raw[pos:m.start()]
        for ch in seg:
            if ch == "\n":
                continue
            X, Y = x * CW, y * CH
            if bg:
                d.rectangle([X, Y, X + CW - 1, Y + CH - 1], fill=bg)
            if ch == "█":
                d.rectangle([X, Y, X + CW - 1, Y + CH - 1], fill=fg)
            elif ch == "▌":
                d.rectangle([X, Y, X + CW // 2, Y + CH - 1], fill=fg)
            elif ch.strip():
                f = arab if is_arabic(ch) else mono
                d.text((X, Y + 2), ch, font=f, fill=fg)
            x += 1
        code = m.group(1)
        parts = code.split(";")
        if code in ("", "0"):
            fg, bg, bold = T.WHITE, None, False
        elif parts[0] == "1":
            bold = True
        elif parts[0] == "2":
            pass
        elif parts[0] == "38" and len(parts) >= 5:
            fg = (int(parts[2]), int(parts[3]), int(parts[4]))
        elif parts[0] == "48" and len(parts) >= 5:
            bg = (int(parts[2]), int(parts[3]), int(parts[4]))
        pos = m.end()
    y += 1

img.save(out)
print(out, img.size)
