"""Country-year panel of the world record -> ``world/country_year.csv`` (country, year, series, value, unit, source).

    python -I sim/data/build_world_country_year.py

Needs ``world/country.csv`` (run ``build_world_country.py`` first) and, for the IMF rows, ``processed/econ/imf_*.csv``
(``build_econ_imf.py``). Sources, all in ``raw/`` and widened to every country the file holds:
  PWT 10.01 (183 countries, 1950-2019, CC BY 4.0), Maddison Project 2023 (all countries, 1950 on, CC BY 4.0),
  World Bank WDI (all countries via ``build_world_fetch_wdi.py`` for 11 indicators; the 50 in-hand comparator indicators
  fill the rest, CC BY 4.0), IMF IMTS/ER/CPI as already processed (comparator countries; free with attribution),
  UN World Population Prospects 2024, medium variant, estimates to 2023 (CC BY 3.0 IGO),
  Voeten UNGA ideal points (``ideal_2026FP.csv``, CC0).
``country`` is the ``code`` of ``country.csv`` valid for the iso3 in that year; a year before the state existed maps to
the first code of that iso3 (the territory's series; ``territory_pre`` = 1 there). Rows for a year after a state ended,
and WDI aggregates (regions, income groups), are dropped. Series names are the source's own (``rgdpna``, ``SP.POP.TOTL``,
``TPopulation1July``). Key: (country, year, series, source). Regime type and leader are absent: V-Dem needs a form and
Archigos states no licence (see ``world/COVERAGE.md``).
"""
from __future__ import annotations

import gzip
import json
import os
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
# D17 housekeeping: the raw downloads and the two large tables live outside OneDrive (KSIM_WORLD_DATA; sim/data/SOURCES.md)
_EXT = Path(r"C:/Users/anant/kerala-data/world-record")
WDATA = Path(os.environ.get("KSIM_WORLD_DATA") or (_EXT if _EXT.is_dir() else HERE))
RAWW = WDATA / "raw" / "world"
RAWE = HERE / "raw" / "econ"
PROC = HERE / "processed" / "econ"
OUT = WDATA / "world" / "country_year.csv"
COLS = ["country", "year", "series", "value", "unit", "source"]

PWT_UNITS = {
    "rgdpe": "mil. 2017US$ (expenditure-side real GDP at chained PPPs)",
    "rgdpo": "mil. 2017US$ (output-side real GDP at chained PPPs)",
    "rgdpna": "mil. 2017US$ (real GDP at constant 2017 national prices)",
    "pop": "millions", "emp": "millions (persons engaged)", "hc": "index (human capital)",
    "xr": "national currency per US$ (exchange rate)",
    "pl_gdpo": "price level of CGDPo (PPP/XR), USA 2017=1", "csh_x": "share of merchandise exports at current PPPs",
    "csh_m": "share of merchandise imports at current PPPs",
}
WPP = {"TPopulation1July": "thousands (1 July)", "TFR": "births per woman", "LEx": "years (life expectancy at birth)",
       "IMR": "deaths per 1,000 live births", "CBR": "births per 1,000 population", "CDR": "deaths per 1,000 population",
       "NetMigrations": "thousands (net migrants in the year)"}
WPP_LAST = 2023  # estimates; 2024 onward is projection


class Resolver:
    """iso3 + year -> country code, by the validity windows of country.csv."""

    def __init__(self) -> None:
        c = pd.read_csv(HERE / "world" / "country.csv", keep_default_na=False)
        c["valid_to"] = pd.to_numeric(c["valid_to"], errors="coerce").fillna(9999).astype(int)
        self.rows: dict[str, list[tuple[int, int, str]]] = {}
        for r in c.itertuples():
            self.rows.setdefault(r.iso3, []).append((r.valid_from, r.valid_to, r.code))
        for v in self.rows.values():
            v.sort()

    def __call__(self, iso3: str, year: int) -> str | None:
        v = self.rows.get(iso3)
        if not v:
            return None
        for a, b, code in v:
            if a <= year <= b:
                return code
        return v[0][2] if year < v[0][0] else None

    def frame(self, d: pd.DataFrame, iso_col: str) -> pd.DataFrame:
        pairs = d[[iso_col, "year"]].drop_duplicates()
        pairs["country"] = [self(i, y) for i, y in zip(pairs[iso_col], pairs["year"])]
        d = d.merge(pairs, on=[iso_col, "year"], how="left")
        return d[d.country.notna()]


def pwt() -> pd.DataFrame:
    d = pd.read_stata(RAWE / "pwt" / "pwt1001.dta")
    long = d.melt(id_vars=["countrycode", "year"], value_vars=list(PWT_UNITS), var_name="series").dropna(subset=["value"])
    long["unit"] = long.series.map(PWT_UNITS)
    long["source"] = "PWT 10.01"
    return long.rename(columns={"countrycode": "iso3"})


def maddison() -> pd.DataFrame:
    d = pd.read_excel(HERE / "raw" / "mpd2023_web.xlsx", sheet_name="Full data")
    d = d[d.year >= 1950]
    long = d.melt(id_vars=["countrycode", "year"], value_vars=["gdppc", "pop"], var_name="series").dropna(subset=["value"])
    long["unit"] = long.series.map({"gdppc": "2011 international $ per head", "pop": "thousands"})
    long["source"] = "Maddison Project Database 2023"
    return long.rename(columns={"countrycode": "iso3"})


def wdi() -> pd.DataFrame:
    files: dict[str, Path] = {f.name: f for f in (RAWE / "worldbank_wdi").glob("*.json.gz")}
    files.update({f.name: f for f in (RAWW / "worldbank_wdi").glob("*.json.gz")})  # all-country files win
    rows = []
    for f in sorted(files.values()):
        payload = json.loads(gzip.open(f, "rt", encoding="utf-8").read())
        for r in payload[1] or []:
            if r.get("value") is None or not r.get("countryiso3code"):
                continue
            rows.append((r["countryiso3code"], int(r["date"]), r["indicator"]["id"], float(r["value"]), r["indicator"]["value"]))
    d = pd.DataFrame(rows, columns=["iso3", "year", "series", "value", "unit"])
    d["source"] = "WDI 2026-10"
    return d


def imf() -> pd.DataFrame:
    parts = []
    for name in ("imf_er.csv", "imf_cpi.csv", "imf_dots.csv"):
        p = PROC / name
        if not p.exists():
            continue
        d = pd.read_csv(p)
        d = d[d.month.isna()]
        if name == "imf_dots.csv":
            d = d[d.series.isin(["exports_fob_to_WORLD", "imports_cif_to_WORLD"])]
        if name == "imf_er.csv":
            d = d[d.series.str.endswith("PA_RT")]
        d = d.rename(columns={"region": "iso3"})
        parts.append(d[["iso3", "year", "series", "value", "unit", "source"]])
    return pd.concat(parts) if parts else pd.DataFrame(columns=["iso3", "year", "series", "value", "unit", "source"])


def wpp() -> pd.DataFrame:
    d = pd.read_csv(RAWW / "un_wpp" / "WPP2024_Demographic_Indicators_Medium.csv.gz", low_memory=False)
    d = d[(d.LocTypeName == "Country/Area") & d.ISO3_code.notna() & (d.Time <= WPP_LAST)]
    long = d.melt(id_vars=["ISO3_code", "Time"], value_vars=list(WPP), var_name="series").dropna(subset=["value"])
    long["unit"] = long.series.map(WPP)
    long["source"] = "UN WPP 2024 (medium, estimates)"
    return long.rename(columns={"ISO3_code": "iso3", "Time": "year"})


def voeten() -> pd.DataFrame:
    d = pd.read_csv(RAWW / "voeten_unga" / "ideal_2026FP.csv")
    d = d.dropna(subset=["iso3c", "IdealPointFP"])
    out = pd.DataFrame({"iso3": d.iso3c, "year": d.year, "series": "unga_ideal_point", "value": d.IdealPointFP,
                        "unit": "index (Bailey, Strezhnev, Voeten; higher = closer to the US and the West)",
                        "source": "Voeten UNGA ideal points 2026FP"})
    return out


def main() -> None:
    res = Resolver()
    parts = []
    for name, fn in [("pwt", pwt), ("maddison", maddison), ("wdi", wdi), ("imf", imf), ("wpp", wpp), ("voeten", voeten)]:
        try:
            d = fn()
        except FileNotFoundError as e:
            print("skipped", name, e)
            continue
        d = d[d.year >= 1950]
        n0 = len(d)
        d = res.frame(d, "iso3")
        print(f"{name}: {len(d)} rows kept of {n0}; {d.country.nunique()} countries", flush=True)
        parts.append(d[COLS])
    d = pd.concat(parts, ignore_index=True)
    d["year"] = d["year"].astype(int)
    d = d.drop_duplicates(["country", "year", "series", "source"])
    d = d.sort_values(["country", "series", "year", "source"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(OUT, index=False)
    print(f"{OUT.name}: {len(d)} rows, {d.country.nunique()} countries, {d.series.nunique()} series, "
          f"{d.year.min()}-{d.year.max()}")


if __name__ == "__main__":
    main()
