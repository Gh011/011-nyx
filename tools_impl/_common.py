#!/usr/bin/env python3
"""أدوات مشتركة لتنفيذ أدوات 011&NYX: رأس موحّد، أسئلة، وتشغيل الأوامر.
تشتغل في الشاشة العادية (بعد الخروج من الشاشة البديلة) عشان الأدوات الحقيقية
تطلع بسرعتها الكاملة وتفاعلها الطبيعي."""
import shutil
import subprocess
import sys

import analyzer
import error_tr
import theme as T
import tool_screen as TS

W = lambda: shutil.get_terminal_size((100, 30)).columns

# قيمة خاصة تعني "رجوع" — الأداة ترجّع للقائمة إذا شافتها
CANCEL = object()
BACK_WORDS = {"q", "رجوع", "back", "خروج", "0", "b"}


def is_back(v):
    """هل المستخدم طلب الرجوع؟ (CANCEL أو None)"""
    return v is CANCEL or v is None

# ألوان شدّة النتائج (أزرق مؤكدة / أخضر قوي / أصفر محتمل / أحمر لا فايدة)
SEV = {
    "blue":   ((0x5a, 0xc8, 0xff), "مؤكدة"),
    "green":  ((0x4a, 0xd6, 0x84), "قوي"),
    "yellow": ((0xe8, 0xc3, 0x4a), "محتمل"),
    "red":    ((0xef, 0x6b, 0x6b), "لا فايدة"),
}


def _c(s):
    return " " * max(0, (W() - TS.visw(s)) // 2) + s


def clear():
    sys.stdout.write("\x1b[2J\x1b[H")
    sys.stdout.flush()


def header(tool):
    """رأس الأداة: إمبلم صغير + الاسم + الوصف + تنبيه الاستخدام"""
    clear()
    print()
    for line in TS.emblem_lines(tool["id"])[:7]:
        print(_c(line))
    print()
    for line in TS.name_lines(tool["name"]):
        print(_c(line))
    print()
    print(_c(T.paint("› ", T.ACCENT) + T.paint(T.rtl(tool["desc"]), T.MUTED)))
    print(_c(T.paint(T.rtl("استخدمها على أنظمة تملكها أو بتصريح فقط"), T.DIM)))
    print(_c(T.paint("─" * 46, T.DIM)))
    print()


def rule():
    print(T.paint("─" * W(), T.DIM))


def info(msg):
    print(T.paint("  » ", T.ACCENT) + T.paint(T.rtl(msg), T.MUTED))


def warn(msg):
    print(T.paint("  ! ", T.WHITE) + T.paint(T.rtl(msg), T.WHITE))


def ask(label, default=None, required=False):
    """سؤال نصّي؛ يرجّع القيمة، أو None لو فاضي وغير مطلوب، أو CANCEL لو طلب رجوع"""
    tip = T.paint(f"  [{default}]", T.DIM) if default else ""
    hint = T.paint(T.rtl("(q رجوع)"), T.DIM)
    while True:
        # السؤال العربي بسطر لحاله، وسطر الإدخال نظيف تحته — عشان الكتابة
        # اللاتينية ما تختلط بالعربي فتنعكس في الطرفية
        print(T.paint("  ◆ ", T.ACCENT) + T.paint(T.rtl(label), T.TEXT) + tip
              + "   " + hint)
        sys.stdout.write(T.paint("  ‹ ", T.ACCENT))
        sys.stdout.flush()
        try:
            val = input().strip()
        except EOFError:
            return default
        if val.lower() in BACK_WORDS:
            return CANCEL
        if not val:
            val = default
        if val:
            return val
        if not required:
            return None
        warn("لازم تدخل قيمة (أو q للرجوع)")


def choose(label, options):
    """قائمة مرقّمة؛ يرجّع index المختار، أو CANCEL لو طلب رجوع (0 / q / فاضي)"""
    print(T.paint("  ◆ ", T.ACCENT) + T.paint(T.rtl(label), T.TEXT)
          + T.paint(T.rtl("   (0 رجوع)"), T.DIM))
    for i, op in enumerate(options, 1):
        print("    " + T.paint(f"{i}", T.ACCENT) + T.paint(") ", T.DIM)
              + T.paint(T.rtl(op), T.TEXT))
    while True:
        sys.stdout.write(T.paint("  ‹ ", T.DIM))
        sys.stdout.flush()
        try:
            val = input().strip()
        except EOFError:
            return CANCEL
        if val.lower() in BACK_WORDS:
            return CANCEL
        if val.isdigit() and 1 <= int(val) <= len(options):
            return int(val) - 1


def have(binary):
    return shutil.which(binary) is not None


def missing(binary):
    clear()
    warn(f"الأداة '{binary}' مو مركّبة على النظام")
    info(f"ركّبها بـ: sudo apt install {binary}")
    pause()


def wrap_ar(text, width):
    """تقسيم نص عربي على أسطر بعرض معيّن (بالكلمات)"""
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 <= width:
            cur = (cur + " " + w).strip()
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines or [""]


def show_analysis(tool_id, text, target=None):
    """يعرض تحليل النتائج ملوّنًا: أزرق مؤكدة، أخضر قوي، أصفر محتمل، أحمر لا فايدة، مع شرح عربي"""
    findings = analyzer.analyze(tool_id, text, target)
    if findings is None:
        return
    blues = [f for f in findings if f["sev"] == "blue"]
    greens = [f for f in findings if f["sev"] == "green"]
    yellows = [f for f in findings if f["sev"] == "yellow"]
    reds = [f for f in findings if f["sev"] == "red"]
    print()
    head = (T.paint("  ▟ ", T.ACCENT) + T.paint(T.rtl("التحليل"), T.WHITE, bold=True) + "   "
            + T.paint(f"● {len(blues)}", SEV["blue"][0]) + " "
            + T.paint(f"● {len(greens)}", SEV["green"][0]) + " "
            + T.paint(f"● {len(yellows)}", SEV["yellow"][0]) + " "
            + T.paint(f"● {len(reds)}", SEV["red"][0]))
    print(head)
    # دليل الألوان
    legend = "   ".join(T.paint("● ", SEV[s][0]) + T.paint(T.rtl(SEV[s][1]), T.DIM)
                        for s in ("blue", "green", "yellow", "red"))
    print("  " + legend)
    print(T.paint("  " + "─" * 46, T.DIM))
    wrapw = min(64, W() - 10)
    for f in blues + greens + yellows:
        color = SEV[f["sev"]][0]
        print("  " + T.paint("● ", color) + T.paint(f["title"], T.WHITE, bold=True))
        for ln in wrap_ar(f["why"], wrapw):
            print("      " + T.paint(T.rtl(ln), T.MUTED))
        print()
    for f in reds:
        print("  " + T.paint("● ", SEV["red"][0]) + T.paint(f["title"], T.DIM)
              + T.paint("  " + T.rtl(f["why"]), T.DIM))
    if not findings:
        print("  " + T.paint(T.rtl("ما طلع شي واضح — راجع المخرجات فوق"), T.MUTED))


def show_errors(text, cmd=None):
    """مترجم الأخطاء: لو فيه خطأ إنجليزي معروف، يشرحه بالعربي مع الحل"""
    issues = error_tr.translate(text, cmd)
    if not issues:
        return
    print()
    print(T.paint("  ⚠ ", T.ACCENT)
          + T.paint(T.rtl("مترجم الأخطاء"), T.WHITE, bold=True))
    print(T.paint("  " + "─" * 46, T.DIM))
    wrapw = min(64, W() - 12)
    for it in issues:
        print("  " + T.paint("✗ ", SEV["red"][0])
              + T.paint(T.rtl("المشكلة: "), T.WHITE, bold=True))
        for ln in wrap_ar(it["problem"], wrapw):
            print("      " + T.paint(T.rtl(ln), T.MUTED))
        print("  " + T.paint("➜ ", SEV["green"][0])
              + T.paint(T.rtl("الحل: "), T.WHITE, bold=True))
        for ln in wrap_ar(it["fix"], wrapw):
            print("      " + T.paint(T.rtl(ln), SEV["green"][0]))
        print()


def run_cmd(cmd, note=None, analyze=None, target=None):
    """يشغّل أمرًا حقيقيًا ويعرض مخرجاته مباشرة (بسرعته الكاملة)، ثم يحلّلها.
    analyze = id الأداة لتشغيل المحلّل. Ctrl+C يوقف الأداة ويحلّل اللي طلع."""
    if not have(cmd[0]):
        return missing(cmd[0])
    print()
    print(T.paint("  $ ", T.ACCENT) + T.paint(" ".join(cmd), T.MUTED))
    if note:
        info(note)
    rule()
    print()
    captured = []
    proc = None
    try:
        proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, bufsize=1, errors="replace")
        for line in proc.stdout:
            sys.stdout.write(line)
            sys.stdout.flush()
            captured.append(line)
        proc.wait()
    except KeyboardInterrupt:
        if proc:
            proc.terminate()
        print()
        info("أوقفت الأداة")
    except Exception as e:                       # noqa: BLE001
        warn(f"صار خطأ: {e}")
    print()
    rule()
    out = "".join(captured)
    show_errors(out, cmd)
    if analyze:
        show_analysis(analyze, out, target)
    return out


def run_interactive(cmd, note=None):
    """للأدوات التفاعلية (msfconsole) — بدون التقاط ولا تحليل"""
    if not have(cmd[0]):
        return missing(cmd[0])
    print()
    print(T.paint("  $ ", T.ACCENT) + T.paint(" ".join(cmd), T.MUTED))
    if note:
        info(note)
    rule()
    print()
    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        pass
    print()
    rule()


def launch_gui(cmd, name):
    """يفتح أداة رسومية في الخلفية ويرجّع فورًا"""
    if not have(cmd[0]):
        return missing(cmd[0])
    try:
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
        info(f"فتحت {name} في نافذة منفصلة")
    except Exception as e:                        # noqa: BLE001
        warn(f"ما قدرت أفتح {name}: {e}")


def pause(label="للرجوع للقائمة"):
    print()
    sys.stdout.write("  " + T.paint("Enter", T.ACCENT)
                     + T.paint(T.rtl(" " + label), T.DIM) + " ")
    sys.stdout.flush()
    try:
        input()
    except EOFError:
        pass


def _explain(ex):
    """يطبع شرح الثغرة: الفايدة، وين توديك، وش تسوي بعدها"""
    wrapw = min(66, W() - 10)
    rows = [("💡", "الفايدة", ex.get("fayda", "")),
            ("➜", "وين توديك", ex.get("wen", "")),
            ("▶", "وش تسوي بعدها", ex.get("baad", ""))]
    for icon, head, body in rows:
        print("  " + T.paint(icon + " ", SEV["blue"][0])
              + T.paint(T.rtl(head), T.WHITE, bold=True))
        for ln in wrap_ar(body, wrapw):
            print("      " + T.paint(T.rtl(ln), T.MUTED))
        print()


def verify_loop(tool_id, text, target=None):
    """شاشة التحقّق التفاعلية: نتائج خضراء مرقّمة → تختار رقم → نتأكد تلقائيًا.
    مؤكدة → شرح كامل بالأزرق. كاذبة → أحمر ورجوع تختار غيرها (التحاليل محفوظة)."""
    import re as _re
    findings = analyzer.analyze(tool_id, text, target) or []
    items = [f for f in findings if f.get("verify")]
    if not items:
        return
    done = {}            # الرقم → نتيجة التحقّق (blue/red) عشان ما تضيع
    while True:
        print()
        print(T.paint("  ▟ ", T.ACCENT)
              + T.paint(T.rtl("التحقّق التلقائي — اختر رقم عشان أتأكد منه"), T.WHITE, bold=True))
        print(T.paint("  " + "─" * 46, T.DIM))
        for i, f in enumerate(items, 1):
            mark = ""
            if i in done:
                mark = (T.paint("  ✓ مؤكدة", SEV["blue"][0]) if done[i] == "blue"
                        else T.paint("  ✗ كاذبة", SEV["red"][0]))
            dot = T.paint("● ", SEV[f["sev"]][0])
            print("  " + T.paint(f"[{i}] ", T.ACCENT) + dot
                  + T.paint(f["title"], T.TEXT) + mark)
        print("  " + T.paint("[0] ", T.ACCENT) + T.paint(T.rtl("رجوع للقائمة"), T.DIM))
        sys.stdout.write("  " + T.paint("‹ ", T.DIM))
        sys.stdout.flush()
        try:
            val = input().strip()
        except EOFError:
            return
        if val in ("0", "q", "رجوع", "") or val.lower() == "back":
            return
        if not val.isdigit() or not (1 <= int(val) <= len(items)):
            continue
        f = items[int(val) - 1]
        v = f["verify"]
        print()
        info(f"أتحقّق من: {f['title']}")
        out = run_cmd(v["cmd"])          # تشغيل حقيقي مباشر (بلا تحليل)
        if _re.search(v["ok"], out):
            done[int(val)] = "blue"
            print(T.paint("  ✓ ", SEV["blue"][0])
                  + T.paint(T.rtl("مؤكدة! الخدمة/الثغرة حقيقية. هذا شرحها:"), SEV["blue"][0], bold=True))
            print()
            _explain(v["explain"])
        else:
            done[int(val)] = "red"
            print(T.paint("  ✗ ", SEV["red"][0])
                  + T.paint(T.rtl("ما تأكّدت — غالبًا إنذار كاذب، تجاهلها."), SEV["red"][0], bold=True))
            print("  " + T.paint(T.rtl("ارجع واختر وحدة ثانية، التحاليل محفوظة."), T.DIM))
        pause("للرجوع لقائمة التحقّق")
