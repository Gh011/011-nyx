#!/usr/bin/env python3
"""الشاشة الرئيسية المدمجة:
  اليمين = البنت كبيرة بطول الشاشة (أساسية)
  اليسار = الشعار فوق ثم قائمة الأدوات تحته
كل شي يتكيّف مع حجم التيرمنال."""
import re
import shutil
import sys
import time
import unicodedata

import banner
import menu
import theme as T
from keys import Keyboard
from tools_registry import TOOLS

GAP = 4              # المسافة بين العمود والبنت
_SGR = re.compile(r"\x1b\[[0-9;]*m")


def visw(s):
    """العرض المرئي لسطر فيه أكواد ألوان"""
    plain = _SGR.sub("", s)
    n = 0
    for ch in plain:
        if unicodedata.combining(ch) or unicodedata.category(ch) == "Cf":
            continue
        n += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return n


def vpad(s, width):
    return s + " " * max(0, width - visw(s))


def cells_to_ansi(rows):
    """صفوف خلايا البانر → أسطر ملوّنة، مع توحيد العرض"""
    w = max(len(r) for r in rows)
    out = []
    for r in rows:
        r = list(r) + [banner.BLANK] * (w - len(r))
        out.append(banner.to_ansi(r))
    return out


def logo_lines(max_w):
    """أكبر شعار عرضه <= max_w"""
    best = None
    for _, kind in banner.logo.TIERS:
        cells = banner.logo_cells(kind)
        w = max(len(r) for r in cells)
        if w <= max_w:
            best = cells
    if best is None:
        best = banner.logo_cells("small")
    return cells_to_ansi(best)


def girl_width(size):
    return len(banner.GIRLS[size][0]) // 2 if size else 0


def girl_lines(size):
    if not size:
        return [], 0, 0
    rows = banner.girl_cells(size)
    lines = cells_to_ansi(rows)
    return lines, len(lines), max(len(r) for r in rows)


def compose(selected, cols, lines, reveal=1.0):
    margin = 2
    inner = min(menu.DEF_INNER, max(30, cols - 40))
    panel = menu.panel_body(selected, inner, reveal)
    foot = menu.footer_lines(selected)

    # العمود الأيسر: شعار + فراغ + لوحة + فراغ + تذييل
    left_w_cap = inner + 2
    logo = logo_lines(left_w_cap)
    left = logo + [""] + panel + [""] + foot
    left_w = max(visw(x) for x in left)
    left_h = len(left)

    # البنت: أكبر حجم يدخل طولًا وعرضًا
    girl_size = None
    for s in sorted(banner.GIRLS):
        gw = girl_width(s)
        if s <= lines - 2 and left_w + GAP + gw <= cols - margin * 2:
            girl_size = s
    gl, gh, gw = girl_lines(girl_size)

    block_h = max(left_h, gh)
    lt = (block_h - left_h) // 2       # توسيط العمودين عموديًا
    gt = (block_h - gh) // 2
    total_w = left_w + (GAP + gw if gw else 0)
    pad_x = " " * max(0, (cols - total_w) // 2)

    rows = []
    for i in range(block_h):
        li = i - lt
        left_part = left[li] if 0 <= li < left_h else ""
        line = pad_x + vpad(left_part, left_w)
        gi = i - gt
        if gw and 0 <= gi < gh:
            line += " " * GAP + gl[gi]
        rows.append(line)

    top = max(0, (lines - block_h) // 2)
    return ["\x1b[2J\x1b[H"] + [""] * top + rows


def draw(selected, reveal=1.0):
    size = shutil.get_terminal_size((110, 34))
    sys.stdout.write("\n".join(compose(selected, size.columns, size.lines, reveal)))
    sys.stdout.flush()


def choose():
    """يعرض الشاشة المدمجة ويرجّع id الأداة، أو None عند الخروج"""
    T.enable_colors()
    T.hide_cursor()
    sel = 0
    try:
        with Keyboard() as kb:
            last = shutil.get_terminal_size()
            for step in range(1, 7):        # ظهور ناعم للقائمة
                draw(sel, step / 6)
                time.sleep(0.025)
            draw(sel, 1.0)
            while True:
                k = kb.get(0.3)
                size = shutil.get_terminal_size()
                if size != last:
                    last = size
                    draw(sel)
                if k is None:
                    continue
                if k in ("up", "down"):
                    sel = (sel + (1 if k == "down" else -1)) % len(TOOLS)
                    draw(sel)
                elif k == "home":
                    sel = 0
                    draw(sel)
                elif k == "end":
                    sel = len(TOOLS) - 1
                    draw(sel)
                elif k and k.isdigit() and 1 <= int(k) <= len(TOOLS):
                    sel = int(k) - 1
                    draw(sel)
                    time.sleep(0.12)
                    return TOOLS[sel]["id"]
                elif k == "enter":
                    return TOOLS[sel]["id"]
                elif k == "quit":
                    return None
    finally:
        T.show_cursor()


if __name__ == "__main__":
    T.enter_alt()
    try:
        c = choose()
    finally:
        T.exit_alt()
    print("اخترت:", c)
