"""V3-201: the dated world-event levers (1962-66) as a list, so the old path can be recovered: strip(levers) removes exactly these dated changes
(the levers' own defaults are neutral), which is the "off" path the bit-identical test compares with the commit before the item."""
from __future__ import annotations

WORLDEV = {
    "aid.scale": ("1965-09", "1966-03", "1966-06", "1967-01"),
    "india.pol_stress": ("1962-11", "1963-04", "1964-06", "1964-12", "1965-09", "1966-04"),
    "india.settle_share": ("1965-10", "1966-06"),
    "india.rupee": ("1966-06",),
    "india.demand": ("1962-11", "1963-04", "1965-08", "1965-11"),
    "health.fp_index": ("1962-01", "1964-01", "1966-01", "1969-01", "1973-01"),            # V3-206: real Kerala family-planning and campaign paths (the old path is the flat 1961 level)
    "health.campaign": ("1962-01",),
}


def strip(levers) -> None:
    for name, labels in WORLDEV.items():
        v = levers.t[name]
        v["changes"] = [c for c in v["changes"] if c["from"] not in labels]
    levers.set("politics.news.world", 0, "1961-12")
