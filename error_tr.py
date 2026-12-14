#!/usr/bin/env python3
"""مترجم الأخطاء: يقرأ مخرجات الأداة، يلقط الأخطاء الإنجليزية الشائعة،
ويشرحها بالعربي مع الحل. يرجّع قائمة {مشكلة، حل} — فاضية لو ما فيه خطأ واضح.
القاعدة: أنماط محدّدة (عبارات فاصلة) عشان ما تطلع إنذارات كاذبة من مخرجات عادية."""
import re

# (نمط، المشكلة بالعربي، الحل بالعربي)
RULES = [
    # ── صلاحيات / root ─────────────────────────────────────
    (r"you requested a scan type which requires root|requires? (?:raw socket|root)|"
     r"QUITTING!.*(?:root|privilege)|TCP/IP fingerprinting.*requires root",
     "هذا الفحص يحتاج صلاحية root.",
     "شغّل الأمر بـ sudo قبله، أو اختر فحصًا لا يحتاج root (مثل الفحص السريع)."),
    (r"dnet: Failed to open device|Unable to open interface|socket troubles|"
     r"Operation not permitted",
     "النظام منع العملية — غالبًا نقص صلاحية أو منفذ محمي.",
     "جرّب بـ sudo. لو مستمر، تأكد إن الكرت/الواجهة متاحة."),
    (r"[Pp]ermission denied",
     "الصلاحية مرفوضة على ملف أو عملية.",
     "استخدم sudo، أو تأكد إن عندك صلاحية الوصول للملف/المجلد."),
    # ── الهدف / الشبكة ─────────────────────────────────────
    (r"Failed to resolve|Name or service not known|could not resolve|"
     r"getaddrinfo|Temporary failure in name resolution|Unable to resolve",
     "ما قدر يحوّل اسم الدومين لعنوان IP (مشكلة DNS أو اسم غلط).",
     "تأكد من كتابة الدومين صح، وإن النت شغّال. جرّب تحط الـ IP مباشرة."),
    (r"Network is unreachable|No route to host",
     "ما فيه طريق للهدف — الشبكة لا توصله.",
     "تأكد إنك على نفس الشبكة أو عندك VPN/راوت للهدف، وإنه شغّال."),
    (r"Note: Host seems down|0 hosts up|host.*appears to be down|"
     r"skipping host.*not responding",
     "الهدف يبدو مطفّى أو يحجب الـ ping (وهو قد يكون شغّالًا فعلًا).",
     "أضف -Pn للأمر عشان يتجاوز فحص الـ ping ويكمل الفحص."),
    (r"onnection refused",
     "الاتصال مرفوض — المنفذ مقفل أو الخدمة مو شغّالة.",
     "تأكد إن الخدمة شغّالة على المنفذ، أو جرّب منفذًا/هدفًا ثانيًا."),
    (r"onnection timed out|Connection timeout|timed out|Read timeout",
     "انتهت المهلة — الهدف بطيء أو جدار حماية يسقط الاتصال.",
     "جرّب تزيد المهلة، أو قلّل السرعة، أو تأكد إن الهدف وصّال."),
    (r"unable to connect to the target URL|URL is not accessible|"
     r"[Uu]nable to connect to",
     "ما قدر يتصل بالرابط/الهدف المطلوب.",
     "تأكد إن الموقع شغّال ومفتوح، والرابط مكتوب كامل مع http:// أو https://."),
    (r"certificate verify failed|SSL.*error|SSL: |handshake failure|"
     r"CERTIFICATE_VERIFY_FAILED",
     "فشل في شهادة الـ SSL/TLS (شهادة منتهية أو موقّعة ذاتيًا غالبًا).",
     "لو الأداة تدعم تجاهل الشهادة استخدم خيار -k أو --insecure، وهذا طبيعي في مختبرات التدريب."),
    # ── ملفات / قوائم كلمات ────────────────────────────────
    (r"rockyou(?:\.txt)?.*(?:No such file|not found)|"
     r"(?:wordlist|Wordlist).*(?:No such file|not found|cannot open)|"
     r"fopen:.*No such file",
     "قائمة الكلمات (wordlist) مو موجودة في المسار.",
     "فك ضغط rockyou: sudo gunzip /usr/share/wordlists/rockyou.txt.gz — أو ثبّت seclists: sudo apt install seclists."),
    (r"No such file or directory",
     "ملف أو مسار مو موجود.",
     "تأكد من المسار والاسم، وإن الملف موجود فعلًا في مكانه."),
    # ── مصادقة / ردود ويب ─────────────────────────────────
    (r"Access denied for user|Authentication (?:to host )?failed|"
     r"Login failed|authentication failure",
     "بيانات الدخول (المستخدم/الباسورد) غلط.",
     "جرّب حسابًا آخر أو كلمة مرور ثانية، أو خمّن بقائمة كلمات."),
    (r"\b401\b.*[Uu]nauthorized|HTTP/.*401",
     "الصفحة تطلب تسجيل دخول (401).",
     "تحتاج بيانات دخول صحيحة، أو جرّب تجاوز المصادقة/تخمينها."),
    (r"\b403\b.*[Ff]orbidden|HTTP/.*403",
     "الوصول ممنوع للصفحة (403).",
     "جرّب مسارات ثانية، أو رؤوس (headers) مختلفة، أو تجاوز القيود."),
    # ── أعطال ─────────────────────────────────────────────
    (r"command not found|: not found",
     "الأمر مو مركّب على النظام.",
     "ثبّته بـ sudo apt install <اسم الأداة>."),
    (r"Segmentation fault|Illegal instruction|core dumped|Aborted",
     "الأداة انهارت فجأة.",
     "جرّب تعيد التشغيل، أو حدّث الأداة، أو قلّل حجم المدخلات."),
]


def translate(text, cmd=None, limit=3):
    """يرجّع قائمة {problem, fix} لأول الأخطاء المكتشفة (بلا تكرار)."""
    if not text:
        return []
    found, seen = [], set()
    for pat, problem, fix in RULES:
        if re.search(pat, text):
            if problem in seen:
                continue
            seen.add(problem)
            found.append({"problem": problem, "fix": fix})
            if len(found) >= limit:
                break
    return found
