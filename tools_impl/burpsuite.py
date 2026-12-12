#!/usr/bin/env python3
"""Burp Suite — اعتراض طلبات الويب"""
from . import _common as C


def run(tool):
    C.header(tool)
    C.info("Burp Suite أداة رسومية لاعتراض وتعديل طلبات المتصفح")
    C.info("بعد ما يفتح: فعّل البروكسي على 127.0.0.1:8080 في متصفحك")
    print()
    kind = C.choose("وش تبي", [
        "افتح Burp Suite",
        "رجوع",
    ])
    if kind == 0:
        for name in ("burpsuite", "BurpSuiteCommunity"):
            if C.have(name):
                C.launch_gui([name], "Burp Suite")
                break
        else:
            C.missing("burpsuite")
            return
    else:
        return
    C.pause()
