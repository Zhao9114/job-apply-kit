"""Shared LaTeX pieces for the resume and cover letter, so both always look the same."""
import os
import re
import shutil
import subprocess
import sys
import tempfile

_ESCAPES = {
    "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
    "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
    "<": r"\textless{}", ">": r"\textgreater{}",
}


def tex(s):
    """Escape plain text for LaTeX."""
    return "".join(_ESCAPES.get(ch, ch) for ch in str(s))


def preamble(font_pt, margin_in):
    """Jake's-resume-style preamble shared by both documents."""
    return rf"""\documentclass[letterpaper,{font_pt}pt]{{article}}
\usepackage{{latexsym}}
\usepackage[empty]{{fullpage}}
\usepackage{{titlesec}}
\usepackage[usenames,dvipsnames]{{color}}
\usepackage{{enumitem}}
\usepackage[hidelinks]{{hyperref}}
\usepackage{{fancyhdr}}
\usepackage[english]{{babel}}
\usepackage{{tabularx}}
\usepackage[letterpaper,margin={margin_in}in]{{geometry}}
\input{{glyphtounicode}}
\pdfgentounicode=1
\pagestyle{{fancy}}
\fancyhf{{}}
\fancyfoot{{}}
\renewcommand{{\headrulewidth}}{{0pt}}
\renewcommand{{\footrulewidth}}{{0pt}}
\urlstyle{{same}}
\raggedbottom
\raggedright
\setlength{{\tabcolsep}}{{0in}}
\titleformat{{\section}}{{\vspace{{-4pt}}\scshape\raggedright\large}}{{}}{{0em}}{{}}[\color{{black}}\titlerule \vspace{{-5pt}}]
"""


def header(master):
    """Centered name and contact block, identical on resume and cover letter."""
    c = master["contact"]

    def link(url, text):
        return rf"\href{{{url}}}{{\underline{{{tex(text)}}}}}"

    line1 = r" $|$ ".join([
        tex(c["location"]),
        link(f"mailto:{c['email']}", c["email"]),
        tex(c["phone"]),
    ])
    line2 = r" $|$ ".join([
        link(f"https://{c['github']}", c["github"]),
        link(f"https://{c['linkedin']}", c["linkedin"]),
        link(f"https://{c['portfolio']}", c["portfolio"]),
    ])
    return rf"""\begin{{center}}
    {{\Huge \scshape {tex(master['name'])}}} \\ \vspace{{3pt}}
    \small {line1} \\ \vspace{{1pt}}
    \small {line2}
\end{{center}}
"""


def compile_pdf(source, out_pdf, keep_tex=True):
    """Compile LaTeX source to out_pdf. Returns the page count. Exits 3 if LaTeX isn't installed."""
    if not shutil.which("pdflatex"):
        print("NO LATEX: pdflatex is not installed here.", file=sys.stderr)
        sys.exit(3)
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "doc.tex")
        with open(src, "w", encoding="utf-8") as f:
            f.write(source)
        run = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "doc.tex"],
            cwd=tmp, capture_output=True, text=True, timeout=120,
        )
        log = open(os.path.join(tmp, "doc.log"), encoding="utf-8", errors="replace").read() \
            if os.path.exists(os.path.join(tmp, "doc.log")) else run.stdout
        if run.returncode != 0 or not os.path.exists(os.path.join(tmp, "doc.pdf")):
            errors = [l for l in log.splitlines() if l.startswith("!")][:5]
            print("LATEX ERROR:\n" + "\n".join(errors or [run.stdout[-1500:]]), file=sys.stderr)
            sys.exit(1)
        m = re.search(r"Output written on doc\.pdf \((\d+) pages?", log)
        pages = int(m.group(1)) if m else 1
        out_dir = os.path.dirname(os.path.abspath(out_pdf))
        os.makedirs(out_dir, exist_ok=True)
        shutil.copy(os.path.join(tmp, "doc.pdf"), out_pdf)
        if keep_tex:
            shutil.copy(src, os.path.splitext(out_pdf)[0] + ".tex")
        return pages
