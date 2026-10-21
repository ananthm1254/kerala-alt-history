"""RBI handbooks (HTML table views) -> tidy CSVs.

    .venv/Scripts/python.exe -I sim/data/build_econ_rbi.py

The RBI's Excel/PDF files (rbidocs.rbi.org.in) sit behind a JavaScript bot challenge and cannot be fetched by script,
so the HTML views of the same tables (https://www.rbi.org.in/Scripts/PublicationsView.aspx?id=<n>) were saved instead
(2026-10-21). Inputs, each with ``_table_index.txt`` (id > title):
  ``raw/econ/rbi_states/T<nnn>_id<id>.html.gz``        Handbook of Statistics on Indian States 2024-25 (Dec 2025), 181 tables
  ``raw/econ/rbi_states_2018ed/T<nnn>_id<id>.html.gz`` same handbook, 2018 edition, tables 12-44 (SDP at factor cost by sector,
                                                      from 1990-91 at 1980-81/1993-94/1999-2000/2004-05/2011-12 bases)
  ``raw/econ/rbi_hbie/T<nnn>_id<id>.html.gz``          Handbook of Statistics on the Indian Economy 2025-26, 247 tables
  ``raw/econ/rbi_hbie_2010ed/T<nnn>_id<id>.html.gz``   same, 2009-10 edition (ids 12692-12880): long national series from
                                                      1950-51 (national accounts, crops, money) and 1970-71 (WPI, CPI, gold)
  ``raw/econ/rbi_hbie_2010ed/other_editions/``         NSDP state-wise from 1980-81 (ids 12696, 13593, 14361) and per capita (11594)
Outputs
  ``processed/econ/rbi_tables_index.csv``: handbook, series, page id, title, statewise (one row per table)
  ``processed/econ/rbi_<handbook>.csv``: series, region, year_label, year, value, unit, base, item, source
     ``series`` = "<handbook code>:T<nnn>" (look the title up in the index), ``item`` = the non-year row/column label
     (e.g. a sub-column such as Rural/Urban, or the line item in national tables), ``region`` = the state for state-wise
     tables (blank for national tables), ``year`` = first calendar year of ``year_label``, ``base`` = base year of
     the constant-price block when the table gives one.
State-wise tables are cut to Kerala, All India and comparator states to keep the files small (the raw HTML has all).
This is a generic parser: multi-level column headers are flattened; check the title before use. "-", "NA" dropped.
Known limit: tables whose header has sub-columns (e.g. Rural/Urban x Male/Female) keep only the innermost label.
"""
from __future__ import annotations

import gzip
import re
from html.parser import HTMLParser
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAWE = HERE / "raw" / "econ"
OUTDIR = HERE / "processed" / "econ"
YEAR = re.compile(r"^((19|20)\d\d)(\s*-\s*(\d\d|\d\d\d\d))?(\s*\(.*\))?\s*[*#@^$]*$")
HANDBOOKS = {
    "rbi_states": ("HBIS2025", "Handbook of Statistics on Indian States 2024-25", RAWE / "rbi_states", "*.html.gz"),
    "rbi_states_2018ed": ("HBIS2018", "Handbook of Statistics on Indian States 2018", RAWE / "rbi_states_2018ed",
                          "*.html.gz"),
    "rbi_hbie": ("HBIE2026", "Handbook of Statistics on the Indian Economy 2025-26", RAWE / "rbi_hbie", "*.html.gz"),
    "rbi_hbie_2010ed": ("HBIE2010", "Handbook of Statistics on the Indian Economy 2009-10 (+ 4 tables of other editions)",
                        RAWE / "rbi_hbie_2010ed", "**/*.html.gz"),
}
KEEP_STATES = {"kerala", "all india", "all-india", "india", "tamil nadu", "karnataka", "andhra pradesh", "telangana",
               "goa", "maharashtra", "punjab", "west bengal", "gujarat", "odisha", "orissa", "bihar", "uttar pradesh",
               "assam"}


# Indian Economy handbook tables left out of the processed files (financial-market and banking detail, quarterly/
# weekly duplicates, and the rupee twins of US-dollar tables). They stay in raw/ and are listed in the index (kept=False).
DROP = re.compile(r"Securities|Yield of|Redemption Yield|Borrowing|Bank|IFCI|IDBI|SIDBI|EXIM|NABARD|Financial Assistance|Financial Institutions|"
                  r"Monetary|Money|Reserve Bank|Quarterly|Weekly|Daily|Projects|Cost Overrun|Investment Position|Mutual|"
                  r"Insurance|Share Price|SENSEX|Treasury|Call|Commercial Paper|Certificates of Deposit|Liabilities and Assets|"
                  r"Turnover|Capital Market|Primary Market|Debentures|NPA|CRAR|Refinance|Credit|(?<!Non-Resident )Deposit|eRupee|"
                  r"Payment System|Digital|Equity|Stock Exchange|Price/Earning|Price/Book|Telegraphic|"
                  r"- Rupees|– Rupees|Rupees \(|Rupees$", re.I)


class _Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables, self.row, self.cell, self.span = [], None, None, 1

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.tables.append([])
        elif tag == "tr" and self.tables:
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = ""
            cs = str(dict(attrs).get("colspan", "1") or "1")
            self.span = int(cs) if cs.isdigit() else 1

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            self.row.extend([" ".join(self.cell.split())] * self.span)
            self.cell = None
        elif tag == "tr" and self.row is not None:
            if any(c for c in self.row):
                self.tables[-1].append(self.row)
            self.row = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell += data


def _num(s: str):
    s = re.sub(r"[*#@^$]+$", "", s.replace(",", "").replace("−", "-").strip()).strip()
    try:
        return float(s)
    except ValueError:
        return None


def _isyear(s: str) -> bool:
    return bool(YEAR.match(s.strip()))


def _align(lab, n):
    """Last n-1 cells of a label row, lined up with the data cells of a row of length n."""
    if lab is None:
        return None
    if len(lab) == n:
        return lab[1:]
    if len(lab) >= n - 1:
        return lab[-(n - 1):]
    return None


def parse_file(path: Path, code: str):
    html = gzip.open(path, "rt", encoding="utf-8", errors="ignore").read()
    p = _Tables()
    p.feed(html)
    m = re.search(r"T(\d{3})_id(\d+)", path.name)
    if m:
        tno, tid = int(m.group(1)), m.group(2)
    else:
        m = re.search(r"id(\d+)", path.name)
        tid = m.group(1) if m else path.name
        tm = re.search(r"TABLE\s*(\d+)\s*:", html, re.I)
        tno = int(tm.group(1)) if tm else 0
    out, title, labels = [], "", []
    for t in p.tables:
        if len(t) < 4:
            continue
        unit, base_full, numrow = "", "", None
        hdrs, active, after_data = [], [], False  # label rows above the current block of data rows
        for r in t:
            first = r[0].strip()
            if len(set(r)) == 1:  # full-width rows: unit, base, title, notes
                if first.upper().startswith("TABLE") and not title:
                    title = re.sub(r"\s*\((Contd|Concld|Continued)\.?\)", "", first, flags=re.I).strip()
                if first.startswith("(") and "base" in first.lower():
                    base_full = first.strip("()")
                elif first.startswith("(") and len(first) < 60:
                    unit = first.strip("()")
                continue
            cells = [c.strip() for c in r if c.strip()]
            data = [_num(c) for c in r[1:]]
            if all(c.isdigit() and len(c) <= 3 for c in cells):
                numrow = ["col" + c for c in r]  # column-number row "1 2 3 ...": fallback column labels
                continue
            if sum(v is not None for v in data) == 0 or (not active and not hdrs and not _isyear(first)
                                                          and all(_isyear(c) for c in cells[1:])):
                if after_data:
                    hdrs, after_data = [], False
                hdrs.append(r)
                if len(labels) < 6:
                    labels.append(" | ".join(r))
                continue
            if hdrs:
                active, hdrs = hdrs, []
            after_data = True
            aligned = [a for a in (_align(h, len(r)) for h in active) if a is not None]
            if not aligned:
                nr = _align(numrow, len(r))
                aligned = [nr] if nr else []
            if not aligned:
                continue
            for k, v in enumerate(data):
                if v is None:
                    continue
                labs = [a[k].strip() for a in aligned if k < len(a) and a[k].strip()]
                base = next((x for x in labs if "base" in x.lower()), base_full)
                labs = [x for x in labs if "base" not in x.lower()]
                ycol = next((x for x in labs if _isyear(x)), "")
                rest = " / ".join(dict.fromkeys(x for x in labs if not _isyear(x)))
                if _isyear(first):
                    region, ylab, item = rest, first, ""
                else:
                    region, ylab, item = first, ycol, rest
                ym = re.match(r"(19|20)\d\d", ylab)
                out.append([f"{code}:T{tno:03d}", region, ylab, int(ym.group(0)) if ym else None, v, unit, base,
                            item, f"RBI {code} T{tno} id{tid}"])
    return tno, tid, out, title, " || ".join(labels)


def _index_titles(folder: Path) -> dict:
    titles = {}
    for f in folder.glob("**/_table_index.txt"):
        for line in f.read_text(encoding="utf-8", errors="ignore").splitlines():
            if ">" in line:
                i, t = line.split(">", 1)
                titles[i.strip()] = t.split("' style")[0].strip()
    return titles


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    idx_rows = []
    for name, (code, label, folder, pattern) in HANDBOOKS.items():
        titles = _index_titles(folder)
        rows = []
        for f in sorted(folder.glob(pattern)):
            fcode = f"HBIE-id{re.search(r'id(\d+)', f.name).group(1)}" if "other_editions" in f.parts else code
            tno, tid, out, title, labels = parse_file(f, fcode)
            if not out:
                continue
            ttl = titles.get(str(tid)) or title
            skip = code.startswith("HBIE") and (DROP.search(ttl or "") is not None)
            idx_rows.append({"handbook": label, "series": f"{fcode}:T{tno:03d}", "page_id": tid, "title": ttl,
                             "statewise": None, "kept": not skip, "header_rows": labels[:400]})
            if skip:
                continue
            d = pd.DataFrame(out, columns=["series", "region", "year_label", "year", "value", "unit", "base",
                                           "item", "source"])
            statewise = bool(d.region.str.lower().str.startswith("kerala").any())
            if statewise:
                d = d[d.region.str.lower().str.strip().isin(KEEP_STATES)].copy()
            else:  # national table: the row label is a line item, not a region
                d["item"] = (d["region"] + " / " + d["item"]).str.strip(" /")
                d["region"] = ""
            rows.append(d)
            idx_rows[-1]["statewise"] = statewise
        df = pd.concat(rows, ignore_index=True)
        df["year"] = df["year"].astype("Int64")
        df = df[["series", "region", "year_label", "year", "value", "unit", "base", "item", "source"]]
        df.to_csv(OUTDIR / f"{name}.csv", index=False)
        print(f"{name}.csv: {len(df)} rows from {df.series.nunique()} tables; Kerala rows "
              f"{(df.region.str.lower() == 'kerala').sum()}, years {df.year.min()}-{df.year.max()}")
    pd.DataFrame(idx_rows).to_csv(OUTDIR / "rbi_tables_index.csv", index=False)


if __name__ == "__main__":
    main()
