#!/usr/bin/env python3
"""Rewrite the stats block in README.md from tracker.csv. Run before every commit."""
import csv, collections, datetime, os, re
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = list(csv.DictReader(open(os.path.join(root, "tracker.csv"), newline="", encoding="utf-8")))
st = lambda r: (r.get("status") or "").split(":")[0].strip().lower()
sub = [r for r in rows if st(r) == "submitted"]
queued = [r for r in rows if st(r) == "queued"]
skipped = [r for r in rows if st(r) == "skipped"]
def table(counter, head):
    out = [f"| {head} | Count |", "|---|---|"]
    out += [f"| {k} | {v} |" for k, v in counter.most_common()]
    return "\n".join(out)
by_source = collections.Counter(r["source"] or "?" for r in sub)
by_type = collections.Counter(r["type"] or "?" for r in sub)
by_day = collections.Counter(r["date"] for r in sub)
reasons = collections.Counter((r["status"].split(":", 1)[1].strip() if ":" in r["status"] else "other") for r in skipped)
mins = [float(r["minutes"]) for r in sub if (r.get("minutes") or "").replace(".", "", 1).isdigit()]
avg = f"{sum(mins)/len(mins):.1f}" if mins else "n/a"
recent = sub[-10:][::-1]

def q(x): return '"' + str(x).replace('"', "'")[:28] + '"'
def pie(title, counter):
    return ["```mermaid", f"pie showData title {title}", *[f"    {q(k)} : {v}" for k, v in counter.most_common() if v], "```"]
def bars(title, counter, ordered=False):
    items = sorted(counter.items()) if ordered else counter.most_common(8)
    if not items: return []
    return ["```mermaid", "xychart-beta", f"    title {q(title)}",
            "    x-axis [" + ", ".join(q(k) for k, _ in items) + "]",
            f"    y-axis \"Count\" 0 --> {max(v for _, v in items) + 1}",
            "    bar [" + ", ".join(str(v) for _, v in items) + "]", "```"]
outcomes = collections.Counter({"Submitted": len(sub), "Queued": len(queued), "Skipped": len(skipped)})

rep_path = os.path.join(root, "replies.csv")
reps = list(csv.DictReader(open(rep_path, newline="", encoding="utf-8"))) if os.path.exists(rep_path) else []
rep_lines = []
if reps:
    oc = collections.Counter(r["outcome"] for r in reps)
    cos = len({r["company"] for r in reps})
    rate = f"{100*cos/max(len(sub),1):.0f}%"
    rep_lines = ["### Replies from companies",
        "| Replies | Companies | Interviews | Rejections | Reply rate (companies / submitted) |", "|---|---|---|---|---|",
        f"| **{len(reps)}** | {cos} | {oc.get('interview',0)} | {oc.get('rejection',0)} | {rate} |", "",
        *pie("Reply outcomes", oc), "",
        "| Date | Company | Role | Outcome |", "|---|---|---|---|",
        *[f"| {r['date']} | {r['company']} | {r['role']} | {r['outcome']} |" for r in sorted(reps, key=lambda r: r['date'], reverse=True)[:10]], ""]
chart_lines = ["### Charts", *pie("Outcomes", outcomes), "", *pie("Submitted by source", by_source), "",
               *bars("Submitted per day", by_day, ordered=True), "", *bars("Top skip reasons", reasons), ""]
lines = [
    f"_Last updated {datetime.date.today().isoformat()}_",
    "",
    "| Submitted | Queued for me | Skipped | Total handled | Avg minutes per submit |",
    "|---|---|---|---|---|",
    f"| **{len(sub)}** | {len(queued)} | {len(skipped)} | {len(rows)} | {avg} |",
    "",
    *rep_lines,
    *chart_lines,
    "### Submitted by source", table(by_source, "Source"), "",
    "### Submitted by type", table(by_type, "Type"), "",
    "### Submitted per day", "| Day | Count |", "|---|---|",
    *[f"| {d} | {c} |" for d, c in sorted(by_day.items(), reverse=True)], "",
    "### Top skip reasons", table(collections.Counter(dict(reasons.most_common(8))), "Reason"), "",
    "### Latest 10 submitted", "| Date | Company | Role | Match |", "|---|---|---|---|",
    *[f"| {r['date']} | {r['company']} | {r['role']} | {r['match']} |" for r in recent],
]
readme_path = os.path.join(root, "README.md")
readme = open(readme_path, encoding="utf-8").read()
block = "<!-- STATS:START -->\n" + "\n".join(lines) + "\n<!-- STATS:END -->"
readme = re.sub(r"<!-- STATS:START -->.*?<!-- STATS:END -->", lambda m: block, readme, flags=re.S)

# Big-company "apply by hand" list: rendered near the top of README with clickable links (rows expire after 7 days via prune_big.py)
bc_path = os.path.join(root, "big-companies.md")
bc_rows = []
if os.path.exists(bc_path):
    for l in open(bc_path, encoding="utf-8").read().split("\n"):
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if len(c) >= 8 and re.match(r"\d{4}-\d{2}-\d{2}$", c[0]) and c[7].lower() != "applied":
            bc_rows.append(c)
bc_lines = ["## Big companies: apply by hand", "",
            "Jobs the skills couldn't finish on their own. Click **Apply**, finish it, then delete the row in [big-companies.md](big-companies.md). Rows expire 7 days after they were added.", ""]
if bc_rows:
    bc_lines += ["| Added | Company | Role | Apply | Why it needs me | Posted |", "|---|---|---|---|---|---|"]
    bc_lines += [f"| {c[0]} | {c[1]} | {c[2]} | [Apply]({c[4]}) | {c[5]} | {c[6]} |" for c in sorted(bc_rows, reverse=True)]
else:
    bc_lines += ["_Nothing waiting right now._"]
bc_block = "<!-- BIG:START -->\n" + "\n".join(bc_lines) + "\n<!-- BIG:END -->"
if "<!-- BIG:START -->" in readme:
    readme = re.sub(r"<!-- BIG:START -->.*?<!-- BIG:END -->", lambda m: bc_block, readme, flags=re.S)
else:
    readme = readme.replace("\n## Stats", "\n" + bc_block + "\n\n## Stats", 1)
open(readme_path, "w", encoding="utf-8").write(readme)
print(f"stats: {len(sub)} submitted, {len(queued)} queued, {len(skipped)} skipped")
