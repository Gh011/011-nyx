#!/usr/bin/env python3
"""ثيم 011&NYX المشترك: الألوان (أحمر + أبيض) وأدوات الطرفية
كل الملفات تستورد من هنا عشان اللون يكون موحّد."""
import os
import sys

# ── الألوان: أحمر وأبيض (على خلفية سوداء) ───────────────────
WHITE = (0xff, 0xff, 0xff)
RED = (0xe5, 0x1d, 0x2b)         # الأحمر الأساسي
LOGO_GRAD = [(0xff, 0xff, 0xff), (0xff, 0xb0, 0xb0), (0xff, 0x3b, 0x3b)]  # أبيض ← أحمر فاقع
SHADOW = (0x5e, 0x0c, 0x12)      # ظل أحمر غامق
GIRL_PAL = [(0x3a, 0x0a, 0x0e), (0x8f, 0x1a, 0x22), (0xcf, 0x45, 0x4d), (0xf2, 0xc2, 0xc2), WHITE]
TEXT = WHITE
MUTED = (0xcf, 0x9a, 0x9a)       # وردي باهت للنص الثانوي
DIM = (0x7a, 0x4a, 0x4a)         # أحمر باهت جدًا
ACCENT = (0xff, 0x3b, 0x3b)      # أحمر فاقع للعناصر المهمة
FADE = (0x1e, 0x0c, 0x0c)
SEL_BG = (0x58, 0x12, 0x16)      # خلفية العنصر المحدّد (أحمر غامق)
SEL_BAR = (0xff, 0x3b, 0x3b)     # الشريط الجانبي للمحدّد (أحمر)
BG = (0x0d, 0x08, 0x08)


def fg(c):
    return "\x1b[38;2;%d;%d;%dm" % c


def bg(c):
    return "\x1b[48;2;%d;%d;%dm" % c


RESET = "\x1b[0m"
BOLD = "\x1b[1m"
DIM_S = "\x1b[2m"


def paint(text, color=None, back=None, bold=False):
    s = ""
    if bold:
        s += BOLD
    if color:
        s += fg(color)
    if back:
        s += bg(back)
    return s + text + RESET


def enable_colors():
    if os.name == "nt":
        os.system("")


def hide_cursor():
    sys.stdout.write("\x1b[?25l")


def show_cursor():
    sys.stdout.write("\x1b[?25h")


def enter_alt():
    sys.stdout.write("\x1b[?1049h")


def exit_alt():
    sys.stdout.write("\x1b[0m\x1b[?25h\x1b[?1049l")


def clear():
    sys.stdout.write("\x1b[2J\x1b[H")


RLI, PDI = "⁧", "⁩"      # عازل اتجاه: يخلي العربي RTL بدون ما يلخبط الإطار

# تشكيل العربي (وصل الحروف) إن توفّرت المكتبة؛ وإلا نرجع النص كما هو
try:
    import arabic_reshaper as _reshaper
    _cfg = {"delete_harakat": False, "support_ligatures": True}

    def _shape(s):
        return _reshaper.reshape(s) if any("؀" <= c <= "ۿ" for c in s) else s
except Exception:                  # noqa: BLE001
    def _shape(s):
        return s


def rtl(s):
    """يشكّل العربي (يوصّل حروفه) ويعزله عن الإطار والأرقام حوله.
    الوصل يضمن نصًا غير متقطّع، والعازل يحافظ على ترتيب الأسطر."""
    return RLI + _shape(s) + PDI


def lerp(stops, t):
    t = max(0.0, min(1.0, t))
    seg = t * (len(stops) - 1)
    i = min(int(seg), len(stops) - 2)
    f = seg - i
    a, b = stops[i], stops[i + 1]
    return tuple(round(a[k] + (b[k] - a[k]) * f) for k in range(3))
