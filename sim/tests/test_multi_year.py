"""T-0108 step 3: the five-year check (tools/multi_year.py). One seed always (no drift without a cause); five seeds when KSIM_SLOW=1."""
import os
import sys

import pytest

from kerala_sim import paths

sys.path.insert(0, str(paths.ROOT / "tools"))
import multi_year as MY  # noqa: E402

W1955 = "world-1955-01_1955-12-steer-s1955/world_approved"
HAVE = (paths.RUNS / W1955).is_dir() and MY.STEER.is_file()


def _check(tab: dict) -> None:
    assert sorted(tab) == [1956, 1957, 1958, 1959, 1960]
    for y, r in tab.items():
        assert -5 < r["real_growth_pct"] < 10, (y, "growth")
        assert 1.0 < r["cover_dec"] < 40.0 and r["cover_ni_dec"] < 40.0, (y, "cover")
        assert r["deposits_lakh"] > 0 and r["notes_lakh"] > 0, (y, "deposits and notes stay positive")
        assert r["debt_gdp"] < 30.0, (y, "debt")
        assert 10 < r["money_gdp"] < 35, (y, "money over GDP")
        assert r["dep_swing_pct"] < 40.0, (y, "deposit swing")
        assert 12 <= r["exports_gdp"] + r["imports_gdp"] <= 60 and abs(r["exports_gdp"] - r["imports_gdp"]) < 6, (y, "trade")
    assert tab[1956]["dep_swing_pct"] < 15.0                          # T-0108 step 2


@pytest.mark.skipif(not HAVE, reason="needs the approved 1955 World and the scratch 1956 steering file")
def test_five_years_one_seed_do_not_drift():
    res = [MY.run_arm((str(MY.STEER), str(paths.RUNS / W1955), 1956, "1960-12", str(paths.RUNS), None))]
    assert res[0]["halt"] is None
    _check(MY.table(res))


@pytest.mark.skipif(not HAVE or not os.environ.get("KSIM_SLOW"), reason="slow: set KSIM_SLOW=1")
def test_five_years_five_seeds():
    res = MY.run(5)
    assert not [r["halt"] for r in res if r["halt"]]
    _check(MY.table(res))
