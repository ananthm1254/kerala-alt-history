"""The exchange kit (T-0089 B / C2; params/exchanges.yaml; ENGINES.md A-EX*). Native from 1955-01, quiet before.

The Securities and Forward Contracts Act 1955 (July 1955), the Cochin Commodity Exchange (October 1955) and the Cochin Stock Exchange (January 1956) are fixed canon.
Stock side: listings, market capitalisation, a share index driven by the large firms' return-over-hurdle and the lending rate, new issues (which lower the hurdles of the
large sectors and of light_mfg, published as exchanges.month.hurdle_relief_*), and a crash hazard that rises with the index's gap over its 24-month trend.
Commodity side: futures in pepper and rubber (from October 1955), coconut oil and coir yarn (from 1957); open interest as a share of the crop; hedging damps the growers'
price move around its 12-month mean (published as exchanges.hedge, read by commodities and plantations). No ledger leg: the kit has no fees.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick
from ..engines.community import _months_between
from kerala_sim import yamlcache

MN = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def config() -> dict:
    return yamlcache.load((paths.SIM / "params" / "exchanges.yaml"))


def damp_prices(world, prices: dict, who: str) -> dict:
    """A-EX8: the growers' price move away from its 12-month mean is damped by the hedge share. A copy of `prices`; unchanged before the futures exist."""
    try:
        hedge = world.get("~exchanges.hedge", who) or {}
    except KeyError:
        return prices
    if not hedge:
        return prices
    out = dict(prices)
    for pn, h in hedge.items():
        if pn in out and h.get("damp"):
            out[pn] = float(h["ref"]) + (float(out[pn]) - float(h["ref"])) * (1.0 - float(h["damp"]))
    return out


class Exchanges(BaseEngine):
    key = "exchanges"
    cadence = frozenset({"M"})
    phase = "market"
    reads = ("~firms_agent.hurdle", "~money.credit", "drivers.month")
    writes = ("exchanges.month", "exchanges.hedge")
    posts = ()

    def __init__(self) -> None:
        self.cfg = config()
        self.s = {"listings": 0, "cap_lakh": 0.0, "index": None, "hist": [], "issue_labels": [], "ema": {}, "crashes": []}

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def _event(self, world, tick: Tick, text: str, importance: str = "high") -> dict:
        return {"date": f"1 {MN[tick.month]}", "y": tick.year, "m": tick.month, "day": 1, "section": "economy", "marker": "S", "importance": importance,
                "text": text, "run_id": getattr(world, "run_id", ""), "engine": self.key}

    def _large_gap(self, world) -> float | None:
        try:
            h = world.get("~firms_agent.hurdle", self.key) or {}
        except KeyError:
            return None
        by = h.get("by_sector")
        if not by:
            return None
        from .firms_agent import config as fcfg
        rets = {k: float(v["ret"]) for k, v in fcfg()["sectors"].items()}
        return sum(rets[k] - float(by[k]) for k in rets if k in by) / len(rets)

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        c, s, label = self.cfg, self.s, tick.label
        if label < c["active_from"]:
            return Result()
        res = Result(assumptions=["A-EX1", "A-EX2", "A-EX3", "A-EX4", "A-EX5", "A-EX6", "A-EX7", "A-EX8"])
        f = c["founding"]
        if label == f["act"]["label"]:
            res.events.append(self._event(world, tick, f"The {f['act']['title']} comes into force: share dealing and forward contracts are regulated, and the Reserve Bank begins licensing exchanges."))
        if label == f["commodity_exchange"]["label"]:
            res.events.append(self._event(world, tick, "The Cochin Commodity Exchange opens at Mattancherry, with futures in pepper and rubber."))
        stock_on = label >= f["stock_exchange"]["label"]
        crash_fall = 0.0
        ix = c["index"]
        if label == f["stock_exchange"]["label"]:
            s["listings"], s["index"] = int(c["listings_start"]), float(ix["start"])
            s["cap_lakh"] = s["listings"] * float(c["cap_per_listing_lakh"])
            res.events.append(self._event(world, tick, f"The Cochin Stock Exchange opens with {s['listings']} listed companies, among them the KIRI's minority holdings and the larger business groups."))
        elif stock_on:
            gap = self._large_gap(world)
            try:
                lend = float((world.get("~money.credit", self.key) or {}).get("lending_rate", ix["rate_ref"]))
            except KeyError:
                lend = float(ix["rate_ref"])
            g = (gap if gap is not None else float(ix["gap_ref"])) - float(ix["gap_ref"])
            mu = (float(ix["drift_year"]) + float(ix["beta_gap"]) * g - float(ix["beta_rate"]) * (lend - float(ix["rate_ref"]))) / 12.0
            an = ix.get("anchor") or {}
            if an and label >= str(an.get("from", "9999-99")):
                # A-EX3b: the index is a level, not an integral of the gap. Log index moves at kappa a year towards a fair value: the index at the
                # switch, grown at drift_year, times exp(beta_gap x gap - beta_rate x rate gap). A lasting gap moves the level once, not for ever.
                a0 = s.setdefault("anchor0", [s["index"], tick.year * 12 + tick.month])
                yrs = (tick.year * 12 + tick.month - int(a0[1])) / 12.0
                fair = float(a0[0]) * math.exp(float(ix["drift_year"]) * yrs + float(ix["beta_gap"]) * g - float(ix["beta_rate"]) * (lend - float(ix["rate_ref"])))
                mu = (float(ix["drift_year"]) + float(an.get("kappa", 0.5)) * (math.log(fair) - math.log(s["index"]))) / 12.0
            ni = s["index"] * math.exp(mu + float(ix["sigma_month"]) * float(rng.standard_normal()))
            cr = c["crash"]
            h = s["hist"][-int(cr["window"]):]
            if len(h) >= int(cr["min_history"]):
                trend = sum(h) / len(h)
                p = min(float(cr["cap"]), float(cr["base"]) + float(cr["k"]) * max(0.0, math.log(ni / trend)))
                hit = float(rng.random()) < p
                res.draws.append({"engine": self.key, "label": label, "what": "exchange crash", "p": round(p, 5), "value": int(hit)})
                if hit:
                    crash_fall = float(rng.uniform(cr["fall_lo"], cr["fall_hi"]))
                    ni *= 1.0 - crash_fall
                    s["crashes"].append({"label": label, "fall": round(crash_fall, 4)})
                    res.events.append(self._event(world, tick, f"The Cochin Stock Exchange crashes: the share index falls {100 * crash_fall:.0f}% in a month."))
            s["index"] = ni
            iss = c["issues"]
            lam = float(iss["per_year"]) * math.exp(float(iss["index_k"]) * max(0.0, math.log(ni / float(ix["start"])))) / 12.0
            for _ in range(int(rng.poisson(lam))):
                s["issue_labels"].append(label)
                if float(rng.random()) < float(iss["new_listing_share"]):
                    s["listings"] += 1
            s["cap_lakh"] = s["listings"] * float(c["cap_per_listing_lakh"]) * ni / float(ix["start"])
        if stock_on:
            s["hist"].append(s["index"])
        s["issue_labels"] = [x for x in s["issue_labels"] if _months_between(x, label) < 12]
        n12 = len(s["issue_labels"])
        rl = c["relief"]
        large = min(float(rl["cap_large"]), n12 * float(rl["per_issue_large"]))
        world.put("exchanges.month", {"label": label, "listings": s["listings"], "index": round(s["index"] or 0.0, 3), "cap_lakh": round(s["cap_lakh"], 2), "issues_12m": n12,
                                      "hurdle_relief_large": round(large, 6), "hurdle_relief_light": round(large * float(rl["light_mult"]), 6)}, self.key)
        # commodity side
        fu = c["futures"]
        try:
            prices = world.get("drivers.month", self.key)["prices"]
        except KeyError:
            prices = {}
        hedge, oi_t, ema_n = {}, 0.0, float(fu["ema_months"])
        for name, cc in c["commodities"].items():
            pn = cc.get("price")
            if pn and pn in prices:
                p0 = float(prices[pn])
                s["ema"][name] = p0 if name not in s["ema"] else s["ema"][name] + (p0 - s["ema"][name]) * 2.0 / (ema_n + 1.0)
            if label < cc["from"]:
                continue
            share = float(fu["max_share"]) * min(1.0, (_months_between(cc["from"], label) + 1) / float(fu["ramp_months"]))
            oi_t += share * float(cc["crop_t"])
            if pn and pn in prices:
                hedge[pn] = {"damp": round(min(1.0, float(fu["hedge_k"]) * share), 5), "ref": round(s["ema"][name], 5)}
        world.put("exchanges.hedge", hedge, self.key)
        res.indicators = {"exch_listings": s["listings"], "exch_index": round(s["index"] or 0.0, 2), "exch_cap_lakh": round(s["cap_lakh"], 1),
                          "exch_futures_oi_t": round(oi_t, 1), "exch_crash": round(crash_fall, 4)}
        return res

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "exchanges.json").write_text(json.dumps(self.s), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "exchanges.json"
        if p.is_file():
            self.s = json.loads(p.read_text(encoding="utf-8"))
