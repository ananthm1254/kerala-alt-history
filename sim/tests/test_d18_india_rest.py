"""D18 part A: India without Kerala adds up (V1 for India): twin + rest = India in every row; grades are the weaker
of the two parts; the build reports twin shares outside [0, 1] rather than clipping them."""
import importlib.util

from kerala_sim.paths import SIM
from kerala_sim.world import twin

spec = importlib.util.spec_from_file_location("build_india_rest", SIM / "data" / "build_india_rest.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)


def test_rest_adds_up_and_grades():
    d, problems = B.build()
    assert len(d) > 500 and {"population", "gdp_current", "remittances", "rubber_output"} <= set(d.series)
    assert ((d.twin + d.rest - d.india).abs() <= 1e-9 * d.india.abs().clip(lower=1)).all()
    assert B.weaker("A", "E") == "E" and B.weaker("B", "C") == "C"
    assert all("outside [0, 1]" in p or "basis" in p for p in problems)


def test_reader_matches_the_file():
    r = twin.india_rest("population", 1971)
    assert r is not None and 0.03 < r["twin_share"] < 0.06 and abs(r["twin"] + r["rest"] - r["india"]) < 1
