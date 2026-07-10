#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
מושך את רשימת הערוצים הישראלית של iptv-org, ומשנה את שמות הערוצים
כך שיתאימו בדיוק לשמות בלוח השידורים של epgshare.
המזהים מרוקנים בכוונה, כדי לאלץ הצלבה לפי שם (עובד בגרסה החינמית).
רץ אוטומטית פעם ביום דרך GitHub Actions.
"""

import re
import urllib.request
import gzip
import sys

M3U_URL = "https://iptv-org.github.io/iptv/countries/il.m3u"
EPG_URL = "https://epgshare01.online/epgshare01/epg_ripper_IL1.xml.gz"

# מיפוי: שם באנגלית בקובץ  ->  שם התצוגה המדויק בלוח השידורים
NAME_MAP = [
    ("Channel 9",        "ערוץ 9 שידור חי"),
    ("Disney Channel",   "דיסני"),
    ("Hidabroot",        "ערוץ הידברות"),
    ("Junior",           "ג’וניור"),
    ("Kan 11",           "ערוץ 11 כאן שידור חי"),
    ("Kan Kids",         "כאן חינוכית"),
    ("Kan Educational",  "כאן חינוכית"),
    ("Knesset Channel",  "ערוץ הכנסת"),
    ("Makan 33",         "מכאן"),
    ("Nickelodeon",      "ניקלודיאון שידור חי"),
    ("Now 14",           "ערוץ 14 שידור חי"),
    ("Reshet 13",        "רשת"),
    ("i24NEWS Arabic",   "i24NEWS ARABIC"),
    ("i24NEWS French",   "i24NEWS FRENCH"),
    ("I24 News Hebrew",  "עברית i24"),
    ("Nick Jr.",         "ניק ג’וניור"),
    ("TeenNick",         "ערוץ TeenNick"),
]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main():
    print("מושך את רשימת הערוצים...")
    m3u = fetch(M3U_URL).decode("utf-8", errors="replace")

    try:
        raw = fetch(EPG_URL)
        _ = gzip.decompress(raw)
        print("מקור לוח השידורים חי ותקין.")
    except Exception as e:
        print(f"אזהרה: מקור לוח השידורים לא נגיש כרגע ({e}). ממשיך בכל זאת.")

    lines = m3u.split("\n")
    out = []
    matched = 0
    for line in lines:
        if line.startswith("#EXTINF"):
            m = re.match(r"(#EXTINF[^,]*,)(.+)", line)
            if m:
                head, name = m.group(1), m.group(2).strip()
                for eng, heb in NAME_MAP:
                    if eng.lower() in name.lower():
                        head = re.sub(r'tvg-id="[^"]*"', 'tvg-id=""', head)
                        line = head + heb
                        matched += 1
                        break
        out.append(line)

    with open("israel_tv.m3u", "w", encoding="utf-8") as f:
        f.write("\n".join(out))

    total = sum(1 for l in lines if l.startswith("#EXTINF"))
    print(f"שונו שמות ל-{matched} ערוצים מתוך {total}. נשמר: israel_tv.m3u")

    if matched == 0:
        print("שגיאה: לא שונה אף ערוץ — ייתכן שהמבנה של המקור השתנה.")
        sys.exit(1)


if __name__ == "__main__":
    main()
