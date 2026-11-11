"""T-0104 step 2 (A-FL-4): the budget's foreign service head is posted gov -> row from 1956, nothing before."""
import pytest

from kerala_sim import paths
from kerala_sim.econ import monthly
from kerala_sim.world import steer as S
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.runner import run

W1955 = "world-1955-01_1955-12-steer-s1955/world_approved"
STEER = paths.ROOT / "collab" / "scratch" / "T-0104" / "steer-1956.yaml"


def test_switch_is_1956():
    assert int(monthly.load()["foreign_service_from"]) == 1956


@pytest.mark.skipif(not ((paths.RUNS / W1955).is_dir() and STEER.is_file()), reason="needs the approved 1955 World and the scratch steering file")
def test_foreign_service_posts_in_1956():
    w = S.load_world(S.load_file(STEER), 1956, runs_root=paths.RUNS)
    run(w, "1956-01", "1956-03", canon_source=CanonSource(runs_root=paths.RUNS))
    posts = [p for r in w.history.values() for p in r["posts"] if p.get("ref") == "foreign_service"]
    assert len(posts) == 3 and all(p["frm"] == "gov" and p["to"] == "row" and p["kind"] == "import" for p in posts)
    assert 2.0 < posts[0]["amount_lakh"] < 5.0          # about 36 lakh a year
