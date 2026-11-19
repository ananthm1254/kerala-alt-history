"""K2 international migration (sim/design/D35-migration.md, D27 phase 3), first cut: the stock of Kerala nationals abroad by destination and
origin division, departures, returns, forced returns, remittances (formal and informal), households with an emigrant, NRI deposits (an
indicator, KR-U10). Phase `physical`, after demography, monthly; each January the year's flows are computed (kits/abroad.py) and spread
evenly over the months. Off to 1958, shadow from 1959-01 (params/world_modes.yaml).

Destinations (KR-U1): india, ceylon, malaya_singapore, burma, gulf, uk, north_america, other. Ceylon and Malaya-Singapore open at the legacy
econ engine's end-1958 stocks (A-K2-10); the remittance per emigrant of every destination but the Gulf (sourced, A-K2-12) is scaled once at
the opening so the first month's remittance equals the legacy flow (A-K2-11). The Gulf follows the GCC's employment (A-K2-3, A-K2-4), fitted
on 1980-1990 by tools/k2_gulf_backtest.py.

Links (params/abroad.yaml, 9999 until the user sets a year): `remittance` (econ_m's transfer:remittance post = K2's monthly remittances) and
`politics` (channels). Not built yet (D35 section 9): the cell grid (community, sex, age, skill), the demography and population_adapter
links (A-DM-G1 stands), hh_cells, return_capital, land_saving, labour, worldresponse, immigration quotas, the air factor, passports.
"""
from __future__ import annotations

import json
from pathlib import Path

from ... import paths, yamlcache
from ..contract import BaseEngine, Result, Tick
from ..kits import abroad as ka
from ..levers import overlay
from .. import prices_link

FILE = paths.SIM / "params" / "abroad.yaml"
SHOCKS = paths.SIM / "params" / "abroad_shocks.yaml"
DESTS = ("india", "ceylon", "malaya_singapore", "burma", "gulf", "uk", "north_america", "other")
OLD = ("ceylon", "malaya_singapore", "burma")
CONST = ("india", "uk", "north_america", "other")


def base() -> dict:
    return yamlcache.load(FILE) or {}


def shocks() -> list[dict]:
    return (yamlcache.load(SHOCKS) or {}).get("forced_returns") or []


def par(world, label: str) -> dict:
    eng = getattr(world, "by_key", {}).get("params") if world is not None else None
    p, _ = overlay(base(), getattr(eng, "tree", None), "abroad", label)
    return p


def live(world, name: str, label: str) -> bool:
    v = ((par(world, label).get("links") or {}).get(name) or {}).get("live_from", 9999)
    return int(label[:4]) >= int(float(v))


def read(world, label: str, name: str, path: str):
    if world is None or not live(world, name, label):
        return None
    return getattr(world, "lag", {}).get(path)


def _get(world, key, who, default=None):
    try:
        v = world.get(key, who)
        return default if v is None else v
    except KeyError:
        return default


def legacy(world) -> tuple[dict, float]:
    """The legacy econ engine's end-of-last-year stocks (persons) and remittances (Rs lakh a year); ({}, 0) when absent."""
    mig = getattr(getattr((getattr(world, "by_key", {}) or {}).get("econ"), "model", None), "mig", None)
    if mig is None:
        return {}, 0.0
    st = mig.stock.sum(axis=0) * 1000.0
    return {"ceylon": float(st[0]), "malaya_singapore": float(st[1])}, float(mig.remittances.sum()) * 100.0


def year_flows(p: dict, stock: dict, year: int) -> dict:
    """The year's flows by destination: {dest: {stock, departures, returns, forced}} (A-K2-2..5, A-K2-9)."""
    acc, out = p["access"], {}
    forced = {s["dest"]: float(s["persons"]) for s in shocks() if int(s["year"]) == year}
    for d in OLD:
        out[d] = ka.old_year(stock[d], float(p["old"]["inflow_share"]), float(p["old"]["return_rate"]), float(acc[d]))
    for d in CONST:
        c = p["const"][d]
        out[d] = ka.const_year(stock[d], float(c["inflow"]), float(acc[d]), float(c["return_rate"]))
    out["gulf"] = ka.gulf_year(stock["gulf"], year, p["gulf"], access=float(acc["gulf"]), forced=forced.get("gulf", 0.0))
    for d in DESTS:
        out[d].setdefault("forced", 0.0)
    return out


class Abroad(BaseEngine):
    key = "abroad"
    cadence = frozenset({"M"})
    phase = "physical"
    after = ("demography",)
    reads = ("population.total", "~econ.year", "~money.month", "~rbk_policy.policy")   # D42: money's CPI (A-D42-O03), the peg (A-D42-L01)
    writes = ("abroad.month", "abroad.year")
    posts = ()

    def __init__(self) -> None:
        self.st: dict | None = None

    def _open(self, world, p, year: int = 0) -> dict:
        stock = {d: float(p["opening"][d]) for d in DESTS}
        leg, leg_remit = legacy(world)
        stock.update(leg)
        ey = _get(world, "~econ.year", self.key, {}) or {}
        if leg_remit <= 0:
            leg_remit = float(ey.get("remit_gdp_pct", 0.0) or 0.0) / 100.0 * float(ey.get("gdp_crore", 0.0) or 0.0) * 100.0
        r = p["remit"]
        gulf = stock["gulf"] * float(r["gulf"]) / 1e5
        rest = sum(stock[d] * float(r.get(d, r.get("india"))) for d in DESTS if d not in ("gulf",) + OLD) / 1e5
        old_raw = sum(stock[d] for d in OLD) * float(r["india"]) / 1e5
        scale = max(0.0, (leg_remit - gulf) / max(rest + old_raw, 1e-9)) if int(r["old_solve"]) else 1.0
        return {"stock": stock, "start": dict(stock), "end": dict(stock), "flows": {}, "year": None, "scale": scale, "legacy_remit_lakh": leg_remit,
                "cpi0": prices_link.cpi(world, self.key, year, ey, 1.0), "nri": 0.0, "by_div": {}}

    def _peg(self, world, p, year: int) -> float:
        """A-D42-L01: foreign earnings are converted at the rupee rate, so from `peg_from` the rupee remittance per emigrant scales by the RBK's
        effective peg (`~rbk_policy.policy` peg_rate, 1.0 = par, higher after a devaluation; the month before, as money's A-TD-3b reads it, not
        trade.fx, which reads abroad.month in the same month). 1.0 before."""
        if int(year) < int(float(p.get("peg_from", 9999))):
            return 1.0
        return float((_get(world, "~rbk_policy.policy", self.key, {}) or {}).get("peg_rate", 1.0) or 1.0)

    def _per(self, p, d) -> float:
        r = p["remit"]
        if d == "gulf":
            return float(r["gulf"])
        return float(r.get(d, r["india"])) * self.st["scale"]

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        p = par(world, tick.label)
        if tick.label < str(p.get("shadow_from", "1959-01")):
            return Result()
        if self.st is None:
            self.st = self._open(world, p, tick.year)
        st = self.st
        if st["year"] != tick.year:
            st["start"] = dict(st["end"])
            st["flows"] = year_flows(p, st["start"], tick.year)
            st["end"] = {d: st["flows"][d]["stock"] for d in DESTS}
            st["year"] = tick.year
        f = tick.month / 12.0
        st["stock"] = {d: st["start"][d] + f * (st["end"][d] - st["start"][d]) for d in DESTS}
        ey = _get(world, "~econ.year", self.key, {}) or {}
        cpi_r = prices_link.cpi_rel(world, self.key, tick.year, ey, st["cpi0"]) * self._peg(world, p, tick.year)
        by_dest = {d: st["stock"][d] * self._per(p, d) * cpi_r / 12.0 / 1e5 for d in DESTS}      # Rs lakh this month
        remit = sum(by_dest.values())
        formal = remit * float(p["remit"]["formal_share"])
        st["nri"] += formal * float(p["remit"]["deposit_share"])
        tot = sum(st["stock"].values())
        div = {dv: 0.0 for dv in p["division"]["gulf"]}
        for d in DESTS:
            w = p["division"]["gulf" if d == "gulf" else "other"]
            for dv in div:
                div[dv] += st["stock"][d] * float(w[dv])
        pop = float(_get(world, "population.total", self.key, 0.0) or 0.0)
        hh = pop / float(p["households"]["hh_size"]) if pop > 0 else 0.0
        hh_pct = 100.0 * tot / float(p["households"]["emigrants_per_household"]) / hh if hh > 0 else 0.0
        fl = st["flows"]
        month = {"label": tick.label, "stock": {d: round(v, 0) for d, v in st["stock"].items()}, "stock_total": round(tot, 0),
                 "by_division": {k: round(v, 0) for k, v in div.items()},
                 "departures_month": {d: round(fl[d]["departures"] / 12.0, 1) for d in DESTS},
                 "returns_month": {d: round((fl[d]["returns"]) / 12.0, 1) for d in DESTS},
                 "remittance_lakh": round(remit, 3), "remittance_formal_lakh": round(formal, 3), "remittance_by_dest_lakh": {d: round(v, 3) for d, v in by_dest.items()},
                 "nri_deposits_lakh": round(st["nri"], 2), "households_with_emigrant_pct": round(hh_pct, 3),
                 "channels": {"emigrants_k": round(tot / 1e3, 2), "gulf_share": round(st["stock"]["gulf"] / tot, 4) if tot else 0.0,
                              "returnee_k": round(sum(fl[d]["returns"] for d in DESTS) / 1e3, 2), "households_with_emigrant_pct": round(hh_pct, 3),
                              "immigrants_india_k": 0.0}}
        world.put("abroad.month", month, self.key)
        if tick.month == 12:
            world.put("abroad.year", {"year": tick.year, "flows": {d: {k: round(v, 1) for k, v in fl[d].items() if isinstance(v, (int, float))} for d in DESTS},
                                      "remittance_crore": None}, self.key)
        return Result(indicators={"k2_emigrants_k": round(tot / 1e3, 2), "k2_gulf_k": round(st["stock"]["gulf"] / 1e3, 2),
                                  "k2_remit_lakh": round(remit, 2), "k2_nri_deposits_lakh": round(st["nri"], 1), "k2_hh_emigrant_pct": round(hh_pct, 3)},
                      assumptions=["A-K2-2", "A-K2-3", "A-K2-4", "A-K2-5", "A-K2-10", "A-K2-11", "A-K2-12"])

    def save(self, folder: Path) -> None:
        if self.st is None:
            return
        Path(folder).mkdir(parents=True, exist_ok=True)
        (Path(folder) / "abroad.json").write_text(json.dumps(self.st, default=float), encoding="utf-8")

    def load(self, folder: Path) -> None:
        f = Path(folder) / "abroad.json"
        if f.exists():
            self.st = json.loads(f.read_text(encoding="utf-8"))
