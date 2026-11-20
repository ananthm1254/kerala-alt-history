"""D17 W2: the commodity market model, its shadow engine and checks V1 (identity), V2 (parity), V4 (responses to real shocks) and V5 (adding up)."""
from __future__ import annotations

import pandas as pd
import pytest

from kerala_sim import paths
from kerala_sim.world import markets as M, runner as R, steer as S
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.engines import worldmarkets as WM
from kerala_sim.world.twin import Twin

W1955 = "world-1955-01_1955-12-steer-s1955/world_approved"
STEER = paths.SIM / "tests" / "fixtures" / "steer-1956-test.yaml"
HAVE = (paths.RUNS / W1955).is_dir() and STEER.is_file()
DATA = paths.DATA / "world"


# ---- the pure model -------------------------------------------------------------------------------------------------------------------------------------
def test_no_change_in_gives_no_change_out():
    for g in WM.goods().values():
        for k in (0, 2, 50):
            assert M.good_price_delta(g, 0.3, 0.0, k) == 0.0
    assert M.price_delta(0.0, 0.5, 0.3, 0.2) == 0.0                  # a supplier with no share moves nothing


def test_sign_and_size():
    p = M.price_delta(0.2, 0.10, 0.3, 0.2)                           # -0.2*0.1/(0.3+0.8*0.2)
    assert p == pytest.approx(-0.02 / 0.46)
    assert M.price_delta(0.2, -0.10, 0.3, 0.2) == pytest.approx(0.02 / 0.46)       # symmetric, opposite sign
    assert M.price_delta(0.4, 0.1, 0.3, 0.2) < M.price_delta(0.2, 0.1, 0.3, 0.2) < 0   # more share, more price move
    assert abs(M.price_delta(0.2, 0.1, 0.3, 1.0)) < abs(M.price_delta(0.2, 0.1, 0.3, 0.1))   # more supply response, less price move
    with pytest.raises(ValueError):
        M.price_delta(1.2, 0.1, 0.3, 0.2)


def test_long_run_is_smaller_than_short_run_and_the_ramp_is_linear():
    for g in WM.goods().values():
        sr, lr = M.good_price_delta(g, 0.3, 0.1, 0), M.good_price_delta(g, 0.3, 0.1, 99)
        assert sr < 0 and lr < 0
        assert abs(M.blend(g.eps_sr, g.eps_lr, g.ramp / 2, g.ramp) - (g.eps_sr + g.eps_lr) / 2) < 1e-12
    pepper = WM.goods()["pepper"]
    assert abs(M.good_price_delta(pepper, 0.2, 0.1, 5)) < abs(M.good_price_delta(pepper, 0.2, 0.1, 0))     # pepper vines bear after the ramp


def test_v5_adding_up_exporters_receipts_equal_importers_spending():
    for g in WM.goods().values():
        for s in (0.02, 0.1, 0.45, 0.9):
            for q in (-0.5, -0.1, 0.03, 0.4):
                for k in (0, 3, 20):
                    f = M.value_flows(s, q, M.blend(g.eta_sr, g.eta_lr, k, g.ramp), M.blend(g.eps_sr, g.eps_lr, k, g.ramp))
                    assert abs(f["gap"]) < 1e-12, (g.name, s, q, k, f)


# ---- the measured shares ----------------------------------------------------------------------------------------------------------------------------------
def test_share_table_and_the_five_per_cent_line():
    d = pd.read_csv(DATA / "kerala_export_shares.csv")
    over = set(d[d.over_line].good)
    assert {"pepper", "cardamom (with nutmeg and mace)", "cashew shelled", "coir (raw)", "tea", "copra"} <= over
    assert not ({"natural rubber", "coconut oil"} & over)
    assert (d.kerala_world_share <= d.india_world_share + 1e-9).all()
    assert set(WM.FAO_NAME.values()) <= set(d.good)                  # every built good has a share in every decade
    for g in WM.FAO_NAME.values():
        assert set(d[d.good == g].period) == {p for _, p in WM.PERIODS}


# ---- V4: real supply shocks the elasticities were not fitted on ----------------------------------------------------------------------------------------
def v4_cases():
    w = pd.read_csv(DATA / "world_export_year.csv").set_index(["good", "year"])
    sk = pd.read_csv(DATA / "v4_shocks.csv")
    goods = WM.goods()
    inv = {v: k for k, v in WM.FAO_NAME.items()}
    rows = []
    for r in sk.itertuples():
        if r.good not in inv:
            continue
        g = goods[inv[r.good]]
        s, q = r.exporter_qty_prev_t / r.world_qty_prev_t, (r.exporter_qty_t - r.exporter_qty_prev_t) / r.exporter_qty_prev_t

        def uv(y):
            return w.loc[(r.good, y), "world_value_kusd"] / w.loc[(r.good, y), "world_qty_t"]
        obs = uv(r.year) / uv(r.year - 1) - 1.0
        pred = M.good_price_delta(g, s, q, 0.0)
        rows.append(dict(good=inv[r.good], kind=r.kind, exporter=r.exporter, year=int(r.year), s=s, q=q, pred=pred, obs=obs,
                         ok=(obs * pred > 0 and 1 / 3 <= obs / pred <= 3)))
    return pd.DataFrame(rows)


def test_v4_the_models_against_the_largest_real_supply_shocks():
    """The shock: the largest one-year change in a non-Indian exporter's quantity, as a share of the world's (FAOSTAT, 1965-2022), one rise and one fall per
    good, found by data/build_world_markets_data.py. Predicted: the short-run price delta of year t. Observed: the world export unit value of t over t-1
    (nominal US$ per tonne). Band stated before reading the result for each good: same sign and observed/predicted between 1/3 and 3. The elasticities are
    from the literature (research/world-commodity-elasticities.md), not fitted to these shocks. The outcome is pinned: it is a result, not a gate on the model."""
    c = v4_cases()
    assert len(c) == 12
    fall, rise = c[c.kind == "supply fall"], c[c.kind == "supply rise"]
    assert set(fall[fall.ok].good) == {"pepper", "cashew", "coir", "copra"}          # supply falls: sign right and within a factor 3
    assert not rise.ok.any()                                                          # supply rises: the model over-predicts the fall in every case
    assert set(c[~c.ok].good) >= {"cardamom", "tea"}                                  # cardamom and tea fail on both shocks (reported as open)


# ---- the engine: identity, sign, size, parity -------------------------------------------------------------------------------------------------------------
class FakeWorld:
    def __init__(self):
        self.store: dict = {}

    def get(self, path, key):
        p = path.lstrip("~")
        if p not in self.store:
            raise KeyError(p)
        return self.store[p]

    def put(self, path, val, key):
        self.store[path] = val


class T:
    def __init__(self, y, m):
        self.year, self.month, self.label = y, m, f"{y}-{m:02d}"


def run_engine(scale_from: int | None, scale: float, years=range(1957, 1962)):
    """Feed the engine an alternate whose shipments follow the twin's yearly series (each good, spread evenly over the months), times `scale` from the year
    `scale_from` on; returns the December records by year."""
    e = WM.WorldMarkets()
    tw = Twin()
    w = FakeWorld()
    dec = {}
    for y in years:
        for m in range(1, 13):
            lines = {}
            for g, (ser, area) in WM.QTY_SERIES.items():
                v = tw.value(ser, area, y)[0] / 12.0 * (scale if scale_from is not None and y >= scale_from else 1.0)
                lines[e.cfg["goods"][g]["sim"]] = {"lakh": v, "price_factor": 1.0}
            w.store["econ_m.exports"] = {"lines": lines}
            e.step(w, T(y, m), [], None)
        dec[y] = w.store["worldmarkets.month"]
    return dec, w, e


def test_v1_identity_alternate_equal_to_twin_gives_zero_price_delta():
    dec, w, _ = run_engine(None, 1.0)
    for y, rec in dec.items():
        for g, r in rec["goods"].items():
            assert "gap" not in r, (y, g, r)
            assert abs(r["q"]) < 1e-9 and r["price_delta"] == 0.0
    assert abs(w.store["worldmarkets.year"]["mean_price_delta"]["pepper"]) < 1e-12


def test_engine_sign_and_size_with_ten_per_cent_more_shipped():
    dec, _, e = run_engine(1958, 1.10)
    r = dec[1960]["goods"]["pepper"]                       # the twin's pepper output is not flat, but the alternate follows it: q is the 10% step only
    assert r["q"] == pytest.approx(0.10, abs=1e-6)
    s = e.shares[("pepper", "1961-69")]
    assert r["s"] == pytest.approx(s, abs=1e-5)
    assert r["price_delta"] < 0 and r["price_delta"] == pytest.approx(M.good_price_delta(e.goods["pepper"], s, 0.10, r["k"]), abs=1e-5)
    assert dec[1958]["goods"]["pepper"]["k"] == pytest.approx(0.0) or dec[1958]["goods"]["pepper"]["k"] <= 1.0
    assert dec[1957]["goods"]["pepper"]["base_year"] is True and dec[1957]["goods"]["pepper"]["price_delta"] == 0.0
    sr, lr = r["price_delta_short_run"], r["price_delta_long_run"]
    assert lr > sr and sr < r["price_delta"] <= lr + 1e-9      # the long-run move is smaller than the short-run move; the year's value lies between


def test_a_missing_side_is_a_named_gap_not_a_zero():
    e = WM.WorldMarkets()
    w = FakeWorld()
    w.store["econ_m.exports"] = {"lines": {}}
    e.step(w, T(1957, 1), [], None)
    assert all("gap" in r for r in w.store["worldmarkets.month"]["goods"].values())


@pytest.mark.skipif(not HAVE, reason="needs the approved 1955 World and the scratch 1956 steering file")
@pytest.mark.xdist_group("worldmarkets")
def test_v2_the_shadow_changes_no_indicator_and_1956_is_untouched():
    from conftest import d17_on
    def arm(off: bool):
        st = S.load_file(STEER)
        st["start_from"] = str(paths.RUNS / W1955)
        w = S.load_world(st, 1956, runs_root=paths.RUNS)
        if off:
            w.modes = w.modes.with_override(["worldmarkets"], "1947-", "off")
        recs = {}
        orig = R.step_month

        def step(world, tick, *a, **k):
            rec = orig(world, tick, *a, **k)
            recs[tick.label] = (dict(rec["indicators"]), len(rec["posts"]), rec["by_engine"]["worldmarkets"]["mode"], world.shadow.get("worldmarkets", {}).get("month"))
            return rec

        R.step_month = step
        try:
            R.run(w, S.first_label(w), "1957-03", canon_source=CanonSource(runs_root=paths.RUNS))
        finally:
            R.step_month = orig
        return recs

    on, off = d17_on("worldmarkets", "month", last="1957-03"), arm(True)
    assert on.keys() == off.keys()
    for lab in on:
        assert on[lab][0] == off[lab][0] and on[lab][1] == off[lab][1], lab
        assert off[lab][2] == "off"
    assert all(on[l][2] == "off" and on[l][3] is None for l in on if l < "1957-01")
    assert all(on[l][2] == "shadow" for l in on if l >= "1957-01")
    m = on["1957-03"][3]
    assert set(m["goods"]) == set(WM.QTY_SERIES) and all("gap" not in r for r in m["goods"].values())
