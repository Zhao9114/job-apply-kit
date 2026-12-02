#!/usr/bin/env python3
"""Build a one-page cover letter (LaTeX -> PDF) with the same header as the resume.

Usage:
  python3 tools/build_cover_letter.py resume/master.json letter.json out.pdf

Writes out.pdf plus out.tex (the LaTeX source) next to it. Contact info comes from master.json,
so the letter and resume always match.

letter.json:
{
  "date": "December 1, 2026",                         # optional, defaults to today
  "recipient": ["Jordan Rivera", "Engineering Manager", "Acme Corp"],  # optional, only lines you know
  "greeting": "Dear Hiring Manager,",
  "paragraphs": ["Opening...", "Middle...", "Closing..."],
  "signoff": "Best,"                                  # optional, defaults to "Best,"
}

Exit codes: 0 = written, 1 = bad input or LaTeX error, 2 = over one page (nothing written),
3 = LaTeX not installed (nothing written).
"""
import datetime
import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from latex_common import compile_pdf, header, preamble, tex  # noqa: E402


def fail(msg, code=1):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def build(master, letter):
    paragraphs = [p.strip() for p in letter.get("paragraphs", []) if p.strip()]
    if not paragraphs:
        fail("letter.json needs at least one paragraph")
    if not letter.get("greeting"):
        fail("letter.json needs a greeting")
    date = letter.get("date") or datetime.date.today().strftime("%B %-d, %Y")

    out = [r"\begin{document}", header(master), r"\vspace{-4pt}\noindent\rule{\textwidth}{0.4pt}\par", r"\vspace{12pt}"]
    out.append(rf"\noindent {tex(date)}\par")
    out.append(r"\vspace{12pt}")
    recipient = [r for r in letter.get("recipient", []) if r.strip()]
    if recipient:
        out.append(r"\noindent " + r" \\ ".join(tex(r) for r in recipient) + r"\par")
        out.append(r"\vspace{12pt}")
    out.append(rf"\noindent {tex(letter['greeting'])}\par")
    out.append(r"\vspace{8pt}")
    for p in paragraphs:
        out.append(rf"\noindent {tex(p)}\par")
        out.append(r"\vspace{8pt}")
    out.append(rf"\noindent {tex(letter.get('signoff', 'Best,'))}\par")
    out.append(r"\vspace{4pt}")
    out.append(rf"\noindent {tex(master['name'])}\par")
    out.append(r"\end{document}")
    return preamble(11, 0.85) + r"\setlength{\parskip}{0pt}\setlength{\parindent}{0pt}" + "\n" + "\n".join(out) + "\n"


def main():
    if len(sys.argv) != 4:
        fail(__doc__)
    try:
        master = json.load(open(sys.argv[1], encoding="utf-8"))
        letter = json.load(open(sys.argv[2], encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        fail(f"could not read input: {e}")
    out_pdf = sys.argv[3]
    with tempfile.TemporaryDirectory() as tmp:
        trial = os.path.join(tmp, "letter.pdf")
        pages = compile_pdf(build(master, letter), trial)
        if pages > 1:
            print(f"TOO LONG: {pages} pages. Trim the letter to about 350 words and try again.", file=sys.stderr)
            sys.exit(2)
        os.makedirs(os.path.dirname(os.path.abspath(out_pdf)), exist_ok=True)
        shutil.move(trial, out_pdf)
        shutil.move(os.path.splitext(trial)[0] + ".tex", os.path.splitext(out_pdf)[0] + ".tex")
    print(f"OK: wrote {out_pdf} (1 page)")


if __name__ == "__main__":
    main()
