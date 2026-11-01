from kerala_sim import paths
from kerala_sim.world import steer as ST
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick, labels
from kerala_sim.world.kits.negotiate import load
from kerala_sim.world.runner import step_month


def test_seven_menus_sum_to_one_and_resolve():
    mf = load(1952, folder=None)
    assert len(mf.menus) == 7
    for m in mf.menus:
        assert abs(sum(m.options.values()) - 1.0) < 1e-9, m.key
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1952.yaml", 1952), 1952)
    src = CanonSource()
    for lbl in labels("1952-01", "1952-10"):
        step_month(w, Tick(int(lbl[:4]), int(lbl[5:])), canon_source=src)
    out = w.by_key["negotiations"].outcomes
    for k in ("us_technical", "burma_rice_1952", "ioc", "siam_rice_1952", "pakistan_legation", "japan_trade", "mahe_1952"):
        assert k in out, k
