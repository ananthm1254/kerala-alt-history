"""C2 abkari (sim/design/D32-alcohol-tobacco.md): the pure month (engines/abkari.month_model) on base data, the switches (params/abkari.yaml
`links`, all off by default) and the levers."""
import copy

import pytest

from kerala_sim.world.engines import abkari

DIVS = ["travancore", "cochin", "malabar", "canara", "islands"]
PERSONS = {"travancore": 6.0e6, "cochin": 1.6e6, "malabar": 5.0e6, "canara": 1.5e6, "islands": 2.0e4}


def _st(p):
    bases = abkari.division_base(p, PERSONS)
    st = {"bases": bases, "alc0": {d: 10.0 for d in DIVS}, "tob0": {d: 20.0 for d in DIVS}, "auction": {},
          "arrack_pg0": sum(float(b.get("arrack_pg", 0.0)) for b in bases.values()) / 12.0}
    for d in DIVS:
        st["auction"][d] = {"dry": 0.0, "rental_year": float(bases[d].get("rental_lakh", 0.0))}
    return st


def _inp(alc=10.0, tob=20.0, prohib=0.0, draw=(1.0, 0.0)):
    return {"label": "1959-06", "alc": {d: alc for d in DIVS}, "tob": {d: tob for d in DIVS}, "cpi_rel": 1.0, "prohibition": prohib,
            "persons": PERSONS, "hooch_draw": draw}


def test_every_switch_is_off_by_default():
    for name, v in abkari.base()["links"].items():
        assert int(v["live_from"]) == 9999, name
        assert not abkari.live(None, name, "2020-01")
        assert abkari.read(None, "2020-01", name) is None


def test_levers_mirror_the_file():
    from kerala_sim.world.params_tree import ParamTree
    t = ParamTree.load()

    def walk(pre, x):
        if isinstance(x, dict):
            for k, v in x.items():
                yield from walk(pre + [k], v)
        elif not isinstance(x, list):
            yield "abkari." + ".".join(pre), x
    for path, v in walk([], abkari.base()):
        assert t.has(path), path
        assert t.params[path].default == v, path


def test_base_year_reproduces_the_sources():
    p = abkari.base()
    out = abkari.month_model(p, _st(p), _inp())
    tv = out["by_division"]["travancore"]
    b = p["base"]["travancore"]
    wet = 1.0 - float(p["illicit_wet"])                     # the wet illicit trade takes its share of licensed sales at base prices
    assert tv["tree_tax"] * 12 == pytest.approx(b["tree_tax_lakh"] * wet, rel=1e-4)
    assert tv["tobacco"] * 12 == pytest.approx(b["tobacco_lakh"], rel=1e-4)
    assert tv["arrack_pg"] * 12 == pytest.approx(b["arrack_pg"] * wet, rel=1e-4)
    assert tv["toddy_shops"] == pytest.approx(b["toddy_shops"])


def test_revenue_is_the_sum_of_its_parts():
    p = abkari.base()
    out = abkari.month_model(p, _st(p), _inp())
    for d, r in out["by_division"].items():
        assert r["revenue"] == pytest.approx(sum(r[k] for k in ("rental", "tree_tax", "arrack_duty", "imfl", "drugs", "tobacco")), abs=1e-3)
    assert out["revenue"] == pytest.approx(sum(r["revenue"] for r in out["by_division"].values()), abs=1e-2)


def test_malabar_and_canara_scale_from_travancore_per_head():
    p = abkari.base()
    b = abkari.division_base(p, PERSONS)
    k = 0.8 * PERSONS["malabar"] / PERSONS["travancore"]
    assert b["malabar"]["rental_lakh"] == pytest.approx(p["base"]["travancore"]["rental_lakh"] * k)
    assert b["islands"]["rental_lakh"] == 0.0


def test_prohibition_ends_licensed_sales_and_raises_illicit():
    p = abkari.base()
    wet = abkari.month_model(p, _st(p), _inp())
    dry = abkari.month_model(p, _st(p), _inp(prohib=1.0))
    for d in DIVS:
        r = dry["by_division"][d]
        assert all(v == 0.0 for v in r["licensed"].values())
        assert r["toddy_shops"] == 0.0 and r["rental"] == 0.0 and r["arrack_duty"] == 0.0
    assert dry["illicit_pg"] > wet["illicit_pg"] > 0
    assert dry["tappers_k"] == 0.0
    assert dry["tobacco"] == pytest.approx(wet["tobacco"])          # tobacco is not prohibited


def test_prohibition_by_division_only_touches_that_division():
    p = copy.deepcopy(abkari.base())
    p["dry"]["malabar"] = 1.0
    out = abkari.month_model(p, _st(p), _inp())
    assert out["by_division"]["malabar"]["licensed"]["toddy"] == 0.0
    assert out["by_division"]["travancore"]["licensed"]["toddy"] > 0.0


def test_a_duty_rise_lowers_licensed_arrack_by_the_elasticity():
    p = copy.deepcopy(abkari.base())
    a = abkari.month_model(p, _st(p), _inp())["by_division"]["travancore"]["licensed"]["arrack"]
    p["duty"]["arrack"] = 2.0
    b = abkari.month_model(p, _st(p), _inp())["by_division"]["travancore"]["licensed"]["arrack"]
    pr = 1.0 + p["duty_share"]["arrack"]
    wet0 = 1 - p["illicit_wet"]
    wet1 = 1 - min(0.5, p["illicit_wet"] * pr ** p["illicit_gap_elasticity"])
    assert b / a == pytest.approx(pr ** p["elasticity"]["arrack"] * wet1 / wet0, rel=1e-4)
    assert b < a


def test_enforcement_lowers_illicit_supply():
    p = copy.deepcopy(abkari.base())
    a = abkari.month_model(p, _st(p), _inp(prohib=1.0))["illicit_pg"]
    p["enforcement"] = 4.0
    b = abkari.month_model(p, _st(p), _inp(prohib=1.0))["illicit_pg"]
    assert b == pytest.approx(a / 2.0, rel=1e-6)                   # elasticity 0.5


def test_tappers_follow_trees():
    p = abkari.base()
    out = abkari.month_model(p, _st(p), _inp())
    trees = sum(r["trees"] for r in out["by_division"].values())
    assert out["tappers_k"] * 1000 == pytest.approx(trees / p["trees_per_tapper"], rel=1e-3)
    half = abkari.month_model(p, _st(p), _inp(alc=5.0))
    assert half["tappers_k"] == pytest.approx(out["tappers_k"] * 0.5 ** -p["elasticity"]["toddy"] * 0.5 ** (1 + p["elasticity"]["toddy"]), rel=1e-3)


def test_hooch_draw():
    p = abkari.base()
    assert abkari.month_model(p, _st(p), _inp(draw=(1.0, 0.0)))["hooch_deaths"] == 0
    out = abkari.month_model(p, _st(p), _inp(draw=(0.0, 0.0)))
    assert out["hooch_deaths"] == p["hooch"]["deaths_median"]
    dry = abkari.month_model(p, _st(p), _inp(prohib=1.0))
    assert dry["hooch_rate"] > out["hooch_rate"]                    # illicit volume weighs three times licensed arrack


def test_rentals_shrink_when_prohibition_widens_after_the_auction():
    p = copy.deepcopy(abkari.base())
    st = _st(p)
    full = abkari.month_model(p, st, _inp())["by_division"]["cochin"]["rental"]
    p["dry"]["cochin"] = 0.5
    half = abkari.month_model(p, st, _inp())["by_division"]["cochin"]["rental"]
    assert half == pytest.approx(full * 0.5)
