#!/usr/bin/env python3
"""011&NYX — الواجهة الرئيسية
البانر ثم قائمة الأدوات. شغّل:  python3 app.py"""
import importlib
import shutil
import sys
import time

import banner
import menu
import theme as T
import tool_screen
from keys import Keyboard
from tools_registry import by_id


def splash():
    """شاشة البانر الكبير لحاله (مثل أول). Enter = القائمة، q = خروج.
    الأسهم وعجلة الفارة تتجاهل عشان ما يختفي."""
    T.hide_cursor()
    try:
        with Keyboard() as kb:
            last = None
            first = True
            while True:
                size = shutil.get_terminal_size((110, 34))
                if size != last:
                    last = size
                    T.clear()
                    lines = banner.render(size.columns, size.lines - 2)
                    sys.stdout.write("\n".join(lines))
                    hint = (T.paint("  Enter", T.ACCENT) + T.paint(T.rtl(" للقائمة") + "     ", T.DIM)
                            + T.paint("q", T.ACCENT) + T.paint(T.rtl(" خروج"), T.DIM))
                    cx = max(0, (size.columns - 24) // 2)
                    sys.stdout.write("\n\n" + " " * cx + hint)
                    sys.stdout.flush()
                    first = False
                k = kb.get(0.3)
                if k == "enter":
                    return True
                if k == "quit":
                    return False
    finally:
        T.show_cursor()


def run_tool(tool_id):
    """الأدوات المنفّذة تشتغل في الشاشة العادية (عشان تطلع كاملة وتفاعلية)؛
    غير المنفّذة تعرض شاشة الأداة (إمبلم + اسم)."""
    tool = by_id(tool_id)
    try:
        mod = importlib.import_module(f"tools_impl.{tool_id}")
    except ModuleNotFoundError:
        return tool_screen.show(tool)
    T.exit_alt()
    T.show_cursor()
    try:
        mod.run(tool)
    except KeyboardInterrupt:
        pass
    except Exception as e:                       # noqa: BLE001
        # أي خطأ في الأداة ما يطيّح البرنامج — نعرضه ونرجع للقائمة
        print("\n" + T.paint("  ! ", T.ACCENT) + T.paint(T.rtl(f"صار خطأ: {e}"), T.TEXT))
        try:
            input(T.paint("  Enter " + "للرجوع", T.DIM))
        except (EOFError, KeyboardInterrupt):
            pass
    finally:
        T.enter_alt()
        T.hide_cursor()


def main():
    T.enable_colors()
    T.enter_alt()
    try:
        while True:
            if not splash():           # بانر كبير لحاله (q = خروج نهائي)
                return
            while True:
                choice = menu.choose()  # شاشة القائمة لحالها
                if choice is None:      # q/← = رجوع للبانر الرئيسي
                    break
                run_tool(choice)
    finally:
        T.exit_alt()
        sys.stdout.flush()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        T.exit_alt()
    print(T.paint(T.rtl("مع السلامة 👋"), T.ACCENT))
