"""T-0113 step 0: the target table (D16 phase 7 A): every row has a measure, bands are ordered, the command prints for the 1956 run and anchors outside a band are findings."""
import pytest

from kerala_sim import paths
from kerala_sim.world import targets as T

RUN = paths.RUNS / "world-1956-01_1956-12-steer-s1956"


def test_rows_are_well_formed():
    rows = T.rows()
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    for r in rows:
        assert r["measure"] in T.MEASURES
        assert r["status"] in ("anchor", "guide")
        lo, hi = r["band"]
        assert lo < hi
        assert r["source"]


def test_empty_state_gives_na_everywhere():
    vals = T.measures({}, None)
    assert set(vals) == {r["id"] for r in T.rows()}
    assert all(v is None for v in vals.values())


def test_verdicts():
    row = {"band": [1.0, 2.0]}
    assert T.verdict(row, None) == "n/a"
    assert T.verdict(row, 1.5) == "in" and T.verdict(row, 0.5) == "below" and T.verdict(row, 2.5) == "above"


@pytest.mark.skipif(not (RUN / "world" / "world.json").is_file(), reason="needs the 1956 steering run")
def test_table_for_the_1956_run():
    state, months, year = T.load_run(RUN)
    assert year == "1956"
    vals = T.measures(state, months)
    assert vals["exports_row_crore"] == pytest.approx(54.02, abs=0.05)        # the run's rest-of-world exports, Rs crore
    assert vals["investment_rate"] == pytest.approx(8.13, abs=0.01)          # the plan's rule, until phase 5 posts investment
    assert vals["money_gdp"] == pytest.approx(23.54, abs=0.05)
    assert T.anchor_findings(RUN) == []
    assert "| Indicator | Sim |" in T.table(vals, year)
