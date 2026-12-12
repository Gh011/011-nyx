#!/usr/bin/env python3
"""sqlmap — اكتشاف واستغلال ثغرات SQL"""
from . import _common as C


def run(tool):
    C.header(tool)
    url = C.ask("رابط الصفحة (مثال: http://site/page.php?id=1)", required=True)
    if C.is_back(url):
        return
    kind = C.choose("وش تبي تسوي", [
        "فحص هل فيه ثغرة",
        "استخراج قواعد البيانات",
        "استخراج الجداول من قاعدة",
        "فحص عميق (level 3 risk 2)",
    ])
    if C.is_back(kind):
        return
    extra = {
        0: [],
        1: ["--dbs"],
        2: ["--tables"],
        3: ["--level", "3", "--risk", "2"],
    }[kind]
    cmd = ["sqlmap", "-u", url, "--batch", "--random-agent"] + extra
    if kind == 2:
        db = C.ask("اسم قاعدة البيانات (اختياري)")
        if db and not C.is_back(db):
            cmd += ["-D", db]
    C.run_cmd(cmd, note="sqlmap ياخذ وقت حسب الموقع", analyze="sqlmap")
    C.pause()
