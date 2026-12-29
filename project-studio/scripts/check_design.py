r"""Check a finished document against the design standard (references/design.md).

    python check_design.py <doc folder>          # its slides/*.pptx and tex/**/*.tex
    python check_design.py deck.pptx main.tex    # single files

Slides (.pptx): shapes drawn by hand that are rounded, tinted, gradient-filled,
theme-coloured or shadowed, colours outside the house palette, text too faint
to read, pictographs. deck.save() runs the same check.

Paper (.tex): tinted table cells, vertical rules and \hline in tables,
coloured or boxed text, pictographs.

Figures are checked when they are made: figstyle.save() prints the warnings,
so re-run a figure script to see them again.

Prints one line per finding and exits with 1 when there are any.
"""
import argparse
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figstyle as fs

# (pattern, what is wrong and what to do); looked for after \begin{document}
TEX_RULES = (
    (r"\\(?:rowcolor|cellcolor|columncolor|rowcolors)\b",
     r"tinted table cells. Set the value that matters in bold (\textbf)."),
    (r"\\hline\b",
     r"\hline in a table. Use \toprule, \midrule and \bottomrule (booktabs), with no line "
     r"between the rows."),
    (r"\\(?:colorbox|fcolorbox|shadowbox|ovalbox|Ovalbox|doublebox)\b",
     r"boxed or tinted text. Emphasis is \emph or \textbf."),
    (r"\\begin\{(?:tcolorbox|mdframed|shaded|snugshade|framed)\*?\}",
     r"a coloured or framed box around text. Write it as a paragraph."),
    (r"\\(?:textcolor|color)\s*(?:\[[^\]]*\])?\{",
     r"coloured words. Emphasis is \emph or \textbf."),
)
TABLE = re.compile(r"\\begin\{(?:tabular|tabularx|tabulary|tabular\*|longtable)\}(.*)")
DRAWING = ("tikzpicture", "axis", "pgfpicture", "lstlisting", "verbatim")


def tex_problems(path):
    """(line number, message) for what breaks the design standard in a LaTeX file."""
    with open(path, encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
    start = next((i + 1 for i, l in enumerate(lines) if r"\begin{document}" in l), 0)
    out, inside = [], None
    for no, raw in enumerate(lines[start:], start + 1):
        line = re.sub(r"(?<!\\)%.*", "", raw)
        if inside:                                   # drawings and listings use colours freely
            if r"\end{%s}" % inside in line:
                inside = None
            continue
        m = re.search(r"\\begin\{(%s)\}" % "|".join(DRAWING), line)
        if m and r"\end{%s}" % m.group(1) not in line:
            inside = m.group(1)
            continue
        for pat, msg in TEX_RULES:
            if re.search(pat, line):
                out.append((no, msg))
        m = TABLE.search(line)
        if m and "|" in m.group(1):
            out.append((no, "vertical rules in a table (| in the column list). A table has "
                            "three horizontal rules and no vertical ones."))
        found = fs.pictographs(line)
        if found:
            out.append((no, f"pictograph(s) in the text ({', '.join(found[:4])}). Say it in words."))
    return out


def pptx_problems(path):
    """(slide number, message) for what breaks the design standard in a deck."""
    from pptx import Presentation
    import slides
    return slides.design_problems(Presentation(path))


def targets(paths):
    for p in paths:
        if os.path.isdir(p):
            found = sorted(glob.glob(os.path.join(p, "slides", "*.pptx"))
                           + glob.glob(os.path.join(p, "tex", "**", "*.tex"), recursive=True))
            if not found:                            # not a document folder: take what is in it
                found = sorted(glob.glob(os.path.join(p, "*.pptx"))
                               + glob.glob(os.path.join(p, "*.tex")))
            yield from (f for f in found if not os.path.basename(f).startswith("~$"))
        else:
            yield p


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="+", help="document folder, .pptx or .tex files")
    a = ap.parse_args()
    n = checked = 0
    for path in targets(a.paths):
        name = os.path.basename(path)
        if path.lower().endswith(".pptx"):
            found = [(f"slide {no}", msg) for no, msg in pptx_problems(path)]
        elif path.lower().endswith(".tex"):
            found = [(f"line {no}", msg) for no, msg in tex_problems(path)]
        else:
            print(f"{name}: not a .pptx or .tex file, skipped")
            continue
        checked += 1
        for where, msg in found:
            n += 1
            print(f"{name} {where}: {msg}")
    if not checked:
        print("No .pptx or .tex file found.")
    elif n:
        print(f"{n} finding(s) in {checked} file(s). Figures are checked by figstyle.save().")
    else:
        print(f"Nothing in {checked} file(s) breaks the design standard. "
              f"Figures are checked by figstyle.save().")
    sys.exit(1 if n else 0)


if __name__ == "__main__":
    main()
