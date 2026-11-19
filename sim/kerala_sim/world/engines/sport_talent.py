"""K9 sport talent (sim/design/D41 section 3C, D27 phase 5), first cut G0 plus the championship link. Phase `social`, monthly: talent each
January, the Games in the month they open. Off to 1958, shadow from 1959-01. All draws on the engine's own hashed generator; `sport`
keeps its stream.

  talent  T_s,d = youth_d x participation_s x (literacy / open)^a x (real income per head / open)^b x (open mort / mort)^c x (1 + units/open)^g
  rating  R_s = R_s,open + beta x ln(sum_d T_s,d / open); R_open solved so the opening P(medal) is the lever (A-SPG9 for athletics)
  Games   each entrant medals with P = logistic((R_s - W_s,t) / 100), W rising w_drift a year (A-SG-3); records only (SG02 not built)

Links: `championship` (sport reads sport_talent.year from the lag), `channels`, `proposals`. Not built: `games` as events, `actors_life`,
`budget`, cricket, the demography youth array (A-SG-2b).
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from ... import paths, yamlcache
from ..contract import BaseEngine, Result, Tick
from ..levers import overlay

FILE = paths.SIM / "params" / "sport_talent.yaml"
CAL = paths.SIM / "calendar" / "real"
DIVS = ("travancore", "cochin", "malabar", "canara")
SPORTS = ("athletics", "football", "hockey", "swimming")


def base() -> dict:
    return yamlcache.load(FILE) or {}


def par(world, label: str) -> dict:
    eng = getattr(world, "by_key", {}).get("params") if world is not None else None
    p, _ = overlay(base(), getattr(eng, "tree", None), "sport_talent", label)
    return p


def live(world, name: str, label: str) -> bool:
    v = ((par(world, label).get("links") or {}).get(name) or {}).get("live_from", 9999)
    return int(label[:4]) >= int(float(v))


def read(world, label: str, name: str, path: str):
    if world is None or not live(world, name, label):
        return None
    return getattr(world, "lag", {}).get(path)


def _rng(label: str, salt: str) -> np.random.Generator:
    return np.random.default_rng(int(hashlib.sha256(f"sport_talent:{label}:{salt}".encode()).hexdigest()[:12], 16))


def _get(world, key, who, default=None):
    try:
        v = world.get(key, who)
        return default if v is None else v
    except KeyError:
        return default


def games_in(year: int, month: int) -> list[tuple[str, str]]:
    out = []
    for g in ("olympics_summer", "asian_games", "commonwealth_games"):
        f = CAL / f"{g}.csv"
        if not f.exists():
            continue
        for r in pd.read_csv(f).itertuples():
            s = str(r.start)
            if s[:4] == str(year) and int(s[5:7]) == month:
                out.append((g, str(r.name)))
    return out


def logit(p: float) -> float:
    p = min(max(p, 1e-6), 1 - 1e-6)
    return math.log(p / (1 - p))


class SportTalent(BaseEngine):
    key = "sport_talent"
    cadence = frozenset({"M"})
    phase = "social"
    after = ("demography", "education", "households", "health")
    reads = ("population.total", "~econ.year", "~society.literacy", "health.mort_mult", "~sport_talent.year")   # the last: sport's lag (SG01)
    writes = ("sport_talent.month", "sport_talent.year")

    def __init__(self) -> None:
        self.st: dict | None = None

    def _inputs(self, world) -> dict:
        ey = _get(world, "~econ.year", self.key, {}) or {}
        pop = float(_get(world, "population.total", self.key, 1.0) or 1.0)
        cpi = float(ey.get("cpi", 1.0) or 1.0)
        inc = float(ey.get("gdp_crore", 0.0) or 0.0) / cpi / pop if ey.get("gdp_crore") else None
        lit = _get(world, "~society.literacy", self.key, None)
        lit = float(lit) if isinstance(lit, (int, float)) else None
        mm = _get(world, "health.mort_mult", self.key, None)
        mort = float(np.asarray(mm, float).mean()) if mm is not None else None
        return {"pop": pop, "inc": inc, "lit": lit, "mort": mort}

    def _talent(self, p: dict, x: dict) -> dict:
        o, t = self.st["open"], p["talent"]
        rel = lambda k: (x[k] / o[k]) if (x.get(k) and o.get(k)) else 1.0
        common = rel("lit") ** float(t["a_school"]) * rel("inc") ** float(t["b_income"])
        common *= (1.0 / rel("mort")) ** float(t["c_health"])
        common *= (1.0 + float(p["programme"]["units"]) / float(p["programme"]["open_units"])) ** float(t["g_programme"])
        youth = x["pop"] * float(p["youth_share"])
        return {s: {d: youth * float(p["div_share"][d]) * float(t["participation"][s]) * common for d in DIVS} for s in SPORTS}

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        p = par(world, tick.label)
        if tick.label < str(p.get("shadow_from", "1959-01")):
            return Result()
        x = self._inputs(world)
        if self.st is None:
            self.st = {"open": dict(x), "T": None, "T0": None, "medal_years": [], "last_medal": None, "year_acc": {"medals": 0, "entrants": 0, "games": []}}
        st = self.st
        if tick.month == 1 or st["T"] is None:
            st["T"] = self._talent(p, x)
            if st["T0"] is None:
                st["T0"] = json.loads(json.dumps(st["T"]))
        beta = float(p["talent"]["beta_elo"])
        lnT = {s: math.log(max(sum(st["T"][s].values()), 1e-9) / max(sum(st["T0"][s].values()), 1e-9)) for s in SPORTS}
        lnT_div = {d: math.log(max(st["T"]["football"][d], 1e-9) / max(st["T0"]["football"][d], 1e-9)) for d in DIVS}
        results = []
        gp = p["games"]
        for g, name in games_in(tick.year, tick.month):
            if not int(float(gp["entry"].get(g, 0))):
                continue
            gen = _rng(tick.label, g)
            for s in SPORTS:
                n = int(float(gp["entrants"].get(s, 0)))
                p0 = float((gp["p_medal_open"].get(g) or {}).get(s, 0.0))
                if n <= 0 or p0 <= 0:
                    continue
                z = logit(p0) + (beta * lnT[s] - float(gp["w_drift"]) * (tick.year - 1959)) / 100.0
                pm = 1.0 / (1.0 + math.exp(-z))
                medals = int((gen.random(n) < pm).sum())
                results.append({"games": g, "name": name, "sport": s, "entrants": n, "p_medal": round(pm, 5), "medals": medals})
                st["year_acc"]["medals"] += medals
                st["year_acc"]["entrants"] += n
            st["year_acc"]["games"].append(name)
        if any(r["medals"] for r in results):
            st["last_medal"] = tick.year
        props = []
        held = sum(1 for r in results)
        if held and (st["last_medal"] is None or tick.year - st["last_medal"] >= int(p["proposals"]["medals_none_years"])):
            props.append({"kind": "sports_body", "years_without_medal": None if st["last_medal"] is None else tick.year - st["last_medal"]})
        champ_elo = {d: round(beta * lnT_div[d], 3) for d in DIVS}
        month = {"label": tick.label, "talent": {s: {d: round(v, 1) for d, v in st["T"][s].items()} for s in SPORTS},
                 "rating_delta": {s: round(beta * lnT[s], 3) for s in SPORTS}, "championship_elo_delta": champ_elo, "games": results, "proposals": props,
                 "channels": {"games_medals_year": st["year_acc"]["medals"], "talent_athletics_rel": round(math.exp(lnT["athletics"]), 4)}}
        world.put("sport_talent.month", month, self.key)
        if tick.month == 12 or tick.month == 1 and tick.year == 1959:
            world.put("sport_talent.year", {"year": tick.year, "championship_elo_delta": champ_elo, "medals": st["year_acc"]["medals"],
                                            "entrants": st["year_acc"]["entrants"], "games": list(st["year_acc"]["games"])}, self.key)
        if tick.month == 12:
            st["year_acc"] = {"medals": 0, "entrants": 0, "games": []}
        return Result(indicators={"sg_talent_athletics_rel": round(math.exp(lnT["athletics"]), 4), "sg_medals": sum(r["medals"] for r in results),
                                  "sg_games": len({r["name"] for r in results})},
                      assumptions=["A-SG-1", "A-SG-2", "A-SG-2b", "A-SG-3"])

    def save(self, folder: Path) -> None:
        if self.st is None:
            return
        Path(folder).mkdir(parents=True, exist_ok=True)
        (Path(folder) / "sport_talent.json").write_text(json.dumps(self.st, default=float), encoding="utf-8")

    def load(self, folder: Path) -> None:
        f = Path(folder) / "sport_talent.json"
        if f.exists():
            self.st = json.loads(f.read_text(encoding="utf-8"))
