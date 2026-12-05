"""sport_core (V3-205): a minimal sport REPORTER. It wraps the legacy sport-talent kernel (world/engines/sport_talent.py: talent by sport and division from youth,
literacy, real income per head and mortality; January talent, the rating shift in Elo points) as a library, driven from the v3 state, and adds the international
results draw the Neon round 9 D answer lacks. Applies nothing to the economy.

Inputs, as ratios on the cutover so the kernel's opening values stand: population (cohorts), adult literacy (the cutover value x the education core's ratio, or the
society core's), real income per head (annual GDP over the CPI over population), mortality (the health core's mortality factor, mean over ages).
Results (Games from the calendar: Olympics, Asian Games, Commonwealth Games, and the South Asian Federation Games from 1984): for each sport the entrants' strength
z = logit(p_open) + (beta ln T/T0 - w_drift (year - 1959)) / 100 (the kernel's own rule) is set against a field of n nations (levers sport.field_*): the field's z_j sit
at the quantiles of a normal(z_mean, z_sd); a performance is z + N(0, 1). Plain run: the expected placing (1 + sum_j Phi((z_j - z) / sqrt 2)) and expected medals
(entrants x P(medal)); a shocks run draws the performances on the core's own stream sim.rng("sport"). The kernel's own medal draw (hashed by label) is not used.
From `sport.draw.on` (V3-343, 1963 builds A15) the placing and the medals are drawn even in a plain run, on a generator keyed by (seed, Games name, sport), so a given seed always gives the same result and the
year's order of draws does not matter (expected values were all a plain run gave: 0.6 medals over the 1962 Games). No athlete names are generated: results are counts and placings by sport. Held: the football league (world/engines/sport.py), the championship Elo link, cricket,
the programme budget (sport_talent `links` are all dated 9999 in legacy as well)."""
from __future__ import annotations

import math
import pickle
import zlib
from pathlib import Path

import numpy as np

from ..world.contract import Tick
from .cuts import DEFAULT, cache
from .facades_core import _World

CACHE = Path(__file__).resolve().parents[2] / "core_v3_out" / "sport_1961-12.pkl"
GAMES = ("olympics_summer", "asian_games", "commonwealth_games", "south_asian_games")
SPORTS = ("athletics", "football", "hockey", "swimming")


def load_sport(cut: str = DEFAULT) -> dict:
    path = cache("sport", cut, CACHE)
    if not path.is_file():
        from .cuts import world as world_at
        st = world_at(cut).by_key["sport_talent"].st
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(pickle.dumps(st, protocol=4))
    return pickle.loads(path.read_bytes())


def _phi(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


class SportCore:
    name = "sport_core"

    def calibrate(self, sim) -> None:
        from ..world.engines.sport_talent import SportTalent
        self.k = SportTalent()
        self.k.st = pickle.loads(pickle.dumps(load_sport(sim.cut)))
        self.w = _World()
        self.gdp, self.n0, self.cpi0, self.gdp0 = [], None, None, None
        self.year = {"medals_exp": 0.0, "games": 0, "results": []}

    def _inputs(self, sim) -> None:
        s, m = sim.state, sim.m
        o = self.k.st["open"]
        pop = float(s.cells.persons.sum())
        if self.n0 is None:
            self.n0, self.cpi0 = pop, float(m["cpi"])
        self.gdp = (self.gdp + [float(m["gdp"])])[-12:]
        if self.gdp0 is None and len(self.gdp) == 12:
            self.gdp0 = float(np.mean(self.gdp))
        rel_inc = 1.0
        if self.gdp0:
            rel_inc = (float(np.mean(self.gdp)) / self.gdp0) / (float(m["cpi"]) / self.cpi0) / (pop / self.n0)
        soc = getattr(sim, "society", None)
        lit = float(m["literacy"]) if soc is not None and "literacy" in m else o["lit"] * float(__import__("kerala_sim.core_v3.education_core", fromlist=["lit_scale"]).lit_scale(sim))
        hc = getattr(sim, "health", None)
        mort = o["mort"] * (float(np.mean(hc.mort_extra)) if hc is not None and getattr(hc, "acting", False) else 1.0)
        self.w.vals.update({"population.total": o["pop"] * pop / self.n0, "econ.year": {"gdp_crore": 1.0 * rel_inc, "cpi": 1.0}, "society.literacy": lit,
                            "health.mort_mult": np.array([mort])})
        # the kernel reads income per head as gdp_crore / cpi / pop: give it the cutover value x the relative change
        self._inc_target = o["inc"] * rel_inc

    def step(self, sim) -> None:
        if float(sim.L("sport.on")) <= 0:
            return
        s, m = sim.state, sim.m
        tick = Tick(int(s.label[:4]), int(s.label[5:7]))
        self._inputs(sim)
        o = self.k.st["open"]
        pop = float(self.w.vals["population.total"])
        self.w.vals["econ.year"] = {"gdp_crore": self._inc_target * pop, "cpi": 1.0}
        self.k.step(self.w, tick, [], None)
        st = self.k.st
        p = self._params(tick.label)
        beta = float(p["talent"]["beta_elo"])
        lnT = {sp: math.log(max(sum(st["T"][sp].values()), 1e-9) / max(sum(st["T0"][sp].values()), 1e-9)) for sp in SPORTS}
        results = []
        from ..world.engines.sport_talent import games_in
        import pandas as pd
        from ..paths import SIM
        gl = list(games_in(tick.year, tick.month))
        sa = SIM / "calendar" / "real" / "south_asian_games.csv"
        if sa.is_file():
            gl += [("south_asian_games", str(r.name)) for r in pd.read_csv(sa).itertuples() if str(r.start)[:4] == str(tick.year) and int(str(r.start)[5:7]) == tick.month]
        rng = sim.rng("sport") if sim.shocks else None
        keyed = "sport.draw.on" in sim.levers.t and float(sim.L("sport.draw.on")) > 0.0       # V3-343 (A15): drawn placings and medals, keyed by seed and Games
        for g, name in gl:
            gi = GAMES.index(g)
            n = int(sim.L("sport.field_n")[gi])
            zm, zs = float(sim.L("sport.field_z_mean")[gi]), float(sim.L("sport.field_z_sd")[gi])
            field = np.array([zm + zs * _ppf((j + 0.5) / n) for j in range(n)])
            for k, sp in enumerate(SPORTS):
                ent = int(float(p["games"]["entrants"].get(sp, 0)))
                p0 = float(p["games"]["p_medal_open"][g][sp]) if g in p["games"]["p_medal_open"] else float(sim.L("sport.p_open_sag")[k])
                if ent <= 0 or p0 <= 0:
                    continue
                z = math.log(p0 / (1.0 - p0)) + (beta * lnT[sp] - float(p["games"]["w_drift"]) * (tick.year - 1959)) / 100.0
                pm = 1.0 / (1.0 + math.exp(-z))
                if keyed:
                    rk = np.random.default_rng([int(sim.seed), zlib.crc32(f"{g}|{name}".encode()), zlib.crc32(sp.encode())])      # the same seed and Games draw the same result
                    y = z + rk.normal(0, 1)
                    place = 1.0 + int((field + rk.normal(0, 1, n) > y).sum())
                    medals = float((rk.random(ent) < pm).sum())
                elif rng is None:
                    place = 1.0 + float(sum(_phi((fj - z) / math.sqrt(2.0)) for fj in field))
                    medals = ent * pm
                else:
                    y = z + rng.normal(0, 1)
                    place = 1.0 + int((field + rng.normal(0, 1, n) > y).sum())
                    medals = float((rng.random(ent) < pm).sum())
                results.append({"games": g, "name": name, "sport": sp, "entrants": ent, "p_medal": pm, "placing": place, "medals": medals})
                self.year["medals_exp"] += medals
        self.year["games"] += len(gl)
        self.year["results"] += results
        m["sport"] = {"talent_rel": {sp: math.exp(lnT[sp]) for sp in SPORTS}, "rating_delta": {sp: beta * lnT[sp] for sp in SPORTS}, "results": results,
                      "year_medals": self.year["medals_exp"], "year_games": self.year["games"]}
        if tick.month == 12:
            m["sport"]["year"] = {"medals": self.year["medals_exp"], "games": self.year["games"], "results": list(self.year["results"])}
            self.year = {"medals_exp": 0.0, "games": 0, "results": []}

    def _params(self, label: str) -> dict:
        from ..world.engines.sport_talent import par
        return par(self.w, label)


def _ppf(q: float) -> float:
    """Inverse normal CDF by bisection (the field's quantiles)."""
    lo, hi = -8.0, 8.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if _phi(mid) < q:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)
