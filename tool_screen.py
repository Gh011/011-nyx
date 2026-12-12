#!/usr/bin/env python3
"""شاشة الأداة: الإمبلم (صورة) فوق + اسم الأداة بخط كبير + وصف وحالة.
تُستدعى عند اختيار أداة. زر Enter/←  يرجّع للقائمة."""
import re
import shutil
import sys
import time
import unicodedata

import font5
import theme as T
from emblems import EMBLEMS
from keys import Keyboard

try:
    from tool_photos import PHOTOS
except ImportError:
    PHOTOS = {}

_SGR = re.compile(r"\x1b\[[0-9;]*m")
EMB_PAL = [None, (0x5e, 0x14, 0x18), (0xa8, 0x24, 0x2c), (0xe5, 0x5a, 0x5a), T.WHITE]


def visw(s):
    plain = _SGR.sub("", s)
    n = 0
    for ch in plain:
        if unicodedata.combining(ch) or unicodedata.category(ch) == "Cf":
            continue
        n += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return n


def center(s, cols):
    return " " * max(0, (cols - visw(s)) // 2) + s


def _half(top, bot, color_top, color_bot):
    """حرفان علوي/سفلي (شفاف = فراغ) → خلية نصف بلوك"""
    t = color_top if top else None
    b = color_bot if bot else None
    if t and b:
        return T.fg(t) + T.bg(b) + "▀" + T.RESET
    if t:
        return T.fg(t) + "▀" + T.RESET
    if b:
        return T.fg(b) + "▄" + T.RESET
    return " "


def emblem_lines(tool_id):
    grid = EMBLEMS.get(tool_id)
    if not grid:
        return []
    w = max(len(r) for r in grid)
    grid = [r.ljust(w, "0") for r in grid]
    if len(grid) % 2:
        grid.append("0" * w)
    out = []
    for y in range(0, len(grid), 2):
        line = ""
        for x in range(w):
            tv, bv = int(grid[y][x]), int(grid[y + 1][x])
            line += _half(tv, bv, EMB_PAL[tv] if tv else None, EMB_PAL[bv] if bv else None)
        out.append(line)
    return out


PHOTO_INK = (0xff, 0xe8, 0xe8)      # لون نقاط الصورة (أبيض مائل للوردي)


def photo_lines(tool_id):
    """صورة الأداة فن برايل أبيض/أسود، موسّطة على أعرض سطر"""
    grid = PHOTOS.get(tool_id)
    if not grid:
        return []
    w = max(len(r) for r in grid)
    return [T.paint(r.center(w).replace(" ", "⠀"), PHOTO_INK) for r in grid]


def art_lines(tool_id):
    """صورة الأداة إن وُجدت، وإلا الإمبلم المرسوم"""
    return photo_lines(tool_id) or emblem_lines(tool_id)


def name_lines(text):
    """اسم بخط font5 → 3 أسطر نصف بلوك بتدرّج الموف"""
    g = font5.grid(text)
    w = max(len(r) for r in g)
    g = [r.ljust(w, "·") for r in g] + ["·" * w]      # 6 أسطر
    grad = T.LOGO_GRAD
    out = []
    for yi, y in enumerate(range(0, 6, 2)):
        col = T.lerp(grad, yi / 2)
        line = ""
        for x in range(w):
            t = g[y][x] == "#"
            b = g[y + 1][x] == "#"
            line += _half(t, b, col, col)
        out.append(line)
    return out


def compose(tool, cols, lines):
    emb = emblem_lines(tool["id"])        # الإمبلم المرسوم (مفضّل)
    name = name_lines(tool["name"])
    icon_tag = (T.paint(tool["icon"] + "  ", T.ACCENT)
                + T.paint(T.rtl(tool["tag"]), T.MUTED))
    cat = T.paint("[ ", T.DIM) + T.paint(T.rtl(tool["cat"]), T.ACCENT) + T.paint(" ]", T.DIM)
    desc = T.paint(T.rtl(tool["desc"]), T.MUTED)
    status = (T.paint("○ ", T.MUTED) + T.paint(T.rtl("قيد الإضافة"), T.MUTED)) \
        if not tool.get("ready") else (T.paint("● ", T.WHITE) + T.paint(T.rtl("جاهزة"), T.WHITE))
    hint = T.paint("Enter", T.ACCENT) + T.paint(T.rtl(" رجوع للقائمة"), T.DIM)

    block = []
    block += emb
    block += [""]
    block += name
    block += [""]
    block += [icon_tag, "", cat, "", desc, "", status, "", hint]

    rendered = [center(b, cols) for b in block]
    top = max(0, (lines - len(rendered)) // 2)
    return ["\x1b[2J\x1b[H"] + [""] * top + rendered


def draw(tool):
    size = shutil.get_terminal_size((110, 34))
    sys.stdout.write("\n".join(compose(tool, size.columns, size.lines)))
    sys.stdout.flush()


def show(tool):
    """يعرض شاشة الأداة؛ يرجّع عند Enter/رجوع/خروج"""
    T.enable_colors()
    T.hide_cursor()
    try:
        with Keyboard() as kb:
            last = None
            while True:
                size = shutil.get_terminal_size()
                if size != last:
                    last = size
                    draw(tool)
                k = kb.get(0.3)
                if k in ("enter", "back", "left", "quit"):
                    return
    finally:
        T.show_cursor()


if __name__ == "__main__":
    from tools_registry import TOOLS
    T.enter_alt()
    try:
        show(TOOLS[0])
    finally:
        T.exit_alt()
