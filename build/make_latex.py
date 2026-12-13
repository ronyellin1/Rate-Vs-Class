#!/usr/bin/env python3
"""Make the LaTeX sources from the final markdown.

    python3 build/make_latex.py            # writes latex/{body.tex, arxiv.tex, jstat.tex, figures/}

Source: build/rate-vs-class-draft6_pdf.md (the --final text; run make_pdf.py --final first).
body.tex is the pandoc conversion of the body with the reference list turned into a
thebibliography; arxiv.tex (article class) and jstat.tex (iopart class, IOP's file,
not distributed here) wrap it. Compile: cd latex && pdflatex arxiv (twice).
"""
import pathlib, re, subprocess, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "build" / "rate-vs-class-draft6_pdf.md"
OUT = ROOT / "latex"
OUT.mkdir(exist_ok=True)
(OUT / "figures").mkdir(exist_ok=True)

text = SRC.read_text()
m = re.match(r"---\n(.*?)\n---\n", text, re.S)
header, body = m.group(1), text[m.end():]

def yaml_scalar(key):
    mm = re.search(rf'^{key}: "(.*)"$', header, re.M)
    return mm.group(1) if mm else ""

title = yaml_scalar("title")
shorttitle = yaml_scalar("shorttitle")
date = yaml_scalar("date")
abstract = re.search(r"^abstract: \|\n((?:  .*\n)+)", header, re.M).group(1)
abstract = "\n".join(l[2:] for l in abstract.splitlines()).strip()

# ---------- body: drop the leading rule, split off the references
body = body.lstrip("\n")
body = re.sub(r"^---\n", "", body)
i = body.index("## References")
main_md, refs_md = body[:i], body[i:]
# the manuscript's Data-availability section is re-added by each wrapper in its own form
main_md = re.sub(r"## Data availability\n.*?(?=\n## |\Z)", "", main_md, flags=re.S)
# the Acknowledgements section likewise: arxiv.tex prints it as a starred section, jstat.tex as \ack{}
ack_m = re.search(r"## Acknowledgements\n(.*?)(?=\n## |\Z)", main_md, re.S)
ACK = ack_m.group(1).strip() if ack_m else ""
main_md = re.sub(r"## Acknowledgements\n.*?(?=\n## |\Z)", "", main_md, flags=re.S)

# figures: copy and point at figures/
for fig in set(re.findall(r"\]\(([^)]+\.pdf)\)", main_md)):
    shutil.copy(ROOT / "build" / fig, OUT / "figures" / fig)
shutil.copy(ROOT / "build" / "orcid.pdf", OUT / "orcid.pdf")   # ORCID icon used by iopjournal.cls's \orcid macro
main_md = re.sub(r"\]\(([^)]+\.pdf)\)", r"](figures/\1)", main_md)


# pandoc: body only
body_tex = subprocess.run(
    ["pandoc", "-f", "markdown", "-t", "latex", "--wrap=none", "--shift-heading-level-by=-1"],
    input=main_md, capture_output=True, text=True, check=True).stdout

# figures: pandoc 3 emits \pandocbounded{\includegraphics[keepaspectratio]{...}}; make them full width
body_tex = re.sub(r"\\pandocbounded\{\\includegraphics\[keepaspectratio\]\{([^}]+)\}\}",
                  r"\\includegraphics[width=\\linewidth]{\1}", body_tex)
body_tex = body_tex.replace("\\includegraphics[keepaspectratio]{", "\\includegraphics[width=\\linewidth]{")
body_tex = re.sub(r"\\includegraphics\[[^\]]*\]\{", r"\\includegraphics[width=\\linewidth,keepaspectratio]{", body_tex)   # pandoc 3.1 sets width and height, which stretches

# references: "n. text" entries -> thebibliography
entries = []
for line in refs_md.splitlines():
    mm = re.match(r"^(\d+)\. (.*)$", line)
    if mm:
        entries.append((int(mm.group(1)), mm.group(2)))
assert [n for n, _ in entries] == list(range(1, len(entries) + 1)), "reference numbering"
items = []
for n, md in entries:
    tex = subprocess.run(["pandoc", "-f", "markdown", "-t", "latex", "--wrap=none"],
                         input=md, capture_output=True, text=True, check=True).stdout.strip()
    items.append(f"\\bibitem{{r{n}}} {tex}")
bib = ("\\begin{thebibliography}{99}\n" + "\n".join(items) + "\n\\end{thebibliography}\n")

(OUT / "body.tex").write_text(body_tex.rstrip("\n") + "\n")
(OUT / "refs.tex").write_text(bib)   # thebibliography prints its own "References" heading

UNICODE = r"""
% Unicode characters used in the text (pdflatex)
\usepackage{newunicodechar}
\newunicodechar{–}{--}
\newunicodechar{—}{---}
\newunicodechar{§}{\S}
\newunicodechar{′}{\ensuremath{'}}
\newunicodechar{″}{\ensuremath{''}}
\newunicodechar{‴}{\ensuremath{'''}}
\newunicodechar{±}{\ensuremath{\pm}}
\newunicodechar{−}{\ensuremath{-}}
\newunicodechar{×}{\ensuremath{\times}}
\newunicodechar{≥}{\ensuremath{\ge}}
\newunicodechar{≤}{\ensuremath{\le}}
\newunicodechar{°}{\ensuremath{^\circ}}
\newunicodechar{Δ}{\ensuremath{\Delta}}
\newunicodechar{→}{\ensuremath{\to}}
\newunicodechar{∞}{\ensuremath{\infty}}
\newunicodechar{≈}{\ensuremath{\approx}}
\newunicodechar{≠}{\ensuremath{\ne}}
\newunicodechar{·}{\ensuremath{\cdot}}
"""

COMMON = r"""
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\setkeys{Gin}{keepaspectratio}
\usepackage{booktabs,longtable,array,calc}
\usepackage{float}
\floatplacement{figure}{H}
\usepackage{caption}
\captionsetup{labelformat=empty}
\usepackage[hidelinks]{hyperref}
\setcounter{secnumdepth}{-\maxdimen}  % section numbers are literal in the text
\providecommand{\tightlist}{\setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}}
\providecommand{\pandocbounded}[1]{#1}
"""

arxiv = rf"""% arXiv version — article class, pdflatex.
\pdfoutput=1
\documentclass[11pt,a4paper]{{article}}
\usepackage[T1]{{fontenc}}
\usepackage[utf8]{{inputenc}}
\usepackage{{mathptmx}}
\usepackage[scaled=0.92]{{helvet}}
\usepackage{{courier}}
\usepackage{{microtype}}
\usepackage[margin=1in]{{geometry}}
{COMMON}{UNICODE}
\title{{{title}}}
\author{{R. Yellin Bergovoy\thanks{{Corresponding author: rony@kmslh.com}}, Y. David, D. Gower\\[3pt]
\normalsize Core AI Research, KMS Lighthouse, Israel}}
\date{{{date}}}
\begin{{document}}
\maketitle
\begin{{abstract}}
{abstract}
\end{{abstract}}
\input{{body}}
\section*{{Acknowledgements}}
{ACK}
\section*{{Data availability}}
Code, result files, figure scripts and the pre-registered task specifications are at https://github.com/ronyellin1/Rate-Vs-Class.
\input{{refs}}
\end{{document}}
"""
(OUT / "arxiv.tex").write_text(arxiv)

JSTAT_PRE = r"""
\setkeys{Gin}{keepaspectratio}
\usepackage{mathptmx}
\usepackage[scaled=0.92]{helvet}
\usepackage{courier}
\usepackage{amsmath,amssymb}
\usepackage{booktabs,longtable,array,calc}
\usepackage{float}
\floatplacement{figure}{H}
\providecommand{\tightlist}{\setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}}
\providecommand{\pandocbounded}[1]{#1}
\setcounter{secnumdepth}{-\maxdimen}  % section numbers are literal in the text
% figure and table labels are literal in the captions ("Fig. 4.", "Table B2."): print the caption text only
\makeatletter
\renewcommand{\@makecaption}[2]{\vskip\abovecaptionskip
  \noindent{\small #2}\par\vskip\belowcaptionskip}
\makeatother
"""

jstat = rf"""% JSTAT version — IOP's iopjournal class (iopjournal.cls from IOP's LaTeX template, 2025 edition).
% Compile: pdflatex jstat (twice). Running head is set by the class.
% ORCID of the corresponding author set (R. Yellin Bergovoy, 2026-11-30); co-authors' ORCIDs optional (the \orcid macro after the name, iD as its argument; the icon is orcid.pdf from IOP's template). Keywords set with Ron 2026-11-30.
\documentclass{{iopjournal}}
\usepackage[T1]{{fontenc}}
\usepackage[utf8]{{inputenc}}
{JSTAT_PRE}{UNICODE}
\begin{{document}}
\articletype{{Paper}}
\title{{{title}}}
\author{{R Yellin Bergovoy$^{{1,*}}$\orcid{{0000-0002-9624-8048}}, Y David$^1$ and D Gower$^1$}}
\affil{{$^1$Core AI Research, KMS Lighthouse, Israel}}
\affil{{$^*$Author to whom any correspondence should be addressed.}}
\email{{rony@kmslh.com}}
\keywords{{machine learning, language models, statistical mechanics, iterated maps and Markov kernels, conserved quantities, metastability, phase portrait, non-normal transient growth}}
\begin{{abstract}}
{abstract}
\end{{abstract}}
\input{{body}}
\input{{refs}}
\ack{{{ACK}}}
\funding{{This work was carried out at KMS Lighthouse and received no dedicated funding.}}
\data{{Code, result files, figure scripts and the pre-registered task specifications are at https://github.com/ronyellin1/Rate-Vs-Class.}}
\end{{document}}
"""
(OUT / "jstat.tex").write_text(jstat)

readme = """# LaTeX sources

- `body.tex`, `refs.tex` — the paper's body and reference list, generated from the final markdown by `build/make_latex.py`; edit the markdown, not these files.
- `arxiv.tex` — arXiv wrapper (article class). `pdflatex arxiv` twice. Submit `arxiv.tex`, `body.tex`, `refs.tex`, `figures/`.
- `jstat.tex` — JSTAT wrapper for IOP's `iopjournal` class (`iopjournal.cls`, from IOP's LaTeX template, kept here). `pdflatex jstat` twice. Submit `jstat.tex`, `body.tex`, `refs.tex`, `figures/`, `iopjournal.cls`, `orcid.pdf`.
- `figures/` — the figure PDFs.

Section numbers and figure/table labels are literal in the text (as in the markdown); citations are literal [n] numbers matching the `thebibliography` order.
"""
(OUT / "README.md").write_text(readme)
print("wrote", OUT, "body.tex", len(body_tex), "chars;", len(entries), "references")
