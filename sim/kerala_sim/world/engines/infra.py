"""I1 infrastructure (sim/design/D33-infrastructure.md, D27 phase 3). Phase `public`, after development, capacity and government, monthly.
Off to 1958, shadow from 1959-01 (params/world_modes.yaml): it computes and publishes `infra.power`, `infra.month`, `infra.network`,
`infra.irrigation`, `infra.water`, `infra.air`, `infra.proposals` and `infra.ledger`; other engines read them only behind the dated links of
params/infra.yaml (levers `infra.links.*`), each 9999 until the user sets a year:

  power         capacity's load-shedding bus, firms' power_ok and government's issue read infra.power instead of development.power
  plan_heads    capacity's road and irrigation schemes stop (the Plan's money becomes I1's projects)
  irrigation    agriculture reads infra.irrigation instead of development.irrigation
  network       hours and rice wedges for D1 and K2 (the transport engine is off from 1959-01, IF-U9)
  import_cap    agriculture's rice import cap = 60,000 t x Cochin's capacity / opening (A-IF-16)
  health_water  health's sanitation index from safe water and latrines (A-IF-17)
  air           Gulf seats a week into K2
  budget        O&M of the assets opened since 1959 (A-IF-18)
  channels      the channels in infra.month for the catalogue's `when`

Power (A-IF-1..7): demand = development's opening base load plus Fund need, the industrial part growing with the real value added of the
electricity-using sectors and the domestic part with connections and real income per head; supply = development's canon plants (read each
month, counted once) plus I1's own, hydro scaled by rain availability; shortfall = max(0, 1 - firm supply / demand), development's meaning.
Projects (kits/projects.py, A-IF-10..15): the Annual Plan's heads fill envelopes; each July the six-year power gap orders hydro sites and a
thermal template; big ones are proposals (IF-U1 b), the rest start; what no project uses buys minor works (connections, roads, irrigation,
water, latrines, phone lines, seats). Assumptions A-IF-* in sim/ENGINES.md.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from ... import paths, yamlcache
from ..contract import BaseEngine, Result, Tick
from ..kits import projects as pk
from ..levers import overlay
from .. import prices_link

FILE = paths.SIM / "params" / "infra.yaml"
SITES = paths.SIM / "params" / "infra" / "sites.csv"


def base() -> dict:
    return yamlcache.load(FILE) or {}


def par(world, label: str) -> dict:
    eng = getattr(world, "by_key", {}).get("params") if world is not None else None
    p, _ = overlay(base(), getattr(eng, "tree", None), "infra", label)
    return p


def live(world, name: str, label: str) -> bool:
    v = ((par(world, label).get("links") or {}).get(name) or {}).get("live_from", 9999)
    return int(label[:4]) >= int(float(v))


def read(world, label: str, name: str, path: str):
    """The lagged value of `path` for a reader whose link `name` is live at `label`, else None (the A-LK-0 pattern)."""
    if world is None or not live(world, name, label):
        return None
    return getattr(world, "lag", {}).get(path)


def sites() -> list[dict]:
    with open(SITES, encoding="utf-8") as f:
        return [r for r in csv.DictReader(f)]


def _get(world, key, who, default=None):
    try:
        v = world.get(key, who)
        return default if v is None else v
    except KeyError:
        return default


class Infra(BaseEngine):
    key = "infra"
    cadence = frozenset({"M"})
    phase = "public"
    after = ("development", "capacity", "government")
    reads = ("development.power", "development.irrigation", "climate.month", "~econ_m.sector_month", "~econ.year", "government.budget", "population.total",
             "~infra.power", "~infra.irrigation", "~infra.water", "~infra.network", "~infra.air", "~infra.month", "~infra.ledger",
             "~money.month")
    writes = ("infra.power", "infra.month", "infra.network", "infra.irrigation", "infra.water", "infra.air", "infra.proposals", "infra.ledger")
    posts = ()

    def __init__(self) -> None:
        self.st: dict | None = None

    # ------------------------------------------------------------------ opening
    def _open(self, world, tick, p) -> dict:
        dp = _get(world, "development.power", self.key, {}) or {}
        hist = (getattr(world.by_key.get("development"), "history", {}) or {}).get(tick.label) or {}
        dev_pw = hist.get("power") or {}
        ey = _get(world, "~econ.year", self.key, {}) or {}
        roads = dict(p["roads"]["km_open"])
        irr = _get(world, "development.irrigation", self.key, {}) or {}
        return {
            "opened": tick.label,
            "demand0_mw": float(dp.get("base_load_mw", 0.0)) + float(dev_pw.get("need_mw", 0.0)),
            "va0": None, "inc0": None, "base_growth": 0.0,
            "connections": float(p["power"]["connections_open"]), "connections0": float(p["power"]["connections_open"]), "waiting": 0.0,
            "own_mw": {"hydro": 0.0, "hydro_storage": 0.0, "thermal": 0.0},
            "rain": {d: [1.0] * int(p["power"]["hydro"]["storage_window_months"]) for d in p["divisions"]},
            "roads_km": roads, "roads0": sum(roads.values()),
            "cochin_mt": float(p["ports"]["cochin_mt_open"]), "cochin_mt0": float(p["ports"]["cochin_mt_open"]),
            "gdp0": float(ey.get("gdp_crore", 0.0) or 0.0) / max(prices_link.cpi_year(world, self.key, tick.year, ey, 1.0), 1e-9),
            "phone_lines": float(p["telecom"]["lines_open"]), "seats": {"gulf": float(p["air"]["gulf_seats_week_open"]), "other": float(p["air"]["other_seats_week_open"])},
            "water": {"safe": float(p["water"]["safe_open"]), "latrine": float(p["water"]["latrine_open"])},
            "irr_extra_ha": 0.0, "dev_irr_acres0": float(irr.get("irrigated_acres", 0.0)),
            "env": {}, "plan_year": None, "plan_by_head": {},
            "reg": {}, "seq": 0, "demand_hist": [], "om_base_lakh": 0.0, "log": [],
        }

    # ------------------------------------------------------------------ power
    def _avail(self, st, p, climate) -> tuple[float, float]:
        bd = (climate or {}).get("by_div") or {}
        for d in p["divisions"]:
            r = float((bd.get(d) or {}).get("ratio", 1.0) or 1.0)
            st["rain"][d] = (st["rain"][d] + [r])[-int(p["power"]["hydro"]["storage_window_months"]):]
        h = p["power"]["hydro"]
        e, lo, hi = float(h["rain_elasticity"]), float(h["avail_floor"]), float(h["avail_cap"])

        def mean_w(n):
            vals = [np.mean(st["rain"][d][-n:]) for d in ("travancore", "cochin", "malabar") if st["rain"][d]]
            return float(np.mean(vals)) if vals else 1.0
        sto = min(hi, max(lo, mean_w(int(h["storage_window_months"])) ** e))
        ror = min(hi, max(lo, mean_w(int(h["ror_window_months"])) ** e))
        return sto, ror

    def _power(self, world, tick, p) -> dict:
        st = self.st
        dp = _get(world, "development.power", self.key, {}) or {}
        hist = (getattr(world.by_key.get("development"), "history", {}) or {}).get(tick.label) or {}
        dev_pw = hist.get("power") or {}
        dev_thermal = float(dev_pw.get("thermal_mw", 0.0) or 0.0)
        dev_hydro = float(dp.get("supply_mw", 0.0)) - dev_thermal
        # demand (A-IF-1, A-IF-2)
        dm = p["power"]["demand"]
        ey = _get(world, "~econ.year", self.key, {}) or {}
        cpi = max(prices_link.cpi(world, self.key, tick.year, ey, 1.0), 1e-9)          # A-D42-O03: the month's values by money's CPI from 1959
        cpi_y = max(prices_link.cpi_year(world, self.key, tick.year, ey, 1.0), 1e-9)   # the annual GDP by money's mean over the same year
        sm = (_get(world, "~econ_m.sector_month", self.key, {}) or {}).get("sectors") or {}
        va = sum(float((sm.get(s) or {}).get("value_lakh", 0.0)) for s in dm["sectors"]) / cpi
        pop = float(_get(world, "population.total", self.key, 0.0) or 0.0)
        inc = (float(ey.get("gdp_crore", 0.0) or 0.0) / cpi_y) / max(pop, 1.0)
        if st["va0"] is None and va > 0:
            st["va0"] = va
        if st["inc0"] is None and inc > 0:
            st["inc0"] = inc
        va_r = va / st["va0"] if st["va0"] else 1.0
        inc_r = inc / st["inc0"] if st["inc0"] else 1.0
        sh = float(dm["industrial_share"])
        d0 = float(st["demand0_mw"])
        demand = d0 * (sh * va_r ** float(dm["va_elasticity"]) + (1.0 - sh) * (st["connections"] / st["connections0"]) * inc_r ** float(dm["hh_income_elasticity"]))
        # supply (A-IF-4..6)
        sto, ror = self._avail(st, p, _get(world, "climate.month", self.key, {}))
        own = st["own_mw"]
        hydro_firm = dev_hydro * sto + own["hydro_storage"] * sto + (own["hydro"] - own["hydro_storage"]) * ror
        thermal = (dev_thermal + own["thermal"]) * float(p["power"]["thermal"]["availability"])
        firm = hydro_firm + thermal + float(p["power"]["india_import_mw"])
        shortfall = max(0.0, 1.0 - firm / demand) if demand > 0 else 0.0
        installed = dev_hydro + dev_thermal + own["hydro"] + own["thermal"]
        st["demand_hist"] = (st["demand_hist"] + [demand])[-12 * 6:]
        avail = max(0.0, firm - demand)
        need = float(dev_pw.get("need_mw", 0.0) or 0.0)
        return {"label": tick.label, "shortfall": round(shortfall, 6), "supply_mw": round(installed, 3), "base_load_mw": round(demand, 3),
                "factor": 1.0 if need <= 0 else round(min(1.0, avail / need), 6), "firm_mw": round(firm, 3), "peak_mw": round(demand, 3),
                "storage_avail": round(sto, 4), "ror_avail": round(ror, 4), "own_mw": dict(own), "dev_mw": round(dev_hydro + dev_thermal, 3),
                "connections": round(st["connections"], 1), "waiting": round(st["waiting"], 1)}

    # ------------------------------------------------------------------ envelopes and projects
    def _envelopes(self, world, tick, p) -> None:
        st = self.st
        bud = _get(world, "government.budget", self.key, {}) or {}
        ap = bud.get("annual_plan") or {}
        if ap.get("by_head") and bud.get("label") != st.get("plan_label"):
            st["plan_label"], st["plan_year"], st["plan_by_head"] = bud.get("label"), int(ap["year"]), dict(ap["by_head"])
        if st["plan_year"] is None:
            return
        for head, split in p["projects"]["plan_split"].items():
            amt = float(st["plan_by_head"].get(head, 0.0)) / 12.0
            for sub, sh in split.items():
                st["env"][sub] = st["env"].get(sub, 0.0) + amt * float(sh)

    def _cpi_mult(self, world, p, year: int) -> float:
        ey = _get(world, "~econ.year", self.key, {}) or {}
        return max(prices_link.cpi(world, self.key, year, ey, float(p["cpi_ref"])), 1e-9) / float(p["cpi_ref"])     # A-D42-O03

    def _originate(self, world, tick, p, power, rng, res) -> None:
        """July (A-IF-14): the power gap in the horizon year orders the candidates; at most max_starts_year new projects a year."""
        st, o = self.st, p["projects"]["origination"]
        cm = self._cpi_mult(world, p, tick.year)
        dh = st["demand_hist"]
        g = 0.0
        if len(dh) >= 24:
            yrs = min(len(dh), 12 * int(o["growth_window_years"])) / 12.0
            g = max(0.0, (dh[-1] / dh[-int(yrs * 12)]) ** (1.0 / max(yrs - 1.0 / 12, 1e-9)) - 1.0)
        H = float(o["horizon_years"]["power"])
        need = power["peak_mw"] * (1.0 + g) ** H * (1.0 + float(o["reserve_margin"]["power"]))
        pipe = sum(r["mw"] for r in st["reg"].values() if r["kind"] in ("hydro", "thermal") and r["status"] in ("building", "proposed"))
        gap = need - (power["firm_mw"] + pipe)
        starts = 0
        for c in pk.candidates_power(p, sites(), st["reg"], cm):
            if gap <= 0 or starts >= int(o["max_starts_year"]):
                break
            st["seq"] += 1
            pid = f"infra:{c['site']}" if c["site"] else f"infra:thermal-{st['seq']}"
            prop = pk.needs_approval(p, c, cm)
            st["reg"][pid] = {**c, "id": pid, "envelope": "generation", "status": "proposed", "proposed": tick.label}
            if prop:
                res.proposals.append({"kind": "project", "engine": self.key, "id": pid, "label": tick.label,
                                      "text": f"{c['name']}: {c['mw']:.0f} MW, about Rs {c['cost_lakh']:,.0f} lakh over {c['months']} months (I1 origination; approve with infra.projects.approve.{c['site'] or c['kind']}: 1)"})
                st["log"].append({"label": tick.label, "kind": "proposed", "id": pid})
            else:
                pk.start(st["reg"], pid, tick.label, p, rng)
                st["log"].append({"label": tick.label, "kind": "start", "id": pid})
            gap -= c["mw"]
            starts += 1

    def _decide(self, world, tick, p, rng) -> list:
        """Proposals approved by lever (infra.projects.approve.<id>) or, when autonomous, after the decision lag."""
        st, o, out = self.st, p["projects"]["origination"], []
        appr = ((p.get("projects") or {}).get("approve") or {})
        for pid in sorted(st["reg"]):
            r = st["reg"][pid]
            if r["status"] != "proposed":
                continue
            v = appr.get(r["site"] or r["kind"], -1)
            v = None if v is None or int(float(v)) < 0 else int(float(v))
            lag = (tick.year * 12 + tick.month) - (int(r["proposed"][:4]) * 12 + int(r["proposed"][5:7]))
            if v == 0:
                r["status"] = "rejected"
            elif v == 1 or (int(o["autonomous"]) and lag >= int(o["decision_lag_months"])):
                pk.start(st["reg"], pid, tick.label, p, rng)
                out.append(r)
        return out

    def _ports(self, world, tick, p, rng) -> float:
        """Cochin: use grows with real GDP; a berth starts in July when use over capacity passes 1 - reserve and the ports envelope can pay."""
        st = self.st
        ey = _get(world, "~econ.year", self.key, {}) or {}
        gdp = float(ey.get("gdp_crore", 0.0) or 0.0) / max(prices_link.cpi_year(world, self.key, tick.year, ey, 1.0), 1e-9)
        use = float(p["ports"]["use_share_open"]) * st["cochin_mt0"] * ((gdp / st["gdp0"]) ** float(p["ports"]["gdp_elasticity"]) if st["gdp0"] > 0 and gdp > 0 else 1.0)
        cong = use / max(st["cochin_mt"], 1e-9)
        if tick.month == 7 and cong > 1.0 - float(p["projects"]["origination"]["reserve_margin"]["ports"]):
            building = any(r["kind"] == "berth" and r["status"] == "building" for r in st["reg"].values())
            cost = float(p["projects"]["berth_cost_lakh"]) * self._cpi_mult(world, p, tick.year)
            if not building:
                st["seq"] += 1
                pid = f"infra:berth-{st['seq']}"
                st["reg"][pid] = {"id": pid, "kind": "berth", "site": None, "name": "a two-berth extension at Cochin", "division": "cochin", "mw": 0.0, "storage": False,
                                  "mt": 2 * float(p["projects"]["berth_mt_year"]), "cost_lakh": 2 * cost, "months": int(p["projects"]["berth_months"]),
                                  "envelope": "ports", "status": "proposed", "proposed": tick.label}
                pk.start(st["reg"], pid, tick.label, p, rng)
        return cong

    def _minor(self, world, tick, p) -> None:
        """December (A-IF-10): envelope money not committed to the next six months of building projects buys minor works at unit cost."""
        st, cm, u = self.st, self._cpi_mult(world, p, tick.year), p["projects"]["minor_unit_lakh"]
        pop = float(_get(world, "population.total", self.key, 0.0) or 0.0)
        for sub in list(st["env"]):
            keep = 6.0 * pk.committed_month(st["reg"], sub)
            free = max(0.0, st["env"][sub] - keep)
            if free <= 0:
                continue
            st["env"][sub] -= free
            if sub == "distribution":
                st["connections"] += free / (float(p["power"]["connection_cost_lakh"]) * cm)
            elif sub == "roads":
                km = free / (float(u["road_km"]) * cm)
                tot = st["roads0"]
                for d in st["roads_km"]:
                    st["roads_km"][d] += km * p["roads"]["km_open"][d] / tot
            elif sub in ("major", "minor"):
                st["irr_extra_ha"] += free / (float(u["irrigated_ha_" + sub]) * cm)
            elif sub == "water" and pop > 0:
                st["water"]["safe"] = min(1.0, st["water"]["safe"] + free / (float(u["water_person"]) * cm) / pop)
            elif sub == "sanitation" and pop > 0:
                st["water"]["latrine"] = min(1.0, st["water"]["latrine"] + free / (float(u["sanitation_person"]) * cm) / pop)
            elif sub == "telecom":
                st["phone_lines"] += free / (float(u["phone_line"]) * cm)
            elif sub == "air":
                st["seats"]["other"] += free / (float(u["air_seat_week"]) * cm)
            elif sub in ("generation", "ports", "rail"):
                st["env"][sub] += free                              # held for the next project (generation, ports) or no rail kind yet

    def _commission(self, r: dict, p) -> None:
        st = self.st
        st["om_base_lakh"] += float(r.get("spent", 0.0))
        if r["kind"] == "hydro":
            st["own_mw"]["hydro"] += r["mw"]
            if r.get("storage"):
                st["own_mw"]["hydro_storage"] += r["mw"]
        elif r["kind"] == "thermal":
            st["own_mw"]["thermal"] += r["mw"]
        elif r["kind"] == "berth":
            st["cochin_mt"] += float(r.get("mt", 0.0))

    # ------------------------------------------------------------------ network
    def _network(self, tick) -> dict:
        from . import transport as tr
        from ..kits import network as nw
        cfg = tr.config()
        idx = sum(self.st["roads_km"].values()) / max(self.st["roads0"], 1e-9)
        mult = idx ** float(base()["roads"]["speed_elasticity"])
        c = tr.scaled_cfg(cfg, mult)
        edges = tr.Transport().edges_for(tick.year, cfg)
        hours = nw.times(edges, c)
        raw, wedge, w = tr.rice_wedges(c, edges)
        return {"label": tick.label, "hours": {a: {b: round(h, 4) for b, h in row.items()} for a, row in hours.items()}, "road_speed_mult": mult,
                "wedge": {n: round(v, 6) for n, v in wedge.items()}, "spread": round(max(wedge.values()) / min(wedge.values()), 6)}

    # ------------------------------------------------------------------ step
    def step(self, world, tick: Tick, due: list, rng) -> Result:
        p = par(world, tick.label)
        if tick.label < str(p.get("shadow_from", "1959-01")):
            return Result()
        if self.st is None:
            self.st = self._open(world, tick, p)
        st = self.st
        res = Result(assumptions=["A-IF-1", "A-IF-4", "A-IF-10", "A-IF-11", "A-IF-14", "A-IF-16", "A-IF-17"])
        self._envelopes(world, tick, p)
        started = self._decide(world, tick, p, rng)
        opened = pk.month(st["reg"], st["env"], tick.label)
        for r in opened:
            self._commission(r, p)
            st["log"].append({"label": tick.label, "kind": "open", "id": r["id"]})
            res.events.append({"engine": self.key, "kind": "infra_open", "label": tick.label, "text": f"{r['name'].capitalize()} is commissioned ({r['mw']:.0f} MW)." if r["mw"] else f"{r['name'].capitalize()} opens."})
        for r in started:
            res.events.append({"engine": self.key, "kind": "infra_start", "label": tick.label, "text": f"Work begins on {r['name']}."})
        power = self._power(world, tick, p)
        if tick.month == 7:
            self._originate(world, tick, p, power, rng, res)
        cong = self._ports(world, tick, p, rng)
        if tick.month == 12:
            self._minor(world, tick, p)
        world.put("infra.power", power, self.key)
        ey = _get(world, "~econ.year", self.key, {}) or {}
        pop = float(_get(world, "population.total", self.key, 0.0) or 0.0)
        inc_r = 1.0
        if st["inc0"]:
            inc_r = ((float(ey.get("gdp_crore", 0.0) or 0.0) / max(prices_link.cpi_year(world, self.key, tick.year, ey, 1.0), 1e-9)) / max(pop, 1.0)) / st["inc0"]
        demand_lines = float(p["telecom"]["lines_open"]) * max(inc_r, 0.0) ** float(p["telecom"]["income_elasticity"]) * (pop / max(st.get("pop0") or pop, 1.0))
        st.setdefault("pop0", pop)
        phone_wait = max(0.0, demand_lines - st["phone_lines"])
        irr_ha = st["irr_extra_ha"]
        dev_irr = _get(world, "development.irrigation", self.key, {}) or {}
        irr = {k: float(dev_irr.get(k, 0.0)) for k in ("irrigated_acres", "protected_acres", "stabilised_acres")}
        irr["irrigated_acres"] = irr.get("irrigated_acres", 0.0) + irr_ha / float(p["irrigation"]["ha_per_acre"])
        world.put("infra.irrigation", {k: round(v, 1) for k, v in irr.items()}, self.key)
        k = float(p["water"]["k_index"])
        chg = 0.5 * ((st["water"]["safe"] - float(p["water"]["safe_open"])) + (st["water"]["latrine"] - float(p["water"]["latrine_open"])))
        san = float(p["water"]["safe_open"]) + k * chg
        world.put("infra.water", {"safe_share": round(st["water"]["safe"], 5), "latrine_share": round(st["water"]["latrine"], 5),
                                  "sanitation_index": {d: round(san, 5) for d in p["divisions"]}}, self.key)
        world.put("infra.air", {"gulf_seats_week": round(st["seats"]["gulf"], 1), "other_seats_week": round(st["seats"]["other"], 1)}, self.key)
        if tick.month == 1 or "net" not in st:
            st["net"] = self._network(tick)
        world.put("infra.network", st["net"], self.key)
        cap_t = float(p["ports"]["import_cap_t_open"]) * st["cochin_mt"] / st["cochin_mt0"]
        props = [{"id": r["id"], "name": r["name"], "mw": r["mw"], "cost_lakh": round(r["cost_lakh"], 1), "since": r["proposed"]}
                 for r in st["reg"].values() if r["status"] == "proposed"]
        world.put("infra.proposals", props, self.key)
        ledger = []
        if tick.month == 12 and st["om_base_lakh"] > 0:
            ledger = [{"id": f"INFRA-{tick.year + 1}", "year": tick.year + 1, "kind": "set_head", "head": "Infrastructure: operation and maintenance (I1)",
                       "lakh": round(st["om_base_lakh"] * float(p["projects"]["om_share"]), 2), "rename_to": None, "title": "Infrastructure O&M (I1)",
                       "source": "infra engine (A-IF-18)"}]
        world.put("infra.ledger", ledger, self.key)
        roads = sum(st["roads_km"].values())
        world.put("infra.month", {"label": tick.label, "roads_km": {d: round(v, 1) for d, v in st["roads_km"].items()}, "cochin_mt": round(st["cochin_mt"], 3),
                                  "port_congestion": round(cong, 4), "import_cap_t": round(cap_t, 1), "phone_lines": round(st["phone_lines"], 1),
                                  "phone_waiting": round(phone_wait, 1), "irrigated_ha_extra": round(irr_ha, 1), "envelopes": {k2: round(v, 2) for k2, v in st["env"].items()},
                                  "projects": {s: sum(1 for r in st["reg"].values() if r["status"] == s) for s in ("proposed", "building", "open", "rejected")},
                                  "channels": {"power_shortfall": power["shortfall"], "port_congestion": round(cong, 4), "phone_waiting_k": round(phone_wait / 1e3, 3),
                                               "safe_water_share": round(st["water"]["safe"], 4)}}, self.key)
        res.indicators = {"if_supply_mw": power["supply_mw"], "if_firm_mw": power["firm_mw"], "if_demand_mw": power["peak_mw"], "if_shortfall": power["shortfall"],
                          "if_own_mw": round(sum(v for k2, v in st["own_mw"].items() if k2 != "hydro_storage"), 1), "if_building": sum(1 for r in st["reg"].values() if r["status"] == "building"),
                          "if_proposed": len(props), "if_roads_km": round(roads, 1), "if_cochin_mt": round(st["cochin_mt"], 3), "if_safe_water": round(st["water"]["safe"], 4),
                          "if_latrine": round(st["water"]["latrine"], 4), "if_import_cap_t": round(cap_t, 1), "if_connections_k": round(st["connections"] / 1e3, 2),
                          "if_phone_lines_k": round(st["phone_lines"] / 1e3, 2),
                          "travel_hours_trivandrum_mangalore": round(st["net"]["hours"]["Trivandrum"]["Mangalore"], 2), "rice_price_spread": st["net"]["spread"]}
        return res

    # ------------------------------------------------------------------ persistence
    def save(self, folder: Path) -> None:
        if self.st is None:
            return
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "infra.json").write_text(json.dumps(self.st, default=float), encoding="utf-8")

    def load(self, folder: Path) -> None:
        f = Path(folder) / "infra.json"
        if f.exists():
            self.st = json.loads(f.read_text(encoding="utf-8"))
