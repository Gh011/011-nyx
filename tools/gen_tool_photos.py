"""يحوّل صور الأدوات (assets/tools/<id>.*) إلى فن نقاط برايل أبيض/أسود ناعم
ويحفظها في tool_photos.py. يشتغل على ويندوز؛ الكالي ما يحتاج PIL."""
from pathlib import Path
from PIL import Image, ImageOps, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "tools"
DOT_W = 64                     # أقصى عرض بالنقاط (÷2 = أعمدة) → 32 عمود
DOT_H = 60                     # أقصى ارتفاع بالنقاط (÷4 = أسطر) → 18 سطر
INK = 150                      # عتبة: الأغمق من كذا يصير نقطة
IDS = ["nmap", "wireshark", "burpsuite", "sqlmap", "john", "metasploit"]
BITS = [(0, 0, 0x01), (0, 1, 0x02), (0, 2, 0x04), (1, 0, 0x08),
        (1, 1, 0x10), (1, 2, 0x20), (0, 3, 0x40), (1, 3, 0x80)]


def find(tool_id):
    for ext in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"):
        p = SRC / f"{tool_id}{ext}"
        if p.exists():
            return p
    return None


def convert(path):
    img = Image.open(path).convert("L")
    # قص على المحتوى (غير الأبيض)
    box = img.point(lambda v: 255 if v < 238 else 0).getbbox()
    if box:
        img = img.crop(box)
    W, H = img.size
    scale = min(DOT_W / W, DOT_H / H)
    dw = max(2, round(W * scale))
    dh = max(4, round(H * scale))
    dw += dw % 2                 # زوجي (عرض خلية برايل = نقطتين)
    dh += (-dh) % 4              # مضاعف 4 (طول خلية برايل = 4 نقاط)
    img = img.resize((dw, dh), Image.LANCZOS)
    img = ImageOps.autocontrast(img, cutoff=1)
    img = img.filter(ImageFilter.UnsharpMask(radius=1.5, percent=160, threshold=2))
    px = img.load()

    rows = []
    for cy in range(0, dh, 4):
        line = ""
        for cx in range(0, dw, 2):
            code = 0
            for dx, dy, bit in BITS:
                if px[cx + dx, cy + dy] < INK:     # الحبر الغامق = نقطة
                    code |= bit
            line += chr(0x2800 + code)
        rows.append(line.rstrip("⠀"))
    # شيل الأسطر الفاضية فوق/تحت
    while rows and not rows[0].strip():
        rows.pop(0)
    while rows and not rows[-1].strip():
        rows.pop()
    return rows


photos = {}
for tid in IDS:
    p = find(tid)
    if p:
        photos[tid] = convert(p)
        print(tid, "←", p.name, len(photos[tid]), "rows x", max(len(r) for r in photos[tid]), "cols")

src = "# ملف مولَّد من tools/gen_tool_photos.py، لا تعدّله يدوي\n"
src += "# لكل أداة: أسطر فن برايل أبيض/أسود\nPHOTOS = {\n"
for tid, rows in photos.items():
    src += f"    {tid!r}: [\n" + "".join(f"        {r!r},\n" for r in rows) + "    ],\n"
src += "}\n"
(ROOT / "tool_photos.py").write_text(src, encoding="utf-8")
print("كتبت tool_photos.py:", ", ".join(photos) or "لا شيء")
