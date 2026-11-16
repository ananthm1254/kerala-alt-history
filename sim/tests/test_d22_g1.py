"""D22 G1 (T-0134): the owner and entity register."""
from __future__ import annotations

import numpy as np
import pytest
import yaml

from kerala_sim import paths
from kerala_sim.world import register as rg
from kerala_sim.world import register_opening as ro

W1958 = "world-1958-01_1958-12-steer-s1958/world_approved"
HAVE_FIRMS = (ro.FIRMS_RUN / "sectors.json").is_file()


def pyramid() -> rg.Register:
    """family -> 60% of H -> 50% of M -> 40% of O; public holds the rest."""
    r = rg.Register()
    r.add_owner({"id": "family:x", "class": "kerala_private"})
    r.add_owner({"id": "public:kerala", "class": "public"})
    for e, listed in (("H", False), ("M", True), ("O", True)):
        r.add_entity({"id": e, "kind": "company", "sector": "textiles", "capital": 100.0, "listed": listed})
    L = lambda s, d, x: r.add_link({"type": "holds", "src": s, "dst": d, "share": x, "from": "1950-01", "source": "test"})  # noqa: E731
    L("family:x", "H", 0.6); L("public:kerala", "H", 0.4)
    L("H", "M", 0.5); L("public:kerala", "M", 0.5)
    L("M", "O", 0.4); L("public:kerala", "O", 0.6)
    return r


def test_integrated_ownership_on_a_three_level_pyramid():
    an = rg.analyse(pyramid(), "1959-01")
    o, e, U = an["owners"], an["entities"], an["U"]
    fx = o.index("family:x")
    assert U[fx, e.index("H")] == pytest.approx(0.6)
    assert U[fx, e.index("M")] == pytest.approx(0.30)
    assert U[fx, e.index("O")] == pytest.approx(0.12)
    # public: 0.4 + 0.4*... the columns of U sum to 1 when every share is held
    assert U.sum(axis=0) == pytest.approx(np.ones(3))


def test_weakest_link_control_and_wedge():
    an = rg.analyse(pyramid(), "1959-01")
    for e in ("H", "M", "O"):
        assert an["controller"][e]["by"] == "family:x"
    assert an["controller"]["O"]["rights"] == pytest.approx(0.4)          # min(0.5, 0.4) along the chain
    assert an["wedge"]["O"] == pytest.approx(0.4 - 0.12)
    # raise the listed threshold above 0.4: O is no longer controlled
    an2 = rg.analyse(pyramid(), "1959-01", threshold_listed=0.45)
    assert an2["controller"]["O"]["by"] is None and an2["controller"]["M"]["by"] == "family:x"


def test_managing_agency_controls_unless_an_owner_has_a_majority():
    r = pyramid()
    r.add_owner({"id": "foreign:agent", "class": "foreign_sterling"})
    r.add_link({"type": "manages", "src": "foreign:agent", "dst": "O", "from": "1950-01", "source": "test"})
    r.add_link({"type": "manages", "src": "foreign:agent", "dst": "H", "from": "1950-01", "source": "test"})
    an = rg.analyse(r, "1959-01")
    assert an["controller"]["O"]["by"] == "foreign:agent" and an["controller"]["O"]["via"] == "managing agency"
    assert an["wedge"]["O"] == pytest.approx(1.0)                          # control by contract, no cash-flow rights
    assert an["controller"]["H"]["by"] == "family:x"                       # 0.6 is a majority: the agency yields


def test_public_never_controls():
    r = rg.Register()
    r.add_owner({"id": "public:kerala", "class": "public"})
    r.add_entity({"id": "E", "kind": "company", "sector": "tiles", "capital": 1.0})
    r.add_link({"type": "holds", "src": "public:kerala", "dst": "E", "share": 1.0, "from": "1950-01", "source": "t"})
    assert rg.analyse(r, "1959-01")["controller"]["E"]["by"] is None


def test_a_cycle_that_does_not_converge_is_refused():
    A = np.array([[0.0, 1.0], [1.0, 0.0]])
    with pytest.raises(ValueError):
        rg.integrated(np.zeros((1, 2)), A)
    A2 = np.array([[0.0, 0.3], [0.3, 0.0]])                                # a converging cross-holding is fine
    U = rg.integrated(np.array([[0.7, 0.7]]), A2)
    assert U[0, 0] == pytest.approx(1.0) and U[0, 1] == pytest.approx(1.0)


def test_links_are_append_only():
    r = pyramid()
    n = len(r.links)
    r.change_holding("family:x", "H", 0.7, "1960-01", source="test")
    assert len(r.links) == n + 1
    old = [ln for ln in r.links if ln["src"] == "family:x" and ln["dst"] == "H"]
    assert old[0]["to"] == "1960-01" and old[0]["share"] == 0.6 and old[1]["share"] == 0.7
    with pytest.raises(ValueError):
        r.close_link(r.links.index(old[0]), "1961-01")
    assert rg.analyse(r, "1959-06")["U"][0, 0] == pytest.approx(0.6)       # history is kept: 1959 still reads 0.6


def test_every_opening_row_has_a_source_or_an_assumption():
    spec = yaml.safe_load(ro.OPENING_PATH.read_text(encoding="utf-8"))
    for sec in ("owners", "entities", "links", "group_map"):
        for row in spec[sec]:
            assert row.get("source") or row.get("assumption"), (sec, row)


@pytest.mark.skipif(not HAVE_FIRMS, reason="the approved firms run is not in this checkout")
def test_canon_1947_shares_carried_by_the_firms_block():
    s = ro.shares_1947()
    assert round(s["state"], 3) == 0.535 and round(s["kerala"], 3) == 0.233 and round(s["european"], 3) == 0.165
    assert round(s["top5"], 2) == 0.12                                     # canon: the top five hold 12% of modern capital


@pytest.mark.skipif(not HAVE_FIRMS, reason="the approved firms run is not in this checkout")
def test_opening_reproduces_canon_shares_and_sums():
    op = ro.build()
    reg = op["register"]
    an = rg.analyse(reg, "1959-01")
    o, e, U = an["owners"], an["entities"], an["U"]
    u = lambda own, ent: U[o.index(own), e.index(ent)]                    # noqa: E731
    assert u("state:kerala", "firm:fact") == pytest.approx(0.51) and u("group:seshasayee", "firm:fact") == pytest.approx(0.49)
    assert u("state:kerala", "firm:ksm") == pytest.approx(0.60) and u("foreign:london-cosmopolitan", "firm:ksm") == pytest.approx(0.40)
    assert u("state:kerala", "firm:travancore-titanium") == pytest.approx(0.52)
    assert u("state:kerala", "bank:kib") == pytest.approx(1.0)
    assert an["controller"]["bank:tnb"]["by"] == "group:kandathil"
    assert an["controller"]["bank:meenachil"]["by"] == "group:meenachil"
    assert an["controller"]["firm:aluva-tyre"]["by"] == "group:kandathil"
    assert an["controller"]["firm:punalur-paper"]["by"] == "state:kerala"   # through KIRI
    # the five canon houses are the five largest saved groups
    houses = {reg.owners[x]["firms_id"]: x for x in reg.owners if reg.owners[x].get("firms_id") is not None}
    assert [houses[i] for i in (4, 3, 9, 2, 1)] == ["group:kandathil", "group:meenachil", "group:thrissur", "group:vanchinad", "group:venad"]
    # entities + bins = carried + offsets, by sector, within 1e-6 (A-FS-1 for capital); bins never negative
    tot = ro.sector_totals(op)
    for s, row in op["carried"].items():
        want = sum(row.values()) + sum(op["offsets"].get(s, {}).values())
        assert tot[s] == pytest.approx(want, abs=1e-6), s
        assert min(op["bins"][s].values()) >= -1e-9
    # every prod work has exactly one operator
    works = [ln["dst"] for ln in reg.valid("1959-01", "operates")]
    import csv
    ids = [r["work_id"] for r in csv.DictReader(open(paths.SIM / "params" / "prod" / "works.csv", encoding="utf-8"))]
    assert sorted(works) == sorted(f"work:{i}" for i in ids)


@pytest.mark.skipif(not HAVE_FIRMS, reason="the approved firms run is not in this checkout")
@pytest.mark.parametrize("scale", [3.5 * 1.2, 5.0 * 2.0])
def test_bins_stay_non_negative_across_the_scale_band(scale):
    op = ro.build(scale=scale)
    for s, row in op["bins"].items():
        assert min(row.values()) >= -1e-9


@pytest.mark.skipif(not (paths.RUNS / W1958).is_dir(), reason="the approved 1958 World is not in this checkout")
def test_register_published_in_a_1959_world_run():
    from kerala_sim.world.modes import Modes
    from kerala_sim.world.registry import load_engines
    from kerala_sim.world.runner import run
    from kerala_sim.world.state import World
    engines = [e for e in load_engines(paths.SIM / "params" / "engines.yaml") if e.key != "worldtrade"]
    w = World.load(paths.RUNS / W1958, engines=engines, modes=Modes.from_yaml(paths.SIM / "params" / "world_modes.yaml"))
    run(w, "1959-01", "1959-02")
    assert not w.halt
    reg = w.state["finance"]["register"]
    assert reg["label"] == "1959-01" and reg["controller"]["firm:fact"]["by"] == "state:kerala"
    c = reg["concentration"]
    assert 0.10 < c["top_owned"][5] < 0.20 and 0.45 < c["share_by_class"]["state"] < 0.56
