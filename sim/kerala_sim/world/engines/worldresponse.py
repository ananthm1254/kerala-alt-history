"""The world response engine (D17 W6 and W7, design D17-world-deviation.md 4.4 (c), 4.4 (d), 4.6): labour substitution, the tier 1 and 2 country response,
the promotion rule, and the locality report's raw rows (V6).

Yearly (December), phase `close`, after `worldmarkets` and `worldtrade`. Shadow from 1957-01 (params/world_modes.yaml, its own switch; off before): nothing reads
it, it posts nothing, it publishes no indicator and changes no Kerala indicator. No random draw. Parameters: params/world_response.yaml; model: world/response.py.

Inputs: `worldtrade.year` (Kerala's income ratio A_KL and the solver's income change for every country), `worldmarkets.year` (price deltas, for the terms of
trade), `worlddelta.month` (the people channel, for the labour gap). The first December seen is the calibration year, as in worldmarkets (A-WD-W3): deviations
are measured from it. Where an input is a named gap the term is zero and the gap is listed (never a made-up number). Publishes `worldresponse.year`.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import numpy as np
import yaml

from ... import paths
from .. import response as RS
from .. import tradebase as TB
from ..contract import BaseEngine, Result, Tick
from kerala_sim import yamlcache

CFG = paths.SIM / "params" / "world_response.yaml"


def load_cfg() -> dict:
    return yamlcache.load(CFG)


def load_tot_goods() -> dict:
    """{country: {good: share of GDP}} from data/world/tier_export_goods.csv; {} when the file is not in hand."""
    out: dict = {}
    if RS.TOT_GOODS.is_file():
        with open(RS.TOT_GOODS, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                out.setdefault(r["country"], {})[r["good"]] = float(r["share_of_gdp"])
    return out


class WorldResponse(BaseEngine):
    key = "worldresponse"
    cadence = frozenset({"M"})
    phase = "close"
    after = ("worlddelta", "worldmarkets", "worldtrade")
    reads = ("worldtrade.year", "worldmarkets.year", "worlddelta.month")
    writes = ("worldresponse.year",)
    posts = ()

    def __init__(self) -> None:
        self.cfg = load_cfg()
        self._base = None
        self.state = {"ln0": None, "lnprev": None, "dy": {}, "level": {}, "history": {}, "promotion_log": [], "tier_prev": {}}

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def _get(self, world, path):
        try:
            return world.get(path, self.key)
        except KeyError:
            return None

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        if tick.month != 12:
            return Result()
        wt = self._get(world, "worldtrade.year")
        if not wt or wt.get("year") != tick.year or wt.get("A_KL") is None:
            world.put("worldresponse.year", {"year": tick.year, "gap": "no worldtrade.year for this December"}, self.key)
            return Result()
        wm = (self._get(world, "worldmarkets.year") or {}).get("mean_price_delta") or {}
        wd = self._get(world, "worlddelta.month") or {}
        out = self.year(tick.year, wt, wm, wd)
        world.put("worldresponse.year", out, self.key)
        return Result()

    # the model of one year, separate so the tests can drive it
    def year(self, year: int, wt: dict, price_delta: dict, wd: dict) -> dict:
        if self._base is None:
            self._base = TB.split_base(1956)[1]
        b = self._base
        names = list(b.names)
        w = RS.weights(names, b.X)
        tier = RS.tiers(names, b.Y, year, self.cfg["tiers"])
        r = self.cfg["response"]
        st = self.state
        gaps = []
        lnk, lni = math.log(wt["A_KL"]), math.log(1.0 + wt["income_change"]["INrest"])
        if st["ln0"] is None:
            st["ln0"] = {"KL": lnk, "INrest": lni}
            st["lnprev"] = dict(st["ln0"])
            calibration = True
        else:
            calibration = False
        src = {"KL": lnk - st["lnprev"]["KL"], "INrest": lni - st["lnprev"]["INrest"]}
        st["lnprev"] = {"KL": lnk, "INrest": lni}
        active = {n for n in names if tier[n] in (1, 2)}
        tot_goods = load_tot_goods()
        dtot = {c: sum(sh * float(price_delta.get(g, 0.0)) for g, sh in tot_goods.get(c, {}).items()) for c in active}
        if not tot_goods:
            gaps.append("terms of trade: exports by good as a share of GDP are not in hand for any tier 1 or 2 country (data/world/tier_export_goods.csv absent), so dtot = 0")
        prev = dict(st["dy"])
        dy = RS.gvar_step(prev, w, names, active, dtot, r["rho"], r["beta"], r["gamma"])
        idx = {n: i for i, n in enumerate(names)}
        rows = {}
        for n in sorted(active):
            st["level"][n] = st["level"].get(n, 0.0) + dy[n]
            chain = {s: r["beta"] * float(w[idx[n], idx[s]]) * prev.get(s, 0.0) for s in RS.SOURCES}
            rows[n] = {"tier": tier[n], "growth_dev": dy[n], "level_dev": st["level"][n], "from_kerala": chain["KL"], "from_india_rest": chain["INrest"],
                       "own_lag": r["rho"] * prev.get(n, 0.0), "tot": dtot.get(n, 0.0), "solver_first_round": wt["income_change"].get(n)}
        st["dy"] = {**dy, **src}
        # promotion (A-WD7): the largest delta of a country: its response (tiers 1, 2) or the solver's first-round income change (every tier)
        for n in names:
            if tier[n] == "source":
                continue
            d = max([abs(dy.get(n, 0.0)), abs(wt["income_change"].get(n) or 0.0)])
            st["history"].setdefault(n, []).append((year, d))
        pr = RS.promotions(st["history"], tier, float(self.cfg["promotion"]["threshold"]), int(self.cfg["promotion"]["years"]))
        for p in pr:
            if not any(q["country"] == p["country"] and q["years"] == p["years"] for q in st["promotion_log"]):
                st["promotion_log"].append(p)
        # labour (4.4 c)
        people = (wd.get("channels") or {}).get("people") or {}
        flows = people.get("emigrant_flow_by_destination")
        lab: dict = {"status": "gap", "what": "the Kerala engines publish no emigrant flow by destination and the twin has none (W1 named gap), so the alternate-minus-twin gap in workers is unknown"}
        if flows:
            stocks = RS.load_stocks()
            sy = RS.stock_year(stocks, year)
            gap_by = {d: float(v) for d, v in flows.items()}
            res = RS.fill_gap(gap_by, stocks[sy], float(self.cfg["labour"]["other_origin_fill"]))
            per = (wd.get("channels") or {}).get("money", {}).get("remittance_per_worker")
            lab = {"status": "computed", "stock_year": sy, "fill": float(self.cfg["labour"]["other_origin_fill"]), "by_destination": res, "v5_residual": RS.v5_residual(res),
                   "remittance_change_by_origin": RS.remittance_change(res, per), "kerala_workers_kept_home": -sum(gap_by.values())}
        else:
            gaps.append(lab["what"])
        if "BGD" not in names:
            gaps.append("Bangladesh (tier 1 from 1971) is not in the 1956 base matrix; its trade stays inside Pakistan's row")
        top = sorted(((abs(v["level_dev"]), n) for n, v in rows.items()), reverse=True)[:8]
        return {"year": year, "calibration_year": calibration, "sources_growth_dev": src, "tiers": {k: sum(1 for t in tier.values() if t == k) for k in (1, 2, 3)},
                "tier1": sorted(n for n in names if tier[n] == 1), "tier2": sorted(n for n in names if tier[n] == 2), "response": rows,
                "largest_level_dev": [{"country": n, "level_dev": rows[n]["level_dev"]} for _, n in top], "labour": lab,
                "promotions": pr, "promotion_log": list(st["promotion_log"]), "gaps": gaps, "params": dict(r)}

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "worldresponse.json").write_text(json.dumps(self.state), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "worldresponse.json"
        if p.is_file():
            self.state = json.loads(p.read_text(encoding="utf-8"))
            self.state["history"] = {k: [tuple(x) for x in v] for k, v in self.state["history"].items()}
