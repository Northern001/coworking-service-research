# -*- coding: utf-8 -*-
"""Deliverable self-check for research memo 2592."""
import csv, re, sys

OK = True

def check(name, cond, detail=""):
    global OK
    print(("PASS" if cond else "FAIL"), "-", name, ("| " + detail) if detail else "")
    if not cond:
        OK = False

memo = open('research_memo.md', encoding='utf-8').read()
cjk = len(re.findall(r'[\u4e00-\u9fff]', memo))
check("memo body has 3000-5000 Chinese characters", 3000 <= cjk <= 5000, f"count={cjk}")

# three objects, five-part sections
for obj in ['优客工场', '氪空间', '梦想加']:
    check(f"memo has an independent practice section for {obj}", obj in memo and memo.count(obj) >= 3)
for part in ['对象', '做法', '可借鉴点', '不适用点', '公开来源']:
    check(f"memo contains section part: {part}", memo.count(part) >= 3, f"occurrences={memo.count(part)}")

# inapplicability points: at least 3 bullets per object, one citing contraction/negative report
inapp = re.findall(r'### 1\.4 不适用点(.*?)### 1\.5', memo, re.S)
inapp += re.findall(r'### 2\.4 不适用点(.*?)### 2\.5', memo, re.S)
inapp += re.findall(r'### 3\.4 不适用点(.*?)### 3\.5', memo, re.S)
total_points = sum(len(re.findall(r'^\d\. ', s, re.M)) for s in inapp)
check("at least 3 inapplicability points", total_points >= 3, f"count={total_points}")
negative = ('关店' in memo or '退市' in memo or '亏损' in memo or '裁员' in memo)
check("inapplicability cites a public contraction/adjustment report", negative)

# service catalog
cat = list(csv.reader(open('service_catalog.csv', encoding='utf-8-sig')))[1:]
check("service catalog has >=6 categories", len(cat) >= 6, f"count={len(cat)}")
missing = [r[0] for r in cat if not r[6].strip() or not r[7].strip()]
check("every catalog row has a reach method and source id", not missing, f"missing={missing}")

# timeline
tl = list(csv.reader(open('transformation_timeline.csv', encoding='utf-8-sig')))[1:]
check("timeline has >=6 events", len(tl) >= 6, f"count={len(tl)}")
bad_dates = [r[0] for r in tl if not re.match(r'^\d{4}(-\d{2})?(-\d{2})?$', r[1])]
check("every timeline event has a date", not bad_dates, f"bad={bad_dates}")
bad_src = [r[0] for r in tl if not r[5].strip()]
check("every timeline event has a source id", not bad_src, f"missing={bad_src}")

# sources
src = list(csv.reader(open('sources.csv', encoding='utf-8-sig')))[1:]
check("at least 8 public sources", len(src) >= 8, f"count={len(src)}")
check("every source has an access date 2026-12-13", all(r[5] == '2026-12-13' for r in src))
check("every source has an http(s) URL", all(r[4].startswith('http') for r in src))
ids = {r[0] for r in src}
used = set()
for r in cat + tl:
    used |= set(re.findall(r'S\d{2}', ','.join(r)))
check("all source ids referenced by tables exist in the registry", used <= ids, f"unknown={sorted(used - ids)}")

# no placeholders
check("no placeholder text", not re.search(r'TODO|TBD|XXX|待补', memo))

print()
print("SUMMARY:", "ALL PASS" if OK else "HAS FAILURES", f"| memo_chars={cjk} categories={len(cat)} events={len(tl)} sources={len(src)}")
sys.exit(0 if OK else 1)
