#!/usr/bin/env python3
"""Delete rows from big-companies.md whose 'Date found' (the day it was put on the list) is more than 7 days old.
Applied or not, old rows just go; no backlog. Run at the start of every job-apply session."""
import datetime, os, re
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "big-companies.md")
cut = datetime.date.today() - datetime.timedelta(days=7)
keep, gone = [], []
for l in open(P, newline="").read().split("\n"):
    m = re.match(r"\|\s*(\d{4}-\d{2}-\d{2})\s*\|", l)
    if m and datetime.date.fromisoformat(m.group(1)) < cut:
        gone.append(l)
    else:
        keep.append(l)
open(P, "w", newline="").write("\n".join(keep))
print(f"pruned {len(gone)} big-companies rows older than 7 days")
