#!/usr/bin/env python3
"""بانر 011&NYX: الشعار يسار والبنت يمين، ثيم أحمر وأبيض
يرسم نفسه من جديد كل ما تغيّر حجم التيرمنال، ويتوسّط الشاشة.
  python3 banner.py          وضع حي (q أو Enter = خروج)
  python3 banner.py --print  يطبعه مرة وحدة"""
import os
import shutil
import sys
import time

import logo
import theme as _T
from art import ALPHA, GIRLS

# ── الثيم: أحمر وأبيض (مصدره الموحّد theme.py) ─────────────
WHITE = _T.WHITE
LOGO_GRAD = _T.LOGO_GRAD
SHADOW = _T.SHADOW
GIRL_PAL = _T.GIRL_PAL
TEXT = _T.TEXT
MUTED = _T.MUTED
ACCENT = _T.ACCENT
FADE = _T.FADE

GAP = 4
BLANK = (" ", None, None)


def lerp(stops, t):
    t = max(0.0, min(1.0, t))
    seg = t * (len(stops) - 1)
    i = min(int(seg), len(stops) - 2)
    f = seg - i
    a, b = stops[i], stops[i + 1]
    return tuple(round(a[k] + (b[k] - a[k]) * f) for k in range(3))


def text_cells(s, fg):
    return [(c, fg, None) for c in s]


def half_cells(grid, color_of):
    """شبكة أنصاف أسطر → خلايا ▀▄ بلونين"""
    rows = []
    for y in range(0, len(grid), 2):
        top_l = grid[y]
        bot_l = grid[y + 1] if y + 1 < len(grid) else None
        row = []
        for x in range(len(top_l)):
            t = color_of(top_l, x, y)
            b = color_of(bot_l, x, y + 1) if bot_l else None
            if t and b:
                row.append(("█", t, None) if t == b else ("▀", t, b))
            elif t:
                row.append(("▀", t, None))
            elif b:
                row.append(("▄", b, None))
            else:
                row.append(BLANK)
        rows.append(row)
    return rows


# ── الشعار ───────────────────────────────────────────────
def logo_cells(kind):
    if isinstance(kind, int):
        grid = logo.pixels(kind)
        w, h = len(grid[0]), len(grid)
        def color_of(line, x, y):
            c = line[x]
            if c == "F":
                return lerp(LOGO_GRAD, (x / w) * 0.75 + (y / h) * 0.25)
            return SHADOW if c == "S" else None
        return half_cells(grid, color_of)
    lines = logo.big() if kind == "big" else logo.small()
    w = max(len(l) for l in lines)
    rows = []
    for y, line in enumerate(lines):
        row = []
        for x, ch in enumerate(line):
            if ch == " ":
                row.append(BLANK)
            elif ch in "█▀▄":
                row.append((ch, lerp(LOGO_GRAD, (x / w) * 0.75 + (y / len(lines)) * 0.25), None))
            else:
                row.append((ch, SHADOW, None))
        rows.append(row)
    return rows


# ── البنت ────────────────────────────────────────────────
def girl_cells(size):
    if not size:
        return []
    def color_of(line, x, y):
        pair = line[x * 2:x * 2 + 2]
        if pair[0] == ".":
            return None
        al = int(pair[1]) / 3
        return tuple(round(v * al) for v in lerp(GIRL_PAL, ALPHA.index(pair[0]) / 31))
    return _girl_rows(GIRLS[size], color_of)


def _girl_rows(art, color_of):
    w = len(art[0]) // 2
    rows = []
    for y in range(0, len(art), 2):
        top_l, bot_l = art[y], art[y + 1] if y + 1 < len(art) else "." * len(art[y])
        row = []
        for x in range(w):
            t, b = color_of(top_l, x, y), color_of(bot_l, x, y + 1)
            if t and b:
                row.append(("▀", t, b))
            elif t:
                row.append(("▀", t, None))
            elif b:
                row.append(("▄", b, None))
            else:
                row.append(BLANK)
        rows.append(row)
    return rows


# ── التجميع ──────────────────────────────────────────────
def left_block(kind, tagline="kali toolkit", version="v1.0"):
    rows = logo_cells(kind)
    rows += [
        [],
        text_cells("▸ ", ACCENT) + text_cells(" ".join(tagline.upper()), TEXT),
        text_cells("  every tool, one search away", MUTED),
        [],
        text_cells("  " + version, ACCENT) + text_cells("  ·  coded by ", MUTED) + text_cells("011", TEXT),
    ]
    return rows


def build(kind, size):
    left = left_block(kind)
    left_w = max(len(r) for r in left)
    girl = girl_cells(size)
    gh = len(girl)
    top = max(0, (gh - len(left)) // 2)
    total = max(gh, top + len(left))
    rows = []
    for i in range(total):
        li = i - top
        lrow = left[li] if 0 <= li < len(left) else []
        row = list(lrow)
        if i < gh:
            row += [BLANK] * (left_w - len(lrow) + GAP) + girl[i]
        rows.append(row)
    width = max(len(r) for r in rows)
    line = [("─", lerp([FADE, ACCENT, WHITE, ACCENT, FADE], x / max(1, width - 1)), None)
            for x in range(width)]
    return rows + [[], line]


_cache = {}


def dims(kind, size):
    key = (kind, size)
    if key not in _cache:
        rows = build(kind, size)
        _cache[key] = (max(len(r) for r in rows), len(rows), rows)
    return _cache[key]


def layout(cols, lines):
    """يجرّب كل أحجام الشعار والبنت ويختار اللي يعبّي الشاشة أكثر"""
    best, best_score = None, -1
    for _, kind in logo.TIERS:
        left = left_block(kind)
        lw, lh = max(len(r) for r in left), len(left)
        for size in [None] + sorted(GIRLS):
            w, h, _ = dims(kind, size)
            if w > cols - 2 or h > lines - 2:
                continue
            gw = w - lw - GAP
            if size and size < lh + 2:        # البنت لازم تكون أطول من الشعار
                continue
            if size and lw > gw * 1.5:        # الشعار ما يطغى على البنت
                continue
            score = lw * lh + gw * h * 2.5
            if score > best_score:
                best, best_score = (kind, size), score
    return best or ("small", None)


def to_ansi(row):
    out, last = [], None
    for ch, fg, bg in row:
        if (fg, bg) != last:
            seq = "\x1b[0m"
            if fg:
                seq += "\x1b[38;2;%d;%d;%dm" % fg
            if bg:
                seq += "\x1b[48;2;%d;%d;%dm" % bg
            out.append(seq)
            last = (fg, bg)
        out.append(ch)
    return "".join(out) + "\x1b[0m"


def render(cols, lines):
    """البانر كنص جاهز، متوسّط بالطول والعرض"""
    w, h, rows = dims(*layout(cols, lines))
    pad_x = " " * max(0, (cols - w) // 2)
    pad_y = max(0, (lines - h) // 2)
    return ["" for _ in range(pad_y)] + [pad_x + to_ansi(r) for r in rows]


def compact(cols, max_lines):
    """البانر بلا حشو عمودي، يختار حجمًا يدخل في max_lines، متوسّط أفقيًا
    يرجّع (الأسطر، ارتفاعها) ليوضع فوق القائمة في نفس الشاشة"""
    w, h, rows = dims(*layout(cols, max_lines))
    pad_x = " " * max(0, (cols - w) // 2)
    return [pad_x + to_ansi(r) for r in rows], h


# ── الوضع الحي ───────────────────────────────────────────
QUIT_KEYS = ("q", "Q", "\r", "\n")


def quit_pressed():
    """يقرأ كل الأزرار المنتظرة؛ يطلع بس مع q أو Enter
    (عجلة الفارة والأسهم تتجاهل عشان ما يختفي البانر)"""
    keys = ""
    if os.name == "nt":
        import msvcrt
        while msvcrt.kbhit():
            keys += msvcrt.getwch()
    else:
        import select
        while select.select([sys.stdin], [], [], 0)[0]:
            ch = os.read(sys.stdin.fileno(), 64).decode(errors="ignore")
            if not ch:
                break
            keys += ch
    # نشيل تسلسلات الأسهم والفارة (ESC [ ...)
    i, clean = 0, ""
    while i < len(keys):
        if keys[i] == "\x1b":
            i += 1
            if i < len(keys) and keys[i] in "[O":
                i += 1
                while i < len(keys) and not keys[i].isalpha() and keys[i] != "~":
                    i += 1
            i += 1
            continue
        clean += keys[i]
        i += 1
    return any(k in clean for k in QUIT_KEYS)


def live():
    out = sys.stdout
    old = None
    if os.name != "nt":
        import termios
        import tty
        old = termios.tcgetattr(sys.stdin)
        tty.setcbreak(sys.stdin.fileno())
    else:
        os.system("")
    out.write("\x1b[?1049h\x1b[?25l")   # شاشة بديلة + إخفاء المؤشر
    try:
        last, first = None, True
        while True:
            size = shutil.get_terminal_size((120, 40))
            if size != last:
                last = size
                lines = render(size.columns, size.lines)
                out.write("\x1b[2J\x1b[H")
                for i, l in enumerate(lines):
                    out.write(l + ("\n" if i < len(lines) - 1 else ""))
                    if first:
                        out.flush()
                        time.sleep(0.02)
                out.flush()
                first = False
            if quit_pressed():
                break
            time.sleep(0.08)
    except KeyboardInterrupt:
        pass
    finally:
        out.write("\x1b[0m\x1b[?25h\x1b[?1049l")
        out.flush()
        if old is not None:
            import termios
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old)


def show_once():
    if os.name == "nt":
        os.system("")
    size = shutil.get_terminal_size((120, 40))
    for l in render(size.columns, size.lines - 2):
        print(l)


if __name__ == "__main__":
    if "--print" in sys.argv or not sys.stdout.isatty():
        show_once()
    else:
        live()
