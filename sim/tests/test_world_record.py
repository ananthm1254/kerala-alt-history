"""World record (D17 phase W0): table shapes, keys, validity windows, agreement with processed/econ, the reader.

Tables above 10 MB (country_year, trade_year) and the processed/econ files are git-ignored; tests that need them skip
when they are absent (build them with sim/data/build_world_*.py and build_econ_*.py)."""
from __future__ import annotations

import pandas as pd
import pytest

from kerala_sim import worldrecord as wr

DATA = wr.WORLD_DIR.parent
PROC = DATA / "processed" / "econ"
if not PROC.is_dir():                     # D17 housekeeping: the git-ignored processed files kept outside OneDrive
    from kerala_sim.paths import WORLD_DATA
    PROC = WORLD_DATA / "processed" / "econ"

COLUMNS = {
    "country": ["code", "iso3", "name", "name_history", "valid_from", "valid_to", "predecessor", "successor",
                "territory_pre", "note", "source"],
    "country_year": ["country", "year", "series", "value", "unit", "source"],
    "price_month": ["good", "market", "year", "month", "value", "unit", "source"],
    "trade_year": ["exporter", "importer", "year", "value", "unit", "source"],
    "people_flows": ["origin", "destination", "year", "kind", "value", "source"],
    "event": ["id", "date", "place", "kind", "actors", "title", "source", "fate", "depends_on", "end", "note"],
}
KEYS = {
    "country": ["code"],
    "country_year": ["country", "year", "series", "source"],
    "price_month": ["good", "market", "year", "month", "source", "unit"],
    "trade_year": ["exporter", "importer", "year"],
    "people_flows": ["origin", "destination", "year", "kind"],
    "event": ["id"],
}


def _load(name: str) -> pd.DataFrame:
    try:
        return wr.table(name)
    except FileNotFoundError:
        pytest.skip(f"{name}.csv not built (ignored by git)")


@pytest.mark.parametrize("name", list(COLUMNS))
def test_columns_and_keys(name):
    t = _load(name)
    assert list(t.columns) == COLUMNS[name]
    assert len(t) > 0
    k = KEYS[name]
    kt = t[k].astype(str) if name == "price_month" else t[k]
    assert not kt.duplicated().any(), kt[kt.duplicated(keep=False)].head()


def test_country_validity_windows_are_sane():
    c = wr.table("country")
    to = pd.to_numeric(c.valid_to, errors="coerce").fillna(9999)
    assert (c.valid_from <= to).all()
    # successive states of one iso3 never overlap
    for iso3, g in c.assign(to=to).groupby("iso3"):
        g = g.sort_values("valid_from")
        assert (g.valid_from.values[1:] > g.to.values[:-1]).all(), iso3
    # the cases the brief names
    ids = set(c.code)
    for need in ["SUN", "YUG", "CSK", "PAK.1", "PAK.2", "BGD", "DEU.1", "DEU.2", "DDR", "YEM.1", "YEM.2", "YMD",
                 "VNM.1", "VNM.2", "BHR", "QAT", "ARE", "MYS.1", "MYS.2", "SGP", "LKA", "MMR"]:
        assert need in ids, need
    assert "Ceylon" in c.set_index("code").loc["LKA", "name_history"]
    assert "Burma" in c.set_index("code").loc["MMR", "name_history"]


def test_country_year_rows_inside_valid_dates():
    cy = _load("country_year")
    c = wr.table("country").set_index("code")
    to = pd.to_numeric(c.valid_to, errors="coerce").fillna(9999)
    assert set(cy.country) <= set(c.index)
    m = cy[["country", "year"]].drop_duplicates()
    m["vf"] = m.country.map(c.valid_from)
    m["vt"] = m.country.map(to)
    m["terr"] = m.country.map(c.territory_pre)
    assert not (m.year > m.vt).any()                       # nothing after a state ended
    early = m[m.year < m.vf]
    assert (early.terr == 1).all(), early.head()             # before it began only as the territory's series


@pytest.mark.parametrize("iso3", ["IND", "LKA"])
def test_india_and_ceylon_equal_processed_econ(iso3):
    cy = _load("country_year")
    checks = [("pwt.csv", "PWT 10.01"), ("wdi.csv", "WDI"), ("imf_er.csv", "IMF"), ("imf_cpi.csv", "IMF")]
    seen = 0
    for f, src in checks:
        p = PROC / f
        if not p.exists():
            continue
        proc = pd.read_csv(p)
        proc = proc[(proc.region == iso3) & proc.month.isna()] if "month" in proc else proc[proc.region == iso3]
        mine = cy[(cy.country == iso3) & cy.source.str.startswith(src)]
        for s, g in proc.groupby("series"):
            if s not in set(mine.series):
                continue
            a = g.set_index("year").value
            b = mine[mine.series == s].set_index("year").value
            common = a.index.intersection(b.index)
            assert len(common) > 0
            assert (a[common] - b[common]).abs().max() <= 1e-6 * (1 + a[common].abs().max()), (f, s)
            seen += 1
    if not seen:
        pytest.skip("processed/econ not built")
    assert seen > 10


def test_india_maddison_equals_selected_file():
    cy = _load("country_year")
    sel = pd.read_csv(DATA / "maddison2023_selected.csv")
    for iso3 in ["IND", "LKA"]:
        s = sel[(sel.countrycode == iso3) & (sel.year >= 1950)]
        for col in ["gdppc", "pop"]:
            a = s.dropna(subset=[col]).set_index("year")[col]
            b = cy[(cy.country == iso3) & (cy.series == col) & cy.source.str.startswith("Maddison")].set_index("year").value
            assert len(a) >= 10
            assert (a - b.reindex(a.index)).abs().max() < 1e-6


def test_event_has_one_row_per_source_row():
    ev = wr.table("event")
    n = sum(len(pd.read_csv(f)) for f in (DATA.parent / "calendar" / "real").glob("*.csv"))
    n += len(pd.read_csv(DATA / "india_policies.csv"))
    assert len(ev) == n
    assert ev.fate.isna().all()                                   # D17 W5: depends_on is filled from event_depends.csv (tests/test_d17_w5_fate.py)
    dep = pd.read_csv(DATA / "world" / "event_depends.csv")
    assert ev.depends_on.notna().sum() == len(dep) and set(ev[ev.depends_on.notna()].id) == set(dep.id)


def test_reader_country_mapping_1960_1975_1995():
    exp = {
        1960: {"DEU": "DEU.1", "PAK": "PAK.1", "MYS": "MYS.1", "VNM": "VNM.1", "YEM": "YEM.1", "SUN": "SUN", "BGD": "BGD",
               "SGP": "SGP", "CSK": "CSK", "IND": "IND"},
        1975: {"DEU": "DEU.1", "PAK": "PAK.2", "MYS": "MYS.2", "VNM": "VNM.1", "YEM": "YEM.1", "SUN": "SUN", "BGD": "BGD",
               "SGP": "SGP", "CSK": "CSK", "IND": "IND"},
        1995: {"DEU": "DEU.2", "PAK": "PAK.2", "MYS": "MYS.2", "VNM": "VNM.2", "YEM": "YEM.2", "SUN": None, "BGD": "BGD",
               "SGP": "SGP", "CSK": None, "IND": "IND"},
    }
    for y, m in exp.items():
        for iso3, code in m.items():
            assert wr.resolve(iso3, y) == code, (y, iso3)
        valid = set(wr.countries(y).code)
        for code in m.values():
            if code and y >= int(wr.table("country").set_index("code").loc[code, "valid_from"]):
                assert code in valid, (y, code)
    assert "SUN" not in set(wr.countries(1995).code) and "SUN" in set(wr.countries(1960).code)
    assert "DEU.1" not in set(wr.countries(1995).code)


def test_reader_functions_return_data():
    assert len(wr.events("1952-07")) >= 1
    assert len(wr.price("coconut_oil")) > 100
    assert len(wr.flows(2020)) > 1000
    assert len(wr.countries(2000)) > 150
    try:
        assert len(wr.trade(1970)) > 1000
        assert len(wr.series("IND", "rgdpna")) > 60
        assert wr.series("DEU", "pop").index.min() == 1950
    except FileNotFoundError:
        pytest.skip("ignored tables not built")


def test_tradhist_unit_is_pounds():
    """TRADHIST flows are current British pounds (CEPII's page), not US$. India's summed exports times the dollar rate
    of the pound track the IMF's US$ figure in every year; read as US$ they would be far too low when the pound was
    high (Claude's review of T-0117, 2026-11-13: the first version of this test used 1985 only, when the two units
    nearly coincide)."""
    t = _load("trade_year")
    p = PROC / "imf_dots.csv"
    if not p.exists():
        pytest.skip("processed/econ not built")
    i = pd.read_csv(p)
    i = i[(i.region == "IND") & (i.series == "exports_fob_to_WORLD") & i.month.isna()].set_index("year").value
    usd_per_gbp = {1960: 2.80, 1970: 2.40, 1980: 2.33, 1990: 1.78, 2000: 1.52, 2010: 1.55}  # annual averages, rounded
    th = t[(t.exporter == "IND") & t.source.str.startswith("CEPII TRADHIST")]
    assert set(th.unit) == {"current GBP"}
    for year, rate in usd_per_gbp.items():
        if year not in i.index:
            continue
        mine = th[th.year == year].value.sum()
        assert 0.9 < mine * rate / i[year] < 1.4, year
    if 1960 in i.index:
        assert th[th.year == 1960].value.sum() / i[1960] < 0.6  # as US$ it would be less than half
