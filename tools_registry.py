#!/usr/bin/env python3
"""سجلّ الأدوات: كل أداة اسمها، أيقونتها، وصفها، نوعها، وهل لها واجهة رسومية.
الشغل الفعلي لكل أداة ينضاف لاحقًا واحدة واحدة في مجلد tools_impl/."""

TOOLS = [
    {
        "id": "nmap",
        "name": "Nmap",
        "icon": "◈",
        "tag": "فحص الشبكة والبورتات",
        "desc": "يكتشف الأجهزة الشغالة والبورتات المفتوحة والخدمات وإصداراتها",
        "cat": "شبكات",
        "gui": False,
    },
    {
        "id": "wireshark",
        "name": "Wireshark",
        "icon": "◉",
        "tag": "تحليل ترافيك الشبكة",
        "desc": "يلتقط الباكيتات ويحللها، أو يقرأ ملف لقطة جاهز",
        "cat": "تحليل",
        "gui": True,
    },
    {
        "id": "burpsuite",
        "name": "Burp Suite",
        "icon": "◐",
        "tag": "اعتراض طلبات الويب",
        "desc": "بروكسي يوقف طلبات المتصفح وتعدّلها، أساس اختبار المواقع",
        "cat": "ويب",
        "gui": True,
    },
    {
        "id": "sqlmap",
        "name": "sqlmap",
        "icon": "⬡",
        "tag": "اكتشاف ثغرات SQL",
        "desc": "يفحص رابط ويكتشف ثغرات الحقن ويستخرج قواعد البيانات",
        "cat": "ويب",
        "gui": False,
    },
    {
        "id": "john",
        "name": "John the Ripper",
        "icon": "⬢",
        "tag": "كسر الهاشات",
        "desc": "يسترجع الباسوردات من الهاشات بقوائم الكلمات",
        "cat": "باسوردات",
        "gui": False,
    },
    {
        "id": "metasploit",
        "name": "Metasploit",
        "icon": "✦",
        "tag": "منصة الاستغلال",
        "desc": "آلاف الثغرات والبايلودات الجاهزة مع بحث سريع",
        "cat": "استغلال",
        "gui": False,
    },
    {
        "id": "auto",
        "name": "Auto Scan",
        "icon": "◎",
        "tag": "الفحص الذكي المتسلسل",
        "desc": "تعطيه هدفًا، يبدأ بـ nmap ويبني خطة ويشغّل الأداة المناسبة خطوة خطوة",
        "cat": "آلي",
        "gui": False,
    },
    {
        "id": "update",
        "name": "Update",
        "icon": "↻",
        "tag": "تحديث الأداة",
        "desc": "يجيب آخر نسخة من GitHub ويركّبها ويعيد تشغيل الأداة",
        "cat": "النظام",
        "gui": False,
    },
]


def by_id(tool_id):
    for t in TOOLS:
        if t["id"] == tool_id:
            return t
    return None
