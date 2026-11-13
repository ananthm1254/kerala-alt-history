"""Real-world event table of the world record -> ``world/event.csv``.

    python -I sim/data/build_world_event.py

One row per row of ``sim/calendar/real/*.csv`` (edition, name, host, start, end, checked, notes) and of
``sim/data/india_policies.csv`` (id, date, title, domain, source, note). Those files stay where they are and stay the
source (their loaders keep working); this script only copies them into one table. Nothing is added, merged or
reinterpreted.
Columns: id, date, place, kind, actors, title, source, fate, depends_on, end, note. ``fate`` and ``depends_on`` are
left blank by the calendars; ``depends_on`` is filled from ``world/event_depends.csv`` (phase W5 of D17: id, depends_on, kind, scope, why, source; the
sidecar is the place to edit, a rebuild copies it in). ``fate`` stays blank until an event forks. ``actors`` is blank (the calendars name no actors apart from the host in
``place``). ``kind`` is set by the calendar file (below) or, for the policies, by their ``domain``.
``id`` is ``<series>:<edition>`` for the calendars, the policy id otherwise. ``source`` is the file the row came from
(plus the row's own ``notes`` in ``note``).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
OUT = HERE / "world" / "event.csv"
KIND = {
    "afc_asian_cup": "sport", "asian_games": "sport", "chess_olympiad": "sport", "commonwealth_games": "sport",
    "cricket_world_cup": "sport", "fifa_world_cup": "sport", "icc_trophy": "sport", "olympics_summer": "sport",
    "south_asian_games": "sport", "t20_world_cup": "sport",
    "ceylon_elections": "election", "india_general_elections": "election",
    "cold_war": "diplomacy", "nam_summits": "summit", "saarc_summits": "summit",
    "india_language_states": "state reorganisation",
}
COLS = ["id", "date", "place", "kind", "actors", "title", "source", "fate", "depends_on", "end", "note"]


def calendars() -> pd.DataFrame:
    parts = []
    for f in sorted((SIM / "calendar" / "real").glob("*.csv")):
        d = pd.read_csv(f, keep_default_na=False, dtype=str)
        s = f.stem
        parts.append(pd.DataFrame({
            "id": s + ":" + d.edition, "date": d.start, "place": d.host, "kind": KIND[s], "actors": "",
            "title": d["name"], "source": f"sim/calendar/real/{f.name}", "fate": "", "depends_on": "",
            "end": d.end, "note": d.notes}))
    return pd.concat(parts, ignore_index=True)


def policies() -> pd.DataFrame:
    d = pd.read_csv(HERE / "india_policies.csv", keep_default_na=False, dtype=str)
    return pd.DataFrame({
        "id": d["id"], "date": d.date, "place": "India", "kind": d.domain, "actors": "", "title": d.title,
        "source": "sim/data/india_policies.csv (" + d.source + ")", "fate": "", "depends_on": "", "end": "", "note": d.note})


def main() -> None:
    d = pd.concat([calendars(), policies()], ignore_index=True)[COLS]
    assert d.id.is_unique, d[d.id.duplicated(keep=False)]
    dep = pd.read_csv(HERE / "world" / "event_depends.csv", keep_default_na=False, dtype=str)    # D17 W5: the conditions, each with its source
    assert dep.id.is_unique and set(dep.id) <= set(d.id), sorted(set(dep.id) - set(d.id))
    d["depends_on"] = d.id.map(dict(zip(dep.id, dep.depends_on))).fillna("")
    d = d.sort_values(["date", "id"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(OUT, index=False)
    print(f"{OUT.name}: {len(d)} rows, {d.kind.nunique()} kinds, {d.date.min()} to {d.date.max()}")


if __name__ == "__main__":
    main()
