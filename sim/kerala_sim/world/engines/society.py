"""The legacy society engine in the World (B6-1): each January of a native year, periodkit.society_year for the
year on that January's population groups, with the policy paths held at 1947 (A-L*, as the 1948-50 kickoffs).
Import months: nothing (Result()). Handover: the state from runs/kickoff-1949-preview-s1949/society.json
["state_jan1950"].
"""
from __future__ import annotations

import copy
import json
from pathlib import Path
import sys

import numpy as np

from ... import params, paths, periodkit as pk
from ..contract import BaseEngine, Result, Tick


def _policy(g: dict, extra_rs: float = 0.0) -> dict:
    periods_path = str(paths.SIM / "periods")
    if periods_path not in sys.path:
        sys.path.insert(0, periods_path)
    import y1947_1948 as K
    from ...engines import economy

    policy = {}
    for d in g:
        mis = K.OLD.interp(K.OLD.MISSIONS[d], 1947)
        pscale = K.OLD.cpi_s(1948) / economy.cpi_rel_smooth(1817, K.OLD.CPI_WINDOW)
        econ = {
            s: K.OLD.interp(K.OLD.ECON_INDEX[s], 1947) + (K.OLD.ECON_GAINS if s == "avarna" else 0.0)
            for s in K.OLD.ECON_INDEX
        }
        policy[d] = {
            "abolish": [],
            "econ": econ,
            "converts": {"avarna": mis, "bonded": mis * 0.15},
            "mission": mis * 0.13,
            "print_reach": K.OLD.interp(K.OLD.PRINT, 1947) * (
                K.OLD.interp(K.OLD.PRINT_CANARA, 1947) if d == "canara" else 1.0
            ),
            "state_rs": K.OLD.interp(K.OLD.BUDGET, 1947) * pscale * sum(g[d].values()),
            "open": {"avarna": 1.0, "bonded": 1.0},
            "girls": 1.0,
            "w_mult": {"muslim": 1.8} if d == "malabar" else {},
        }
    if extra_rs > 0:
        pop_total = sum(sum(g[d].values()) for d in g)
        if pop_total > 0:
            for d in g:
                pop_d = sum(g[d].values())
                policy[d]["state_rs"] += extra_rs * pop_d / pop_total
    return policy


class Society(BaseEngine):
    """The legacy society engine in the World (B6-1): each January of a native year, periodkit.society_year for the
    year on that January's population groups, with the policy paths held at 1947 (A-L*, as the 1948-50 kickoffs).
    Import months: nothing (Result()). Handover: the state from runs/kickoff-1949-preview-s1949/society.json
    ["state_jan1950"]."""

    key = "society"
    cadence = frozenset({"M"})
    reads = ("population.groups", "~demography.N", "~demography.vitals", "~development.education",
             "~education.stock")         # D24 E3 (A-ED-18): only while education links.society_literacy is live
    writes = ("society.literacy", "society.rows", "society.agitations")

    def __init__(self) -> None:
        self.st: dict | None = None
        self.years_done: set[int] = set()
        self.literacy: dict[int, float] = {}
        self.last_lit: float | None = None
        self.last_rows: list[dict] = []
        self.last_agitations: list[dict] = []

    def _groups_from_demography(self, world, y: int, raw: dict, g: dict) -> dict:
        """A-D42-O01: from world_adapters.yaml population.groups_from_demography (1959) the rows' persons are demography's (the owner) at 1
        January (`~demography.N`, last month's), carried to the year's end (the point in the year the rows have always used, the legacy
        `next`) by demography's own natural increase of the last year (`~demography.vitals` of December: births less deaths over the
        population), the same rate for every cell. Before, or if demography has not published, the legacy `next` as approved."""
        from . import demography as dm
        if y < dm.society_groups_from_demography():
            return g
        try:
            N = world.get("~demography.N", self.key)
            dv = world.get("~demography.vitals", self.key) or {}
        except KeyError:
            N, dv = None, {}
        if N is None:
            return g
        rate = 0.0
        if dv.get("pop"):
            rate = (float(dv["births_ytd"]) - float(dv["deaths_ytd"])) * 12.0 / max(int(dv.get("months") or 12), 1) / float(dv["pop"])
        return {d: {k: v * (1.0 + rate) for k, v in row.items()} for d, row in dm.division_groups(N).items()}

    def _load_handover(self) -> None:
        path = paths.RUNS / "kickoff-1949-preview-s1949" / "society.json"
        with open(path, encoding="utf-8") as f:
            soc = json.load(f)
        self.st = copy.deepcopy(soc["state_jan1950"])

    def handover(self, world, tick: Tick, canon) -> None:
        self._load_handover()

    def load_canon(self, world, tick: Tick, canon) -> Result:
        world.put("society.literacy", None, self.key)
        world.put("society.rows", [], self.key)
        world.put("society.agitations", [], self.key)
        return Result()

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        y, m = tick.year, tick.month
        if y < 1950:
            world.put("society.literacy", None, self.key)
            world.put("society.rows", [], self.key)
            world.put("society.agitations", [], self.key)
            return Result()

        events = []
        indicators = {}

        if m == 1 or y not in self.years_done:
            if self.st is None:
                self._load_handover()
            raw_groups = world.get("population.groups", self.key)
            g = raw_groups["next"] if isinstance(raw_groups, dict) and "next" in raw_groups else raw_groups
            g = self._groups_from_demography(world, y, raw_groups, g)
            try:
                v = world.get("~development.education", self.key)
            except KeyError:
                v = None
            extra = float(v.get("spend_lakh", 0.0)) * 100000.0 if v else 0.0
            policy = _policy(g, extra)
            sp = params.society()
            rng_soc = np.random.default_rng(y * 10 + 7)
            rows, sev = pk.society_year(sp, self.st, y, g, policy, rng_soc)
            from . import education as _ed           # D24 E3 (A-ED-18): literacy from the education stock while the link is live
            es = _ed.read(world, "~education.stock", tick.label, "society_literacy")
            if es and es.get("lit_5plus_div_sex"):
                # anchored at the switch (as econ, A-ED-16): society keeps its own level of that January and then moves with the
                # stock's change since, by division x sex and by community x sex; its stratum state follows
                anc = getattr(self, "edu_anchor", None)
                if not anc:
                    anc = self.edu_anchor = {"stock": es["lit_5plus_div_sex"],
                                             "own": {r["division"]: {k: r[k] for k in r if k.startswith("lit_")} for r in rows},
                                             "own_st": {d: dict(v) for d, v in self.st["lit"].items()}, "year": y}
                for r in rows:
                    d = r["division"]
                    v, v0, o = es["lit_5plus_div_sex"].get(d), anc["stock"].get(d), anc["own"].get(d)
                    if not v or not v0 or not o or "by_community" not in v:
                        continue
                    cl = lambda x: min(max(x, 0.0), 0.995)                              # noqa: E731
                    r["lit_male"] = cl(o["lit_male"] + v["male"] - v0["male"])
                    r["lit_female"] = cl(o["lit_female"] + v["female"] - v0["female"])
                    r["lit_total"] = cl(o["lit_total"] + v["total"] - v0["total"])
                    for key, val in v["by_community"].items():
                        c, sx = key.split("|")
                        dv = float(val) - float(v0["by_community"].get(key, val))
                        if sx == "m" and f"lit_m_{c}" in o:
                            r[f"lit_m_{c}"] = cl(o[f"lit_m_{c}"] + dv)
                        if d in self.st["lit"] and key in anc["own_st"].get(d, {}):
                            self.st["lit"][d][key] = cl(anc["own_st"][d][key] + dv)
            pop = sum(sum(v.values()) for v in g.values())
            lit = sum(r["lit_total"] * sum(g[r["division"]].values()) for r in rows) / pop

            self.last_lit = lit
            self.literacy[y] = lit
            self.last_rows = rows
            self.last_agitations = sev
            self.years_done.add(y)

            if m == 1:
                indicators["adult_literacy"] = round(lit, 4)

            if sev:
                for ag in sev:
                    events.append({
                        "date": "1 January",
                        "y": y,
                        "m": m,
                        "day": 1,
                        "section": "society",
                        "marker": "S",
                        "importance": "medium",
                        "text": f"Caste agitation in {ag['division'].capitalize()} by {ag['stratum']} community",
                        "run_id": getattr(world, "run_id", ""),
                        "engine": self.key,
                        "division": ag["division"],
                        "stratum": ag["stratum"],
                        "hazard": ag["hazard"],
                    })

        world.put("society.literacy", self.last_lit, self.key)
        world.put("society.rows", self.last_rows, self.key)
        world.put("society.agitations", self.last_agitations, self.key)

        return Result(events=events, indicators=indicators)

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        data = {
            "st": self.st,
            "years_done": sorted(self.years_done),
            "literacy": {str(k): v for k, v in self.literacy.items()},
            "last_lit": self.last_lit,
            "last_rows": self.last_rows,
            "last_agitations": self.last_agitations,
        }
        if getattr(self, "edu_anchor", None):                      # D24 E3 (A-ED-18): only once the link has acted
            data["edu_anchor"] = self.edu_anchor
        (folder / "society.json").write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        p = folder / "society.json"
        if p.is_file():
            data = json.loads(p.read_text(encoding="utf-8"))
            self.st = data.get("st")
            self.years_done = set(data.get("years_done", []))
            self.literacy = {int(k): v for k, v in data.get("literacy", {}).items()}
            if data.get("edu_anchor"):
                self.edu_anchor = data["edu_anchor"]
            self.last_lit = data.get("last_lit")
            self.last_rows = data.get("last_rows", [])
            self.last_agitations = data.get("last_agitations", [])
