#!/usr/bin/env python3
"""الفحص الذكي المتسلسل — يبدأ بـ nmap، وحسب المنافذ المفتوحة يبني خطة
ويشغّل الأداة المناسبة لكل خدمة، خطوة خطوة وبموافقتك في كل مرة.
الهدف: تعطيه IP أو دومين أو مدى، وهو يمشي معك من الصفر للاستغلال."""
import os
import re

from . import _common as C
from .nmap import clean_target
import theme as T

# ── قوائم الكلمات لـ gobuster (نختار أول موجود) ──────────────
WORDLISTS = [
    "/usr/share/wordlists/dirb/common.txt",
    "/usr/share/seclists/Discovery/Web-Content/common.txt",
    "/usr/share/wordlists/dirbuster/directory-list-2.3-small.txt",
]
WEB_PORTS = {80, 443, 8080, 8000, 8443, 8888, 8081}


def _wordlist():
    for w in WORDLISTS:
        if os.path.exists(w):
            return w
    return None


def _web_url(port):
    scheme = "https" if port in (443, 8443) else "http"
    tail = "" if port in (80, 443) else f":{port}"
    return scheme, tail


def _parse_ports(text):
    """يرجّع [(port, svc, ver), ...] للمنافذ المفتوحة من مخرجات nmap"""
    ports = []
    for m in re.finditer(r"^(\d+)/(?:tcp|udp)[ \t]+open[ \t]+(\S+)(?:[ \t]+([^\r\n]*))?$", text, re.M):
        ports.append((int(m.group(1)), m.group(2), (m.group(3) or "").strip()))
    return ports


def _live_hosts(text):
    """عناوين الأجهزة الحيّة من فحص الاكتشاف (-sn)"""
    return list(dict.fromkeys(re.findall(r"Nmap scan report for .*?([\d.]+)\)?$", text, re.M)))


def _evaluate(step, out):
    """يقدّر هل الخطوة جابت فايدة. يرجّع (bool، ملاحظة عربية قصيرة)."""
    import analyzer
    bin_ = step["bin"]
    if not out or not out.strip():
        return False, "ما رجّعت مخرجات"
    if step.get("analyze") == "nmap":           # خطوات سكربتات nmap
        fnd = analyzer.analyze("nmap", out, None) or []
        strong = [f for f in fnd if f["sev"] in ("blue", "green")]
        if re.search(r"State:\s*VULNERABLE", out):
            return True, "ثغرة مؤكدة (VULNERABLE)!"
        if strong:
            return True, f"طلع {len(strong)} نتيجة مفيدة"
        return False, "ما طلع شي قوي"
    if bin_ == "whatweb":
        techs = re.findall(r"\[([^\]]+)\]", out)
        if techs:
            return True, "عرّف تقنيات الموقع"
        return False, "ما عرّف شي واضح"
    if bin_ == "nikto":
        items = [l for l in out.splitlines()
                 if l.strip().startswith("+") and not re.search(
                     r"Target |Start Time|Server:|No banner|Multiple IPs|"
                     r"check for updates|CGI Directories|End Time|host\(s\) tested|"
                     r"requests:", l)]
        if items:
            return True, f"لقّى {len(items)} ملاحظة/ثغرة محتملة"
        return False, "ما لقّى ملاحظات مهمة"
    if bin_ == "gobuster":
        paths = re.findall(r"^(/\S+)\s+\(Status", out, re.M)
        if paths:
            return True, f"كشف {len(paths)} مسار/صفحة مخفية"
        return False, "ما كشف مسارات"
    if bin_ == "searchsploit":
        if re.search(r"No Results|No Result", out):
            return False, "ما فيه استغلال جاهز"
        rows = [l for l in out.splitlines() if "|" in l and "----" not in l]
        if len(rows) > 1:
            return True, f"فيه ~{len(rows) - 1} استغلال محتمل"
        return False, "ما فيه استغلال واضح"
    if bin_ == "dig":
        if re.search(r"XFR size|IN\s+(A|NS|MX|CNAME)", out) and "Transfer failed" not in out:
            return True, "نجح نقل المنطقة — كشف سجلات!"
        return False, "نقل المنطقة مرفوض (طبيعي)"
    return (True, "رجّعت مخرجات") if out.strip() else (False, "فاضية")


# ── بناء الخطة: منفذ → خطوة (عنوان، أمر، شرح، محلّل، أداة) ──────
def build_plan(host, ports):
    plan = []
    svcs = {p for p, _, _ in ports}
    wl = _wordlist()

    def add(title, cmd, note, analyze=None):
        plan.append({"title": title, "cmd": cmd, "note": note,
                     "analyze": analyze, "bin": cmd[0]})

    # الويب: تعريف ← ثغرات ← مجلدات مخفية
    web_ports = sorted(p for p in svcs if p in WEB_PORTS)
    for p in web_ports:
        scheme, tail = _web_url(p)
        url = f"{scheme}://{host}{tail}"
        add(f"تعريف تقنيات الموقع ({p})", ["whatweb", url],
            "يكشف السيرفر والـ CMS واللغات والإضافات المستخدمة في الموقع.")
        add(f"فحص ثغرات الويب ({p})",
            ["nikto", "-h", url] + (["-ssl"] if scheme == "https" else []),
            "يفحص الموقع عن ثغرات وإعدادات خطيرة وملفات حسّاسة معروفة.")
        if wl:
            add(f"كشف المجلدات المخفية ({p})",
                ["gobuster", "dir", "-u", url, "-w", wl, "-q", "-t", "30"],
                "يجرّب أسماء مجلدات وصفحات شائعة عشان يلقى المخفي (لوحات إدارة، نسخ احتياطي).")

    # FTP
    if 21 in svcs:
        add("فحص FTP (دخول مجهول)",
            ["nmap", "--script", "ftp-anon,ftp-syst", "-p", "21", host],
            "يشوف إذا الـ FTP يسمح بدخول anonymous بدون باسورد.", "nmap")
    # SSH
    if 22 in svcs:
        add("فحص خوارزميات SSH",
            ["nmap", "--script", "ssh2-enum-algos,ssh-auth-methods", "-p", "22", host],
            "يعرض طرق الدخول والخوارزميات (تخمين كلمات السر خطوة منفصلة وأثقل).", "nmap")
    # SMB
    if svcs & {139, 445}:
        add("تعداد مشاركات SMB وثغراته",
            ["nmap", "--script", "smb-os-discovery,smb-enum-shares,smb-vuln-ms17-010",
             "-p", "139,445", host],
            "يكشف نظام التشغيل والمشاركات، ويفحص ثغرة EternalBlue الشهيرة.", "nmap")
    # قواعد البيانات
    if 3306 in svcs:
        add("فحص MySQL",
            ["nmap", "--script", "mysql-info,mysql-empty-password", "-p", "3306", host],
            "يشوف الإصدار وهل فيه حساب root بدون باسورد.", "nmap")
    if 5432 in svcs:
        add("فحص PostgreSQL",
            ["nmap", "--script", "pgsql-brute", "-p", "5432", host],
            "يجرّب حسابات PostgreSQL الضعيفة الشائعة.", "nmap")
    if 1433 in svcs:
        add("فحص MSSQL",
            ["nmap", "--script", "ms-sql-info,ms-sql-empty-password", "-p", "1433", host],
            "يكشف إصدار MSSQL وحسابات sa الفاضية.", "nmap")
    # RDP
    if 3389 in svcs:
        add("فحص RDP",
            ["nmap", "--script", "rdp-ntlm-info,rdp-enum-encryption", "-p", "3389", host],
            "يكشف معلومات الجهاز وطريقة التشفير في سطح المكتب البعيد.", "nmap")
    # SNMP
    if 161 in svcs:
        add("فحص SNMP",
            ["nmap", "-sU", "--script", "snmp-info,snmp-brute", "-p", "161", host],
            "يجرّب الـ community strings الشائعة (public/private) ويسحب معلومات النظام.", "nmap")
    # DNS
    if 53 in svcs:
        add("محاولة نقل منطقة DNS",
            ["dig", "axfr", f"@{host}"],
            "يحاول يسحب كل سجلات الدومين — أحيانًا يكشف أسماء أجهزة داخلية.")
    # Redis / Mongo
    if 6379 in svcs:
        add("فحص Redis",
            ["nmap", "--script", "redis-info", "-p", "6379", host],
            "كثير من سيرفرات Redis مفتوحة بلا حماية — يكشف المعلومات.", "nmap")
    if 27017 in svcs:
        add("فحص MongoDB",
            ["nmap", "--script", "mongodb-info", "-p", "27017", host],
            "يكشف قواعد MongoDB المفتوحة بلا مصادقة.", "nmap")

    # خدمات لها إصدار واضح وما لها خطوة خاصة → بحث عن ثغرات
    handled = WEB_PORTS | {21, 22, 139, 445, 3306, 5432, 1433, 3389, 161, 53, 6379, 27017}
    for p, svc, ver in ports:
        if p in handled:
            continue
        if ver and re.search(r"\d", ver):
            q = " ".join(w for w in ver.split() if not w.startswith("("))[:40]
            add(f"بحث عن ثغرات ({p}/{svc})",
                ["searchsploit"] + q.split(),
                f"يبحث عن استغلالات جاهزة لإصدار الخدمة: {q}")
    return plan


# ── واجهة ───────────────────────────────────────────────────
def _prompt_step(idx, total, step):
    """يسأل: شغّل / تخطّى / إيقاف. يرجّع 'run' / 'skip' / 'stop'"""
    print()
    print(T.paint(f"  [{idx}/{total}] ", T.ACCENT)
          + T.paint(T.rtl(step["title"]), T.WHITE, bold=True))
    print("  " + T.paint("› ", T.ACCENT) + T.paint(T.rtl(step["note"]), T.MUTED))
    print("  " + T.paint("$ ", T.DIM) + T.paint(" ".join(step["cmd"]), T.DIM))
    if not C.have(step["bin"]):
        print("  " + T.paint("! ", T.ACCENT)
              + T.paint(T.rtl(f"الأداة {step['bin']} مو مركّبة — بتخطّى (ثبّتها: sudo apt install {step['bin']})"), T.DIM))
        return "skip"
    hint = ("  " + T.paint("Enter/y", T.ACCENT) + T.paint(T.rtl(" شغّل") + "   ", T.DIM)
            + T.paint("s", T.ACCENT) + T.paint(T.rtl(" تخطّى") + "   ", T.DIM)
            + T.paint("q", T.ACCENT) + T.paint(T.rtl(" إيقاف"), T.DIM))
    import sys
    print(hint)                               # التلميح بسطر، والإدخال نظيف تحته
    sys.stdout.write(T.paint("  ‹ ", T.ACCENT))
    sys.stdout.flush()
    try:
        v = input().strip().lower()
    except EOFError:
        return "stop"
    if v in ("", "y", "yes", "ن", "نعم"):
        return "run"
    if v in ("s", "skip", "تخطى", "تخطي"):
        return "skip"
    return "stop"


def run(tool):
    C.header(tool)
    C.info("أعطني هدفًا، وأبدأ بـ nmap ثم أبني خطة وأشغّل الأدوات المناسبة خطوة خطوة.")
    print()
    raw = C.ask("الهدف (IP أو دومين أو مدى مثل 10.0.0.0/24)", required=True)
    if C.is_back(raw):
        return
    target = clean_target(raw)
    if not target:
        C.warn("الهدف مو صحيح")
        return C.pause()
    if target != raw:
        C.info(f"نظّفت الهدف → {target}")

    # مدى؟ نكتشف الأجهزة الحيّة أول، ونخلي المستخدم يختار جهازًا
    if "/" in target:
        C.info("هذا مدى — بكتشف الأجهزة الحيّة أول")
        disc = C.run_cmd(["nmap", "-sn", target], note="فحص اكتشاف سريع")
        hosts = _live_hosts(disc)
        if not hosts:
            C.warn("ما لقيت أجهزة حيّة في المدى")
            return C.pause()
        pick = C.choose("اختر جهازًا أكمل الفحص عليه", hosts)
        if C.is_back(pick):
            return
        target = hosts[pick]
        C.info(f"بكمل على: {target}")

    # 1) فحص الخدمات الأساسي
    print()
    C.info("الخطوة الأولى: فحص المنافذ والخدمات (nmap -sV)")
    out = C.run_cmd(["nmap", "-sV", "-T4", target],
                    note="هذا الأساس اللي تنبني عليه بقية الخطة",
                    analyze="nmap", target=target)
    ports = _parse_ports(out)
    if not ports:
        C.warn("ما فيه منافذ مفتوحة واضحة — ما أقدر أبني خطة")
        C.info("جرّب فحصًا أعمق من شاشة Nmap، أو أضف -Pn لو الهدف يحجب الـ ping")
        return C.pause()

    # 2) بناء الخطة وعرضها
    plan = build_plan(target, ports)
    if not plan:
        C.info("المنافذ المفتوحة ما لها خطوة متابعة تلقائية — راجع تحليل nmap فوق")
        return C.pause()
    print()
    print(T.paint("  ▟ ", T.ACCENT)
          + T.paint(T.rtl(f"الخطة — {len(plan)} خطوة حسب المنافذ المفتوحة"), T.WHITE, bold=True))
    print(T.paint("  " + "─" * 46, T.DIM))
    for i, s in enumerate(plan, 1):
        print("  " + T.paint(f"{i}. ", T.ACCENT) + T.paint(T.rtl(s["title"]), T.TEXT))
    print()
    C.info("بمشي خطوة خطوة، وكل خطوة تختار: تشغّلها، تتخطّاها، أو توقف.")

    # 3) تنفيذ الخطوات بموافقة + تسجيل النتيجة لكل خطوة
    total = len(plan)
    results = []                 # (step, state, note): state = hit/none/skip/stop
    stopped = False
    for i, step in enumerate(plan, 1):
        act = _prompt_step(i, total, step)
        if act == "stop":
            C.info("وقفت الفحص الذكي")
            stopped = True
            break
        if act == "skip":
            results.append((step, "skip", "تخطّيتها"))
            continue
        out = C.run_cmd(step["cmd"], analyze=step["analyze"], target=target)
        hit, note = _evaluate(step, out)
        results.append((step, "hit" if hit else "none", note))

    # 4) الخلاصة: وش صار وهل جاب فايدة
    _summary(target, results, total, stopped)
    C.pause()


def _summary(target, results, total, stopped):
    """تقرير بسيط: كل خطوة وهل جابت فايدة، ونصيحة للخطوة الجاية"""
    hits = [r for r in results if r[1] == "hit"]
    print()
    print(T.paint("  ▟ ", T.ACCENT)
          + T.paint(T.rtl("الخلاصة — وش سوّينا وش طلع"), T.WHITE, bold=True))
    print(T.paint("  " + "─" * 46, T.DIM))
    print("  " + T.paint(T.rtl(f"الهدف: {target}"), T.MUTED))
    print("  " + T.paint(T.rtl(f"خطوات شغّلناها: {len(results)} من {total}"
                                + ("  (وقفت بالنص)" if stopped else "")), T.MUTED))
    print("  " + T.paint(T.rtl(f"خطوات جابت فايدة: {len(hits)}"),
                         _common_green()))
    print(T.paint("  " + "─" * 46, T.DIM))
    for step, state, note in results:
        if state == "hit":
            mark, col = "✓ ", _common_green()
        elif state == "none":
            mark, col = "— ", T.DIM
        else:                                    # skip
            mark, col = "⤫ ", T.DIM
        print("  " + T.paint(mark, col) + T.paint(T.rtl(step["title"]), T.TEXT)
              + T.paint("  " + T.rtl(note), col))
    print()
    if hits:
        print("  " + T.paint("➜ ", _common_green())
              + T.paint(T.rtl("الخطوات اللي عليها ✓ هي اللي تستاهل تتابعها — ارجع لتفاصيلها فوق."),
                        T.MUTED))
    else:
        print("  " + T.paint("➜ ", T.ACCENT)
              + T.paint(T.rtl("ما طلع شي قوي. جرّب فحصًا أعمق، أو أهدافًا/منافذ ثانية."), T.MUTED))


def _common_green():
    return C.SEV["green"][0]
