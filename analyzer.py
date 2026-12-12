#!/usr/bin/env python3
"""محرّك تحليل نتائج الأدوات: يقرأ المخرجات ويصنّفها حسب الفائدة.
كل نتيجة: sev (blue مؤكدة / green قوي / yellow محتمل / red لا فايدة)، title، why (شرح عربي).
يرجّع None لو ما فيه محلّل للأداة."""
import re

B, G, Y, R = "blue", "green", "yellow", "red"


def F(sev, title, why="", verify=None):
    """verify = dict للتحقّق التلقائي: {cmd:[...], ok:'regex', explain:{fayda,wen,baad}}"""
    return {"sev": sev, "title": title, "why": why, "verify": verify}


def _host(text, target):
    """الهدف: المعطى، وإلا نستخرجه من مخرجات nmap"""
    if target:
        return target
    m = re.search(r"Nmap scan report for (?:(\S+) \(([\d.]+)\)|([\d.\w\-.]+))", text)
    if m:
        return m.group(2) or m.group(1) or m.group(3)
    return None


# ── شرح كل خدمة: فايدتها، وين توديك، وش تسوي بعدها ───────────
EXPLAIN = {
    "smb": {
        "fayda": "SMB يشارك ملفات ومجلدات عبر الشبكة. لو فيه مشاركات مفتوحة أو ثغرة، توصل لملفات حساسة أو تنفّذ أوامر على الجهاز.",
        "wen": "يوديك لقراءة وكتابة ملفات الجهاز، وأحيانًا تحكّم كامل (تنفيذ أوامر عن بُعد) لو فيه ثغرة مثل EternalBlue / MS17-010.",
        "baad": "عدّد المشاركات: smbclient -L //الهدف — وافحص الثغرات: nmap --script smb-vuln* الهدف — ولو طلع ms17-010 استغلّه عبر Metasploit.",
    },
    "mysql": {
        "fayda": "قاعدة بيانات فيها كل بيانات التطبيق: مستخدمين، كلمات سر، محتوى.",
        "wen": "لو دخلت تسحب كل البيانات، وأحيانًا تنفّذ أوامر نظام أو ترفع صلاحياتك.",
        "baad": "جرّب دخول بدون باسورد: mysql -u root -h الهدف — ولو نجح: SHOW DATABASES؛ ثم اسحب الجداول المهمة.",
    },
    "ftp": {
        "fayda": "نقل ملفات. لو يسمح بدخول مجهول (anonymous) توصل لملفات بدون أي باسورد.",
        "wen": "تحميل ورفع ملفات على السيرفر، وأحيانًا رفع ملف خبيث لو مربوط بموقع ويب.",
        "baad": "ادخل: ftp الهدف (الاسم anonymous بدون باسورد) — تصفّح بـ ls وحمّل الملفات المهمة بـ get.",
    },
    "ssh": {
        "fayda": "دخول آمن ومشفّر لسطر أوامر الجهاز. لو عرفت حساب وباسورد = تحكّم كامل.",
        "wen": "يوديك لسطر أوامر كامل على الجهاز لو دخلت.",
        "baad": "جرّب كلمات ضعيفة: hydra -l user -P rockyou.txt ssh://الهدف — أو ابحث عن مفاتيح مسربة.",
    },
    "web": {
        "fayda": "تطبيق ويب — أكبر سطح هجوم. فيه صفحات دخول، رفع ملفات، وباراميترات.",
        "wen": "يوديك لثغرات الويب: حقن SQL، XSS، رفع ملفات، ولوحات إدارة.",
        "baad": "افحص: whatweb الهدف — ثم gobuster للمجلدات المخفية — واعترض بـ Burp — وجرّب sqlmap على الروابط.",
    },
    "rdp": {
        "fayda": "سطح مكتب بعيد لويندوز.",
        "wen": "دخول ناجح = شاشة الجهاز كاملة بين يديك.",
        "baad": "جرّب تخمين: hydra rdp — أو ثغرات مثل BlueKeep — واتصل: xfreerdp /u:user /v:الهدف.",
    },
    "generic": {
        "fayda": "خدمة شغّالة على الجهاز وتردّ على الاتصال.",
        "wen": "يوديك لفحص أعمق للخدمة ومعرفة إصدارها وثغراتها.",
        "baad": "ابحث عن ثغرات الإصدار: searchsploit <اسم الخدمة والإصدار> — وجرّب الاتصال المناسب لها.",
    },
    "cve": {
        "fayda": "لو تأكّدت، تعني وجود ثغرة معروفة لها استغلال جاهز غالبًا.",
        "wen": "تختلف حسب الثغرة — من قراءة ملفات، إلى تنفيذ أوامر، إلى تحكّم كامل.",
        "baad": "ابحث عن استغلالها: searchsploit <رقم الثغرة> — أو استخدمها في Metasploit: search <الثغرة>.",
    },
}

# ── سكربتات التحقّق لكل منفذ: (سكربت، نمط النجاح، مفتاح الشرح) ──
NMAP_VERIFY = {
    21:   ("ftp-anon,ftp-syst", r"Anonymous FTP login allowed|FTP server status|ftp-syst", "ftp"),
    22:   ("ssh2-enum-algos,ssh-auth-methods", r"kex_algorithms|auth[_-]methods|publickey|password", "ssh"),
    80:   ("http-title,http-headers", r"http-title|Server:|http-headers|Date:", "web"),
    443:  ("http-title,ssl-cert", r"http-title|commonName|Subject:|Not valid", "web"),
    139:  ("smb-os-discovery,smb-enum-shares,smb-security-mode", r"OS:|Computer name|account_used|Shares|message_signing", "smb"),
    445:  ("smb-os-discovery,smb-enum-shares,smb-vuln-ms17-010", r"OS:|Computer name|Shares|VULNERABLE|account_used", "smb"),
    3306: ("mysql-info,mysql-empty-password", r"Protocol:|Version:|mysql|account has empty password|Salt:", "mysql"),
    3389: ("rdp-ntlm-info", r"Target_Name|Product_Version|NetBIOS|DNS_Domain", "rdp"),
}


# ── خريطة خدمات nmap: المنفذ → (شدّة، شرح وخطوة جاية) ────
NMAP_SERVICES = {
    21:  (G, "FTP مفتوح. جرّب دخول مجهول: ftp {ip} باسم anonymous. لو فيه ملفات تقدر تحمّلها. "
             "افحص: nmap --script ftp-anon -p21 {ip}"),
    22:  (Y, "SSH مفتوح. غالبًا مشفّر ومحمي، بس تقدر تجرّب تخمين كلمات ضعيفة بـ hydra، أو مفاتيح مسربة. "
             "فايدته تعتمد على قوة كلمة السر."),
    23:  (G, "Telnet مفتوح وغير مشفّر — قديم وخطير. ممكن تلتقط بياناته، أو تدخل بكلمات افتراضية. هدف قوي."),
    25:  (Y, "SMTP (بريد). ممكن تعدّد المستخدمين (VRFY) أو تكتشف open relay. فايدة متوسطة."),
    53:  (Y, "DNS. جرّب نقل المنطقة (zone transfer): dig axfr @{ip}. أحيانًا يكشف أسماء أجهزة داخلية."),
    80:  (Y, "خدمة ويب (HTTP). افحصها بـ whatweb/nikto/gobuster، واعترضها بـ Burp، وجرّب sqlmap على الروابط. "
             "الفايدة تعتمد على التطبيق نفسه."),
    443: (Y, "خدمة ويب مشفّرة (HTTPS). نفس HTTP: افحص التطبيق بـ nikto/gobuster/Burp. راجع الشهادة أحيانًا تكشف دومينات."),
    110: (Y, "POP3 (بريد). ممكن تخمين كلمات. فايدة متوسطة."),
    139: (G, "SMB/NetBIOS مفتوح. من أقوى الأهداف. جرّب enum4linux-ng {ip} و smbclient -L //{ip}. "
             "ممكن مشاركات ملفات أو ثغرات مثل EternalBlue."),
    445: (G, "SMB مفتوح. هدف ممتاز. افحص الثغرات: nmap --script smb-vuln* -p445 {ip} (مثل ms17-010). "
             "وعدّد المشاركات: smbclient -L //{ip}. ممكن ملفات أو تنفيذ أوامر."),
    3306:(G, "قاعدة بيانات MySQL. جرّب دخول بدون باسورد: mysql -u root -h {ip}. "
             "لو نجحت تقدر تسحب كل البيانات. هدف قوي."),
    5432:(G, "قاعدة بيانات PostgreSQL. جرّب حسابات ضعيفة (postgres/postgres). ممكن تسحب بيانات أو تنفّذ أوامر."),
    1433:(G, "قاعدة بيانات MSSQL. جرّب sa بكلمة ضعيفة. أحيانًا تنفّذ أوامر نظام عبر xp_cmdshell. هدف قوي."),
    3389:(G, "RDP (سطح مكتب بعيد). جرّب تخمين الحسابات بـ hydra، أو ثغرات مثل BlueKeep. "
             "دخول موفّق = تحكّم كامل بالجهاز."),
    6379:(G, "Redis — كثير يكون بدون حماية. جرّب: redis-cli -h {ip}. ممكن تقرأ/تكتب بيانات أو تصعّد لتنفيذ أوامر."),
    27017:(G,"MongoDB — كثير بدون مصادقة. جرّب: mongo {ip}. ممكن تسحب قواعد كاملة."),
    161: (Y, "SNMP. جرّب community strings (public/private): snmpwalk. أحيانًا يكشف معلومات نظام كثيرة."),
    8080:(Y, "ويب بديل (بروكسي/لوحة إدارة غالبًا). افحصه بـ Burp/gobuster. أحيانًا لوحات تحكم بكلمات افتراضية."),
}


def _nmap(text, target=None):  # noqa: C901
    out = []
    ip = _host(text, target)
    # nmap يطبع "State: VULNERABLE" لمّا يأكّد الثغرة فعلًا (مو مجرّد ذِكر CVE)
    confirmed = bool(re.search(r"State:\s*VULNERABLE\b", text))
    cves = list(dict.fromkeys(re.findall(r"CVE-\d{4}-\d+", text)))
    for cve in cves:
        if confirmed:
            out.append(F(B, cve + " — مؤكدة",
                         f"ثغرة مؤكدة: nmap أثبت الحالة VULNERABLE. استغلالها مباشر — "
                         f"searchsploit {cve} أو استخدمها في Metasploit. أقوى نتيجة ممكنة."))
        else:
            # ثغرة مشتبه بها: نعلّقها بتحقّق تلقائي (إعادة فحص vuln مركّز)
            v = None
            if ip:
                v = {"cmd": ["nmap", "--script", "vuln", ip],
                     "ok": r"State:\s*VULNERABLE\b",
                     "explain": EXPLAIN["cve"]}
            out.append(F(G, cve + " — مشتبه بها",
                         f"nmap ذكر {cve} من سكربت عام وما أكّد الحالة. قد تكون إنذار كاذب — "
                         f"اختر رقمها عشان أتحقّق منها (أعيد فحص الثغرات وأشوف إذا تتأكد).", v))
    if confirmed and not cves:
        out.append(F(B, "ثغرة مؤكدة (VULNERABLE)",
                     "nmap أثبت حالة قابلة للاستغلال. اقرأ اسمها فوق واستغلها عبر searchsploit/Metasploit."))
    seen_vuln = len(out)

    ports_open = []
    closed = 0
    for m in re.finditer(r"^(\d+)/(tcp|udp)\s+(open|filtered|closed)\s+(\S+)(?:\s+(.*))?$", text, re.M):
        port, proto, state, svc, ver = int(m.group(1)), m.group(2), m.group(3), m.group(4), (m.group(5) or "").strip()
        if state != "open":
            closed += 1
            continue
        label = f"{port}/{proto} {svc}" + (f" — {ver}" if ver else "")
        sev, why = NMAP_SERVICES.get(port, (Y, f"بورت مفتوح لخدمة {svc}. افحصها أكثر لتعرف إذا تفيد. ابحث: searchsploit {svc}"))
        why = why.replace("{ip}", "<الهدف>")
        if ver and re.search(r"\d", ver):
            why += f"  (الإصدار: {ver} — ابحث CVE بـ: searchsploit {svc} {ver.split()[-1] if ver.split() else ''})"
        # تحقّق تلقائي للمنافذ الخضراء (نشغّل سكربت تعداد آمن ونشوف إذا ردّت)
        v = None
        if sev == G and ip:
            script, ok, ekey = NMAP_VERIFY.get(port, ("banner", r"\|", "generic"))
            v = {"cmd": ["nmap", "-sV", "--script", script, "-p", str(port), ip],
                 "ok": ok, "explain": EXPLAIN.get(ekey, EXPLAIN["generic"])}
        out.append(F(sev, label, why, v))
        ports_open.append(port)

    if closed:
        out.append(F(R, f"{closed} منفذ مقفل/مفلتر", "ما منها فايدة مباشرة — تجاهلها وركّز على المفتوحة."))
    if not ports_open and seen_vuln == 0 and not closed:
        out.append(F(R, "ما فيه منافذ مفتوحة", "الهدف مغلق أو محمي. جرّب فحص أعمق، أو تأكد إنه شغّال (ping/-Pn)."))
    return out


def _sqlmap(text, target=None):
    out = []
    if re.search(r"is vulnerable", text, re.I) or re.search(r"the back-end DBMS is", text, re.I) \
       or re.search(r"Parameter:.*\n.*Type:", text):
        out.append(F(B, "ثغرة حقن SQL مؤكدة",
                     "sqlmap أثبت إن الموقع قابل للحقن فعلًا! تقدر تسحب قواعد البيانات: أعد التشغيل بخيار "
                     "(استخراج قواعد البيانات)، ثم الجداول ثم البيانات. ممكن توصل لمستخدمين وكلمات سر. خطيرة ومؤكدة."))
    dbs = re.findall(r"^\[\*\]\s+(\w+)$", text, re.M)
    if dbs:
        out.append(F(B, "قواعد بيانات مكتشفة: " + ", ".join(dbs[:8]),
                     "هذي قواعد البيانات اللي قدر يوصلها. استهدف اللي فيها بيانات حساسة (users, admin) "
                     "واستخرج جداولها."))
    if re.search(r"(WAF/IPS)", text, re.I) or re.search(r"might be injectable", text, re.I):
        out.append(F(Y, "حماية محتملة (WAF) أو حقن غير مؤكد",
                     "فيه جدار حماية أو الحقن غير مؤكد. جرّب --tamper أو ارفع الـ level/risk. يمكن يفيد ويمكن لا."))
    if re.search(r"all tested parameters do not appear to be injectable", text, re.I):
        out.append(F(R, "ما فيه ثغرة حقن",
                     "البراميترات المجرّبة ما فيها حقن. جرّب براميترات أخرى، أو ارفع level/risk، أو انتقل لفحص ثاني."))
    return out


def _john(text, target=None):
    out = []
    cracked = re.findall(r"^(\S+):(\S+)", text, re.M)
    # أسطر john --show تكون user:password
    real = [c for c in cracked if not c[0].startswith(("Loaded", "Warning", "Session", "Use", "Proceeding"))]
    if re.search(r"password hash cracked|hashes cracked", text) or real:
        pairs = [f"{u}:{p}" for u, p in real[:8] if p]
        out.append(F(B, "كلمات سر مكسورة" + (": " + ", ".join(pairs) if pairs else ""),
                     "كسرت كلمة السر فعلًا! استخدمها لتسجيل الدخول للخدمة/الحساب. مؤكدة — عندك الآن بيانات دخول صالحة."))
    if re.search(r"No password hashes|0 password hashes cracked|No passwords? (were )?cracked", text, re.I):
        out.append(F(Y, "ما انكسرت كلمات السر",
                     "القائمة الحالية ما نفعت. جرّب قائمة أكبر (rockyou كامل)، أو قواعد: --rules، أو هجوم بالصيغ. "
                     "يمكن تنكسر لاحقًا."))
    return out


def _metasploit(text, target=None):
    out = []
    strong = re.findall(r"^\s*\d+\s+(\S+)\s+.*\b(excellent|great)\b", text, re.I | re.M)
    normal = re.findall(r"^\s*\d+\s+(exploit/\S+)", text, re.M)
    if strong:
        names = ", ".join(sorted({s[0] for s in strong})[:5])
        out.append(F(G, "استغلالات بتقييم عالي",
                     f"فيه استغلالات موثوقة ({names}). استخدمها: use <المسار> ثم set RHOSTS <الهدف> ثم run. "
                     "التقييم العالي يعني فرصة نجاح كبيرة."))
    elif normal:
        out.append(F(Y, f"{len(normal)} استغلال محتمل",
                     "فيه استغلالات بس تقييمها متوسط. اقرأ تفاصيل كل واحد (info) وتأكد إنه يناسب إصدار الهدف قبل ما تجرّب."))
    if re.search(r"No results", text, re.I) or (not strong and not normal):
        out.append(F(R, "ما فيه نتائج",
                     "ما لقى استغلال بهالكلمة. جرّب كلمة أبسط أو اسم الخدمة/الإصدار بالضبط."))
    return out


def _wireshark(text, target=None):
    out = []
    clear = []
    for proto in ("telnet", "ftp", "http", "tftp", "imap", "pop"):
        if re.search(rf"\b{proto}\b", text, re.I):
            clear.append(proto.upper())
    if clear:
        out.append(F(G, "بروتوكولات غير مشفّرة: " + ", ".join(sorted(set(clear))),
                     "هذي البروتوكولات تنقل البيانات بوضوح. ممكن فيها كلمات سر أو معلومات مكشوفة. "
                     "تابعها في Wireshark (Follow Stream) أو: tshark -r <الملف> -Y http.request."))
    if re.search(r"\b(tls|ssl|https)\b", text, re.I):
        out.append(F(Y, "ترافيك مشفّر (TLS/SSL)",
                     "مشفّر، فصعب تقرأ محتواه. يفيد بس في معرفة الوجهات والأحجام، مو المحتوى."))
    if not out:
        out.append(F(Y, "ملخّص بروتوكولات",
                     "راجع الأنواع فوق. ركّز على أي بروتوكول غير مشفّر لأنه الأفيد."))
    return out


PARSERS = {
    "nmap": _nmap, "sqlmap": _sqlmap, "john": _john,
    "metasploit": _metasploit, "wireshark": _wireshark,
}


def analyze(tool_id, text, target=None):
    fn = PARSERS.get(tool_id)
    if not fn:
        return None
    try:
        return fn(text, target)
    except Exception:                       # noqa: BLE001
        return []
