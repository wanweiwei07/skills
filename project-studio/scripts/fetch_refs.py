"""Download the PDF of every cited paper into <doc>/citations/<key>.pdf.

    python fetch_refs.py <doc>/tex/refs.bib                # all entries
    python fetch_refs.py <doc>/tex/refs.bib --cited <doc>/tex/main.tex
                                                           # only keys \\cite'd there
    python fetch_refs.py <doc>/tex/refs.bib --check        # report only, no download

The PDFs go to the ``citations`` folder next to ``tex`` (made by new_doc.py).
Only legal, open sources are used:
  1. a ``pdf`` field or a ``url`` field that ends in .pdf,
  2. arXiv (``eprint`` / ``arxiv`` field, an arxiv.org url, an arXiv DOI, or an
     exact title match in the arXiv API),
  3. the open-access copy that OpenAlex lists for the DOI or the title
     (publisher open access, PubMed Central, institutional repositories).
Paywalled papers are not downloaded. They are listed with their DOI link, so
the user can download them with their own library access and save them as
citations/<key>.pdf. Every file is checked to really be a PDF.

The script also flags entries it cannot find in arXiv or OpenAlex at all:
check those references by hand (wrong title, or a paper that does not exist).
citations/index.md lists every entry with its status. Exit code 1 when any
PDF is missing.
"""
import argparse
import difflib
import glob
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

UA = "project-studio-fetch-refs/1.0"     # generic client name, no personal data
TIMEOUT = 30


# ----------------------------------------------------------------- bib file
def parse_bib(text):
    """{key: {field: value, "type": entry type}} for a .bib file."""
    entries = {}
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
        typ, key = m.group(1).lower(), m.group(2)
        if typ in ("comment", "string", "preamble"):
            continue
        i, depth, j = m.end(), 1, m.end()
        while j < len(text) and depth:
            depth += {"{": 1, "}": -1}.get(text[j], 0)
            j += 1
        body, fields = text[i:j - 1], {"type": typ}
        for f in re.finditer(r"(\w+)\s*=\s*", body):
            k, p = f.group(1).lower(), f.end()
            if p < len(body) and body[p] == "{":
                d, q = 0, p
                while q < len(body):
                    d += {"{": 1, "}": -1}.get(body[q], 0)
                    q += 1
                    if d == 0:
                        break
                val = body[p + 1:q - 1]
            elif p < len(body) and body[p] == '"':
                q = body.find('"', p + 1)
                val = body[p + 1:q]
            else:
                val = re.match(r"[^,\n]*", body[p:]).group(0)
            fields.setdefault(k, " ".join(val.replace("{", "").replace("}", "").split()))
        entries[key] = fields
    return entries


def cited_keys(tex_files):
    keys = set()
    for path in tex_files:
        with open(path, encoding="utf-8") as f:
            text = re.sub(r"(?<!\\)%.*", "", f.read())
        for m in re.finditer(r"\\(?:no)?cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{([^}]*)\}", text):
            keys.update(k.strip() for k in m.group(1).split(",") if k.strip())
    return keys


# --------------------------------------------------------------- web helpers
def _get(url, accept=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **({"Accept": accept} if accept else {})})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.read()


def _norm(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def _same_title(a, b):
    return difflib.SequenceMatcher(None, _norm(a), _norm(b)).ratio() > 0.92


def arxiv_id(e):
    for k in ("eprint", "arxiv", "arxivid"):
        if e.get(k) and re.match(r"(\d{4}\.\d{4,5}|[a-z\-]+/\d{7})", e[k]):
            return e[k]
    for k in ("url", "doi", "journal", "note"):
        m = re.search(r"(?:arxiv\.org/(?:abs|pdf)/|10\.48550/arxiv\.|arxiv:\s*)"
                      r"(\d{4}\.\d{4,5}|[a-z\-]+/\d{7})", e.get(k, ""), re.I)
        if m:
            return m.group(1)
    return None


def arxiv_by_title(title):
    q = urllib.parse.quote(f'ti:"{_norm(title)}"')
    xml = _get(f"http://export.arxiv.org/api/query?search_query={q}&max_results=5").decode("utf-8", "ignore")
    for entry in re.findall(r"<entry>(.*?)</entry>", xml, re.S):
        t = re.search(r"<title>(.*?)</title>", entry, re.S)
        i = re.search(r"<id>http://arxiv\.org/abs/([^<v]+)", entry)
        if t and i and _same_title(" ".join(t.group(1).split()), title):
            return i.group(1)
    return None


def openalex(e):
    """(found, oa_pdf_url or None, doi or None) from OpenAlex."""
    if e.get("doi"):
        doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", e["doi"])
        url = "https://api.openalex.org/works/doi:" + urllib.parse.quote(doi)
        try:
            works = [json.loads(_get(url))]
        except Exception:
            works = []
    else:
        works = []
    if not works and e.get("title"):
        q = urllib.parse.quote(_norm(e["title"]))
        try:
            res = json.loads(_get(f"https://api.openalex.org/works?search={q}&per-page=5"))
            works = [w for w in res.get("results", []) if _same_title(w.get("title"), e["title"])]
        except Exception:
            works = []
    if not works:
        return False, None, None
    w = works[0]
    doi = (w.get("doi") or "").replace("https://doi.org/", "") or None
    urls = []
    for loc in [w.get("best_oa_location")] + (w.get("locations") or []):
        if loc and loc.get("pdf_url"):
            urls.append(loc["pdf_url"])
    return True, (urls[0] if urls else None), doi


def download_pdf(url, dest):
    data = _get(url, accept="application/pdf")
    if not data.startswith(b"%PDF"):
        raise ValueError("not a PDF (probably a login or landing page)")
    with open(dest, "wb") as f:
        f.write(data)
    return len(data)


def is_pdf(path):
    try:
        with open(path, "rb") as f:
            return f.read(4) == b"%PDF"
    except OSError:
        return False


# ---------------------------------------------------------------------- main
def fetch(entries, out_dir, check_only=False):
    rows = []
    for key, e in entries.items():
        dest = os.path.join(out_dir, key + ".pdf")
        title = e.get("title", "")
        if is_pdf(dest):
            rows.append((key, title, "ok", "already in citations/"))
            continue
        tried, found_anywhere, doi = [], False, e.get("doi")
        urls = []
        if e.get("pdf"):
            urls.append(e["pdf"])
        if e.get("url", "").lower().endswith(".pdf"):
            urls.append(e["url"])
        try:
            aid = arxiv_id(e) or (title and arxiv_by_title(title))
            time.sleep(1)                                  # arXiv API etiquette
        except Exception:
            aid = None
        if aid:
            found_anywhere = True
            urls.append(f"https://arxiv.org/pdf/{aid}")
        try:
            ok, oa, oa_doi = openalex(e)
        except Exception:
            ok, oa, oa_doi = False, None, None
        found_anywhere |= ok
        doi = doi or oa_doi
        if oa:
            urls.append(oa)
        status, note = "missing", ""
        if not check_only:
            for u in dict.fromkeys(urls):
                try:
                    n = download_pdf(u, dest)
                    status, note = "ok", f"downloaded from {u} ({n // 1024} KB)"
                    break
                except Exception as ex:
                    tried.append(f"{u}: {ex}")
        if status != "ok":
            link = f"https://doi.org/{doi}" if doi else "(no DOI)"
            if not found_anywhere:
                status, note = "not found", "not in arXiv or OpenAlex: check this reference"
            else:
                note = (f"no open-access PDF; download it with your library access from {link} "
                        f"and save it as citations/{key}.pdf")
            if check_only and urls:
                status, note = "available", "open-access PDF: " + urls[0]
        rows.append((key, title, status, note))
    return rows


def write_index(rows, out_dir):
    with open(os.path.join(out_dir, "index.md"), "w", encoding="utf-8") as f:
        f.write("# Cited papers\n\n| Key | Title | PDF | Note |\n|---|---|---|---|\n")
        for key, title, status, note in rows:
            pdf = f"[{key}.pdf]({key}.pdf)" if status == "ok" else status
            f.write(f"| {key} | {title} | {pdf} | {note} |\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("bib")
    ap.add_argument("--cited", nargs="*", help="only keys cited in these .tex files "
                    "(no file given: every .tex next to the .bib)")
    ap.add_argument("--out", help="default: <doc>/citations")
    ap.add_argument("--check", action="store_true", help="report only, download nothing")
    a = ap.parse_args()
    with open(a.bib, encoding="utf-8") as f:
        entries = parse_bib(f.read())
    if a.cited is not None:
        tex = a.cited or glob.glob(os.path.join(os.path.dirname(os.path.abspath(a.bib)), "**", "*.tex"),
                                   recursive=True)
        keys = cited_keys(tex)
        for k in sorted(keys - entries.keys()):
            print(f"WARNING: \\cite{{{k}}} has no entry in {os.path.basename(a.bib)}")
        entries = {k: v for k, v in entries.items() if k in keys}
    out = a.out or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(a.bib))), "citations")
    os.makedirs(out, exist_ok=True)
    rows = fetch(entries, out, a.check)
    write_index(rows, out)
    for key, title, status, note in rows:
        print(f"{status:9s} {key}: {note}")
    missing = [r for r in rows if r[2] != "ok"]
    print(f"{len(rows) - len(missing)} of {len(rows)} PDF(s) in {out}; index: citations/index.md")
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
