"""يولّد رسمة البنت (نصف بلوك بظلال) ويحفظها في art.py
يشتغل على الويندوز مرة وحدة، والأداة على الكالي ما تحتاج الصورة ولا Pillow."""
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
CROP = (150, 0, 570, 570)       # الراس والكتوف
CROP_FACE = (170, 80, 500, 520)  # الوجه (للأحجام الصغيرة)
GIRL_SIZES = [10, 12, 14, 16, 18, 20, 22, 24, 27, 30, 33, 36, 40, 44, 48, 52, 56, 60]
ALPHA = "0123456789abcdefghijklmnopqrstuv"   # 32 درجة


def load_girl():
    img = Image.open(ROOT / "assets" / "girl.jpg").convert("L")
    # الخلفية = الأبيض المتصل بأطراف الصورة
    m = img.point(lambda v: 255 if v > 232 else 0)
    w, h = m.size
    for x in range(0, w, 4):
        for y in (0, h - 1):
            if m.getpixel((x, y)) == 255:
                ImageDraw.floodfill(m, (x, y), 128)
    for y in range(0, h, 4):
        for x in (0, w - 1):
            if m.getpixel((x, y)) == 255:
                ImageDraw.floodfill(m, (x, y), 128)
    mask = m.point(lambda v: 0 if v == 128 else 255).filter(ImageFilter.MedianFilter(5))
    return img, mask


def girl_half(rows, img, mask):
    """كل خانة = بكسلين فوق بعض؛ لكل بكسل حرفين: الدرجة (0-31) والشفافية (1-3)"""
    crop = CROP if rows >= 24 else CROP_FACE
    g, a = img.crop(crop), mask.crop(crop)
    w, h = g.size
    ph = rows * 2
    pw = round(w * ph / h)
    g = g.filter(ImageFilter.UnsharpMask(radius=3, percent=160, threshold=2))   # توضيح الملامح
    g = ImageOps.autocontrast(g.resize((pw, ph), Image.LANCZOS), cutoff=1)
    a = a.resize((pw, ph), Image.BOX)
    fade = max(2, ph // 10)
    out = []
    for y in range(ph):
        line = ""
        for x in range(pw):
            al = a.getpixel((x, y)) / 255
            # تلاشي ناعم عند حواف القص (فوق وتحت، وجوانب الوجه)
            edge = min((y + 1) / 1.6, ph - y) / fade
            if crop == CROP_FACE:
                edge = min(edge, min(x + 1, pw - x) / fade)
            al *= min(1.0, edge)
            if al < 0.35:
                line += ".."
            else:
                line += ALPHA[g.getpixel((x, y)) * 31 // 255] + str(min(3, int(al * 4)))
        out.append(line)
    # قص الأعمدة الفاضية
    empty = lambda x: all(l[x * 2] == "." for l in out)
    left, right = 0, pw
    while left < pw and empty(left):
        left += 1
    while right > left and empty(right - 1):
        right -= 1
    return [l[left * 2:right * 2] for l in out]


img, mask = load_girl()
girls = {r: girl_half(r, img, mask) for r in GIRL_SIZES}

src = "# ملف مولَّد من tools/gen_art.py، لا تعدّله يدوي\n"
src += f"ALPHA = {ALPHA!r}\n\n"
src += "GIRLS = {\n"
for r, art in girls.items():
    src += f"    {r}: [\n" + "".join(f"        {l!r},\n" for l in art) + "    ],\n"
src += "}\n"
(ROOT / "art.py").write_text(src, encoding="utf-8")
for r, a in girls.items():
    print("girl", r, "rows x", len(a[0]) // 2, "cols")
