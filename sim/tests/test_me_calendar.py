"""The Malayalam Era calendar (T-0080): published anchors, round trips, month lengths, legacy labels."""
import csv
import datetime as dt

import pytest

from kerala_sim import me_calendar as mc
from kerala_sim.paths import ROOT
from kerala_sim.world import events

ANCHORS = ROOT / "sim" / "data" / "me_calendar_anchors.csv"


def anchors(status):
    with open(ANCHORS, newline="", encoding="utf-8") as fh:
        return [r for r in csv.DictReader(fh) if r["status"] == status]


@pytest.mark.parametrize("row", anchors("ok") + anchors("unfetched"), ids=lambda r: r["gregorian"])
def test_published_anchors(row):
    me = mc.to_me(row["gregorian"])
    assert (me.year, me.month, me.day) == (int(row["me_year"]), int(row["month"]), int(row["day"]))


def test_source_mismatches_are_still_listed():
    # 2018: the source gives 15 April; the model's sankranti (08:05 IST on 14 April) puts Medam 1 on the 14th, as
    # the same source does for 2022 (08:42). Kept as a logged mismatch, not tuned away.
    rows = anchors("source_mismatch")
    assert rows and all(mc.to_me(r["gregorian"]).day != int(r["day"]) for r in rows)


def test_round_trip_1900_2030():
    d = dt.date(1900, 1, 1)
    while d < dt.date(2031, 1, 1):
        m = mc.to_me(d)
        assert mc.from_me(m.year, m.month, m.day) == d
        d += dt.timedelta(days=1)


def test_month_and_year_lengths():
    for y in range(1076, 1206):
        lengths = [mc.month_length(y, m) for m in range(1, 13)]
        assert all(29 <= n <= 32 for n in lengths), (y, lengths)
        assert sum(lengths) in (365, 366), (y, sum(lengths))


def test_chingam_1_in_mid_august():
    for g in range(1900, 2031):
        c = mc.chingam_1(g)
        assert c.month == 8 and 15 <= c.day <= 19, (g, c)


def test_fiscal_label_matches_legacy():
    assert all(mc.fiscal_label(y) == f"ME {y - 824}" for y in range(1757, 2026))


def test_formats():
    assert mc.dual("1951-09-25") == "25 September 1951 (9 Kanni 1127)"
    assert mc.dual("1951-09-25", "ml") == "1951 സെപ്റ്റംബർ 25 (1127 കന്നി 9)"
    assert mc.span(1951, 9) == "1127 Chingam–Kanni"
    assert mc.span(1951, 8) == "1126 Karkidakam–1127 Chingam"


def test_event_display_helper():
    ev = {"id": "x", "kind": "k", "source": "s", "date": {"y": 1936, "m": 11, "day": 12}}
    assert events.me_date(ev) == "27 Thulam 1112"
    assert events.me_date({"date": {}}) is None


def test_out_of_range():
    with pytest.raises(ValueError):
        mc.chingam_1(1600)
