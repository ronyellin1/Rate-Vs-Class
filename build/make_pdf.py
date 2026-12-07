"""Generate the paper-form markdown from the manuscript and build the PDF (pack convention, see HANDOFF §7).
Usage: python3 make_pdf.py <manuscript.md> <out_dir>
Strips working notes, title-alternatives and status glyphs; moves the abstract into YAML; replaces
*[Fig. N. ...]* placeholders with image includes. Figures and lmodern.sty must be in <out_dir>."""
import re, sys, subprocess, pathlib

src = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
out_dir = pathlib.Path(sys.argv[2]); out_dir.mkdir(parents=True, exist_ok=True)
FINAL = "--final" in sys.argv   # strip the **[RON: ...]** remarks for the posting version

title = re.match(r"# (.+)", src).group(1).strip()
body = src.split("\n", 1)[1]
body = body.split("## Working notes")[0]                      # strip working notes
body = re.sub(r"\*Dropped from Draft 5:\*.*?\n", "", body)       # pack-internal note
body = re.sub(r"\*Title alternatives.*?\n", "", body)
if FINAL: body = re.sub(r"\*\*\[RON:.*?\]\*\*[ \t]*\n?", "", body, flags=re.S)   # also mid-paragraph remarks
if FINAL:
    # strip the reference-verification notes (what was read, caveats) — they live in the audit sheet, not the paper
    NOTE_STARTS = [" Abstract read", " Full text read", " Reprint read", " Metadata pages read", " arXiv page read",
                   " arXiv abstract and Anthology listing read", " Anthology page read", " First page read",
                   " Main text read", " Proceedings page and arXiv abstract read", " Technical report, not refereed",
                   " Training, not inference", " (A Royal Society", " — publisher page read",
                   " Crossref metadata confirmed", " Post read"]
    def strip_ref(m):
        line = m.group(0)
        # ref. 8: keep the second (book) citation that the note introduces
        cut = min([line.find(s) for s in NOTE_STARTS if line.find(s) > 0] + [len(line)])
        line = line[:cut].rstrip()
        return line if line.endswith(".") else line + "."
    body = re.sub(r"^\d+\. [✓⚠†] .*$", strip_ref, body, flags=re.M)
abstract = re.search(r"## Abstract\s+(.*?)\n\s*---", body, re.S).group(1).strip()
body = re.sub(r"## Abstract\s+.*?\n\s*---\s*", "", body, count=1, flags=re.S)
body = re.sub(r"\*R\. Yellin Bergovoy[^\n]*\n", "", body)         # author line
body = re.sub(r"\*Short title \(running head\):[^\n]*\n", "", body)   # running head (used at the LaTeX step)
body = re.sub(r"\*Draft \d[ab]?,[^\n]*\n", "", body)                   # draft/status line
body = re.sub(r"^(\d+\.) [✓⚠†] ", r"\1 ", body, flags=re.M)      # status glyphs in refs
figs = {"1": "toy_markov_fig.pdf", "2": "toy_v2_fig.pdf", "3": "toy_v2_dsweep_fig.pdf", "4": "fig4_trained_models_depth.pdf", "5": "fig4_trained_models.pdf", "C1": "exp1_memory.pdf", "C2": "exp1c_decoding.pdf", "C3": "exp1d_window.pdf"}
def fig(m):
    n, cap = m.group(1), m.group(2).strip()
    return f"![**Fig. {n}.** {cap}]({figs[n]}){{width=100%}}"
body = re.sub(r"\*\[Fig\. (C?\d)\. (.*?)\]\*", fig, body, flags=re.S)
abstract_yaml = "\n".join("  " + l for l in abstract.splitlines())

yaml = f'''---
title: "{title}"
shorttitle: "Rate, class, and the missing conserved quantity"
author: "R. Yellin Bergovoy^[Corresponding author: rony@kmslh.com], Y. David, D. Gower — Core AI Research, KMS Lighthouse, Israel"
date: "Draft 8 — 13 November 2026"
abstract: |
{abstract_yaml}
fontsize: 10pt
geometry: margin=0.9in
mainfont: "DejaVu Serif"
sansfont: "DejaVu Sans"
monofont: "DejaVu Sans Mono"
header-includes:
  - \\usepackage{{caption}}
  - \\captionsetup{{labelformat=empty}}
  - \\usepackage{{amsmath,amssymb}}
  - \\usepackage{{unicode-math}}
  - \\setmathfont{{Latin Modern Math}}
  - \\usepackage{{float}}
  - \\floatplacement{{figure}}{{H}}
  - \\usepackage{{booktabs,longtable,array}}
colorlinks: true
---
'''
pdf_md = out_dir / "rate-vs-class-draft6_pdf.md"
pdf_md.write_text(yaml + "\n" + body, encoding="utf-8")
pdf = out_dir / "rate-vs-class-draft6.pdf"
r = subprocess.run(["pandoc", pdf_md.name, "-o", pdf.name, "--pdf-engine=xelatex"], cwd=out_dir,
                   capture_output=True, text=True)
print(r.stdout[-2000:], r.stderr[-3000:])
print("ok" if r.returncode == 0 and pdf.exists() else "FAILED")
