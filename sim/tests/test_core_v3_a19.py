"""1963 builds A19 (Neon's review of the 1963 build; collab/BUILDS-BEFORE-1963.md A19): V3-365 to V3-371, D-225 to D-230."""
import json
import sys
from pathlib import Path

import pytest

from kerala_sim.core_v3.levers import Levers

pytestmark = pytest.mark.xdist_group("econ_rs")
pytest.importorskip("kerala_econ")
APPROVED = Path("runs/v3-approved/1962-12/sim.pkl")
TOOLS = Path(__file__).resolve().parents[2] / "tools"

SWITCHES = ("trade.eo_book_on", "import.struct_on", "plan.fx_import_on", "finance.pf_is_debt", "rbk.prepay_tiered_on", "tfp.edu_feed_on",
            "tfp.land_feed_on")


def test_a19_switches_are_off_in_1962_and_on_from_1963():
    L = Levers.load()
    for k in SWITCHES:
        assert float(L.at(k, "1962-12")) == 0 and float(L.at(k, "1963-01")) == 1, k
    assert float(L.at("bop.consortium_cover_cap", "1963-01")) == pytest.approx(4.5)
    assert float(L.at("finance.pf_interest", "1962-12")) == pytest.approx(0.04) and float(L.at("finance.pf_interest", "1963-01")) == pytest.approx(0.045)
    assert (float(L.at("bop.imf_cover_stop", "1963-01")), float(L.at("rbk.sterilise_cover", "1963-01")), float(L.at("rbk.cover_surplus_halt", "1963-01"))) == (3.5, 5.5, 7.5)
    assert float(L.at("rbk.sterilise_share", "1962-12")) == 0 and float(L.at("rbk.sterilise_share", "1963-01")) == pytest.approx(0.65)
    assert float(L.at("trade.landed_pass_months", "1962-12")) == 0 and 3 <= float(L.at("trade.landed_pass_months", "1963-01")) <= 6
    assert float(L.at("education.plan_posts_per_seat", "1962-12")) == 0


def test_a19_every_lever_has_a_bridge_row_and_a_rust_default():
    from kerala_sim.core_v3 import econ_rs_bridge as B
    import kerala_econ as K
    rows = {r for _, r, _ in B.LEVER_MAP}
    names = ("trade.eo_book_on", "trade.eo_comp_scale", "trade.eo_mkt_tau", "trade.eo_mkt_tau_fast", "trade.eo_gw_scale", "import.struct_on", "import.food_sigma",
             "import.int_sigma", "import.cap_sigma", "import.food_floor", "import.is_floor_int", "import.is_floor_mach", "plan.fx_import_on", "finance.pf_is_debt",
             "finance.pf_withdraw", "rbk.prepay_tiered_on", "rbk.prepay_short_cover", "rbk.prepay_short_share", "rbk.prepay_conc_cover", "rbk.prepay_conc_share",
             "bop.imf_cover_stop", "rbk.sterilise_cover", "rbk.sterilise_share", "rbk.cover_surplus_halt", "trade.landed_pass_months", "tfp.edu_feed_on", "tfp.land_feed_on",
             "credit.dfi.crowd_in")
    for n in names:
        assert n in rows, n
    L = Levers.load()
    for n in names:
        assert n in L.t, n


def test_a19_the_feeds_are_year_on_year_changes():
    from kerala_sim.core_v3 import econ_rs_bridge as B
    assert B._rate12([1.0] * 5) == 0.0                                        # under half a year: nothing
    assert B._rate12([3.0 + 0.01 * i for i in range(13)]) == pytest.approx(0.12)


def test_a19_the_surplus_halt_is_a_halt_kind():
    from kerala_sim.core_v3 import year as Y
    assert "cover_surplus" in Y.RUST_HALTS
    assert Y.rust_halts({"rs_halt_flags": {"cover_surplus": True}, "cover": 8.0})[0][0] == "surplus"


@pytest.mark.skipif(not APPROVED.exists(), reason="needs the approved 1962-12 state")
def test_a19_three_years_provident_fund_is_debt_imports_hold_and_cover_is_in_band(tmp_path):
    sys.path.insert(0, str(TOOLS))
    import plan_lookahead_10y as P
    out = tmp_path / "a19.json"
    P.main("size1", str(out), 3)
    r = json.loads(out.read_text())
    assert len(r) == 36 and all(x["real_gdp"] > 0 for x in r)
    last = r[-1]
    assert last["ext_debt"] is not None and last["public_debt"] > 0
    imp = [x["import_value"] / x["nominal_gdp"] for x in r[-12:]]
    assert 0.18 < sum(imp) / 12 < 0.40, imp                                  # the structural rule holds imports near their 1962 share (29%)
    assert 1.0 < last["cover"] < 12.0
