"""Find sentences that are hard to read in the body text and abstract of a
LaTeX paper (or in any text file).

House style: short, simple sentences. The checker reports a sentence when it
* chains many clauses with commas (3 or more commas),
* is long (more than 30 words; 2 CJK characters count as one word),
* joins a short add-on clause with a semicolon, or
* uses the "Label: explanation" form (a colon in running text).

    python check_style.py <doc>/tex/main.tex [--commas 3] [--words 30]

Prints each sentence with its line number and exits with 1 when any are
found. Only running text is checked, which means the abstract and the body
paragraphs. The title, author list, affiliations, keywords, section headings,
figure and table captions, footnotes, the reference list, math and citations
are left out. Lists of items ("a, b, c and d") also
count as commas: rewrite the sentence or make the list a short enumeration
only when it really reads better.
"""
import argparse
import bisect
import re
import sys

SKIP_ENVS = ("equation", "align", "gather", "multline", "eqnarray", "displaymath",
             "math", "tabular", "verbatim", "lstlisting", "thebibliography", "tikzpicture",
             "figure", "table", "algorithm", "keywords", "IEEEkeywords", "IEEEbiography",
             "acks")
# commands whose argument is not running text (the argument may span lines)
NOT_BODY = ("title", "author", "thanks", "affil", "affiliation", "institute", "address",
            "email", "date", "keywords", "caption", "subcaption", "footnote", "chapter",
            "section", "subsection", "subsubsection", "paragraph", "subparagraph",
            "IEEEauthorblockN", "IEEEauthorblockA", "bibitem", "maketitle")
DROP_ARG = ("label", "includegraphics", "usepackage", "documentclass", "bibliography",
            "bibliographystyle", "input", "include", "vspace", "hspace", "setlength",
            "begin", "end", "newcommand", "renewcommand", "def", "url")
REF_ARG = ("cite", "citep", "citet", "ref", "eqref", "autoref", "cref", "Cref")

_CJK = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]")


def _words(s):
    cjk = len(_CJK.findall(s))
    return len(_CJK.sub(" ", s).split()) + cjk / 2


def clean_line(line):
    line = re.sub(r"(?<!\\)%.*", "", line)                       # comments
    line = re.sub(r"\$\$.*?\$\$|\\\[.*?\\\]|\\\(.*?\\\)|\$[^$]*\$", " M ", line)
    line = re.sub(r"\\(?:%s)\*?(?:\[[^\]]*\])?\{[^}]*\}" % "|".join(REF_ARG), "X", line)
    line = re.sub(r"\\(?:%s)\*?(?:\[[^\]]*\]|\{[^}]*\})*" % "|".join(DROP_ARG), " ", line)
    line = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", " ", line)   # other commands
    line = line.replace("~", " ").replace("{", "").replace("}", "")
    return re.sub(r"\\.", " ", line)


def drop_not_body(text):
    """Blank out the title, authors, headings, captions and so on (balanced
    braces, possibly over several lines). Newlines are kept, so line numbers
    stay right."""
    pat = re.compile(r"\\(?:%s)(?![a-zA-Z])\*?(?:\[[^\]]*\])?" % "|".join(NOT_BODY))
    out, i = [], 0
    for m in pat.finditer(text):
        if m.start() < i:
            continue
        j = m.end()
        while j < len(text) and text[j] in " \t":
            j += 1
        if j < len(text) and text[j] == "{":
            depth = 0
            for k in range(j, len(text)):
                depth += {"{": 1, "}": -1}.get(text[k], 0)
                if depth == 0:
                    break
            j = k + 1
        out.append(text[i:m.start()])
        out.append(re.sub(r"[^\n]", " ", text[m.start():j]))
        i = j
    out.append(text[i:])
    return "".join(out)


def body_lines(text):
    """(line number, cleaned text) for the abstract and the body paragraphs."""
    lines = drop_not_body(text).splitlines()
    start = next((i + 1 for i, l in enumerate(lines) if r"\begin{document}" in l), 0)
    out, skip, in_display = [], None, False
    for no, raw in enumerate(lines[start:], start + 1):
        if r"\end{document}" in raw:
            break
        if skip:
            if re.search(r"\\end\{%s\*?\}" % skip, raw):
                skip = None
            continue
        m = re.search(r"\\begin\{(%s)\*?\}" % "|".join(SKIP_ENVS), raw)
        if m:
            if not re.search(r"\\end\{%s\*?\}" % m.group(1), raw):
                skip = m.group(1)
            continue
        if in_display or raw.strip().startswith(r"\["):
            in_display = r"\]" not in raw
            continue
        out.append((no, clean_line(raw)))
    return out


def sentences(text):
    lines = body_lines(text)
    joined, starts, pos = "", [], 0
    for no, s in lines:
        starts.append((pos, no))
        joined += s + " "
        pos = len(joined)
    offs = [p for p, _ in starts]
    blank = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"(぀-鿿])|(?<=[。！？])")
    i = 0
    for m in list(blank.finditer(joined)) + [None]:
        j = m.start() if m else len(joined)
        sent = " ".join(joined[i:j].split())
        if sent:
            k = bisect.bisect_right(offs, i + len(joined[i:j]) - len(joined[i:j].lstrip())) - 1
            yield starts[max(k, 0)][1], sent
        i = m.end() if m else j


def problems(sent, max_commas=3, max_words=30):
    found = []
    n_commas = sent.count(",") + sent.count("，")
    if n_commas >= max_commas:
        found.append(f"{n_commas} commas")
    w = _words(sent)
    if w > max_words:
        found.append(f"{w:.0f} words")
    if re.search(r"\S\s*[;；]\s*\S", sent):
        found.append("semicolon")
    if re.search(r"[A-Za-z\u3040-\u9fff][:：]\s*\S", sent):
        found.append("'Label: explanation' colon")
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file")
    ap.add_argument("--commas", type=int, default=3)
    ap.add_argument("--words", type=int, default=30)
    a = ap.parse_args()
    with open(a.file, encoding="utf-8") as f:
        text = f.read()
    if not a.file.endswith(".tex"):
        text = "\\begin{document}\n" + text
    n = 0
    for no, sent in sentences(text):
        p = problems(sent, a.commas, a.words)
        if p:
            n += 1
            short = sent if len(sent) <= 110 else sent[:107] + "..."
            print(f"line {no}: [{', '.join(p)}] {short}")
    print(f"{n} sentence(s) to simplify" if n else "No hard-to-read sentences found.")
    sys.exit(1 if n else 0)


if __name__ == "__main__":
    main()
