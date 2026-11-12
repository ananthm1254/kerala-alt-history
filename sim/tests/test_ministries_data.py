"""T-0110: the cited ministry table and the real-world side of the ministry-duration backtest (the simulated side needs a long ensemble: not run)."""
import csv
import datetime as dt

from kerala_sim import paths

P = paths.SIM / "data" / "manual" / "ministers_kerala_1957_2021.csv"


def test_real_ministry_durations():
    rows = list(csv.DictReader(P.open(encoding="utf-8")))
    assert len(rows) == 23 and all(r["source_url"].startswith("https://en.wikipedia.org/") for r in rows)
    d = sorted((dt.date.fromisoformat(r["end"]) - dt.date.fromisoformat(r["start"])).days / 365.25 for r in rows if r["end"])
    assert len(d) == 22
    assert 2.0 < sum(d) / len(d) < 3.0 and 0.0 < d[0] < 0.2 and d[-1] > 5.0         # mean about 2.5 years; the shortest weeks; the longest five years or more
    assert sum(x < 1.0 for x in d) >= 5                                              # many ministries last under a year
