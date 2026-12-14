#!/usr/bin/env python3
"""تحديث الأداة من داخل القائمة: يجيب آخر نسخة من GitHub ثم يعيد تشغيل الأداة.
الشغل الفعلي في أمر `011 update` (ملف 011.sh) عشان المنطق يكون في مكان واحد."""
import os
import subprocess
import sys
from pathlib import Path

import theme as T
import tool_screen as TS
from . import _common as C

ROOT = Path(__file__).resolve().parent.parent
INSTALLED = Path("/opt/011-nyx")
LAUNCHER = Path("/usr/local/bin/011")


def _plan():
    """أمر التحديث المناسب: نسخة مركّبة، أو مجلد git، أو None"""
    if ROOT == INSTALLED and LAUNCHER.exists():
        return [str(LAUNCHER), "update"]
    if (ROOT / ".git").exists() and C.have("git"):
        return ["git", "-C", str(ROOT), "pull", "--ff-only"]
    return None


def _version():
    """رقم النسخة الحالية، عشان نعرف هل تغيّر شي بعد التحديث"""
    if (ROOT / ".git").exists():
        r = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                           capture_output=True, text=True)
        return r.stdout.strip()
    try:
        return (ROOT / "VERSION").read_text().strip()
    except OSError:
        return ""


def _restart():
    """يشغّل النسخة الجديدة مكان القديمة (الكود القديم للحين في الذاكرة)"""
    sys.stdout.flush()
    os.chdir(ROOT)
    os.execv(sys.executable, [sys.executable, str(ROOT / "app.py")])


def run(tool):
    C.clear()
    print()
    for line in TS.name_lines(tool["name"]):
        print(C._c(line))
    print()
    cmd = _plan()
    if cmd is None:
        C.warn("ما أقدر أحدّث هذي النسخة من هنا")
        C.info("ركّب الأداة بـ install.sh من صفحتها في GitHub، وبعدها يشتغل الزر")
        C.pause()
        return
    C.info("ممكن يطلب كلمة سر الجهاز عشان يركّب النسخة الجديدة")
    print()
    sys.stdout.flush()
    before = _version()
    code = subprocess.run(cmd).returncode
    print()
    if code != 0:
        C.warn("ما اكتمل التحديث، جرّب مرة ثانية")
        C.pause()
    elif _version() == before:
        C.info("ما فيه تحديث جديد، عندك آخر نسخة")
        C.pause()
    else:
        C.info("تم التحديث")
        C.pause("لتشغيل النسخة الجديدة")
        _restart()
