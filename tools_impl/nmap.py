#!/usr/bin/env python3
"""Nmap — فحص الشبكة والبورتات"""
import re

from . import _common as C


def clean_target(t):
    """ينظّف الهدف: يشيل https:// والمستخدم@ والمسار و:البورت عشان nmap يقبله.
    https://site.com/page → site.com"""
    t = t.strip()
    t = re.sub(r"^[a-zA-Z][\w+.-]*://", "", t)   # يشيل http:// أو https:// ...
    t = t.split("?")[0]
    if "/" in t:
        host, _, rest = t.partition("/")
        # نحافظ على مدى CIDR (مثل 10.0.0.0/24)، ونشيل مسار الرابط
        t = f"{host}/{rest}" if rest.isdigit() else host
    if "@" in t:                                  # يشيل user:pass@
        t = t.split("@")[-1]
    # يشيل :البورت (بس مو IPv6 اللي فيه نقطتين كثير)
    if t.count(":") == 1 and t.split(":")[1].isdigit():
        t = t.split(":")[0]
    return t


def run(tool):
    C.header(tool)
    raw = C.ask("الهدف (IP أو دومين أو مدى)", required=True)
    if C.is_back(raw):
        return
    target = clean_target(raw)
    if not target:
        C.warn("الهدف مو صحيح")
        return C.pause()
    if target != raw:
        C.info(f"نظّفت الهدف → بفحص: {target}")
    kind = C.choose("نوع الفحص", [
        "سريع — أشهر البورتات",
        "كامل — بورتات + الخدمات وإصداراتها",
        "فحص ثغرات — مع سكربتات الثغرات",
        "اكتشاف الأجهزة — من دون فحص بورتات",
    ])
    if C.is_back(kind):
        return
    flags = {
        0: ["-F", "-T4"],
        1: ["-sV", "-T4"],
        2: ["-sV", "--script", "vuln", "-T4"],
        3: ["-sn"],
    }[kind]
    out = C.run_cmd(["nmap"] + flags + [target],
                    note="الفحص الكامل وفحص الثغرات ياخذ وقت أطول",
                    analyze="nmap", target=target)
    C.verify_loop("nmap", out, target)      # تحقّق تلقائي من النتائج الخضراء
    C.pause()
