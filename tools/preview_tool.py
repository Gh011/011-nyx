"""يرسم شاشة أداة في PNG: preview_tool.py out.png TOOL_INDEX COLS LINES"""
import re
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import tool_screen  # noqa: E402
import theme as T  # noqa: E402
from tools_registry import TOOLS  # noqa: E402

CW, CH = 11, 24
mono = ImageFont.truetype("C:/Windows/Fonts/CascadiaMono.ttf", 18)
arab = ImageFont.truetype("C:/Windows/Fonts/tahoma.ttf", 17)
out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "tool.png"
idx = int(sys.argv[2]) if len(sys.argv) > 2 else 0
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 100
lines = int(sys.argv[4]) if len(sys.argv) > 4 else 36

frame = tool_screen.compose(TOOLS[idx], cols, lines)
img = Image.new("RGB", (cols * CW, lines * CH), T.BG)
d = ImageDraw.Draw(img)
SGR = re.compile(r"\x1b\[([0-9;]*)m")
is_ar = lambda ch: "\u0600" <= ch <= "\u06ff" or "\ufb50" <= ch <= "\ufeff"

y = 0
for raw in frame:
    raw = raw.replace("\x1b[2J", "").replace("\x1b[H", "")
    x = 0
    fg, bg = T.WHITE, None
    pos = 0
    for m in SGR.finditer(raw):
        for ch in raw[pos:m.start()]:
            X, Y = x * CW, y * CH
            if bg:
                d.rectangle([X, Y, X + CW - 1, Y + CH - 1], fill=bg)
            if ch == "▀":
                d.rectangle([X, Y, X + CW - 1, Y + CH // 2 - 1], fill=fg)
            elif ch == "▄":
                d.rectangle([X, Y + CH // 2, X + CW - 1, Y + CH - 1], fill=fg)
            elif ch == "█":
                d.rectangle([X, Y, X + CW - 1, Y + CH - 1], fill=fg)
            elif "⠀" <= ch <= "⣿":
                code = ord(ch) - 0x2800
                for dx, dy, b in [(0, 0, 1), (0, 1, 2), (0, 2, 4), (1, 0, 8),
                                  (1, 1, 16), (1, 2, 32), (0, 3, 64), (1, 3, 128)]:
                    if code & b:
                        cx, cy = X + 2 + dx * 5, Y + 2.5 + dy * 5
                        d.ellipse([cx - 1.7, cy - 1.7, cx + 1.7, cy + 1.7], fill=fg)
            elif ch.strip():
                d.text((X, Y + 2), ch, font=(arab if is_ar(ch) else mono), fill=fg)
            x += 1
        parts = m.group(1).split(";")
        if m.group(1) in ("", "0"):
            fg, bg = T.WHITE, None
        elif parts[0] == "1":
            pass
        elif parts[0] == "38" and len(parts) >= 5:
            fg = (int(parts[2]), int(parts[3]), int(parts[4]))
        elif parts[0] == "48" and len(parts) >= 5:
            bg = (int(parts[2]), int(parts[3]), int(parts[4]))
        pos = m.end()
    y += 1
img.save(out)
print(out, TOOLS[idx]["name"], img.size)
