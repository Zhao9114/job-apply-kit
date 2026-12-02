#!/usr/bin/env python3
"""Seen-jobs cache for Handshake (hs) and LinkedIn (li): seen.csv = src,id,date,status, last 30 days only.

  python3 tools/seen.py start hs   -> JS to paste on https://app.joinhandshake.com/job-tracker?status=applied
                                      (loads cached skips, re-reads the last 30 days of Handshake applies)
  python3 tools/seen.py start li   -> JS to paste on any LinkedIn page
                                      (loads cached skips + LinkedIn jobs in tracker.csv)
  <seen_dump.js output> | python3 tools/seen.py save   -> merges new rows, prunes > 30 days
"""
import csv, datetime, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "seen.csv")
cutoff = (datetime.date.today() - datetime.timedelta(days=30)).isoformat()


def load():
    if not os.path.exists(CSV):
        return {}
    return {(r["src"], r["id"]): (r["date"], r["status"])
            for r in csv.DictReader(open(CSV, newline="")) if r["date"] >= cutoff}


def write(rows):
    with open(CSV, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["src", "id", "date", "status"])
        for (src, i), (d, s) in sorted(rows.items(), key=lambda kv: (kv[1][0], kv[0]), reverse=True):
            w.writerow([src, i, d, s])


args = sys.argv[1:]
if len(args) == 2 and args[0] == "start" and args[1] in ("hs", "li"):
    src = args[1]
    rows = {i: v for (s, i), v in load().items() if s == src}
    if src == "hs":
        # Handshake applies are re-read from the tracker page, so only skips need embedding.
        rows = {i: v for i, v in rows.items() if v[1] != "applied"}
    else:
        # LinkedIn cards already say "Applied"; also add LinkedIn jobs logged in tracker.csv.
        for r in csv.DictReader(open(os.path.join(ROOT, "tracker.csv"), newline="")):
            m = re.search(r"linkedin\.com/jobs/view/(\d+)", r.get("link") or "")
            if m and (r.get("date") or "") >= cutoff:
                rows.setdefault(m.group(1), (r["date"], (r.get("status") or "").split(":")[0] or "seen"))
    cache = ";".join(f"{i},{d},{s}" for i, (d, s) in rows.items())
    js = open(os.path.join(ROOT, "tools", f"seen_start_{src}.js")).read()
    print(js.replace("__CACHE__", cache).replace("__CUTOFF__", cutoff))
elif args == ["save"]:
    rows, added, group = load(), 0, None
    for tok in sys.stdin.read().split():
        if tok.endswith(":"):
            parts = tok[:-1].split(",")
            group = (parts[0], parts[1], parts[2]) if len(parts) == 3 and parts[1] >= cutoff else None
        elif tok.isdigit() and group:
            key = (group[0], tok)
            added += key not in rows
            rows[key] = (group[1], group[2])
    write(rows)
    print(f"seen.csv: {len(rows)} rows (+{added}), pruned before {cutoff}")
else:
    print(__doc__)
