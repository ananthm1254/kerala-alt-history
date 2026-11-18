"""The world commodity markets engine (D17 W2, design D17-world-deviation.md 4.4 (a) and 4.7): the world price delta by good, alternate against twin.

Phase `close`, after `worlddelta`. Shadow from 1957-01 (params/world_modes.yaml, its own switch; off before): nothing reads it, it posts nothing, it publishes no
indicator and so changes no Kerala indicator. No random draw. Parameters: params/world_markets.yaml; the model: world/markets.py.

What it does each month, for each good with a market model:
  1. Kerala's shipments in the alternate: the line `econ_m.exports.lines[good].lakh` (rupees, so price times quantity) divided by that line's price factor and the
     rupee peg, which gives a quantity index in the plan's units; summed from January (year to date).
  2. The twin's shipments: the twin's yearly quantity series for the good (twin tables; output or India's exports, by good, see QTY_SERIES), the year's figure.
  3. q = (alternate year-to-date over its own year-to-date of the base year 1957, same months) / (twin's year over its base year 1957) - 1 (A-WD-M2). Both sides
     are indexed to 1957 because the sim's plan units and the twin's tonnes are not the same measure; 1957 itself therefore shows q = 0 (the calibration year)
     and the first price delta is for 1958, the year the design's first live piece (commodity prices) would start.
  4. s = Kerala's share of world exports in the decade (data/world/kerala_export_shares.csv); k = years since the deviation began; p from markets.good_price_delta.
Publishes `worldmarkets.month` (every month) and `worldmarkets.year` (December: the year's mean price delta by good).
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick
from ..markets import Good, blend, good_price_delta
from ..twin import Twin
from kerala_sim import yamlcache

CFG = paths.SIM / "params" / "world_markets.yaml"
SHARES = paths.DATA / "world" / "kerala_export_shares.csv"
# the twin's yearly quantity of each good (series, area): Kerala's own output where the twin has it, India's exports (Kerala's share of them held steady) otherwise
QTY_SERIES = {"pepper": ("pepper_output_kl", "KL"), "cardamom": ("cardamom_output_kl", "KL"), "tea": ("tea_output_kl", "KL"),
              "cashew": ("cashew_kernels_india_export_t", "IN"), "coir": ("coir_india_export_t", "IN"), "copra": ("coconut_output_nuts_kl", "KL")}
FAO_NAME = {"pepper": "pepper", "cardamom": "cardamom (with nutmeg and mace)", "cashew": "cashew shelled", "coir": "coir (raw)", "tea": "tea", "copra": "copra"}
PERIODS = [(1969, "1961-69"), (1979, "1970s"), (1989, "1980s"), (1999, "1990s"), (2009, "2000s"), (2019, "2010s"), (9999, "2020-24")]


def load_cfg() -> dict:
    return yamlcache.load(CFG)


def goods(cfg: dict | None = None) -> dict[str, Good]:
    cfg = cfg or load_cfg()
    return {k: Good(k, v["eta_sr"], v["eta_lr"], v["eps_sr"], v["eps_lr"], v["ramp"], v["grade"], v.get("src", "")) for k, v in cfg["goods"].items()}


def load_shares(path: Path = SHARES) -> dict:
    d = pd.read_csv(path)
    return {(r.good, r.period): float(r.kerala_world_share) for r in d.itertuples()}


def period_of(year: int) -> str:
    return next(lab for top, lab in PERIODS if year <= top)


def compute_q(ytd_alt: float, base_alt_ytd: float | None, tw_year: float | None, tw_base: float | None) -> float | None:
    """q = (alternate year to date over its base) / (twin's year over its base) - 1; None where a side is missing or zero."""
    if not base_alt_ytd or not tw_year or not tw_base or ytd_alt is None:
        return None
    return (ytd_alt / base_alt_ytd) / (tw_year / tw_base) - 1.0


class WorldMarkets(BaseEngine):
    key = "worldmarkets"
    cadence = frozenset({"M"})
    phase = "close"
    after = ("worlddelta",)
    reads = ("econ_m.exports", "~rbk_policy.policy")
    writes = ("worldmarkets.month", "worldmarkets.year")
    posts = ()

    def __init__(self) -> None:
        self.cfg = load_cfg()
        self.goods = goods(self.cfg)
        self.shares = load_shares()
        self.twin: Twin | None = None
        self.ytd: dict = {}            # good -> year-to-date quantity index of the alternate
        self.base: dict = {}           # good -> {"cum": [12 year-to-date values of the base year], "tw": the twin's base-year figure}
        self.onset: dict = {}          # good -> (year, month) the deviation began, or None
        self.pd_sum: dict = {}         # good -> [sum of the year's price deltas, months]

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def _get(self, world, path):
        try:
            return world.get(path, self.key)
        except KeyError:
            return None

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        if self.twin is None:
            self.twin = Twin()
        y, m = tick.year, tick.month
        if m == 1:
            self.ytd, self.pd_sum = {}, {}
        ex = self._get(world, "econ_m.exports")
        peg = float((self._get(world, "~rbk_policy.policy") or {}).get("peg_rate", 1.0)) or 1.0
        by = int(self.cfg["base_year"])
        out: dict = {}
        for g, G in self.goods.items():
            line = ((ex or {}).get("lines") or {}).get(self.cfg["goods"][g]["sim"])
            ser, area = QTY_SERIES[g]
            tw = self.twin.value(ser, area, y)
            rec: dict = {"grade": G.grade, "twin_series": ser, "twin_grade": tw[1] if tw else None}
            if line is None or tw is None:
                rec["gap"] = "no shipments line published" if line is None else f"no twin figure for {ser} in {y}"
                out[g] = rec
                continue
            pf = float(line.get("price_factor", 1.0)) or 1.0
            vol = float(line["lakh"]) / (pf * peg)
            self.ytd[g] = self.ytd.get(g, 0.0) + vol
            if y == by:
                b = self.base.setdefault(g, {"cum": [None] * 12, "tw": float(tw[0])})
                b["cum"][m - 1] = self.ytd[g]
                b["tw"] = float(tw[0])
                rec.update(q=0.0, base_year=True, price_delta=0.0)
                out[g] = rec
                continue
            b = self.base.get(g)
            q = compute_q(self.ytd[g], (b["cum"][m - 1] if b else None), float(tw[0]), (b["tw"] if b else None))
            if q is None:
                rec["gap"] = "no base year for this good (the run did not pass through 1957, or a side is zero)"
                out[g] = rec
                continue
            clip = float(self.cfg["q_clip"])
            qc = max(-clip, min(clip, q))
            if abs(q) > abs(qc):
                rec["q_clipped_from"] = round(q, 4)
            on = self.onset.get(g)
            if abs(qc) > float(self.cfg["onset_threshold"]):
                if on is None:
                    on = self.onset[g] = (y, m)
            else:
                on = self.onset[g] = None
            k = ((y - on[0]) * 12 + (m - on[1])) / 12.0 if on else 0.0
            s = self.shares.get((FAO_NAME[g], period_of(y)), 0.0)
            eta, eps = blend(G.eta_sr, G.eta_lr, k, G.ramp), blend(G.eps_sr, G.eps_lr, k, G.ramp)
            p = good_price_delta(G, s, qc, k)
            rec.update(q=round(qc, 6), s=round(s, 5), k=round(k, 3), eta=round(eta, 4), eps=round(eps, 4), price_delta=round(p, 6),
                       price_delta_short_run=round(good_price_delta(G, s, qc, 0.0), 6), price_delta_long_run=round(good_price_delta(G, s, qc, 1e9), 6))
            ps = self.pd_sum.setdefault(g, [0.0, 0])
            ps[0] += p
            ps[1] += 1
            out[g] = rec
        world.put("worldmarkets.month", {"label": tick.label, "base_year": by, "goods": out,
                                         "price_delta": {g: r["price_delta"] for g, r in out.items() if "price_delta" in r}}, self.key)
        if m == 12:
            world.put("worldmarkets.year", {"year": y, "mean_price_delta": {g: v[0] / v[1] for g, v in self.pd_sum.items() if v[1]}}, self.key)
        return Result()

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "worldmarkets.json").write_text(json.dumps({"ytd": self.ytd, "base": self.base, "onset": self.onset, "pd_sum": self.pd_sum}), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "worldmarkets.json"
        if p.is_file():
            j = json.loads(p.read_text(encoding="utf-8"))
            self.ytd, self.base, self.pd_sum = j.get("ytd", {}), j.get("base", {}), j.get("pd_sum", {})
            self.onset = {g: (tuple(v) if v else None) for g, v in j.get("onset", {}).items()}
