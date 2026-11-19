"""I1 infrastructure (sim/design/D33-infrastructure.md): the project kit, the engine's opening against development's power, hydro availability,
proposals in canon and autonomous mode, the import cap and the sanitation index at the opening, and the links (all off by default)."""
import copy

import numpy as np
import pytest

from kerala_sim.world.contract import Tick
from kerala_sim.world.engines import infra
from kerala_sim.world.kits import projects as pk


class _Dev:
    def __init__(self):
        self.history = {}


class FakeWorld:
    def __init__(self, ratio=1.0):
        self.by_key = {"development": _Dev()}
        self.lag = {}
        self.out = {}
        self.ratio = ratio
        self.state = {
            "development.power": {"shortfall": 0.0, "supply_mw": 86.5, "base_load_mw": 55.53, "factor": 1.0},
            "development.irrigation": {"irrigated_acres": 52754.0, "protected_acres": 125000.0, "stabilised_acres": 0.0},
            "~econ.year": {"cpi": 1.16, "gdp_crore": 677.0},
            "~econ_m.sector_month": {"sectors": {s: {"value_lakh": 100.0} for s in ("modern_mfg", "construction_utilities", "plantations", "other_traditional")}},
            "government.budget": {"label": "1959-07", "annual_plan": {"year": 1959, "by_head": {"power": 92.9, "transport": 35.7, "irrigation": 92.9, "housing_other": 36.3}}},
            "population.total": 1.5e7,
        }

    def get(self, key, who):
        if key == "climate.month":
            return {"by_div": {d: {"ratio": self.ratio} for d in ("travancore", "cochin", "malabar", "canara")}}
        if key not in self.state:
            raise KeyError(key)
        return self.state[key]

    def put(self, key, value, who):
        self.out[key] = value


def _tick(y, m):
    return Tick(year=y, month=m)


def _run(w, eng, months, start=(1959, 1)):
    y, m = start
    for _ in range(months):
        w.by_key["development"].history[f"{y}-{m:02d}"] = {"power": {"supply_mw": 86.5, "base_load_mw": 55.53, "need_mw": 13.0, "thermal_mw": 0.0}}
        eng.step(w, _tick(y, m), [], np.random.default_rng(1))
        m += 1
        if m > 12:
            y, m = y + 1, 1


def test_every_link_is_off_by_default():
    for name, v in infra.base()["links"].items():
        assert int(v["live_from"]) == 9999, name
        assert not infra.live(None, name, "2020-01")
        assert infra.read(None, "2020-01", name, "infra.power") is None


def test_levers_mirror_the_file():
    from kerala_sim.world.params_tree import ParamTree
    t = ParamTree.load()

    def walk(pre, x):
        if isinstance(x, dict):
            for k, v in x.items():
                yield from walk(pre + [k], v)
        elif not isinstance(x, list):
            yield "infra." + ".".join(pre), x
    for path, v in walk([], infra.base()):
        assert t.has(path), path


def test_nothing_before_the_shadow_date():
    w, e = FakeWorld(), infra.Infra()
    e.step(w, _tick(1958, 12), [], np.random.default_rng(1))
    assert e.st is None and not w.out


def test_opening_matches_development():
    w, e = FakeWorld(), infra.Infra()
    _run(w, e, 1)
    pw = w.out["infra.power"]
    assert pw["supply_mw"] == pytest.approx(86.5)
    assert pw["shortfall"] == 0.0
    assert pw["base_load_mw"] == pytest.approx(55.53 + 13.0, rel=1e-6)    # opening demand = development's base load + Fund need
    assert w.out["infra.month"]["import_cap_t"] == pytest.approx(60000.0)  # A-IF-16 starts neutral
    assert all(v == pytest.approx(0.30) for v in w.out["infra.water"]["sanitation_index"].values())   # A-IF-17 starts neutral
    assert w.out["infra.irrigation"]["irrigated_acres"] == pytest.approx(52754.0)


def test_a_drought_lowers_hydro():
    wet, dry = FakeWorld(1.0), FakeWorld(0.5)
    e1, e2 = infra.Infra(), infra.Infra()
    _run(wet, e1, 12)
    _run(dry, e2, 12)
    assert dry.out["infra.power"]["firm_mw"] < 0.7 * wet.out["infra.power"]["firm_mw"]
    assert dry.out["infra.power"]["shortfall"] > 0.0


def test_spend_never_exceeds_the_envelope():
    reg = {"a": {"id": "a", "kind": "hydro", "status": "building", "envelope": "generation", "cost_actual": 120.0, "months_actual": 12,
                 "spent": 0.0, "months_built": 0}}
    env = {"generation": 25.0}
    spent = 0.0
    for i in range(24):
        before = env["generation"]
        pk.month(reg, env, f"1960-{i % 12 + 1:02d}")
        assert env["generation"] >= -1e-9
        spent += before - env["generation"]
        env["generation"] += 5.0                       # less than the 10 a month the project needs: it stalls some months
    assert reg["a"]["spent"] == pytest.approx(spent)
    assert reg["a"]["months_built"] < 24


def test_big_hydro_is_a_proposal_small_starts():
    p = infra.base()
    cands = {c["site"]: c for c in pk.candidates_power(p, infra.sites(), {}, 1.0) if c["site"]}
    assert pk.needs_approval(p, cands["idukki_1"], 1.0)
    assert not pk.needs_approval(p, cands["panniar"], 1.0)
    assert "idukki_2" not in cands                     # its gate (Idukki stage 1) is shut


def _proposed(e):
    e.st["reg"]["infra:idukki_1"] = {"id": "infra:idukki_1", "kind": "hydro", "site": "idukki_1", "name": "Idukki", "mw": 390.0, "storage": True,
                                     "cost_lakh": 6000.0, "months": 60, "envelope": "generation", "status": "proposed", "proposed": "1959-07"}


def test_a_proposal_waits_in_canon_mode_and_starts_in_autonomous_mode():
    w, e = FakeWorld(), infra.Infra()
    _run(w, e, 1)
    _proposed(e)
    p = infra.base()
    assert e._decide(w, _tick(1960, 8), p, np.random.default_rng(1)) == []
    assert e.st["reg"]["infra:idukki_1"]["status"] == "proposed"
    pa = copy.deepcopy(p)
    pa["projects"]["origination"]["autonomous"] = 1
    assert e._decide(w, _tick(1960, 6), pa, np.random.default_rng(1)) == []        # 11 months: not yet
    assert len(e._decide(w, _tick(1960, 7), pa, np.random.default_rng(1))) == 1
    assert e.st["reg"]["infra:idukki_1"]["status"] == "building"


def test_the_approve_lever_decides():
    w, e = FakeWorld(), infra.Infra()
    _run(w, e, 1)
    _proposed(e)
    p = copy.deepcopy(infra.base())
    p["projects"]["approve"]["idukki_1"] = 0
    e._decide(w, _tick(1959, 9), p, np.random.default_rng(1))
    assert e.st["reg"]["infra:idukki_1"]["status"] == "rejected"


def test_save_and_load(tmp_path):
    w, e = FakeWorld(), infra.Infra()
    _run(w, e, 3)
    e.save(tmp_path)
    e2 = infra.Infra()
    e2.load(tmp_path)
    assert e2.st["connections"] == pytest.approx(e.st["connections"])
    assert e2.st["env"] == pytest.approx(e.st["env"])
