"""معاينة لوحة التحليل في PNG: preview_analysis.py out.png"""
import re
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import theme as T  # noqa
from tools_impl import _common as C  # noqa

SAMPLE = """Nmap scan report for target (10.0.0.5)
Host is up (0.011s latency).
PORT     STATE  SERVICE VERSION
22/tcp   open   ssh     OpenSSH 6.6.1p1
445/tcp  open   microsoft-ds Samba smbd 3.X
3306/tcp open   mysql   MySQL 5.5
9929/tcp closed nping-echo
| smb-vuln-ms17-010:
|   VULNERABLE:
|   State: VULNERABLE
|   IDs:  CVE:CVE-2017-0143
Nmap done"""

# التقاط مخرجات show_analysis
import io
buf = io.StringIO()
old = sys.stdout
sys.stdout = buf
C.show_analysis("nmap", SAMPLE)
sys.stdout = old
lines = buf.getvalue().split("\n")

CW, CH = 10, 23
mono = ImageFont.truetype("C:/Windows/Fonts/CascadiaMono.ttf", 17)
arab = ImageFont.truetype("C:/Windows/Fonts/tahoma.ttf", 16)
cols = max((C.TS.visw(l) for l in lines), default=80) + 4
img = Image.new("RGB", (max(cols, 70) * CW, (len(lines) + 2) * CH), T.BG)
d = ImageDraw.Draw(img)
SGR = re.compile(r"\x1b\[([0-9;]*)m")
is_ar = lambda ch: "\u0600" <= ch <= "\u06ff" or "\ufb50" <= ch <= "\ufeff"
for yi, raw in enumerate(lines):
    x = 0
    fg = T.WHITE
    pos = 0
    for m in SGR.finditer(raw):
        for ch in raw[pos:m.start()]:
            X, Y = (x + 1) * CW, (yi + 1) * CH
            if ch.strip():
                d.text((X, Y), ch, font=(arab if is_ar(ch) else mono), fill=fg)
            x += 1
        parts = m.group(1).split(";")
        if m.group(1) in ("", "0"):
            fg = T.WHITE
        elif parts[0] == "38" and len(parts) >= 5:
            fg = (int(parts[2]), int(parts[3]), int(parts[4]))
        pos = m.end()
    for ch in raw[pos:]:
        X, Y = (x + 1) * CW, (yi + 1) * CH
        if ch.strip():
            d.text((X, Y), ch, font=(arab if is_ar(ch) else mono), fill=fg)
        x += 1
out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "analysis.png"
img.save(out)
print(out, img.size)
