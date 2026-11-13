"""Country table of the world record -> ``world/country.csv``.

    python -I sim/data/build_world_country.py

Base: CEPII Gravity 202211 ``Countries_V202211.csv`` (252 country ids, with ``first_year`` and ``last_year`` where a
state appears or disappears; successor states have their own ids, e.g. DEU.1 West Germany to 1989 and DEU.2 Germany from
1990). Licence Etalab 2.0. https://cepii.fr/CEPII/en/bdd_modele/bdd_modele_item.asp?id=8 (downloaded 2026-11-13).
Added: codes found in the other tables (PWT, Maddison, UN WPP, TRADHIST; WDI aggregates are not countries) that Gravity does not carry, named from
the file they came from; and a short overlay of reference facts (renames, Gulf states before independence, the
Czechoslovak end date) marked ``overlay`` in the ``source`` column.

Columns: code (unique), iso3 (several codes may share one iso3 over time), name, name_history, valid_from, valid_to
(blank = still valid), predecessor, successor, territory_pre (1 = sources also give a series for the territory before
the state existed; set for every state created after 1950), note, source.
Reader rule (``kerala_sim.worldrecord``): iso3 + year -> the code whose valid_from <= year <= valid_to.
"""
from __future__ import annotations

import zipfile
import os
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
# D17 housekeeping: the raw downloads and the two large tables live outside OneDrive (KSIM_WORLD_DATA; sim/data/SOURCES.md)
_EXT = Path(r"C:/Users/anant/kerala-data/world-record")
WDATA = Path(os.environ.get("KSIM_WORLD_DATA") or (_EXT if _EXT.is_dir() else HERE))
RAWW = WDATA / "raw" / "world"
RAWE = HERE / "raw" / "econ"
OUT = HERE / "world" / "country.csv"
FIRST = 1948  # CEPII Gravity starts in 1948; the world record's own series start in 1950

# code -> overrides. Reference facts, not from CEPII.
OVERLAY = {
    "CSK": dict(valid_to=1992, note="CEPII gives 1993; the federation ended 31 Dec 1992 and CZE and SVK start in 1993"),
    "LKA": dict(name_history="Ceylon (dominion from 4 Feb 1948; renamed Sri Lanka 1972)"),
    "MMR": dict(name_history="Burma (independent 4 Jan 1948; renamed Myanmar 1989)"),
    "MYS.1": dict(name="Malaya and Singapore (Malaysia from 1963)",
                  note="CEPII id for Malaysia + Singapore to 1964; the Federation of Malaya was independent from 31 Aug 1957"),
    "MYS.2": dict(name_history="Malaysia formed 16 Sep 1963 (CEPII starts this row in 1965, the year Singapore left)"),
    "BHR": dict(valid_from=1971, territory_pre=1, note="British-protected state until 1971; series before are for the territory"),
    "QAT": dict(valid_from=1971, territory_pre=1, note="British-protected state until 1971; series before are for the territory"),
    "ARE": dict(valid_from=1971, territory_pre=1, name_history="Trucial States before 1971",
                note="independent 2 Dec 1971; series before are for the territory"),
    "KWT": dict(valid_from=1961, territory_pre=1, note="independent 19 Jun 1961; series before are for the territory"),
    "BGD": dict(territory_pre=1, name_history="East Pakistan 1947-71",
                note="sources also carry a series for the territory before 1971"),
}
CHAIN_NOTES = {"SUN": "dissolved 1991 into RUS, UKR, BLR, the Baltic, Caucasus and Central Asian republics",
               "YUG": "dissolved 1991-92 (HRV, SVN, MKD, BIH, then SRB and MNE)"}
SUCCESSORS = {
    "SUN": "RUS;UKR;BLR;EST;LVA;LTU;MDA;GEO;ARM;AZE;KAZ;UZB;TKM;KGZ;TJK",
    "YUG": "HRV;SVN;MKD;BIH;SRB;MNE",
    "CSK": "CZE;SVK",
    "DDR": "DEU.2", "YMD": "YEM.2",
    "PAK.1": "PAK.2;BGD", "MYS.1": "MYS.2;SGP", "IDN.1": "IDN.2;TLS", "SDN.1": "SDN.2;SSD", "ETH.1": "ETH.2;ERI",
}


ALIASES = {"USSR": "SUN", "ROM": "ROU", "YAR": "YEM.1", "WDEU": "DEU.1", "EDEU": "DDR", "CZSK": "CSK"}


def _gravity() -> pd.DataFrame:
    z = zipfile.ZipFile(RAWW / "cepii_gravity" / "Gravity_csv_V202211.zip")
    d = pd.read_csv(z.open("Countries_V202211.csv"))
    d = d.rename(columns={"country_id": "code", "country": "name", "first_year": "valid_from", "last_year": "valid_to"})
    d["source"] = "CEPII Gravity 202211"
    return d[["code", "iso3", "name", "valid_from", "valid_to", "source"]]


def _other_names() -> dict[str, tuple[str, str]]:
    """iso3 -> (name, source) for codes in the other datasets."""
    out: dict[str, tuple[str, str]] = {}
    pwt = RAWE / "pwt" / "pwt1001.dta"
    if pwt.exists():
        p = pd.read_stata(pwt, columns=["countrycode", "country"]).drop_duplicates()
        out.update({r.countrycode: (r.country, "PWT 10.01") for r in p.itertuples()})
    mad = HERE / "raw" / "mpd2023_web.xlsx"
    if mad.exists():
        m = pd.read_excel(mad, sheet_name="Full data", usecols=["countrycode", "country"]).drop_duplicates()
        out.update({r.countrycode: (r.country, "Maddison 2023") for r in m.itertuples() if r.countrycode not in out})
    wpp = RAWW / "un_wpp" / "WPP2024_Demographic_Indicators_Medium.csv.gz"
    if wpp.exists():
        w = pd.read_csv(wpp, usecols=["ISO3_code", "Location", "LocTypeName"], low_memory=False)
        w = w[(w.LocTypeName == "Country/Area") & w.ISO3_code.notna()].drop_duplicates("ISO3_code")
        out.update({r.ISO3_code: (r.Location, "UN WPP 2024") for r in w.itertuples() if r.ISO3_code not in out})
    return out


def main() -> None:
    g = _gravity()
    g["name_history"] = ""
    g["territory_pre"] = 0
    g["note"] = ""
    for code, o in OVERLAY.items():
        i = g.index[g.code == code][0]
        for k, v in o.items():
            g.at[i, k] = v
        g.at[i, "source"] = g.at[i, "source"] + "; overlay"
    g["valid_from"] = g["valid_from"].fillna(FIRST).astype(int)
    g["valid_to"] = g["valid_to"].astype("Int64")
    known = set(g.iso3)
    extra = []
    for iso3, (name, src) in sorted(_other_names().items()):
        if iso3 not in known and len(iso3) == 3 and iso3.isalpha() and iso3.isupper():
            extra.append(dict(code=iso3, iso3=iso3, name=name, valid_from=1950, valid_to=pd.NA, name_history="",
                              territory_pre=0, note="not in CEPII Gravity; validity not checked", source=src))
    ty = HERE / "world" / "trade_year.csv"
    if ty.exists():
        t = pd.read_csv(ty, usecols=["exporter", "importer"])
        seen = set(t.exporter) | set(t.importer)
        for iso3 in sorted(seen - known - {e["code"] for e in extra}):
            extra.append(dict(code=iso3, iso3=iso3, name=iso3, valid_from=1948, valid_to=pd.NA, name_history="",
                              territory_pre=0, note="code used by TRADHIST only; name not given", source="CEPII TRADHIST"))
    d = pd.concat([g, pd.DataFrame(extra)], ignore_index=True)
    d["valid_from"] = d["valid_from"].astype(int)
    d["valid_to"] = d["valid_to"].astype("Int64")
    d = d.sort_values(["iso3", "valid_from", "code"]).reset_index(drop=True)
    d["predecessor"] = ""
    d["successor"] = ""
    for _, grp in d.groupby("iso3"):
        idx = list(grp.index)
        for a, b in zip(idx, idx[1:]):
            d.at[a, "successor"] = d.at[b, "code"]
            d.at[b, "predecessor"] = d.at[a, "code"]
    new_state = (d.predecessor == "") & (d.valid_from > 1950) & ~d.code.isin(ALIASES)
    d.loc[new_state, "territory_pre"] = 1  # the sources backcast the territory's series before it was a state
    for c, a in ALIASES.items():
        if (d.code == c).any():
            d.loc[d.code == c, "note"] = f"TRADHIST historical code, same entity as {a}"
    for c, s in SUCCESSORS.items():
        if (d.code == c).any():
            d.loc[d.code == c, "successor"] = s
    for c, n in CHAIN_NOTES.items():
        d.loc[d.code == c, "note"] = n
    cols = ["code", "iso3", "name", "name_history", "valid_from", "valid_to", "predecessor", "successor",
            "territory_pre", "note", "source"]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    d[cols].to_csv(OUT, index=False)
    print(f"{OUT.name}: {len(d)} rows ({len(extra)} outside Gravity), {d.iso3.nunique()} iso3")


if __name__ == "__main__":
    main()
