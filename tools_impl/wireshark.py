#!/usr/bin/env python3
"""Wireshark — تحليل ترافيك الشبكة"""
import os

from . import _common as C


def run(tool):
    C.header(tool)
    kind = C.choose("وش تبي", [
        "افتح Wireshark (واجهة رسومية)",
        "حلّل ملف لقطة (pcap) — ملخّص البروتوكولات",
        "معلومات ملف لقطة",
    ])
    if C.is_back(kind):
        return
    if kind == 0:
        C.launch_gui(["wireshark"], "Wireshark")
    elif kind in (1, 2):
        path = C.ask("مسار ملف اللقطة (.pcap / .pcapng)", required=True)
        if C.is_back(path):
            return
        if not os.path.exists(path):
            C.warn("الملف مو موجود")
            return C.pause()
        if kind == 1:
            C.run_cmd(["tshark", "-r", path, "-q", "-z", "io,phs"], analyze="wireshark")
        else:
            C.run_cmd(["capinfos", path])
    C.pause()
