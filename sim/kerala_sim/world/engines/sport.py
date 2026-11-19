"""Football in the World (B6-2; A-SP1..4).

League (double round-robin) and championship continuing from canon.
"""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import yaml

from ... import paths
from ...monthly import kits
from ..contract import BaseEngine, Result, Tick
from ..errors import ModeError
from kerala_sim import yamlcache

MN = {
    1: "January", 2: "February", 3: "March", 4: "April", 5: "May", 6: "June",
    7: "July", 8: "August", 9: "September", 10: "October", 11: "November", 12: "December"
}


def rebuild_sport_1949_12() -> tuple[kits.League, list]:
    """Rebuild the league exactly as the canon left it at 1949-12."""
    rng_sp = np.random.default_rng(1948 * 10 + 3)
    elo = {"Malabar": 1560, "Travancore": 1550, "Cochin": 1530, "Canara": 1450}
    winners = []
    for a, b in [("Malabar", "Canara"), ("Travancore", "Cochin")]:
        ga, gb = kits.match(rng_sp, elo[a], elo[b], home_adv=0)
        while ga == gb:
            ga, gb = kits.match(rng_sp, elo[a], elo[b], home_adv=0)
        winners.append(a if ga > gb else b)
    ga, gb = kits.match(rng_sp, elo[winners[0]], elo[winners[1]], home_adv=0)
    while ga == gb:
        ga, gb = kits.match(rng_sp, elo[winners[0]], elo[winners[1]], home_adv=0)

    clubs = {
        "Thiruvananthapuram Police AC": 1520, "Kerala Defence Force XI": 1530, "Titanium SC (Kochuveli)": 1500,
        "FACT SC (Alwaye)": 1510, "Kollam Cashew Workers' Club": 1460, "Alappuzha Coir Mills SC": 1470,
        "Kozhikode United": 1540, "Mangalore Sporting": 1450
    }
    league = kits.League(clubs)
    rounds = league.fixtures(rng_sp)
    for m, (i0, i1) in ((10, (0, 2)), (11, (2, 4)), (12, (4, 5))):
        for ri in range(i0, i1):
            for a, b in rounds[ri]:
                league.play(rng_sp, a, b, f"{MN[m]} 1948")

    rng_sp2 = np.random.default_rng(1949 * 10 + 3)
    for m in range(1, 13):
        when = f"{MN[m]} 1949"
        if m <= 4:
            i0, i1 = {1: (5, 7), 2: (7, 9), 3: (9, 11), 4: (11, 14)}[m]
            for ri in range(i0, i1):
                for a, b in rounds[ri]:
                    league.play(rng_sp, a, b, when)
        if m == 5:
            semis, winners_5 = [("Travancore", "Canara"), ("Malabar", "Cochin")], []
            for a, b in semis:
                ga, gb = kits.match(rng_sp2, elo[a], elo[b], home_adv=0)
                while ga == gb:
                    ga, gb = kits.match(rng_sp2, elo[a], elo[b], home_adv=0)
                winners_5.append(a if ga > gb else b)
            ga, gb = kits.match(rng_sp2, elo[winners_5[0]], elo[winners_5[1]], home_adv=0)
            while ga == gb:
                ga, gb = kits.match(rng_sp2, elo[winners_5[0]], elo[winners_5[1]], home_adv=0)
        if m == 10:
            league2 = kits.League(dict(league.clubs))
            rounds2 = league2.fixtures(rng_sp2)
        if m >= 10:
            i0, i1 = {10: (0, 2), 11: (2, 4), 12: (4, 5)}[m]
            for ri in range(i0, i1):
                for a, b in rounds2[ri]:
                    league2.play(rng_sp2, a, b, when)

    return league2, rounds2


class Sport(BaseEngine):
    key = "sport"
    cadence = frozenset({"M"})
    writes = ("sport.league", "sport.championship")
    CONFIG_PATH: Path | None = None

    def __init__(self) -> None:
        self.league: kits.League | None = None
        self.rounds: list | None = None
        self.round_index: int = 0
        self.season: str = ""
        self.cfg: dict | None = None
        self.tables: dict[str, list] = {}
        self.month_results: dict[str, list] = {}

    def _load_cfg(self) -> dict:
        if self.cfg is None:
            p = self.CONFIG_PATH or (paths.SIM / "params" / "sport.yaml")
            self.cfg = yamlcache.load(p) if p.is_file() else {}
        return self.cfg

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def handover(self, world, tick: Tick, canon) -> None:
        self._load_cfg()
        league, rounds = rebuild_sport_1949_12()
        if canon is not None:
            canon_rec = canon.month("1949-12").record.get("league", {})
            canon_table = canon_rec.get("table", [])
            if [list(x) for x in league.standings()] != [list(x) for x in canon_table]:
                raise ModeError("Rebuilt 1949-12 league table does not match canon")
        self.league = league
        self.rounds = rounds
        self.round_index = 5
        self.season = "1949–50"

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        cfg = self._load_cfg()
        if self.league is None:
            self.league, self.rounds = rebuild_sport_1949_12()
            self.round_index = 5
            self.season = "1949–50"

        events = []
        m = tick.month
        y = tick.year
        when = f"{MN[m]} {y}"

        league_months = cfg.get("league", {}).get("months", {})
        league_months = {int(k): v for k, v in league_months.items()}

        if m == 10:
            self.season = f"{y}–{str(y + 1)[2:]}"
            prev_clubs = dict(self.league.clubs)
            self.league = kits.League(prev_clubs)
            self.rounds = self.league.fixtures(rng)
            self.round_index = 0

        if m in league_months:
            i0, i1 = league_months[m]
            res = []
            for ri in range(i0, i1):
                for a, b in self.rounds[ri]:
                    res.append(self.league.play(rng, a, b, when))
            self.round_index = i1
            standings = self.league.standings()
            league_data = {
                "season": self.season,
                "table": standings,
                "results": res,
            }
            world.put("sport.league", league_data, self.key)
            self.tables[tick.label] = [(c, dict(s)) for c, s in standings]   # a copy: the live table changes later
            self.month_results[tick.label] = list(res)

            if m == 4:
                winner, stats = standings[0]
                pts = stats["Pts"]
                events.append({
                    "date": f"{MN[m]} {y}",
                    "y": y,
                    "m": m,
                    "day": 0,
                    "section": "sport",
                    "marker": "S",
                    "text": f"**{winner}** win the {self.season} Kerala Football League with {pts} points",
                    "importance": "medium",
                    "run_id": getattr(world, "run_id", ""),
                    "engine": "sport",
                })

        if m == 5:
            champ_cfg = cfg.get("championship", {})
            elo = champ_cfg.get("elo", {})
            from . import sport_talent as _sg                # D41 SG01: the divisions' Elo drift with their football talent while sport_talent.links.championship is live
            _sy = _sg.read(world, tick.label, "championship", "sport_talent.year")
            if _sy:
                elo = {k: v + float(_sy["championship_elo_delta"].get(k.lower(), 0.0)) for k, v in elo.items()}
            rot = champ_cfg.get("rotation", {}).get(y) or champ_cfg.get("rotation", {}).get(str(y))
            if not rot:
                rot = {"semis": [["Travancore", "Malabar"], ["Cochin", "Canara"]], "venue": "Thrissur"}
            semis = rot["semis"]
            venue = rot["venue"]
            res = []
            winners = []
            for a, b in semis:
                ga, gb = kits.match(rng, elo[a], elo[b], home_adv=0)
                while ga == gb:
                    ga, gb = kits.match(rng, elo[a], elo[b], home_adv=0)
                res.append(f"{a} {ga}–{gb} {b}")
                winners.append(a if ga > gb else b)
            ga, gb = kits.match(rng, elo[winners[0]], elo[winners[1]], home_adv=0)
            while ga == gb:
                ga, gb = kits.match(rng, elo[winners[0]], elo[winners[1]], home_adv=0)
            final_score = f"{winners[0]} {ga}–{gb} {winners[1]}"
            champion = winners[0] if ga > gb else winners[1]

            champ_data = {
                "semis": res,
                "final": final_score,
                "champion": champion,
                "venue": venue,
            }
            world.put("sport.championship", champ_data, self.key)

            events.append({
                "date": f"{MN[m]} {y}",
                "y": y,
                "m": m,
                "day": 0,
                "section": "sport",
                "marker": "S",
                "text": f"**{champion}** win the Kerala inter-division football championship at {venue} ({final_score}).",
                "importance": "medium",
                "run_id": getattr(world, "run_id", ""),
                "engine": "sport",
            })

        return Result(events=events, indicators={}, assumptions=["A-SP1", "A-SP2", "A-SP3", "A-SP4"])

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        data = {
            "season": self.season,
            "round_index": self.round_index,
            "clubs": self.league.clubs if self.league else {},
            "table": self.league.table if self.league else {},
            "results": self.league.results if self.league else [],
            "rounds": self.rounds if self.rounds else [],
            "tables": self.tables,
            "month_results": self.month_results,
        }
        (folder / "sport.json").write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        p = folder / "sport.json"
        if p.is_file():
            data = json.loads(p.read_text(encoding="utf-8"))
            self.season = data.get("season", "")
            self.round_index = data.get("round_index", 0)
            self.rounds = [[tuple(pair) for pair in rd] for rd in data.get("rounds", [])]
            self.tables = data.get("tables", {})
            self.month_results = data.get("month_results", {})
            clubs = data.get("clubs", {})
            if clubs:
                self.league = kits.League(clubs=clubs)
                self.league.table = data.get("table", {})
                self.league.results = data.get("results", [])
