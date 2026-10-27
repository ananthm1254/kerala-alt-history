"""T-0061: the network kit (symmetry, a road built shortens the trip), the rice wedges (state price level unchanged), the sensitivity to A-TT-3 to A-TT-6, and the engine in 1952."""
import copy

import pytest

from kerala_sim.world.engines import transport as T
from kerala_sim.world.kits import network as nw

CFG = T.config()
EDGES = nw.load_edges()


def test_matrix_is_symmetric_and_connected():
    h = nw.times(EDGES, CFG)
    nodes = list(CFG["nodes"])
    for a in nodes:
        assert a in h and h[a][a] == 0.0
        for b in nodes:
            assert b in h[a], (a, b)
            assert h[a][b] == pytest.approx(h[b][a], rel=1e-9)
    assert h["Trivandrum"]["Mangalore"] > h["Trivandrum"]["Ernakulam"] > h["Trivandrum"]["Quilon"] > 0.0


def test_rail_speeds_come_from_the_1948_bradshaw_rows():
    rails = {(e["a"], e["b"]): e["kmh"] for e in EDGES if e["mode"] == "rail" and e["kmh"]}
    assert rails[("Trivandrum", "Quilon")] == pytest.approx(16.4 * 1.609344, abs=0.1)        # 16.4 mph, R-B-TT2 2b [S]
    assert rails[("Shoranur", "Calicut")] == pytest.approx(21.6 * 1.609344, abs=0.2)
    assert rails[("Calicut", "Cannanore")] == pytest.approx(22.4 * 1.609344, abs=0.2)
    assert not any(e["mode"] == "rail" and {e["a"], e["b"]} == {"Quilon", "Ernakulam"} for e in EDGES)   # not open in 1951


def test_a_road_built_shortens_the_trip_and_faster_roads_do_too():
    base = nw.times(EDGES, CFG)["Palghat"]["Ernakulam"]
    built = nw.times(nw.with_project(EDGES, "Palghat", "Ernakulam", 90.0), CFG)["Palghat"]["Ernakulam"]
    assert built < base
    fast = nw.times(EDGES, T.scaled_cfg(CFG, 1.2))["Palghat"]["Ernakulam"]
    assert fast < base


def test_wedge_mean_is_one_so_the_state_price_level_is_unchanged():
    raw, wedge, w = T.rice_wedges(CFG, EDGES)
    assert sum(w[n] * wedge[n] for n in wedge) == pytest.approx(1.0, abs=1e-12)
    assert raw[CFG["port"]] == pytest.approx(1.0) and all(v >= 1.0 for v in raw.values())
    assert sum(w.values()) == pytest.approx(1.0)


def test_zero_freight_gives_zero_spread():
    c = copy.deepcopy(CFG)
    c["freight_rs_ton_mile"] = {k: 0.0 for k in c["freight_rs_ton_mile"]}
    _, wedge, _ = T.rice_wedges(c, EDGES)
    assert max(wedge.values()) == pytest.approx(1.0) and min(wedge.values()) == pytest.approx(1.0)


def spread(c):
    _, wedge, _ = T.rice_wedges(c, EDGES)
    return max(wedge.values()) / min(wedge.values()) - 1.0


def test_sensitivity_of_the_rice_spread_to_the_freight_rates_is_ordered(capsys):
    """The weight each assumption carries (reported in collab/reports/T-0061.md): one rate at a time at its low and high end."""
    base = spread(CFG)
    out = {"central": base}
    for k, (lo, hi) in CFG["freight_ranges"].items():
        for tag, v in (("low", lo), ("high", hi)):
            c = copy.deepcopy(CFG)
            c["freight_rs_ton_mile"][k] = v
            out[f"{k}_{tag}"] = spread(c)
        assert out[f"{k}_low"] <= base + 1e-12 and base <= out[f"{k}_high"] + 1e-12
    print("SENSITIVITY", {k: round(100 * v, 3) for k, v in out.items()})
    assert 0.0 < base < 0.10                                                    # percent-scale spread; the freight cost is small against a Rs 476 tonne


def test_speeds_move_the_times_not_the_wedges_and_a_range_is_ordered():
    h0 = nw.times(EDGES, CFG)["Trivandrum"]["Mangalore"]
    lo, hi = [], []
    for mode, name in (("road", "bus"), ("waterway", "launch")):
        for lim, bucket in ((CFG["ranges_kmh"][mode][name][0], lo), (CFG["ranges_kmh"][mode][name][1], hi)):
            c = copy.deepcopy(CFG)
            c["speeds_kmh"][mode][name] = float(lim)
            bucket.append(nw.times(EDGES, c)["Trivandrum"]["Mangalore"])
    assert max(hi) <= h0 + 1e-9 and min(lo) >= h0 - 1e-9
    print("TIME RANGE Trivandrum-Mangalore h", round(h0, 2), "low-speed", [round(x, 2) for x in lo], "high-speed", [round(x, 2) for x in hi])


def test_engine_in_a_1952_world_publishes_the_matrix_and_wedges():
    import sys
    from kerala_sim import paths
    sys.path.insert(0, str(paths.SIM / "tests" / "channels"))
    from _plant import world_before_june
    w = world_before_june()
    m, p = w.state["transport"]["matrix"], w.state["transport"]["prices"]
    assert m["label"] == "1952-01" and p["label"] == "1952-01"
    assert m["road_speed_mult"] == pytest.approx(1.0, abs=0.01)
    assert sum(p["weights"][n] * p["wedge"][n] for n in p["wedge"]) == pytest.approx(1.0, abs=1e-4)
    assert w.mode_of("transport", 1951) == "off" and w.mode_of("transport", 1952) == "native"
