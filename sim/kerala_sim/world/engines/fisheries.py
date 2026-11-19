"""X1 fisheries and the coast (sim/design/D39-fisheries.md, D27 phase 5), first cut F0-F2. Phase `physical`, after climate, monthly; fleet
decisions each January. Off to 1958, shadow from 1959-01. Every draw is on the engine's own hashed generator, never the World's.

Each month (A-FH-*, sim/ENGINES.md):
  season    effort = boats x base days x the month's season share x (1 - ban share), country craft lose days to storms (A-FH-1, C05)
  catch     q x effort x biomass, three groups (pelagic, prawn, demersal), three fleets (country, motorised, mechanised), four divisions
  stocks    Schaefer surplus production with an AR(1) recruitment shock drawn each January; K and q solved so 1959 is at equilibrium
  prices    home fish price by landings (elasticity -0.8), prawn export price on the CPI (no drivers series for shrimp: A-FH-4b)
  exports   prawn exports = min(prawn catch x export share, cold-chain capacity)
  incomes   revenue, costs and profit per boat; January entry and exit of mechanised boats against the opening profit, berths and licences
  conflict  trawler-country boat clashes by division, Poisson with memory
  index     fisheries.index = this month's catch value at opening prices over the same month at the opening state (1 in January 1959)

Links: `econ_output` (econ_m), `channels`, `proposals`. Not built (D39 section 9): `exports`, `c1_price`, `justice`, `politics`,
`research`, `x2_brackish`, `labour`, inland fisheries, the real-mode backtest.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np

from ... import paths, yamlcache
from ..contract import BaseEngine, Result, Tick
from ..levers import overlay
from .. import prices_link

FILE = paths.SIM / "params" / "fisheries.yaml"
DIVS = ("travancore", "cochin", "malabar", "canara")
GROUPS = ("pelagic", "prawn", "demersal")
FLEETS = ("country", "motorised", "mechanised")


def base() -> dict:
    return yamlcache.load(FILE) or {}


def par(world, label: str) -> dict:
    eng = getattr(world, "by_key", {}).get("params") if world is not None else None
    p, _ = overlay(base(), getattr(eng, "tree", None), "fisheries", label)
    return p


def live(world, name: str, label: str) -> bool:
    v = ((par(world, label).get("links") or {}).get(name) or {}).get("live_from", 9999)
    return int(label[:4]) >= int(float(v))


def read(world, label: str, name: str, path: str):
    if world is None or not live(world, name, label):
        return None
    return getattr(world, "lag", {}).get(path)


def _rng(label: str, salt: str) -> np.random.Generator:
    return np.random.default_rng(int(hashlib.sha256(f"fisheries:{label}:{salt}".encode()).hexdigest()[:12], 16))


def _get(world, key, who, default=None):
    try:
        v = world.get(key, who)
        return default if v is None else v
    except KeyError:
        return default


def effort(p: dict, boats: dict, month: int, rain: dict) -> dict:
    """A-FH-1: boat-days by fleet and division this month."""
    reg = p["regulation"]
    ban = min(1.0, float(reg["monsoon_ban_days"]) / 30.0) if month == int(reg["ban_start_month"]) else 0.0
    if month == int(reg["ban_start_month"]) + 1:
        ban = min(1.0, max(0.0, float(reg["monsoon_ban_days"]) - 30.0) / 31.0)
    out = {}
    for f in FLEETS:
        s = float(p["season"][f][f"m{month}"]) * float(p["fleet"]["days_base"][f])
        for d in DIVS:
            wet = month in [int(x) for x in p.get("storm_months", [])]
            storm = 1.0 - float(p["storm_k"]) * min(1.0, max(0.0, float(rain.get(d, 1.0)) - 1.0)) if (f == "country" and wet) else 1.0
            out[(f, d)] = float(boats[f][d]) * s * max(0.0, storm) * ((1.0 - ban) if f == "mechanised" else 1.0)
    return out


def catch(q: dict, E: dict, B: dict, p: dict) -> dict:
    """A-FH-2: tonnes by (group, fleet, division). An inshore zone moves mechanised prawn and demersal effort offshore at a lower q."""
    reg = p["regulation"]
    off = float(reg["offshore_q_mult"]) if float(reg["inshore_km"]) > 0 else 1.0
    out = {}
    for g in GROUPS:
        for f in FLEETS:
            for d in DIVS:
                m = off if (f == "mechanised" and g != "pelagic") else 1.0
                out[(g, f, d)] = q[g][f] * m * E[(f, d)] * B[g]
    return out


def schaefer(B: float, K: float, r: float, z: float, C: float) -> float:
    return max(0.0, B + r / 12.0 * B * (1.0 - B / K) * math.exp(z) - C)


class Fisheries(BaseEngine):
    key = "fisheries"
    cadence = frozenset({"M"})
    phase = "physical"
    after = ("climate",)
    reads = ("climate.month", "~econ.year", "~fisheries.index", "~money.month")   # ~fisheries.index: so econ_m finds it in the lag (FH01)
    writes = ("fisheries.month", "fisheries.index", "fisheries.year")
    posts = ()

    def __init__(self) -> None:
        self.st: dict | None = None

    def _open(self, world, p) -> dict:
        o, fl = p["opening"], p["fleet"]
        ey = _get(world, "~econ.year", self.key, {}) or {}
        w = float(ey.get("emp_fisheries", 0.0) or 0.0) / 100.0 * float(ey.get("workers_k", 0.0) or 0.0) * 1000.0
        if w <= 0:
            w = float(o["workers_fallback"])
        mech = {d: float(o["mechanised_boats"][d]) for d in DIVS}
        crew_c = max(0.0, w - sum(mech.values()) * float(fl["crew_per_boat"]["mechanised"]))
        boats = {"country": {d: crew_c * float(o["coast_share"][d]) / float(fl["crew_per_boat"]["country"]) for d in DIVS},
                 "motorised": {d: 0.0 for d in DIVS}, "mechanised": mech}
        L = float(o["landings_t"]) * (1.0 + float(o["canara_add_share"]))          # tonnes a year
        b0 = float(o["beta0"])
        K, B, q = {}, {}, {}
        mean_E = {f: sum(float(boats[f][d]) * float(fl["days_base"][f]) * sum(float(v) for v in p["season"][f].values()) / 12.0 for d in DIVS) for f in FLEETS}
        for g in GROUPS:
            Lg = L * float(o["group_share"][g])
            K[g] = Lg / (float(p["stocks"]["r"][g]) * b0 * (1.0 - b0))
            B[g] = b0 * K[g]
            # q by fleet so the year's mean monthly catch is the target split (mechanised pelagic q a fraction of its demersal q)
            q[g] = {}
            for f in FLEETS:
                share = float(o["fleet_share"][f])
                q[g][f] = (Lg / 12.0 * share / (mean_E[f] * B[g])) if mean_E[f] > 0 and share > 0 else 0.0
            if q[g]["motorised"] == 0.0:
                q[g]["motorised"] = q[g]["country"] * 1.5          # an outboard's catch per day over a country craft's (C)
        pm = float(fl["mech_pelagic_q_mult"])
        q["pelagic"]["mechanised"] *= pm
        cc = p["cold_chain"]
        exp0 = float(cc["exports0_t"]) / 12.0
        prawn_m = L * float(o["group_share"]["prawn"]) / 12.0
        return {"K": K, "B": B, "B0": dict(B), "q": q, "z": {g: 0.0 for g in GROUPS}, "boats": boats, "boats0": json.loads(json.dumps(boats)),
                "export_share": exp0 / max(prawn_m, 1e-9), "cap_t": exp0 * float(cc["capacity_mult"]), "exports0": exp0,
                "berths": {d: max(10.0, float(p["harbour"]["berth_mult"]) * mech[d]) for d in DIVS},
                "home0": None, "price_hist": [], "profit": {f: [] for f in FLEETS}, "pi0": {}, "H": {d: 0.0 for d in DIVS},
                "cpue0": None, "clash_hist": [], "year_acc": {}, "year": None}

    def _rain(self, world) -> dict:
        cl = _get(world, "climate.month", self.key, {}) or {}
        return {d: float((v or {}).get("ratio", 1.0)) for d, v in (cl.get("by_div") or {}).items()}

    def _jan(self, p, tick) -> None:
        st, fl = self.st, p["fleet"]
        g = _rng(tick.label, "recruit")
        for gr in GROUPS:
            st["z"][gr] = float(p["stocks"]["ar1"][gr]) * st["z"][gr] + float(g.normal(0.0, float(p["stocks"]["sigma"][gr])))
        if st["year"] is None:
            return
        for f in ("mechanised", "country"):
            hist = st["profit"][f]
            if not hist or f not in st["pi0"]:
                continue
            pi = sum(hist) / len(hist)
            ratio = pi / st["pi0"][f] if st["pi0"][f] > 0 else 1.0
            for d in DIVS:
                n = st["boats"][f][d]
                if f == "mechanised":
                    entry = float(fl["kappa"]) * max(n, 1.0) * max(0.0, ratio - 1.0) + float(p["programme"]["boats"][d])
                    exit_ = float(fl["chi"]) * n * max(0.0, 1.0 - ratio / float(fl["pi_min_share"]))
                    berths = st["berths"][d] + float(p["harbour"]["add"][d])
                    st["boats"][f][d] = max(0.0, min(n + entry - exit_, berths))
                else:
                    st["boats"][f][d] = max(0.0, n * (1.0 + float(fl["chi_country"]) * max(-1.0, min(1.0, ratio - 1.0))))
            tot = sum(st["boats"]["mechanised"].values())
            cap = float(p["regulation"]["licence_cap"])
            if f == "mechanised" and tot > cap:
                st["boats"]["mechanised"] = {d: v * cap / tot for d, v in st["boats"]["mechanised"].items()}

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        p = par(world, tick.label)
        if tick.label < str(p.get("shadow_from", "1959-01")):
            return Result()
        if self.st is None:
            self.st = self._open(world, p)
        st = self.st
        if tick.month == 1:
            self._jan(p, tick)
        st["year"] = tick.year
        rain = self._rain(world)
        E = effort(p, st["boats"], tick.month, rain)
        C = catch(st["q"], E, st["B"], p)
        # the opening state's catch this month (the index base): opening fleet, opening biomass, no regulation, normal rain
        E0 = effort({**p, "regulation": {**p["regulation"], "monsoon_ban_days": 0}}, st["boats0"], tick.month, {})
        C0 = catch(st["q"], E0, st["B0"], {**p, "regulation": {**p["regulation"], "inshore_km": 0}})
        by_g = {g: sum(v for (gg, f, d), v in C.items() if gg == g) for g in GROUPS}
        by_g0 = {g: sum(v for (gg, f, d), v in C0.items() if gg == g) for g in GROUPS}
        pr = p["prices"]
        val = lambda bg: sum(bg[g] * float(pr["prawn_rs_t" if g == "prawn" else "fish_rs_t"]) for g in GROUPS)
        index = val(by_g) / max(val(by_g0), 1e-9)
        for g in GROUPS:
            st["B"][g] = schaefer(st["B"][g], st["K"][g], float(p["stocks"]["r"][g]), st["z"][g], by_g[g])
        # prices and exports (A-FH-4, A-FH-5)
        ey = _get(world, "~econ.year", self.key, {}) or {}
        cpi = prices_link.cpi(world, self.key, tick.year, ey, 1.0)        # A-D42-O03: money's CPI from 1959
        if st.get("cpi0") is None:
            st["cpi0"] = cpi
        cpi_r = cpi / st["cpi0"]
        cap = st["cap_t"] + float(p["cold_chain"]["add_t_month"])
        exports = min(by_g["prawn"] * st["export_share"], cap)
        home = sum(by_g.values()) - exports
        home0 = sum(by_g0.values()) - min(by_g0["prawn"] * st["export_share"], st["cap_t"])
        raw = cpi_r * (max(home, 1e-9) / max(home0, 1e-9)) ** (1.0 / float(pr["home_elasticity"]))
        st["price_hist"] = (st["price_hist"] + [raw])[-int(pr["home_smooth_months"]):]
        home_rel = sum(st["price_hist"]) / len(st["price_hist"])
        prawn_rel = cpi_r
        # incomes (A-FH-6)
        fl = p["fleet"]
        prof = {}
        for f in FLEETS:
            rev = 0.0
            for g in GROUPS:
                cg = sum(C[(g, f, d)] for d in DIVS)
                if g == "prawn":
                    xs = exports / max(by_g["prawn"], 1e-9)
                    rev += cg * (xs * float(pr["prawn_rs_t"]) * prawn_rel + (1 - xs) * float(pr["fish_rs_t"]) * home_rel)
                else:
                    rev += cg * float(pr["fish_rs_t"]) * home_rel
            days = sum(E[(f, d)] for d in DIVS)
            n = sum(st["boats"][f].values())
            cost = days * float(fl["cost_per_day_rs"][f]) * cpi_r
            prof[f] = (rev - cost) / n if n > 0 else 0.0
            st["profit"][f] = (st["profit"][f] + [prof[f]])[-12:]
            if f not in st["pi0"] and len(st["profit"][f]) == 12:
                st["pi0"][f] = sum(st["profit"][f]) / 12.0                 # the opening year's profit is the reference (A-FH-7)
        # conflict (A-FH-8)
        cf, reg = p["conflict"], p["regulation"]
        inshore = float(reg["inshore_effort_share"]) if float(reg["inshore_km"]) > 0 else 1.0
        cpue_c = {d: sum(C[(g, "country", d)] for g in GROUPS) / max(E[("country", d)], 1e-9) for d in DIVS}
        if st["cpue0"] is None:
            st["cpue0"] = {d: sum(C0[(g, "country", d)] for g in GROUPS) / max(E0[("country", d)], 1e-9) for d in DIVS}
        gc = _rng(tick.label, "conflict")
        clashes, deaths = {}, {}
        dec = math.exp(-1.0 / float(cf["tau_months"]))
        for d in DIVS:
            em = E[("mechanised", d)] * inshore
            O = em / max(em + E[("country", d)], 1e-9)
            fall = max(0.0, 1.0 - cpue_c[d] / st["cpue0"][d]) if st["cpue0"][d] > 0 else 0.0
            lam = float(cf["c0"]) * O * (1.0 + fall) * (1.0 + float(cf["alpha"]) * st["H"][d])
            clashes[d] = int(gc.poisson(lam))
            m = float(cf["deaths_mean"])
            deaths[d] = int(sum(min(int(cf["deaths_cap"]), int(gc.poisson(m))) for _ in range(clashes[d])))
            st["H"][d] = st["H"][d] * dec + clashes[d]
        st["clash_hist"] = (st["clash_hist"] + [sum(clashes.values())])[-12:]
        cpue_rel = sum(cpue_c[d] * E[("country", d)] for d in DIVS) / max(sum(st["cpue0"][d] * E[("country", d)] for d in DIVS), 1e-9)
        pq = p["proposals"]
        props = []
        if sum(st["clash_hist"]) >= float(pq["clashes_12m"]) or cpue_rel < 1.0 - float(pq["cpue_fall"]):
            props.append({"kind": "trawl_regulation_demanded", "clashes_12m": sum(st["clash_hist"]), "cpue_country_rel": round(cpue_rel, 4)})
        mech = sum(st["boats"]["mechanised"].values())
        if any(st["boats"]["mechanised"][d] >= st["berths"][d] + float(p["harbour"]["add"][d]) - 0.5 and st["boats"]["mechanised"][d] > 0 for d in DIVS):
            props.append({"kind": "harbour_programme"})
        landings = sum(by_g.values())
        crew = sum(st["boats"][f][d] * float(fl["crew_per_boat"][f]) for f in FLEETS for d in DIVS)
        acc = st["year_acc"]
        for k, v in (("landings_t", landings), ("prawn_exports_t", exports), ("clashes", sum(clashes.values())), ("deaths", sum(deaths.values()))):
            acc[k] = acc.get(k, 0.0) + v
        month = {"label": tick.label, "biomass_t": {g: round(v, 0) for g, v in st["B"].items()}, "catch_t": {g: round(v, 1) for g, v in by_g.items()},
                 "catch_by_fleet_t": {f: round(sum(C[(g, f, d)] for g in GROUPS for d in DIVS), 1) for f in FLEETS},
                 "boats": {f: {d: round(v, 1) for d, v in st["boats"][f].items()} for f in FLEETS}, "crew": round(crew, 0),
                 "profit_per_boat_rs": {f: round(v, 2) for f, v in prof.items()}, "home_price_rel": round(home_rel, 5), "prawn_exports_t": round(exports, 1),
                 "cpue_country_rel": round(cpue_rel, 5), "clashes": clashes, "clash_deaths": deaths, "proposals": props,
                 "channels": {"fish_landings_t": round(landings, 1), "mechanised_boats": round(mech, 1), "cpue_country_rel": round(cpue_rel, 4),
                              "fish_clashes_12m": sum(st["clash_hist"]), "prawn_exports_t": round(exports, 1)}}
        world.put("fisheries.month", month, self.key)
        world.put("fisheries.index", {"label": tick.label, "fisheries": round(index, 9)}, self.key)
        if tick.month == 12:
            world.put("fisheries.year", {"year": tick.year, **{k: round(v, 1) for k, v in acc.items()},
                                         "mechanised_boats": round(mech, 1), "biomass_t": month["biomass_t"]}, self.key)
            st["year_acc"] = {}
        return Result(indicators={"fh_landings_t": round(landings, 0), "fh_index": round(index, 4), "fh_mech_boats": round(mech, 1),
                                  "fh_prawn_exports_t": round(exports, 1), "fh_clashes": sum(clashes.values()), "fh_cpue_country_rel": round(cpue_rel, 4)},
                      assumptions=["A-FH-1", "A-FH-2", "A-FH-3", "A-FH-4", "A-FH-4b", "A-FH-5", "A-FH-6", "A-FH-7", "A-FH-8", "A-FH-9"])

    def save(self, folder: Path) -> None:
        if self.st is None:
            return
        Path(folder).mkdir(parents=True, exist_ok=True)
        (Path(folder) / "fisheries.json").write_text(json.dumps(self.st, default=float), encoding="utf-8")

    def load(self, folder: Path) -> None:
        f = Path(folder) / "fisheries.json"
        if f.exists():
            self.st = json.loads(f.read_text(encoding="utf-8"))
