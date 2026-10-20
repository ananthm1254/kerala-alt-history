"""Shared kits for the monthly engines (sim/ENGINES-ROADMAP.md §1): K1 hazard, K7 negotiation, K2 tournament (light).

Every draw is recorded so the month file's "Draws and decisions" section can list it (probability, outcome, run id).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


# ------------------------------------------------------------------------------------------------ K1 hazard
@dataclass
class Hazard:
    """A yearly rate ``base`` (events a year, or a yearly probability when ``base`` < 1 and ``kind='p'``) times
    multipliers, drawn monthly. ``mults`` are named so the audit trail shows why the rate moved."""
    key: str
    title: str
    base: float
    section: str = "society"
    note: str = ""

    def monthly_p(self, mults: dict[str, float]) -> float:
        lam = self.base
        for v in mults.values():
            lam *= v
        return float(1 - np.exp(-lam / 12.0))

    def draw(self, rng, mults: dict[str, float], when: str) -> dict:
        p = self.monthly_p(mults)
        r = float(rng.random())
        return {"hazard": self.key, "title": self.title, "when": when, "p": p, "draw": r, "fired": bool(r < p),
                "mults": {k: round(v, 3) for k, v in mults.items()}, "base": self.base}


# ------------------------------------------------------------------------------------------------ K7 negotiation
def negotiate(rng, key: str, options: dict[str, float], mods: dict[str, dict[str, float]] | None = None) -> dict:
    """Draw one outcome from a menu. ``options`` {outcome: base weight}; ``mods`` {reason: {outcome: multiplier}}."""
    w = dict(options)
    for m in (mods or {}).values():
        for k, v in m.items():
            w[k] = w.get(k, 0.0) * v
    ks = list(w)
    p = np.array([w[k] for k in ks], float)
    p = p / p.sum()
    r = float(rng.random())
    i = int(min(np.searchsorted(np.cumsum(p), r), len(ks) - 1))
    return {"negotiation": key, "probs": {k: round(float(x), 3) for k, x in zip(ks, p)}, "draw": r, "outcome": ks[i],
            "mods": mods or {}}


# ------------------------------------------------------------------------------------------------ K2 tournament (light)
def match(rng, elo_a: float, elo_b: float, home_adv: float = 60.0, mu: float = 1.35) -> tuple[int, int]:
    """Football score from Elo: expected share -> Poisson goal rates around ``mu`` goals a side (A-SP1)."""
    d = (elo_a + home_adv - elo_b) / 400.0
    e = 1.0 / (1.0 + 10 ** (-d))
    la = mu * np.exp(1.1 * (e - 0.5))
    lb = mu * np.exp(-1.1 * (e - 0.5))
    return int(rng.poisson(la)), int(rng.poisson(lb))


def elo_update(ra: float, rb: float, ga: int, gb: int, k: float = 30.0, home_adv: float = 60.0) -> tuple[float, float]:
    e = 1.0 / (1.0 + 10 ** (-(ra + home_adv - rb) / 400.0))
    s = 1.0 if ga > gb else 0.5 if ga == gb else 0.0
    g = 1.0 if abs(ga - gb) <= 1 else (1.5 if abs(ga - gb) == 2 else (11 + abs(ga - gb)) / 8)
    return ra + k * g * (s - e), rb - k * g * (s - e)


@dataclass
class League:
    clubs: dict[str, float]                     # club -> Elo
    table: dict = field(default_factory=dict)
    results: list = field(default_factory=list)

    def __post_init__(self):
        for c in self.clubs:
            self.table.setdefault(c, {"P": 0, "W": 0, "D": 0, "L": 0, "GF": 0, "GA": 0, "Pts": 0})

    def fixtures(self, rng) -> list[list[tuple[str, str]]]:
        """Double round robin by the circle method; returns rounds."""
        cs = list(self.clubs)
        rng.shuffle(cs)
        n = len(cs)
        rounds = []
        for r in range(n - 1):
            pairs = [(cs[i], cs[n - 1 - i]) for i in range(n // 2)]
            rounds.append([(a, b) if r % 2 == 0 else (b, a) for a, b in pairs])
            cs = [cs[0]] + [cs[-1]] + cs[1:-1]
        return rounds + [[(b, a) for a, b in rd] for rd in rounds]

    def play(self, rng, a: str, b: str, date: str) -> dict:
        ga, gb = match(rng, self.clubs[a], self.clubs[b])
        self.clubs[a], self.clubs[b] = elo_update(self.clubs[a], self.clubs[b], ga, gb)
        for c, f, x in ((a, ga, gb), (b, gb, ga)):
            t = self.table[c]
            t["P"] += 1; t["GF"] += f; t["GA"] += x
            if f > x:
                t["W"] += 1; t["Pts"] += 2           # two points for a win (the era's rule)
            elif f == x:
                t["D"] += 1; t["Pts"] += 1
            else:
                t["L"] += 1
        res = {"date": date, "home": a, "away": b, "score": f"{ga}–{gb}"}
        self.results.append(res)
        return res

    def standings(self) -> list[tuple[str, dict]]:
        return sorted(self.table.items(), key=lambda kv: (-kv[1]["Pts"], -(kv[1]["GF"] - kv[1]["GA"]), -kv[1]["GF"], kv[0]))
