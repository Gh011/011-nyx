"""يرسم إمبلم (صورة رمزية) لكل أداة برسم متجهي عبر PIL، ثم يصغّره لشبكة ظلال
ويحفظها في emblems.py. يشتغل على الويندوز مرة وحدة؛ الأداة على الكالي ما تحتاج PIL."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
S = 192                      # دقة الرسم العالية
CELLS = 24                   # عرض الشبكة النهائي (بكسل) → 24 عمود، 12 سطر نص
SHADES = 5                   # 0 شفاف، 1..4 درجات


def canvas():
    img = Image.new("L", (S, S), 0)
    return img, ImageDraw.Draw(img)


def ring(d, cx, cy, r, w, fill=255):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=fill, width=w)


def nmap():
    """رادار: حلقات + قطاع مسح + نقاط"""
    img, d = canvas()
    c = S // 2
    d.pieslice([c - 86, c - 86, c + 86, c + 86], -60, -10, fill=70)   # قطاع المسح
    for r in (34, 60, 86):
        ring(d, c, c, r, 5, 230)
    d.line([c, c, c + 84, c - 30], fill=255, width=5)                 # شعاع المسح
    for (x, y) in [(c + 40, c - 46), (c - 52, c + 20), (c + 24, c + 60)]:
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=255)
    d.line([c - 92, c, c + 92, c], fill=120, width=3)
    d.line([c, c - 92, c, c + 92], fill=120, width=3)
    return img


def wireshark():
    """موجة إشارة + زعنفة"""
    img, d = canvas()
    c = S // 2
    pts = []
    for x in range(20, S - 20):
        t = (x - 20) / (S - 40)
        y = c + math.sin(t * math.pi * 3) * 46 * math.sin(t * math.pi)
        pts.append((x, y))
    d.line(pts, fill=235, width=7, joint="curve")
    d.polygon([(c, c - 78), (c + 30, c - 18), (c - 30, c - 18)], fill=255)  # زعنفة
    d.line([20, c + 70, S - 20, c + 70], fill=110, width=3)
    return img


def burpsuite():
    """درع اعتراض مع شق"""
    img, d = canvas()
    c = S // 2
    pts = [(c, 24), (S - 36, 56), (S - 48, c + 30), (c, S - 24),
           (48, c + 30), (36, 56)]
    d.polygon(pts, outline=235, width=7)
    d.polygon([(c, 50), (S - 56, 72), (S - 64, c + 22), (c, S - 46),
               (64, c + 22), (56, 72)], fill=55)
    d.line([c - 40, c + 6, c + 40, c - 26], fill=255, width=9)          # شق الاعتراض
    d.ellipse([c - 12, c - 12, c + 12, c + 12], fill=255)
    return img


def sqlmap():
    """أسطوانة قاعدة بيانات + سهم حقن"""
    img, d = canvas()
    c = S // 2
    w, top, bot, eh = 120, 44, 150, 30
    L, R = c - w // 2, c + w // 2
    d.ellipse([L, bot - eh, R, bot + eh], outline=235, width=6)         # قاع
    d.line([L, top, L, bot], fill=235, width=6)
    d.line([R, top, R, bot], fill=235, width=6)
    for yy in (top, top + 46, top + 92):
        d.ellipse([L, yy - eh, R, yy + eh], outline=235, width=6)
    d.ellipse([L, top - eh, R, top + eh], fill=90)
    d.ellipse([L, top - eh, R, top + eh], outline=255, width=6)
    d.line([c + 70, c + 78, c + 20, c + 28], fill=255, width=7)         # سهم
    d.polygon([(c + 14, c + 20), (c + 40, c + 30), (c + 26, c + 50)], fill=255)
    return img


def john():
    """مفتاح"""
    img, d = canvas()
    c = S // 2
    ring(d, c - 34, c - 34, 38, 9, 245)                                # رأس
    d.ellipse([c - 48, c - 48, c - 22, c - 22], fill=0)
    d.line([c - 12, c - 12, c + 66, c + 66], fill=245, width=12)        # ساق
    d.line([c + 40, c + 52, c + 62, c + 30], fill=245, width=10)        # أسنان
    d.line([c + 58, c + 70, c + 78, c + 50], fill=245, width=10)
    return img


def metasploit():
    """منظار تصويب"""
    img, d = canvas()
    c = S // 2
    for r in (40, 82):
        ring(d, c, c, r, 6, 235)
    for a in range(0, 360, 90):                                        # علامات
        x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
        d.line([c + x * 46, c + y * 46, c + x * 92, c + y * 92], fill=235, width=6)
    d.line([c - 24, c, c + 24, c], fill=255, width=4)
    d.line([c, c - 24, c, c + 24], fill=255, width=4)
    d.ellipse([c - 10, c - 10, c + 10, c + 10], fill=255)
    return img


EMBLEMS = {
    "nmap": nmap, "wireshark": wireshark, "burpsuite": burpsuite,
    "sqlmap": sqlmap, "john": john, "metasploit": metasploit,
}

src = "# ملف مولَّد من tools/gen_emblems.py، لا تعدّله يدوي\n"
src += "# كل إمبلم: أسطر بكسل، كل حرف درجة 0 (شفاف) إلى 4\nEMBLEMS = {\n"
for name, fn in EMBLEMS.items():
    img = fn().filter(ImageFilter.GaussianBlur(1.2)).resize((CELLS, CELLS), Image.LANCZOS)
    px = img.load()
    rows = []
    for y in range(CELLS):
        row = ""
        for x in range(CELLS):
            v = px[x, y]
            row += "0" if v < 30 else str(min(4, 1 + v * 4 // 256))
        rows.append(row.rstrip("0") or "0")
    src += f"    {name!r}: [\n" + "".join(f"        {r!r},\n" for r in rows) + "    ],\n"
src += "}\n"
(ROOT / "emblems.py").write_text(src, encoding="utf-8")
print("كتبت emblems.py لـ", ", ".join(EMBLEMS))
