"""Parse real Kerala Legislative Assembly results (1957-2021) from Wikipedia wikitext into one table.

Input : ``raw/wikipedia_kerala_elections/ae_<year>.wiki`` (raw wikitext saved 2026-10-19 via ``action=raw``).
Output: ``manual/kerala_elections/ac_results.csv`` with one row per constituency and year: number, name, category,
winner, winner party, winner votes, runner-up, runner-up party, runner-up votes (and alliances where the page gives
them, 2011-2021). Wikipedia's tables cite the ECI statistical reports. Top-two only: the pages do not list every
candidate. Rows that cannot be parsed are reported, never guessed.

Run from ``sim/``: ``../.venv/Scripts/python data/build_kerala_elections.py``
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw" / "wikipedia_kerala_elections"
OUT = HERE / "manual" / "kerala_elections"
YEARS = [1957, 1960, 1965, 1967, 1970, 1977, 1980, 1982, 1987, 1991, 1996, 2001, 2006, 2011, 2016, 2021]
EXPECTED = {1957: 126, 1960: 126, 1965: 133, 1967: 133, 1970: 133, 1977: 140}   # seats (1957/60: 114 constituencies)

ABBR = re.compile(r"^(?:[A-Z][A-Za-z]{0,3}[A-Z]|[A-Z]{2,})(?:\s?\([A-Za-z.\s]+\))?(?:\s?\(?[A-Z]\)?)?$")
NOT_PARTY = {"GEN", "SC", "ST", "M", "F", "LDF", "UDF", "NDA", "TOTAL", "NOTA"}
PARTY_WORDS = re.compile(r"Party|Congress|League|Independent|Front|Sabha|Samithi|Samiti|Socialist|Janata|Communist|"
                         r"Sangh|Dal|Revolutionary|Swatantra|Morcha|Forum|Federation|Kazhagam|Union|Paksha", re.I)


def strip_markup(s: str) -> tuple[str, bool]:
    """Return (clean text, came_from_party_markup)."""
    party = False
    s = re.sub(r"<ref[^>]*/>", "", s)
    s = re.sub(r"<ref[^>]*>.*?</ref>", "", s, flags=re.S)
    m = re.search(r"\{\{\s*party name with colou?r\s*\|([^|}]+)(?:\|[^}]*)?\}\}", s, re.I)
    if m:
        party = True
        sn = re.search(r"shortname\s*=\s*([^|}]+)", s)
        return m.group(1).strip(), party
    s = re.sub(r"\{\{\s*party colou?r\s*\|[^}]*\}\}", "", s, flags=re.I)
    s = re.sub(r"\{\{[^{}]*\}\}", "", s)
    def link(mm):
        nonlocal party
        tgt, _, lab = mm.group(1).partition("|")
        if PARTY_WORDS.search(tgt) and "constituency" not in tgt.lower():
            party = True
        return lab or tgt
    s = re.sub(r"\[\[([^\]]+)\]\]", link, s)
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("'''", "").replace("''", "").replace("&nbsp;", " ")
    return re.sub(r"\s+", " ", s).strip(), party


def split_attr(cell: str) -> str:
    """Drop a leading 'attr=...|' part (a top-level single pipe outside links and templates)."""
    depth_l = depth_t = 0
    i = 0
    cut = None
    while i < len(cell):
        two = cell[i:i + 2]
        if two == "[[":
            depth_l += 1; i += 2; continue
        if two == "]]":
            depth_l -= 1; i += 2; continue
        if two == "{{":
            depth_t += 1; i += 2; continue
        if two == "}}":
            depth_t -= 1; i += 2; continue
        if cell[i] == "|" and depth_l == 0 and depth_t == 0:
            cut = i
            break
        i += 1
    if cut is not None and re.search(r"(style|bgcolor|align|colspan|rowspan|class|data-sort)", cell[:cut], re.I):
        return cell[cut + 1:]
    return cell


def rows_of(table: str):
    for chunk in re.split(r"\n\|-[^\n]*", table):
        cells = []
        for line in chunk.split("\n"):
            line = line.strip()
            if not line or line[0] not in "|!" or line.startswith(("|}", "{|", "|+")):
                continue
            for c in re.split(r"\|\||!!", line[1:]):
                cells.append(split_attr(c.strip()))
        if cells:
            yield cells


def tables_after(text: str, start: int):
    i = text.find("{|", start)
    while i != -1:
        depth, j = 0, i
        while j < len(text):
            if text.startswith("{|", j):
                depth += 1; j += 2; continue
            if text.startswith("|}", j):
                depth -= 1; j += 2
                if depth == 0:
                    break
                continue
            j += 1
        yield text[i:j]
        i = text.find("{|", j)


def num(s):
    t = s.replace(",", "").replace("%", "").strip()
    if re.fullmatch(r"\d+", t):
        return int(t)
    return None


def is_party(tok, flag):
    if flag:
        return True
    if tok in NOT_PARTY:
        return False
    return bool(ABBR.match(tok)) or bool(PARTY_WORDS.search(tok) and len(tok.split()) <= 7 and not re.search(r"\d", tok))


def parse_row(cells):
    toks = [strip_markup(c) for c in cells]
    toks = [(t, f) for t, f in toks if t != ""]
    if len(toks) < 6 or num(toks[0][0]) is None:
        return None
    no = num(toks[0][0])
    name = toks[1][0]
    rest = toks[2:]
    cat = None
    pidx = [i for i, (t, f) in enumerate(rest) if is_party(t, f)]
    if len(pidx) < 2:
        return None
    alli = [t for t, _ in rest if t in ("LDF", "UDF", "NDA")]
    for t, _ in rest[:pidx[0]]:
        if t in ("GEN", "SC", "ST"):
            cat = t
    p1 = pidx[0]
    # winner name: last non-number, non-gender token before p1
    wname = next((t for t, _ in reversed(rest[:p1]) if num(t) is None and t not in ("M", "F", "GEN", "SC", "ST")
                  and not re.fullmatch(r"[\d.]+%?", t)), None)
    v1i = next((i for i in range(p1 + 1, len(rest)) if num(rest[i][0]) is not None and num(rest[i][0]) >= 50), None)
    if v1i is None:
        return None
    p2 = next((i for i in pidx if i > v1i), None)
    if p2 is None:
        return None
    rname = next((t for t, _ in reversed(rest[v1i + 1:p2]) if num(t) is None and t not in ("M", "F", "LDF", "UDF", "NDA")
                  and not re.fullmatch(r"[\d.]+%?", t)), None)
    v2i = next((i for i in range(p2 + 1, len(rest)) if num(rest[i][0]) is not None and num(rest[i][0]) >= 1), None)
    if v2i is None:
        return None
    return {"ac_no": no, "constituency": name, "category": cat or "", "winner": wname or "", "w_party": rest[p1][0],
            "w_votes": num(rest[v1i][0]), "runner": rname or "", "r_party": rest[p2][0], "r_votes": num(rest[v2i][0]),
            "w_alliance": alli[0] if len(alli) >= 2 else "", "r_alliance": alli[1] if len(alli) >= 2 else ""}


def parse_year(y):
    text = (RAW / f"ae_{y}.wiki").read_text(encoding="utf-8")
    heads = [m.start() for m in re.finditer(r"\n=+\s*[^=\n]*(?:onstituen|By constituency|By-constituency)[^=\n]*=+", text)]
    best = []
    for h in heads or [0]:
        for tab in tables_after(text, h):
            rows = [r for r in (parse_row(c) for c in rows_of(tab)) if r]
            if len(rows) > len(best):
                best = rows
            break
    if len(best) < 100:          # fall back: scan every table
        for tab in tables_after(text, 0):
            rows = [r for r in (parse_row(c) for c in rows_of(tab)) if r]
            if len(rows) > len(best):
                best = rows
    for r in best:
        r["year"] = y
    return best


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    allrows = []
    for y in YEARS:
        rows = parse_year(y)
        nos = sorted({r["ac_no"] for r in rows})
        print(y, len(rows), "rows; numbers", nos[:1], "..", nos[-1:], "missing", sorted(set(range(1, max(nos) + 1)) - set(nos))[:12])
        allrows += rows
    cols = ["year", "ac_no", "constituency", "category", "winner", "w_party", "w_alliance", "w_votes", "runner", "r_party",
            "r_alliance", "r_votes"]
    with open(OUT / "ac_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in allrows:
            w.writerow({c: r.get(c, "") for c in cols})
    print("wrote", len(allrows), "rows")


if __name__ == "__main__":
    main()
