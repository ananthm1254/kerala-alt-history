from kerala_sim.legislature import senate as S


def test_stv_fills_seats_and_is_proportional():
    C = S.load()
    pos = {"a": [0, 0], "b": [1, 0], "c": [0.2, 0.1], "d": [1, 1]}
    for n in (18, 5, 13, 4):
        r = S.stv_count({"a": .4, "b": .3, "c": .2, "d": .1}, pos, n, C)
        assert sum(r.values()) == n
    r = S.stv_count({"a": .4, "b": .3, "c": .2, "d": .1}, pos, 18, C)
    assert r["a"] > r["b"] > r["d"]


def test_class_sizes_half():
    C = S.load()
    assert sum(S.class_sizes(C).values()) == 20
    assert sum(C["seats"].values()) == 40


def test_senate_runs_in_world():
    from kerala_sim import paths
    from kerala_sim.world import steer as ST
    from kerala_sim.world.canon import CanonSource
    from kerala_sim.world.contract import Tick, labels
    from kerala_sim.world.runner import step_month
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1952.yaml", 1952), 1952)
    src = CanonSource()
    for lbl in labels("1952-01", "1953-03"):
        step_month(w, Tick(int(lbl[:4]), int(lbl[5:])), canon_source=src)
        if lbl < "1953-03":
            assert getattr(w.by_key["legislature"].leg, "senate", None) is None
    leg = w.by_key["legislature"].leg
    assert leg.house.council_mode == "senate"
    assert len(leg.house.council) == 40
    assert sum(1 for m in leg.senate["members"] if m["term_end"] == "1956-03") == 20
