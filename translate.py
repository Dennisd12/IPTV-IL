#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
מושך את רשימת הערוצים הישראלית של iptv-org, מתרגם את המזהים כך שיתאימו
ללוח השידורים, ומטמיע הפניה ללוח השידורים בתוך הקובץ עצמו (url-tvg),
כך שכל אפליקציה תטען את לוח השידורים אוטומטית בלי חיבור ידני.
רץ אוטומטית פעם ביום דרך GitHub Actions.
"""

import re
import urllib.request
import gzip
import sys

M3U_URL = "https://iptv-org.github.io/iptv/countries/il.m3u"
EPG_URL = "https://epgshare01.online/epgshare01/epg_ripper_IL1.xml.gz"

MAPPING = [
    ("Channel 9",        "ערוץ.9.שידור.חי.il"),
    ("Disney Channel",   "דיסני.il"),
    ("Hidabroot",        "ערוץ.הידברות.il"),
    ("Junior",           "ג’וניור.il"),
    ("Kan 11",           "ערוץ.11.כאן.שידור.חי.il"),
    ("Kan Kids",         "כאן.חינוכית.il"),
    ("Kan Educational",  "כאן.חינוכית.il"),
    ("Knesset Channel",  "ערוץ.הכנסת.il"),
    ("Makan 33",         "מכאן.il"),
    ("Nickelodeon",      "ניקלודיאון.שידור.חי.il"),
    ("Now 14",           "ערוץ.14.שידור.חי.il"),
    ("Reshet 13",        "רשת.il"),
    ("i24NEWS Arabic",   "i24NEWS.ARABIC.il"),
    ("i24NEWS French",   "i24NEWS.FRENCH.il"),
    ("I24 News Hebrew",  "עברית.i24.il"),
    ("Nick Jr.",         "ניק.ג’וניור.il"),
    ("TeenNick",         "ערוץ.TeenNick.il"),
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
        if line.startswith("#EXTM3U"):
            line = f'#EXTM3U url-tvg="{EPG_URL}"'
        elif line.startswith("#EXTINF"):
            name_part = line.split(",")[-1]
            for key, cid in MAPPING:
                if key.lower() in name_part.lower():
                    line = re.sub(r'tvg-id="[^"]*"', f'tvg-id="{cid}"', line)
                    matched += 1
                    break
        out.append(line)

    with open("israel_tv.m3u", "w", encoding="utf-8") as f:
        f.write("\n".join(out))

    total = sum(1 for l in lines if l.startswith("#EXTINF"))
    print(f"הותאמו {matched} ערוצים מתוך {total}. לוח השידורים מוטמע. נשמר: israel_tv.m3u")

    if matched == 0:
        print("שגיאה: לא הותאם אף ערוץ")
        sys.exit(1)


if __name__ == "__main__":
    main()
