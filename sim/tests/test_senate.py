from kerala_sim.legislature import senate as S


def test_stv_fills_seats_and_is_proportional():
    C = S.load()
    pos = {"a": [0, 0], "b": [1, 0], "c": [0.2, 0.1], "d": [1, 1]}
    for n in (16, 4, 11, 4):
        r = S.stv_count({"a": .4, "b": .3, "c": .2, "d": .1}, pos, n, C)
        assert sum(r.values()) == n
    r = S.stv_count({"a": .4, "b": .3, "c": .2, "d": .1}, pos, 18, C)
    assert r["a"] > r["b"] > r["d"]


def test_class_sizes_half():
    C = S.load()
    cs = S.class_sizes(C)                                  # 35 elected seats (user 2026-11-03): T16 M11 C4 Ca4
    assert sum(C["seats"].values()) == 35 and C["nominated"] == 15
    assert all(cs[d] in (C["seats"][d] // 2, C["seats"][d] // 2 + 1) for d in cs)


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
    assert len(leg.house.council) == 50                                   # 35 elected + 15 nominated (user 2026-11-03)
    noms = [m for m in leg.senate["members"] if m.get("kind") == "nominee"]
    assert len(noms) == 15 and len({m["party"] for m in noms}) == 1 and noms[0]["party"] in leg.house.gov
    names = [m.get("name") for m in leg.senate["members"]]
    assert all(names) and len(set(names)) == 50                          # A-SN10: every senator is a named person
    short = sum(S.class_sizes(S.load()).values()) + S.load()["nominated_short"]
    assert sum(1 for m in leg.senate["members"] if m["term_end"] == "1956-03") == short


def test_senate_conventions_1953():
    """A-SN8 (user 2026-11-03): in 1953 the Senate passes money and routine bills without a division; only contested bills are voted."""
    from kerala_sim import paths
    from kerala_sim.world import steer as ST
    from kerala_sim.world.canon import CanonSource
    from kerala_sim.world.contract import Tick, labels
    from kerala_sim.world.runner import step_month
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1953.yaml", 1953), 1953)
    src = CanonSource()
    for lbl in labels("1953-01", "1953-12"):
        step_month(w, Tick(int(lbl[:4]), int(lbl[5:])), canon_source=src)
    leg = w.by_key["legislature"].leg
    seen = {"convention": 0, "voted": 0}
    for b in leg.bills.values():
        for h in getattr(b, "history", []):
            if h.get("stage") != "council" or h.get("iso", "") < "1953-03-01":
                continue
            if h["text"] == "Senate: passed without a division":
                assert b.is_money() or b.routine
                seen["convention"] += 1
            elif "Senate" in h["text"]:
                assert not (b.is_money() or b.routine) or b.kind == "constitutional"
                seen["voted"] += 1
    assert seen["convention"] > 0
