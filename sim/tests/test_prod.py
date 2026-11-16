"""D20 production layer: catalogue, 1958 calibration, steady state, adoption, land limits, frozen twin, save/load."""
import json
from pathlib import Path

import numpy as np
import pytest

from kerala_sim.econ.state import SECTORS as ECON_SECTORS
from kerala_sim.prod import calibrate, catalog, kernel
from kerala_sim.prod.catalog import SECTORS
from kerala_sim.prod.state import ProdState

FIX = Path(__file__).parent / "fixtures" / "prod_econ_year_1958.json"


@pytest.fixture(scope="module")
def base():
    par = catalog.load_params()
    cat = catalog.load(par)
    y = json.loads(FIX.read_text())
    st = calibrate.build(cat, par, calibrate.targets_from_econ_year(y))
    return par, cat, st, y


def test_sectors_match_econ():
    assert tuple(SECTORS) == tuple(ECON_SECTORS)


def test_catalogue_ids_and_value_added(base):
    par, cat, st, _ = base
    assert len(set(cat.tech_ids)) == cat.T
    assert (cat.va_ratio() > 0.02).all()
    for t, r in enumerate(cat.replaces):
        assert r == "" or r in cat.tech_ids


def test_calibration_is_exact(base):
    par, cat, st, y = base
    va_s = np.array([y["gdp_crore"] * y[f"va_{s}"] for s in SECTORS])          # lakh: crore x 100 x pct / 100
    emp_s = np.array([y["workers_k"] * y[f"emp_{s}"] / 100 for s in SECTORS])
    assert np.allclose(st.cal["va_real_s"], va_s, rtol=1e-9, atol=1e-6)
    _, out = kernel.step(st, cat, par, {"year": st.year + 1, "frozen": True})
    assert np.allclose(out["va_real_s"], va_s, rtol=1e-8, atol=1e-6)
    assert np.allclose(out["emp_s"], emp_s, rtol=1e-8, atol=1e-6)


def test_base_inputs_are_a_steady_state(base):
    par, cat, st, _ = base
    st1, _ = kernel.step(st, cat, par, {"year": st.year + 1, "frozen": True})
    assert np.allclose(st1.p, 1.0, atol=1e-9)
    assert st1.capacity().sum() == pytest.approx(st.capacity().sum(), rel=1e-9)


def test_frozen_twin_never_switches(base):
    par, cat, st, _ = base
    s = st
    for y in range(1959, 1975):
        s, out = kernel.step(s, cat, par, {"year": y, "frozen": True, "hh_growth": {"all": 1.03 ** (y - 1958)}})
        assert out["conversions"] == []
    assert set(np.unique(s.est["tech"])) <= set(st.cal["base_t"].tolist())


def test_land_goods_grow_only_with_area(base):
    par, cat, st, _ = base
    s = st
    paddy = cat.gi("paddy")
    c0 = st.capacity()[st.est["good"] == paddy].sum()
    for y in range(1959, 1969):
        s, _ = kernel.step(s, cat, par, {"year": y, "frozen": True, "hh_growth": {"all": 1.08 ** (y - 1958)}, "wage_index": 0.9})
    c1 = s.capacity()[s.est["good"] == paddy].sum()
    assert c1 <= c0 * (1 + par["land_goods"]["paddy"]) ** 10 + 1e-6


def test_militancy_slows_labour_saving_switches(base):
    par, cat, st, _ = base
    def share(mil):
        s = st
        m = np.zeros(len(SECTORS)); m[SECTORS.index("cashew")] = mil
        for y in range(1959, 1966):                    # unions delay; the diffusion cap (A-PD-35) later binds both paths
            s, out = kernel.step(s, cat, par, {"year": y, "militancy": m, "wage_index": 1.04 ** (y - 1958), "p_border": 1.03 ** (y - 1958)})
        g = cat.gi("cashew_kernel")
        e = s.est
        cap = s.capacity()
        mine = e["good"] == g
        base_t = cat.ti("cashew_kernel.base")
        return 1 - cap[mine & (e["tech"] == base_t)].sum() / cap[mine].sum()
    assert share(1.0) < share(0.0)


def test_save_load_roundtrip(base, tmp_path):
    par, cat, st, _ = base
    s1, _ = kernel.step(st, cat, par, {"year": 1959})
    s1.save(tmp_path / "s.json")
    s2 = ProdState.load(tmp_path / "s.json")
    a, _ = kernel.step(s1, cat, par, {"year": 1960})
    b, _ = kernel.step(s2, cat, par, {"year": 1960})
    assert np.allclose(a.capacity(), b.capacity())
    assert np.allclose(a.p, b.p)


def test_world_inputs_from_econ_year(base):
    from kerala_sim.world.engines.prod import world_inputs
    _, _, _, y = base
    b = {**y, "_real_index": 1.0}
    inp = world_inputs({**y, "year": 1959, "_real_index": 1.04}, b, None, {"by_sector": {"cashew": 0.12}, "strike_risk": {"coconut_coir": 1.0}}, {"shortfall": 0.1}, "sovereign")
    assert inp["hh_growth"]["all"] == pytest.approx(1.04)
    assert inp["militancy"][SECTORS.index("coconut_coir")] == 1.0
    assert inp["power_ok"] == pytest.approx(0.9)


def test_taluks_add_back_to_divisions_and_clusters_land(base):
    from kerala_sim.prod import taluks
    par, cat, st, _ = base
    _, out = kernel.step(st.copy(), cat, par, {"year": st.year + 1, "mode": "sovereign"})
    tm = taluks.TalukMap(cat, par, st.year + 1)
    for k in ("q_dg", "emp_dg", "va_dg"):
        x = tm.downscale(out[k])
        for r in range(4):
            assert np.allclose(x[tm.reg == r].sum(axis=0), out[k][r])
    f = tm.frame(out)
    dist = tm.taluks.set_index("taluk_id").district
    assert dist[f["coir_mats"].idxmax()] == "Alappuzha"
    assert dist[f["cashew_kernel"].idxmax()] == "Kollam"


def test_diffusion_caps_a_technique_chain_and_children_wait_for_parents(base):
    par, cat, st, _ = base
    fy = cat.first_year("real", par)
    hyv, tiller = cat.ti("paddy.hyv"), cat.ti("paddy.power_tiller")
    assert fy[tiller] >= fy[hyv]                                   # a tiller on HYV land cannot come before HYV
    s = st.copy()
    year = int(fy[hyv]) + 2
    s.year = year - 1
    _, out = kernel.step(s, cat, par, {"year": year, "mode": "real", "wage_index": 3.0})
    fam = [k for k in range(cat.T) if hyv in cat.ancestors[k]]
    held = sum(out["tech_share"].get(cat.tech_ids[k], 0.0) for k in fam)
    assert held <= kernel.diffusion_cap(cat, par, year, "real")[hyv] + 1e-9


def test_kerala_first_year_caps_india_first_year():
    par = catalog.load_params()
    cat = catalog.load(par)
    assert cat.first_year("real", par)[cat.ti("fish_frozen.freeze_plant")] == 1963


def test_a_sector_absent_at_the_base_enters_when_econ_gives_it_value_added(base):
    par, cat, st, _ = base
    j = SECTORS.index("it_business")
    assert st.cal["va_s"][j] == 0
    es = {"va_real": np.where(np.arange(len(SECTORS)) == j, 50.0, 0.0), "workers": np.where(np.arange(len(SECTORS)) == j, 5.0, 0.0),
          "beta": np.full(len(SECTORS), 0.6), "p_level": 1.0}
    st1, out = kernel.step(st.copy(), cat, par, {"year": st.year + 1, "mode": "sovereign", "econ_sector": es})
    assert set(out["entered"]) == {"software", "business_services"}
    assert abs(out["va_real_s"][j] - 50.0) < 1.0 and abs(out["emp_s"][j] - 5.0) < 0.2
    st2, out2 = kernel.step(st1, cat, par, {"year": st.year + 2, "mode": "sovereign", "econ_sector": es})
    assert out2["entered"] == [] and abs(out2["va_real_s"][j] - 50.0) < 2.0       # steady after entry


def test_named_works_match_their_staff_and_sit_in_their_taluk(base):
    from kerala_sim.prod import taluks
    par, cat, st, _ = base
    for c in st.cal["works_check"]:
        assert 0.88 * c["workers_source"] <= c["workers_model"] <= c["workers_source"] + 1     # works_cap 0.9 leaves small units
    k = st.cal
    for g, n in par["labour_targets_1958"].items():                                           # A-PD-39
        j = cat.gi(g)
        assert abs(k["q0"][j] * k["lab_unit"][cat.sector_of[j]] * k["lab_int"][j] * 1000.0 - n) <= 0.01 * n + 1
    _, out = kernel.step(st.copy(), cat, par, {"year": st.year + 1, "mode": "sovereign"})
    assert "fact" in out["works"]
    tm = taluks.TalukMap(cat, par, st.year + 1)
    q, _, _ = tm.split(out, st.cal["works"])
    j = cat.gi("aluminium")
    top = tm.taluks.taluk.iloc[int(np.argmax(q[:, j]))]
    assert top == "Aluva"
    assert np.isclose(q.sum(axis=0)[j], out["q_dg"][:4, j].sum())


def test_commission_and_close_named_works(base):
    par, cat, st, _ = base
    w = {"work_id": "test_refinery", "good": "petroleum", "division": "travancore", "owner": "state", "capacity": 500.0,
         "taluk": "Kanayannur"}
    st1, out = kernel.step(st.copy(), cat, par, {"year": st.year + 1, "mode": "sovereign", "commission": [w]})
    assert "test_refinery" in st1.est["name"] and out["works"]["test_refinery"]["q"] > 0
    st2, out2 = kernel.step(st1, cat, par, {"year": st.year + 2, "mode": "sovereign", "close": ["test_refinery"]})
    assert out2["works"]["test_refinery"]["q"] == 0
