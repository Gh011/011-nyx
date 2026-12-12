#!/usr/bin/env python3
"""Metasploit — منصة الاستغلال"""
from . import _common as C


def run(tool):
    C.header(tool)
    kind = C.choose("وش تبي", [
        "ابحث عن استغلال (سريع)",
        "افتح msfconsole كامل",
    ])
    if C.is_back(kind):
        return
    if kind == 0:
        term = C.ask("كلمة البحث (مثال: smb، apache، ms17)", required=True)
        if C.is_back(term):
            return
        C.run_cmd(["msfconsole", "-q", "-x", f"search {term}; exit"],
                  note="أول تشغيل لميتاسبلويت ياخذ شوي", analyze="metasploit")
    elif kind == 1:
        C.info("تطلع من msfconsole بكتابة exit")
        C.run_interactive(["msfconsole", "-q"])
    C.pause()
