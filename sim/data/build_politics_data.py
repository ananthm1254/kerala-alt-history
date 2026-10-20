"""Build the politics engine's data tables from raw downloads (run from ``sim/``).

    ../.venv/Scripts/python data/build_politics_data.py

Outputs
-------
``data/politics/geography/taluks_base.csv``
    The 76 real taluks (Census 2011 sub-districts) covering the kingdom's four divisions: Kerala's 63, Udupi's 3,
    Dakshina Kannada's 5, Kanniyakumari's 4 and Shenkottai. Population, urban share, religion, SC and ST shares,
    literacy and the worker mix (cultivators, agricultural labourers, household industry, other) by religion.
    Sources: Census 2011 C-01 (religion), PCA by religion, PCA (SC) by district (``raw/census2011``).
    The division of each taluk follows the 1947 boundaries (Travancore, Cochin, Malabar, South Canara), a
    judgement at 2011-taluk resolution (A-PO-G2, see ``DIVISION`` below).
``data/politics/geography/constituency_names.csv``
    Real constituency names (Kerala 2008 delimitation, Karnataka and Tamil Nadu 2008 seats in the kingdom's
    territory, and Shencottah) mapped to a taluk. Used only as labels for simulated seats.
``data/manual/kerala_elections/candidates.csv``
    Every candidate in every real Kerala assembly election 1957-2026 (``raw/data_analytics_kerala``, compiled from
    ECI statistical reports by data-analytics.github.io; spot-checked against Wikipedia's tables).
``data/manual/bundestag/<year>_wk.csv``, ``<year>_land.csv``, ``land_population.csv``
    Official Bundestag results 2013, 2017, 2021 (ZeitOnline mirror of the Bundeswahlleiter kerg files) and 2025
    (Bundeswahlleiterin open data): first and second votes by constituency and Land; German population by Land
    used for the seat quotas (Bundeswahlleiter Sitzberechnung documents). For the exact-allocation test (B6).
"""
from __future__ import annotations

import csv
import re
import shutil
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"
GEO = HERE / "politics" / "geography"
MAN = HERE / "manual"

# A-PO-G2: 1947 division of each 2011 taluk (sub-district code -> division). Mixed taluks go to their majority:
# Kochi (Fort Kochi was Malabar, Mattancherry Cochin) -> Cochin; Aluva and Paravur -> Travancore (Alwaye, Parur);
# Chavakkad (Ponnani taluk) -> Malabar; Chittur -> Cochin; Hosdurg (Chirakkal) -> Malabar; Kasaragod -> Canara.
DIVISION = {
    **{c: "canara" for c in (5630, 5522, 5523, 5524, 5561, 5562, 5563, 5564, 5565)},
    **{c: "malabar" for c in (5631, 5632, 5633, 5634, 5635, 5636, 5637, 5638, 5639, 5640, 5641, 5642, 5643, 5644,
                              5645, 5646, 5647, 5648, 5649, 5651, 5653)},
    **{c: "cochin" for c in (5650, 5652, 5654, 5655, 5656, 5660, 5661)},
    **{c: "travancore" for c in (5657, 5658, 5659, 5662, 5663, 5664, 5665, 5666, 5667, 5668, 5669, 5670, 5671, 5672,
                                 5673, 5674, 5675, 5676, 5677, 5678, 5679, 5680, 5681, 5682, 5683, 5684, 5685, 5686,
                                 5687, 5688, 5689, 5690, 5691, 5692, 5881, 5882, 5883, 5884, 5874)},
}
# A-PO-G3: language of the majority outside Malayalam (assumption, weak): share speaking Malayalam as first language
MALAYALAM = {5630: 0.55, 5522: 0.02, 5523: 0.02, 5524: 0.01, 5561: 0.06, 5562: 0.08, 5563: 0.03, 5564: 0.05, 5565: 0.05,
             5881: 0.15, 5882: 0.10, 5883: 0.03, 5884: 0.03, 5874: 0.05}
OTHER_LANG = {**{c: "kannada_tulu" for c in (5630, 5522, 5523, 5524, 5561, 5562, 5563, 5564, 5565)},
              **{c: "tamil" for c in (5881, 5882, 5883, 5884, 5874)}}

# Constituency names whose taluk is not found by town matching (real geography; Claude's judgement where noted)
MANUAL_TALUK = {
    "Nemom": 5691, "Kollam": 5688, "Chavara": 5684, "Kottarakkara": 5687, "Thrissur": 5654, "Kozhikode North": 5640,
    "Kozhikode South": 5640, "Mangalore City North": 5561, "Mangalore City South": 5561, "Mangalore": 5561,
    "Moodabidri": 5561, "Bantval": 5562, "Belthangady": 5563, "Puttur": 5564, "Sullia": 5565, "Udupi": 5523,
    "Kaup": 5523, "Kundapura": 5522, "Byndoor": 5522, "Karkal": 5524, "Kanniyakumari": 5884, "Nagercoil": 5884,
    "Colachel": 5882, "Padmanabhapuram": 5882, "Vilavancode": 5881, "Killiyoor": 5881, "Shencottah": 5874,
    "Peravoor": 5634, "Ottapalam": 5647, "Mannarkkad": 5648, "Tarur": 5651, "Idukki": 5666, "Konni": 5682,
    "Vamanapuram": 5690, "Aruvikkara": 5690, "Wandoor": 5642, "Kovalam": 5692, "Pala": 5668, "Vypin": 5660, "Chathannoor": 5688,
}


def census_tables():
    rows = []
    for f, keep in (("kerala_pcarel.xls", None), ("karnataka_pcarel.xls", {569, 575}), ("tamilnadu_pcarel.xls", {629, 628})):
        x = pd.read_excel(RAW / "census2011" / f)
        x = x[(x["Town/Village"] == 0) & (x.Subdistt != 0)]
        if keep:
            x = x[x.District.isin(keep)]
        x = x[x.Subdistt.isin(DIVISION)]
        for code, g in x.groupby("Subdistt"):
            t = g[g.TRU == "Total"].set_index("Religion")
            u = g[g.TRU == "Urban"].set_index("Religion")
            tot = t.loc["Total"]
            r = {"taluk_id": int(code), "taluk": re.sub(r"^Sub-District - ", "", str(tot.Name)).strip(),
                 "district_2011": int(tot.District), "division": DIVISION[int(code)], "pop2011": int(tot.TOT_P),
                 "urban": float(u.loc["Total"].TOT_P / tot.TOT_P) if "Total" in u.index else 0.0,
                 "literacy": float(tot.P_LIT / (tot.TOT_P - tot.P_06))}
            for rel, key in (("Hindu", "hindu"), ("Muslim", "muslim"), ("Christian", "christian")):
                n = t.loc[rel].TOT_P if rel in t.index else 0
                r[key] = float(n / tot.TOT_P)
                for w in ("CL", "AL", "HH", "OT"):
                    main = t.loc[rel][f"MAIN_{w}_P"] if rel in t.index else 0
                    marg = t.loc[rel][f"MARG_{w}_P"] if rel in t.index else 0
                    r[f"{key}_{w.lower()}"] = float((main + 0.5 * marg) / max(n, 1))
            r["other_rel"] = max(0.0, 1 - r["hindu"] - r["muslim"] - r["christian"])
            r["malayalam"] = MALAYALAM.get(int(code), 0.98)
            r["other_language"] = OTHER_LANG.get(int(code), "")
            rows.append(r)
    df = pd.DataFrame(rows)
    # SC / ST shares from the PCA (SC) and PCA (ST is not downloaded: ST shares come from C-01's PCA REL? no) files
    sc = {}
    for f in sorted((RAW / "census2011" / "pca_sc").glob("sc_*.xls")):
        x = pd.read_excel(f)
        x = x[(x.Level == "SUB-DISTRICT") & (x.TRU == "Total")]
        for _, rr in x.iterrows():
            sc[int(rr.Subdistt)] = int(rr.TOT_P)
    df["sc"] = [sc.get(c, float("nan")) / p for c, p in zip(df.taluk_id, df.pop2011)]
    # Shenkottai (Tirunelveli district file not downloaded): the Kanniyakumari-Thiruvananthapuram mean (A-PO-G4)
    df["sc"] = df.sc.fillna(df[df.district_2011.isin([629, 601])].sc.mean())
    return df


def town_index():
    idx = {}
    for f in ("kerala_pcarel.xls", "karnataka_pcarel.xls", "tamilnadu_pcarel.xls"):
        x = pd.read_excel(RAW / "census2011" / f)
        x = x[(x["Town/Village"] != 0) & (x.Religion == "Total") & (x.TRU != "Rural")]
        for _, r in x.iterrows():
            nm = re.sub(r"\s*\((M|CT|M Corp\.|OG|CB|TP|TMC|CMC|M\.Corp\.|OG\)|[^)]*)\)\s*", " ", str(r.Name)).strip().lower()
            if int(r.Subdistt) in DIVISION:
                idx.setdefault(nm, int(r.Subdistt))
    return idx


def norm(s):
    return re.sub(r"[^a-z]", "", s.lower())


def constituency_names(taluks):
    src = (RAW / "wikipedia_kerala_elections" / "List_of_constituencies_of_the_Kerala_Legislative_Assembly.wiki").read_text(encoding="utf-8")
    rows = re.findall(r"\|\s*(\d+)\s*\n!\s*scope=row\s*\|\s*\[\[([^\]|]+)\|?([^\]]*)\]\](?:\s*\((SC|ST)\))?", src)
    res = {}
    for m in re.finditer(r"\n\|\s*(\d+)\s*\n!\s*scope=row\s*\|\s*\[\[([^\]|]+?)(?:\|([^\]]+))?\]\]([^\n]*)", src):
        no, art, lab, tail = m.groups()
        name = (lab or art.replace(" Assembly constituency", "")).strip()
        resv = "SC" if "(SC)" in tail else "ST" if "(ST)" in tail else ""
        res[int(no)] = (name, art, resv)
    # reservation column: a rowspan column ('None' / 'SC' / 'ST') after the name line
    lines = src.split("\n")
    cur, span, val = None, 0, ""
    for ln in lines:
        m = re.match(r"\|\s*(\d+)\s*$", ln)
        if m:
            cur = int(m.group(1))
            if span > 0:
                span -= 1
                if cur in res:
                    res[cur] = (res[cur][0], res[cur][1], val)
            continue
        if cur and cur in res and span == 0:
            mm = re.match(r"\|\s*(?:rowspan=(\d+)\s*\|)?\s*(?:style=[^|]*\|)?\s*(None|SC|ST)\s*$", ln)
            if mm:
                val = "" if mm.group(2) == "None" else mm.group(2)
                span = int(mm.group(1) or 1) - 1
                res[cur] = (res[cur][0], res[cur][1], val)
    towns = town_index()
    known = {norm(t): c for t, c in zip(taluks.taluk, taluks.taluk_id)}
    out = []
    wc = RAW / "wikipedia_constituencies"
    extra = [(None, n, n + " Assembly constituency", "") for n in
             ("Mangalore City North", "Mangalore City South", "Mangalore", "Moodabidri", "Bantval", "Belthangady",
              "Puttur", "Sullia", "Udupi", "Kaup", "Kundapura", "Byndoor", "Karkal", "Kanniyakumari", "Nagercoil",
              "Colachel", "Padmanabhapuram", "Vilavancode", "Killiyoor", "Shencottah")]
    items = [(no, *v) for no, v in sorted(res.items())] + extra
    for no, name, art, resv in items:
        tid, how = None, ""
        base = name.split(" (")[0]
        if base in MANUAL_TALUK:
            tid, how = MANUAL_TALUK[base], "manual"
        elif norm(base) in known:
            tid, how = known[norm(base)], "taluk name"
        elif base.lower() in towns:
            tid, how = towns[base.lower()], "census town"
        else:
            f = wc / (re.sub(r"[^\w]+", "_", art) + ".wiki")
            if f.exists():
                t = f.read_text(encoding="utf-8")
                hits = re.findall(r"\[\[([^\]|]+?) [Tt]aluk", t)
                hits += [h for h in re.findall(r"in ([A-Z][a-z]+) [Tt]aluk", t)]
                cand = [known.get(norm(h)) for h in hits if known.get(norm(h))]
                if cand:
                    tid, how = max(set(cand), key=cand.count), "article taluk"
                else:
                    for w in re.findall(r"\[\[([^\]|]+)", t):
                        w0 = w.split(",")[0].strip().lower()
                        if w0 in towns:
                            tid, how = towns[w0], "article town"
                            break
        out.append({"name": base, "reserved_2008": resv, "taluk_id": tid, "how": how,
                    "state_2011": "Kerala" if no else ("Karnataka" if base in ("Mangalore City North", "Mangalore City South",
                    "Mangalore", "Moodabidri", "Bantval", "Belthangady", "Puttur", "Sullia", "Udupi", "Kaup", "Kundapura",
                    "Byndoor", "Karkal") else "Tamil Nadu"), "kla_no_2008": no or ""})
    return pd.DataFrame(out)


# ------------------------------------------------------------------------------------------------ Bundestag
PARTY_SHORT = {"Christlich Demokratische Union Deutschlands": "CDU", "Sozialdemokratische Partei Deutschlands": "SPD",
               "Christlich-Soziale Union in Bayern e.V.": "CSU", "Alternative für Deutschland": "AfD",
               "Freie Demokratische Partei": "FDP", "DIE LINKE": "LINKE", "Die Linke": "LINKE",
               "BÜNDNIS 90/DIE GRÜNEN": "GRUENE", "GRÜNE": "GRUENE", "Südschleswigscher Wählerverband": "SSW",
               "Bündnis Sahra Wagenknecht – Vernunft und Gerechtigkeit": "BSW", "Übrige": "Uebrige"}


def parse_kerg(path):
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    lines = [l for l in text.splitlines() if not l.startswith("#")]
    hi = next(i for i, l in enumerate(lines) if l.startswith("Nr;Gebiet;"))
    head = lines[hi].split(";")
    off = 4 if head[3].startswith("Gewählt") else 3
    groups = []
    for j in range(off, len(head), 4):
        if head[j].strip():
            groups.append((head[j].strip(), j))
    recs = []
    for l in lines[hi + 3:]:
        c = l.split(";")
        if len(c) < 5 or not c[0].strip():
            continue
        nr, name, parent = c[0].strip(), c[1].strip(), c[2].strip()
        if parent == "99" and nr.isdigit() and int(nr) > 900:      # 2013 file numbers the Länder 901-916
            nr = str(int(nr) - 900)
        if parent == "" and nr != "99":
            continue
        kind = "bund" if parent == "" else ("land" if parent == "99" else "wk")
        for g, j in groups:
            if g in ("Wahlberechtigte", "Wählende", "Wähler", "Ungültige Stimmen", "Ungültige", "Gültige Stimmen", "Gültige"):
                continue
            def v(k):
                s = c[j + k].strip() if j + k < len(c) else ""
                return int(s) if s.isdigit() else 0
            recs.append({"kind": kind, "nr": int(nr), "name": name, "land": int(parent) if kind == "wk" else (int(nr) if kind == "land" else 99),
                         "party": PARTY_SHORT.get(g, g), "erst": v(0), "zweit": v(2)})
    return pd.DataFrame(recs)


LAND_POP = {   # German population by Land used for the seat quotas (Bundeswahlleiter Sitzberechnung 2013, 2017, 2021)
    2013: [2686085, 1585032, 1559655, 7354892, 575805, 2418267, 2247673, 3025288, 15895182, 4005278, 5388350, 2154202, 3672888, 11353264, 9482902, 919402],
    2017: [2673803, 1548400, 1525090, 7278789, 568510, 2391746, 2145671, 2975745, 15707569, 3914671, 5281198, 2077901, 3661245, 11362245, 9365001, 899748],
    2021: [2659792, 1532412, 1537766, 7207587, 548941, 2397701, 2056177, 2942960, 15415642, 3826905, 5222158, 1996822, 3610865, 11328866, 9313413, 865191],
}
# order as printed in the documents: SH, MV, HH, NI, HB, BB, ST, BE, NW, SN, HE, TH, RP, BY, BW, SL
LAND_ORDER_NAMES = ["Schleswig-Holstein", "Mecklenburg-Vorpommern", "Hamburg", "Niedersachsen", "Bremen", "Brandenburg",
                    "Sachsen-Anhalt", "Berlin", "Nordrhein-Westfalen", "Sachsen", "Hessen", "Thüringen", "Rheinland-Pfalz",
                    "Bayern", "Baden-Württemberg", "Saarland"]


def bundestag():
    out = MAN / "bundestag"
    out.mkdir(parents=True, exist_ok=True)
    files = {2013: "btw2013_kerg.csv", 2017: "btw2017_kerg.csv", 2021: "btw2021_kerg.csv", 2025: "btw25_kerg.csv"}
    for y, f in files.items():
        d = parse_kerg(RAW / "bundestag" / f)
        d[d.kind == "wk"].drop(columns="kind").to_csv(out / f"{y}_wk.csv", index=False)
        land = d[d.kind == "land"].drop(columns="kind")
        land.to_csv(out / f"{y}_land.csv", index=False)
        print(y, "wk rows", (d.kind == "wk").sum(), "wahlkreise", d[d.kind == "wk"].nr.nunique(), "länder", land.nr.nunique())
    rows = []
    for y, pops in LAND_POP.items():
        for n, p in zip(LAND_ORDER_NAMES, pops):
            rows.append({"year": y, "land": n, "german_population": p})
    pd.DataFrame(rows).to_csv(out / "land_population.csv", index=False)


def main():
    GEO.mkdir(parents=True, exist_ok=True)
    tal = census_tables()
    tal = tal.sort_values(["division", "taluk_id"])
    tal.to_csv(GEO / "taluks_base.csv", index=False, float_format="%.5f")
    print("taluks", len(tal), tal.groupby("division").pop2011.sum().to_dict())
    cn = constituency_names(tal)
    cn.to_csv(GEO / "constituency_names.csv", index=False)
    print("constituency names", len(cn), "unmapped:", cn[cn.taluk_id.isna()].name.tolist())
    print(cn.how.value_counts().to_dict())
    (MAN / "kerala_elections").mkdir(parents=True, exist_ok=True)
    shutil.copy(RAW / "data_analytics_kerala" / "assembly_kerala_detail.csv", MAN / "kerala_elections" / "candidates.csv")
    if not (GEO / "changes.yaml").exists():
        (GEO / "changes.yaml").write_text("# Geography change log (see kerala_sim/politics/geography.py). Ordered; replayed by year.\n[]\n", encoding="utf-8")
    bundestag()


if __name__ == "__main__":
    main()
