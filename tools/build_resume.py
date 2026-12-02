#!/usr/bin/env python3
"""Build a one-page tailored resume (LaTeX -> PDF) from resume/master.json.

Usage:
  python3 tools/build_resume.py resume/master.json out.pdf                 # base resume
  python3 tools/build_resume.py resume/master.json out.pdf selection.json  # tailored resume

Writes out.pdf plus out.tex (the LaTeX source) next to it.

selection.json (every key is optional):
{
  "summary": "fullstack",                 # a key from master "summaries", or {"text": "..."}
  "experience": [                         # pick and order bullets per job; jobs stay in master order
    {"id": "acme-intern", "bullets": ["api", "dashboard"]}
  ],
  "projects": [                           # which projects, in this order, and which bullets
    {"id": "photo-app", "bullets": ["app", "ml"]},
    {"id": "budget-bot"}
  ],
  "skills_first": ["React", "TypeScript"],    # moved to the front of their skill line
  "show_honors": true
}

It tries 11pt first and drops to 10pt if needed to stay on one page.
Exit codes: 0 = written, 1 = bad input or LaTeX error, 2 = too long even at 10pt (nothing written),
3 = LaTeX not installed (nothing written).
"""
import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from latex_common import compile_pdf, header, preamble, tex  # noqa: E402

MACROS = r"""
\newcommand{\resumeItem}[1]{\item\small{{#1 \vspace{-2pt}}}}
\newcommand{\resumeSubheading}[4]{
  \vspace{-2pt}\item
    \begin{tabularx}{0.97\textwidth}[t]{X r}
      \textbf{#1} & #2 \\
      \textit{\small#3} & \textit{\small #4} \\
    \end{tabularx}\vspace{-7pt}
}
\newcommand{\resumeProjectHeading}[2]{
    \item
    \begin{tabularx}{0.97\textwidth}{X r}
      \small#1 & #2 \\
    \end{tabularx}\vspace{-7pt}
}
\renewcommand\labelitemii{$\vcenter{\hbox{\tiny$\bullet$}}$}
\newcommand{\resumeSubHeadingListStart}{\begin{itemize}[leftmargin=0.15in, label={}]}
\newcommand{\resumeSubHeadingListEnd}{\end{itemize}}
\newcommand{\resumeItemListStart}{\begin{itemize}}
\newcommand{\resumeItemListEnd}{\end{itemize}\vspace{-5pt}}
"""


def fail(msg, code=1):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def pick(items, wanted, label):
    if wanted is None:
        return list(items)
    by_id = {i["id"]: i for i in items}
    missing = [w for w in wanted if w not in by_id]
    if missing:
        fail(f"unknown {label} id(s): {missing}. Known: {list(by_id)}")
    return [by_id[w] for w in wanted]


def items_block(texts):
    lines = [r"      \resumeItemListStart"]
    lines += [rf"        \resumeItem{{{tex(t)}}}" for t in texts]
    lines.append(r"      \resumeItemListEnd")
    return "\n".join(lines)


def body(master, sel):
    out = [header(master)]

    # Summary
    summ = sel.get("summary", "fullstack")
    if isinstance(summ, dict):
        text = summ.get("text", "").strip()
        if not text:
            fail("summary.text is empty")
    else:
        if summ not in master["summaries"]:
            fail(f"unknown summary '{summ}'. Known: {list(master['summaries'])}")
        text = master["summaries"][summ]
    out.append(r"\section{Summary}")
    out.append(rf"\small{{{tex(text)}}}")

    # Education
    out.append(r"\section{Education}")
    out.append(r"  \resumeSubHeadingListStart")
    for e in master["education"]:
        degree = tex(e["degree"])
        if sel.get("show_honors", True) and e.get("honors"):
            degree += rf" $|$ {tex(e['honors'])}"
        out.append(rf"    \resumeSubheading{{{tex(e['school'])}}}{{{tex(e['location'])}}}{{{degree}}}{{{tex(e['dates'])}}}")
    out.append(r"  \resumeSubHeadingListEnd")

    # Experience: every job stays, in master order; only bullets are picked
    out.append(r"\section{Professional Experience}")
    out.append(r"  \resumeSubHeadingListStart")
    exp_sel = {x["id"]: x.get("bullets") for x in sel.get("experience", [])}
    unknown = [i for i in exp_sel if i not in {j["id"] for j in master["experience"]}]
    if unknown:
        fail(f"unknown experience id(s): {unknown}")
    for job in master["experience"]:
        chosen = pick(job["bullets"], exp_sel.get(job["id"]), f"bullet in {job['id']}")
        if not chosen:
            fail(f"job {job['id']} needs at least one bullet")
        out.append(rf"    \resumeSubheading{{{tex(job['org'])}}}{{{tex(job['location'])}}}{{{tex(job['title'])}}}{{{tex(job['dates'])}}}")
        out.append(items_block([b["text"] for b in chosen]))
    out.append(r"  \resumeSubHeadingListEnd")

    # Projects
    proj_sel = sel.get("projects") or [{"id": p["id"]} for p in master["projects"][:2]]
    projects = pick(master["projects"], [p["id"] for p in proj_sel], "project")
    out.append(r"\section{Projects}")
    out.append(r"  \resumeSubHeadingListStart")
    for p, ps in zip(projects, proj_sel):
        chosen = pick(p["bullets"], ps.get("bullets"), f"bullet in {p['id']}")
        head = rf"\textbf{{{tex(p['name'])}}}, {tex(p['subtitle'])} $|$ \emph{{{tex(p['tech'])}}}"
        out.append(rf"    \resumeProjectHeading{{{head}}}{{{tex(p['year'])}}}")
        out.append(items_block([b["text"] for b in chosen]))
    out.append(r"  \resumeSubHeadingListEnd")

    # Skills
    first = [s.lower() for s in sel.get("skills_first", [])]
    lines = []
    for cat, items in master["skills"].items():
        ordered = sorted(items, key=lambda s: first.index(s.lower()) if s.lower() in first else len(first))
        lines.append(rf"\textbf{{{tex(cat)}}}{{: {tex(', '.join(ordered))}}}")
    out.append(r"\section{Technical Skills}")
    out.append(r" \begin{itemize}[leftmargin=0.15in, label={}]")
    out.append(r"    \small{\item{")
    out.append(" \\\\\n".join("     " + l for l in lines))
    out.append(r"    }}")
    out.append(r" \end{itemize}")
    return "\n".join(out)


def main():
    if len(sys.argv) not in (3, 4):
        fail(__doc__)
    master_path, out_pdf = sys.argv[1], sys.argv[2]
    try:
        master = json.load(open(master_path, encoding="utf-8"))
        sel = json.load(open(sys.argv[3], encoding="utf-8")) if len(sys.argv) == 4 else {}
    except (OSError, json.JSONDecodeError) as e:
        fail(f"could not read input: {e}")

    content = body(master, sel)
    with tempfile.TemporaryDirectory() as tmp:
        trial = os.path.join(tmp, "resume.pdf")
        for pt in (11, 10):
            source = preamble(pt, 0.5) + MACROS + "\n\\begin{document}\n" + content + "\n\\end{document}\n"
            pages = compile_pdf(source, trial)
            if pages == 1:
                os.makedirs(os.path.dirname(os.path.abspath(out_pdf)), exist_ok=True)
                shutil.move(trial, out_pdf)
                shutil.move(os.path.splitext(trial)[0] + ".tex", os.path.splitext(out_pdf)[0] + ".tex")
                print(f"OK: wrote {out_pdf} (1 page, {pt}pt)")
                return
    print("TOO LONG: over one page even at 10pt. Drop a bullet or a project and try again.", file=sys.stderr)
    sys.exit(2)


if __name__ == "__main__":
    main()
