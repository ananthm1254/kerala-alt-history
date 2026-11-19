"""T1 trade fixes (D36): the peg reaches prices (`fx_prices`, A-TD-3b) and the India import rules (`border`, A-TD-14, build B-import-rules)."""
from __future__ import annotations

import numpy as np
import pytest

from kerala_sim.econ import monthly
from kerala_sim.econ.state import SECTORS
from kerala_sim.world import acts_contract as ac
from kerala_sim.world.engines import money_v2, trade as td
from kerala_sim.world.engines.acts import Acts
from kerala_sim.world.engines.money import Money

from test_acts_contract import _World, _ev, _labels, _run


# ---------------------------------------------------------------- fx_prices: the peg in the price block
class _NoChannels:
    """A World with no published channels: now_point falls back to drivers.month(label)."""
    def get(self, key, who):
        raise KeyError(key)


def test_now_point_peg_one_is_unchanged_and_a_devaluation_raises_both_terms():
    w = _NoChannels()
    a = money_v2.now_point(w, "money", "1959-06", 1.0)
    b = money_v2.now_point(w, "money", "1959-06", 1.0, peg=1.0)
    c = money_v2.now_point(w, "money", "1959-06", 1.0, peg=1.1)
    assert a == b
    assert c["wpi"] == pytest.approx(1.1 * a["wpi"]) and c["inr_usd"] == pytest.approx(1.1 * a["inr_usd"])
    assert c["prices"] == a["prices"]                       # world prices stay in dollars; the rate carries the peg


def _par():
    """Three sectors priced three ways: one non-traded, one India-priced, one world-priced on a single series."""
    j_nt, j_in, j_w = 0, 1, 2
    src = {s: None for s in SECTORS}
    src[SECTORS[j_w]] = {"series_x": 1.0}
    nt = np.zeros(len(SECTORS), bool)
    nt[j_nt] = True
    return {"price_source": src, "passthrough": {"sovereign": 1.0}}, nt, (j_nt, j_in, j_w)


def test_a_ten_percent_devaluation_raises_every_price_and_the_traded_one_most():
    par, nt, (j_nt, j_in, j_w) = _par()
    cfg = dict(monthly.money_config())
    cfg["border_map"] = {"series_x": "x"}
    base = {"wpi": 400.0, "inr_usd": 4.76, "prices": {"x": 1.0}}
    now1 = {"wpi": 400.0, "inr_usd": 4.76, "prices": {"x": 1.0}}
    now11 = {"wpi": 440.0, "inr_usd": 4.76 * 1.1, "prices": {"x": 1.0}}       # what now_point gives at peg 1.1
    ones = np.ones(len(SECTORS))
    exp = {s: 1.0 for s in SECTORS}
    P1 = monthly.sector_prices(par, nt, now1, base, 1.0, ones, cfg, exposure=exp)
    P2 = monthly.sector_prices(par, nt, now11, base, 1.0, ones, cfg, exposure=exp)
    assert np.allclose(P1, 1.0)
    lam = float(cfg["dom_passthrough"]["value"])
    assert P2[j_in] == pytest.approx(1.1 ** lam) and P2[j_nt] == pytest.approx(1.1 ** lam)
    assert P2[j_w] == pytest.approx(1.1)                      # full pass-through on the border series (phi 1, exposure 1)
    assert P2[j_w] > P2[j_in] > 1.0


class _MoneyWorld:
    def __init__(self, peg):
        self.peg = peg

    def get(self, key, who):
        if key == "~rbk_policy.policy":
            return {"peg_rate": self.peg}
        raise KeyError(key)


def test_money_reads_the_peg_only_while_fx_prices_is_live(monkeypatch):
    m = Money()
    assert m._fx_peg(_MoneyWorld(1.1), "1960-01") == 1.0                 # the link is off (9999)
    monkeypatch.setattr(td, "live", lambda world, name, label: name == "fx_prices")
    assert m._fx_peg(_MoneyWorld(1.1), "1960-01") == pytest.approx(1.1)
    assert m._fx_peg(_MoneyWorld(1.0), "1960-01") == 1.0


# ---------------------------------------------------------------- border: India's 1957 import rules
BORDER = {"barred": ["cloth"], "cost": 0.02, "reexport_k": 1.0, "enforcement_other": 0.0,
          "india_wedge": {"cloth": 0.5, "kerosene_fuel": 0.5, "machinery": 0.0}}
IMPORTS = {"cloth": 100.0, "kerosene_fuel": 50.0, "machinery": 80.0}


def test_no_wedge_no_reexports():
    r = td.reexports(IMPORTS, {**BORDER, "india_wedge": {}, "rules_in_force": 0})
    assert all(v == 0.0 for v in r.values())


def test_the_rules_stop_reexports_of_barred_goods_only():
    off = td.reexports(IMPORTS, {**BORDER, "rules_in_force": 0})
    on = td.reexports(IMPORTS, {**BORDER, "rules_in_force": 1})
    assert off["cloth"] == pytest.approx(0.48 * 100.0) and off["kerosene_fuel"] == pytest.approx(0.48 * 50.0)
    assert on["cloth"] == 0.0                                 # barred: canon's "no re-export boom" (approved 1957)
    assert on["kerosene_fuel"] == off["kerosene_fuel"] > 0    # not barred: unchanged
    assert on["machinery"] == off["machinery"] == 0.0         # no wedge


def test_the_build_is_done_and_the_lever_is_read():
    assert ac.builds()["B-import-rules"]["status"] == "done"
    assert ac.Readers.load().reads("trade.border.rules_in_force") == "trade"
    assert td.base()["border"]["rules_in_force"] == 0         # off until the act commences


def test_the_act_sets_the_rule_and_no_longer_halts():
    w, eng = _World(), Acts()
    assert w.tree.has("trade.border.rules_in_force")
    months = _labels("1959-02", "1959-08")
    _run(eng, w, months, {"1959-02": [_ev("trade.india_import_rules_1957")]})
    assert w.halt is None
    rec = eng.register[0]
    st = {f["type"]: f["state"] for f in rec["effects"]}
    assert st["set_param"] == "applied", rec["effects"]
    assert w.tree.value("trade.border.rules_in_force", "1959-08") == 1
