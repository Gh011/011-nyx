#!/usr/bin/env python3
"""قائمة الأدوات: تنقّل بالأسهم بحركة سموذ، ثيم موف وأبيض
تُستدعى من app.py، وترجّع id الأداة المختارة أو None لو طلع المستخدم."""
import shutil
import sys
import time
import unicodedata

import theme as T
from keys import Keyboard
from tools_registry import TOOLS


def vis_len(s):
    """الطول المرئي: نتجاهل الدامجة ومحارف التنسيق (العوازل) ونعدّ العريضة باثنين"""
    n = 0
    for ch in s:
        if unicodedata.combining(ch) or unicodedata.category(ch) == "Cf":
            continue
        n += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return n


def pad(s, width):
    return s + " " * max(0, width - vis_len(s))


# ── رسم إطار ─────────────────────────────────────────────
TL, TR, BL, BR, H, V = "╭", "╮", "╰", "╯", "─", "│"
NAME_W = 18          # عرض عمود اسم الأداة (أحرف لاتينية)


def frame(cols):
    """أبعاد اللوحة المتوسّطة"""
    inner = min(66, cols - 6)
    left = max(2, (cols - inner - 2) // 2)
    return inner, left


NAME_W = 18          # عرض عمود اسم الأداة
DEF_INNER = 52       # عرض اللوحة الداخلي الافتراضي


def panel_body(selected, inner, reveal=1.0):
    """صفوف اللوحة فقط (بلا حشو خارجي): إطار + العناصر. عرض كل صف = inner+2"""
    out = []
    title = T.rtl(" اختر أداة ")
    dots = H * (inner - vis_len(title) - 3)
    out.append(T.paint(TL + H, T.DIM) + T.paint(title, T.ACCENT, bold=True)
               + T.paint(dots + H + TR, T.DIM))
    out.append(T.paint(V, T.DIM) + " " * inner + T.paint(V, T.DIM))
    shown = max(1, int(round(len(TOOLS) * reveal)))
    for i, tool in enumerate(TOOLS):
        if i >= shown:
            out.append(T.paint(V, T.DIM) + " " * inner + T.paint(V, T.DIM))
            continue
        num = f"{i + 1}"
        if i == selected:
            row = (T.paint("▌", T.SEL_BAR)
                   + T.paint(f"{num} ", T.ACCENT, T.SEL_BG, bold=True)
                   + T.paint(f" {tool['icon']} ", T.WHITE, T.SEL_BG, bold=True)
                   + T.paint(pad(tool["name"], NAME_W), T.WHITE, T.SEL_BG, bold=True)
                   + T.paint(pad(T.rtl(tool["tag"]) + " ", inner - NAME_W - 5), T.ACCENT, T.SEL_BG))
        else:
            row = (" "
                   + T.paint(f"{num} ", T.DIM)
                   + T.paint(f" {tool['icon']} ", T.DIM)
                   + T.paint(pad(tool["name"], NAME_W), T.TEXT)
                   + T.paint(pad(T.rtl(tool["tag"]), inner - NAME_W - 5), T.MUTED))
        out.append(T.paint(V, T.DIM) + row + T.paint(V, T.DIM))
    out.append(T.paint(V, T.DIM) + " " * inner + T.paint(V, T.DIM))
    out.append(T.paint(BL + H, T.DIM) + T.paint(H * (inner - 2), T.DIM) + T.paint(H + BR, T.DIM))
    return out


def footer_lines(selected):
    """وصف الأداة المحدّدة + سطر التلميحات (بلا حشو خارجي)"""
    desc = T.rtl(TOOLS[selected]["desc"])
    gui = T.rtl("  ◆ واجهة رسومية") if TOOLS[selected]["gui"] else ""
    d = "  " + T.paint("› ", T.ACCENT) + T.paint(desc, T.MUTED) + T.paint(gui, T.DIM)
    hint = ("  " + T.paint("↑↓", T.ACCENT) + T.paint(T.rtl(" تنقّل") + "   ", T.DIM)
            + T.paint("Enter", T.ACCENT) + T.paint(T.rtl(" تشغيل") + "   ", T.DIM)
            + T.paint(f"1-{len(TOOLS)}", T.ACCENT) + T.paint(T.rtl(" سريع") + "   ", T.DIM)
            + T.paint("q/←", T.ACCENT) + T.paint(T.rtl(" رجوع"), T.DIM))
    return [d, "", hint]


def build_rows(selected, cols, reveal=1.0):
    """القائمة وحدها متوسّطة أفقيًا (للاستخدام المستقل)"""
    inner, left = frame(cols)
    pre = " " * left
    out = [pre + r for r in panel_body(selected, inner, reveal)]
    out.append("")
    for f in footer_lines(selected):
        out.append(pre + f if f else "")
    return out


def render(selected, cols, lines_total, reveal=1.0, header_fn=None):
    """يركّب الشعار (فوق) + القائمة (تحت) في شاشة وحدة متوسّطة"""
    rows = build_rows(selected, cols, reveal)
    head = []
    if header_fn is not None:
        budget = lines_total - len(rows) - 2
        if budget >= 7:
            head, _ = header_fn(cols, budget)
    block = head + ([""] if head else []) + rows
    top = max(0, (lines_total - len(block)) // 2)
    return [""] * top + block


def draw(selected, reveal=1.0, header_fn=None):
    """رسم بلا وميض: نرجع المؤشر للأعلى ونكتب فوق الإطار القديم،
    ونمسح بقية كل سطر وما تحت الإطار بدل مسح الشاشة كاملة."""
    size = shutil.get_terminal_size((100, 32))
    out = render(selected, size.columns, size.lines, reveal, header_fn)
    buf = "\x1b[H" + "\n".join(line + "\x1b[K" for line in out) + "\x1b[J"
    sys.stdout.write(buf)
    sys.stdout.flush()


def choose(header_fn=None):
    """يرجّع id الأداة، أو None لو طلع. header_fn(cols, max_lines)->(أسطر، ارتفاع)
    يرسم فوق القائمة في نفس الشاشة (الشعار مثلًا)."""
    T.enable_colors()
    T.hide_cursor()
    sel = 0
    sys.stdout.write("\x1b[2J")      # مسح واحد عند الدخول فقط (بلا وميض بعده)
    try:
        with Keyboard() as kb:
            last_size = shutil.get_terminal_size()
            # ظهور ناعم للقائمة (الشعار ثابت فوقها)
            for step in range(1, 7):
                draw(sel, step / 6, header_fn)
                time.sleep(0.025)
            draw(sel, 1.0, header_fn)
            while True:
                k = kb.get(0.3)
                size = shutil.get_terminal_size()
                if size != last_size:
                    last_size = size
                    draw(sel, 1.0, header_fn)
                if k is None:
                    continue
                if k in ("up", "down"):
                    sel = (sel + (1 if k == "down" else -1)) % len(TOOLS)
                    draw(sel, 1.0, header_fn)
                elif k == "home":
                    sel = 0
                    draw(sel, 1.0, header_fn)
                elif k == "end":
                    sel = len(TOOLS) - 1
                    draw(sel, 1.0, header_fn)
                elif k and k.isdigit() and 1 <= int(k) <= len(TOOLS):
                    sel = int(k) - 1
                    draw(sel, 1.0, header_fn)
                    time.sleep(0.12)
                    return TOOLS[sel]["id"]
                elif k == "enter":
                    return TOOLS[sel]["id"]
                elif k in ("quit", "back", "left"):
                    return None          # رجوع للبانر الرئيسي
    finally:
        T.show_cursor()


if __name__ == "__main__":
    import banner
    T.enter_alt()
    try:
        choice = choose(banner.compact)
    finally:
        T.exit_alt()
    print("اخترت:", choice)
