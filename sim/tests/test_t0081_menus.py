from kerala_sim import paths
from kerala_sim.world import steer as ST
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick, labels
from kerala_sim.world.kits.negotiate import load
from kerala_sim.world.runner import step_month


def test_1953_menus_load_sum_and_resolve():
    mf = load("1953", folder=None)
    assert mf is not None
    assert len(mf.menus) == 8
    keys = [
        "burma_rice_1953",
        "us_technical_1953",
        "siam_rice_1953",
        "cgf",
        "pakistan_legation_1953",
        "mahe_1953",
        "ussr_trade_1953",
        "ioc_recognition_1953",
    ]
    for m in mf.menus:
        assert m.key in keys
        assert abs(sum(m.options.values()) - 1.0) < 1e-9, m.key

    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1953.yaml", 1953), 1953)
    src = CanonSource()
    for lbl in labels("1953-01", "1953-12"):
        step_month(w, Tick(int(lbl[:4]), int(lbl[5:])), canon_source=src)

    out = w.by_key["negotiations"].outcomes
    for k in keys:
        assert k in out, f"Menu {k} not drawn/resolved"
    assert w.state["effects"]["facts"].get("ioc_recognised_month") == "1953-04"
