#!/usr/bin/env python3
"""John the Ripper — كسر الهاشات"""
import os

from . import _common as C

WORDLISTS = [
    "/usr/share/wordlists/rockyou.txt",
    "/usr/share/wordlists/rockyou.txt.gz",
]


def run(tool):
    C.header(tool)
    hashfile = C.ask("مسار ملف الهاشات", required=True)
    if C.is_back(hashfile):
        return
    if not os.path.exists(hashfile):
        C.warn("الملف مو موجود")
        return C.pause()
    found = next((w for w in WORDLISTS if os.path.exists(w)), None)
    wl = C.ask("قائمة الكلمات", default=found or "/usr/share/wordlists/rockyou.txt")
    if C.is_back(wl):
        return
    if wl and wl.endswith(".gz"):
        C.warn("قائمة الكلمات مضغوطة (.gz) — فكّها أول: gunzip " + wl)
        return C.pause()
    cmd = ["john", f"--wordlist={wl}", hashfile] if wl else ["john", hashfile]
    C.run_cmd(cmd)
    # عرض المكسور + تحليله
    if C.have("john"):
        C.info("الباسوردات المكسورة:")
        C.run_cmd(["john", "--show", hashfile], analyze="john")
    C.pause()
