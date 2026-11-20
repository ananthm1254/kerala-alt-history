"""D17 W1: the twin table, the delta and the worlddelta engine (checks V1 and V2)."""
from __future__ import annotations

import pandas as pd
import pytest

from kerala_sim import paths
from kerala_sim.world import delta as D, runner as R, steer as S
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.twin import Twin, TWIN_DIR

W1955 = "world-1955-01_1955-12-steer-s1955/world_approved"
STEER = paths.SIM / "tests" / "fixtures" / "steer-1956-test.yaml"
HAVE = (paths.RUNS / W1955).is_dir() and STEER.is_file()


@pytest.fixture(scope="module")
def table():
    return pd.read_csv(TWIN_DIR / "twin_year.csv", keep_default_na=False)


def test_every_estimate_has_a_rule_and_no_source(table):
    e = table[table.grade == "E"]
    assert len(e) > 1000 and (e.rule.str.startswith("A-WD-")).all() and (e.source == "").all()
    s = table[table.grade.isin(list("ABC"))]
    assert (s.source != "").all()


def test_keys_are_unique_and_context_areas_are_not_twin(table):
    assert not table.duplicated(["series", "area", "year"]).any()
    assert set(table[table.scope == "context"].area) <= {"IN", "WORLD", "TN", "KA"}
    assert not table[table.area.isin(["IN", "WORLD", "TN", "KA"]) & (table.scope == "twin")].shape[0]


def test_printing_errors_and_text_labels_are_out(table):
    pa = table[(table.series == "pepper_area_kl") & (table.year == 1970)]
    assert pa.grade.iloc[0] == "E" and pa.value.iloc[0] != 12            # the printed "12" is not a benchmark
    assert not table[(table.series == "rubber_output_kl") & (table.year == 2012) & (table.grade == "B")].shape[0]
    assert table.year.between(1900, 2025).all()
    assert "rice_requirement_kt" not in set(table.series)


def test_window_is_complete_for_a_filled_series(table):
    x = table[(table.series == "gdp_mp_cur") & (table.area == "IN")]
    assert set(range(1956, 2026)) <= set(x.year)
    x = table[(table.series == "nsdp_fc_total_const") & (table.area == "KL")]
    assert set(range(1956, 2026)) <= set(x.year)
    assert x[x.year == 1993].rule.iloc[0] == "A-WD-C1"                   # chained at an overlap year, not guessed


def test_units_are_one_per_series(table):
    for s in ("rubber_area_kl", "tea_output_kl", "nsdp_fc_total_const"):
        assert table[table.series == s].unit.nunique() == 1


def test_territory_holds_all_parts():
    t = pd.read_csv(TWIN_DIR / "twin_territory_year.csv")
    kl = pd.read_csv(TWIN_DIR / "twin_year.csv", keep_default_na=False)
    p = t[(t.metric == "population") & (t.year == 2011)].value.iloc[0]
    kerala = kl[(kl.series == "population_census") & (kl.area == "KL") & (kl.year == 2011)].value.iloc[0]
    assert kerala < p < kerala * 1.3 and kerala == 33406061                # 2011 census; + Kanniyakumari, Dakshina Kannada, Udupi, Lakshadweep, Shenkottai


def test_v1_twin_fed_as_kerala_gives_zero_deltas():
    tw = Twin()
    for y, m in ((1957, 1), (1957, 6), (1975, 12), (1999, 4), (2011, 3), (2023, 9)):
        view = tw.month_view(y, m)
        view.pop("grades")
        view.pop("deflator_1956")
        alt = {k: (dict(v) if isinstance(v, dict) else v) for k, v in view.items()}
        res = D.compute_delta(alt, view)
        assert set(res["missing"]) == {q for q in D.SCALARS if q not in view}       # a gap only where the twin itself has no figure
        ch = res["channels"]
        vals = [ch["people"]["population"], ch["people"].get("emigrants_stock"), ch["money"]["remittances_lakh"], ch["money"]["gsdp_lakh"]] + list(ch["goods"]["exports_lakh"].values())
        assert vals and all(v == 0.0 for v in vals if v is not None), (y, m, vals)
    view = tw.month_view(1975, 12)
    z = view.pop("deflator_1956")
    view.pop("grades")
    alt = {k: (v / z if k in ("gsdp_lakh", "remittances_lakh") else ({g: x / z for g, x in v.items()} if k == "exports_lakh" else v)) for k, v in view.items()}
    view["deflator_1956"] = z
    real = D.compute_delta(alt, view, alt_at_1956_prices=True)["real_1956"]
    assert real and all(abs(x) < 1e-6 for x in real.values())                 # the twin deflated to 1956 prices and fed in gives zero real deltas
    assert z > 1.5
    assert D.compute_delta({}, {"population": 1.0})["missing"]               # a quantity missing on one side is a gap, not a zero


def test_twin_month_uses_the_fiscal_year():
    tw = Twin()
    a = tw.month_view(1999, 3)["gsdp_lakh"]
    b = tw.month_view(1998, 12)["gsdp_lakh"]
    c = tw.month_view(1999, 4)["gsdp_lakh"]
    assert a == b and c != a                                                # January to March belong to the fiscal year that began the April before


def test_persons_in_office():
    tw = Twin()
    names = {p["name"] for p in tw.persons_in_office(1995, 6)}
    assert "K. R. Narayanan" in names                                       # Vice President 1992-97


@pytest.mark.skipif(not HAVE, reason="needs the approved 1955 World and the scratch 1956 steering file")
@pytest.mark.xdist_group("worlddelta")
def test_v2_the_shadow_changes_no_indicator_and_1956_is_untouched():
    from conftest import d17_on
    def arm(off: bool):
        st = S.load_file(STEER)
        st["start_from"] = str(paths.RUNS / W1955)
        w = S.load_world(st, 1956, runs_root=paths.RUNS)
        if off:
            w.modes = w.modes.with_override(["worlddelta"], "1947-", "off")
        recs = {}
        orig = R.step_month

        def step(world, tick, *a, **k):
            rec = orig(world, tick, *a, **k)
            recs[tick.label] = (dict(rec["indicators"]), len(rec["posts"]), rec["by_engine"]["worlddelta"]["mode"], world.shadow.get("worlddelta", {}).get("month"))
            return rec

        R.step_month = step
        try:
            R.run(w, S.first_label(w), "1957-03", canon_source=CanonSource(runs_root=paths.RUNS))
        finally:
            R.step_month = orig
        return recs

    on, off = d17_on("worlddelta", "month", last="1957-03"), arm(True)
    assert on.keys() == off.keys()
    for lab in on:
        assert on[lab][0] == off[lab][0] and on[lab][1] == off[lab][1], lab     # indicators and posts, month by month
        assert off[lab][2] == "off"
    assert all(on[l][2] == "off" and on[l][3] is None for l in on if l < "1957-01")
    assert all(on[l][2] == "shadow" for l in on if l >= "1957-01")
    m = on["1957-03"][3]
    assert m["channels"]["money"]["remittances_lakh"] is not None and "state" in m["gaps"]
