# LaTeX sources

- `body.tex`, `refs.tex` — the paper's body and reference list, generated from the final markdown by `build/make_latex.py`; edit the markdown, not these files.
- `arxiv.tex` — arXiv wrapper (article class). `pdflatex arxiv` twice. Submit `arxiv.tex`, `body.tex`, `refs.tex`, `figures/`.
- `jstat.tex` — JSTAT wrapper for IOP's `iopjournal` class (`iopjournal.cls`, from IOP's LaTeX template, kept here). `pdflatex jstat` twice. Submit `jstat.tex`, `body.tex`, `refs.tex`, `figures/`, `iopjournal.cls`, `orcid.pdf`.
- `figures/` — the figure PDFs.

Section numbers and figure/table labels are literal in the text (as in the markdown); citations are literal [n] numbers matching the `thebibliography` order.
