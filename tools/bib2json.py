#!/usr/bin/env python3
"""Convert publications.bib into data/publications.json for the Hugo site.

No external dependencies. Usage:
    python tools/bib2json.py publications.bib data/publications.json

Optional per-entry fields you can add in the .bib file:
    featured = {true}     -> shown on the home page
    code     = {https://github.com/...}
    slides   = {https://...}
"""
import json
import re
import sys

ACCENTS = {
    "'": {"a": "á", "e": "é", "i": "í", "o": "ó", "u": "ú", "c": "ć", "n": "ń", "s": "ś", "z": "ź",
          "A": "Á", "E": "É", "I": "Í", "O": "Ó", "U": "Ú", "C": "Ć", "N": "Ń", "S": "Ś", "Z": "Ź"},
    "`": {"a": "à", "e": "è", "i": "ì", "o": "ò", "u": "ù"},
    '"': {"a": "ä", "o": "ö", "u": "ü", "A": "Ä", "O": "Ö", "U": "Ü"},
    "~": {"n": "ñ", "N": "Ñ"},
    "^": {"a": "â", "e": "ê", "i": "î", "o": "ô", "u": "û"},
    ".": {"z": "ż", "Z": "Ż"},
    "k": {"a": "ą", "e": "ę", "A": "Ą", "E": "Ę"},
    "c": {"c": "ç", "C": "Ç"},
}
SYMBOLS = {r"\l": "ł", r"\L": "Ł", r"\o": "ø", r"\O": "Ø", r"\ss": "ß", r"\aa": "å", r"\AA": "Å"}
MATH = {r"\nu": "ν", r"\Delta": "Δ", r"\mu": "μ", r"\pi": "π", r"\tau": "τ", r"\gamma": "γ",
        r"\bar": "", r"\to": "→", r"\rightarrow": "→"}


def latex_to_text(s: str) -> str:
    if not s:
        return s
    # accents like {\'e}, \'{e}, \'e, {\k e}, \k{e}
    def acc(m):
        cmd, ch = m.group(1), m.group(2)
        return ACCENTS.get(cmd, {}).get(ch, ch)
    s = re.sub(r"\\([\'`\"~^.])\s*\{?([A-Za-z])\}?", acc, s)
    s = re.sub(r"\\([kc])\s*\{?\s*([A-Za-z])\}?", acc, s)
    for k, v in sorted(SYMBOLS.items(), key=lambda kv: -len(kv[0])):
        s = re.sub(re.escape(k) + r"(?![A-Za-z])\s?", v, s)
    # math
    def math(m):
        inner = m.group(1)
        for k, v in MATH.items():
            inner = inner.replace(k, v)
        inner = re.sub(r"\\[A-Za-z]+", "", inner)
        return inner.replace("{", "").replace("}", "").replace(" ", "")
    s = re.sub(r"\$([^$]*)\$", math, s)
    s = s.replace("~", "\u00a0").replace("--", "–")
    s = s.replace("{", "").replace("}", "").replace("\\&", "&").replace("\\", "")
    return re.sub(r"\s+", " ", s).strip()


def parse_bib(text: str):
    entries = []
    i, n = 0, len(text)
    while True:
        at = text.find("@", i)
        if at < 0:
            break
        m = re.match(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text[at:])
        if not m:
            i = at + 1
            continue
        etype, key = m.group(1).lower(), m.group(2)
        j = at + m.end()
        fields = {}
        while j < n:
            while j < n and text[j] in " \t\r\n,":
                j += 1
            if j >= n or text[j] == "}":
                j += 1
                break
            fm = re.match(r"([A-Za-z][\w\-]*)\s*=\s*", text[j:])
            if not fm:
                j += 1
                continue
            name = fm.group(1).lower()
            j += fm.end()
            if text[j] == "{":
                depth, k = 0, j
                while k < n:
                    if text[k] == "{":
                        depth += 1
                    elif text[k] == "}":
                        depth -= 1
                        if depth == 0:
                            break
                    k += 1
                val = text[j + 1:k]
                j = k + 1
            elif text[j] == '"':
                depth, k = 0, j + 1
                while k < n:
                    c = text[k]
                    if c == "{":
                        depth += 1
                    elif c == "}":
                        depth -= 1
                    elif c == '"' and depth == 0:
                        break
                    k += 1
                val = text[j + 1:k]
                j = k + 1
            else:
                vm = re.match(r"[^,}\n]+", text[j:])
                val = vm.group(0).strip() if vm else ""
                j += len(vm.group(0)) if vm else 0
            fields[name] = re.sub(r"\s+", " ", val).strip()
        entries.append((etype, key, fields))
        i = j
    return entries


def fmt_author(a: str) -> str:
    a = latex_to_text(a)
    if "," in a:
        last, first = [p.strip() for p in a.split(",", 1)]
    else:
        parts = a.split()
        last, first = parts[-1], " ".join(parts[:-1])
    initials = " ".join(p[0] + "." for p in re.split(r"[\s.]+", first) if p)
    return f"{initials} {last}".strip()


def venue(f: dict) -> str:
    j = latex_to_text(f.get("journal", ""))
    vol = f.get("volume", "")
    # old INSPIRE style: journal "Phys. Rev." + volume "D97"
    m = re.match(r"([A-Z])(\d+)$", vol)
    if m and j and not j.endswith(m.group(1)):
        j, vol = f"{j} {m.group(1)}", m.group(2)
    j = j.replace("Phys.Rev.", "Phys. Rev.").replace("Phys.Lett.", "Phys. Lett.")
    out = j
    if vol:
        out += f" {vol}"
    if f.get("pages"):
        out += f", {latex_to_text(f['pages'])}"
    if not j:
        bt = latex_to_text(f.get("booktitle", ""))
        if bt:
            out = f"In: {bt}"
            if f.get("publisher"):
                out += f", {latex_to_text(f['publisher'])}"
            if f.get("pages"):
                out += f", pp. {latex_to_text(f['pages'])}"
    return out.strip(" ,")


MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]


def parse_month(m: str) -> int:
    m = m.strip().lower()
    if m.isdigit():
        return int(m)
    return MONTHS.index(m[:3]) + 1 if m[:3] in MONTHS else 0


def main(src, dst):
    with open(src, encoding="utf-8") as fh:
        entries = parse_bib(fh.read())
    pubs = []
    for etype, key, f in entries:
        year = re.sub(r"\D", "", f.get("year", "")) or "0"
        authors = [fmt_author(a) for a in re.split(r"\s+and\s+", f.get("author", "")) if a.strip()]
        doi = f.get("doi", "").split(",")[-1].strip()
        if doi.startswith("10.1103/PhysRevD.79.079903"):
            doi = ""
        eprint = f.get("eprint", "")
        published = bool(f.get("journal") or f.get("booktitle")) and etype not in ("misc",)
        pubs.append({
            "key": key,
            "type": etype,
            "title": latex_to_text(f.get("title", "")),
            "authors": authors,
            "year": int(year),
            "month": parse_month(f.get("month", "")),
            "venue": venue(f) if published else "",
            "preprint": not published,
            "doi": doi,
            "arxiv": eprint,
            "url": f.get("url", ""),
            "code": f.get("code", ""),
            "slides": f.get("slides", ""),
            "featured": f.get("featured", "").lower() == "true",
        })
    pubs.sort(key=lambda p: (p["year"], p["month"]), reverse=True)
    with open(dst, "w", encoding="utf-8") as fh:
        json.dump(pubs, fh, ensure_ascii=False, indent=1)
    print(f"Wrote {len(pubs)} publications to {dst}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "publications.bib",
         sys.argv[2] if len(sys.argv) > 2 else "data/publications.json")
