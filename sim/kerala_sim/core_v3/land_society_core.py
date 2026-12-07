"""land_core and society_core (domain 3c): the legacy land and tenure model (kerala_sim.land.core, expected values, no draws) and the legacy
society year (periodkit.society_year: literacy and caste agitation by division and stratum) wrapped as libraries.

land_core: the World land engine state at 1961-12 (tenure by cell, cases, price index, rings) is cached from the approved World; each month
`core.month(st, p, inputs)` runs with the v3 cell state: the tenants' gross income stands for the tenant surplus (Rs lakh a month), the change of the
households' deposits for the saving growth, an open bill whose catalogue id starts `land.` for bill_pending. Parameters are params/land.yaml with the
dated `land.*` set_param effects of Acts (sim.ext_params, filled by legislature_core) laid over them. Like the legacy links (all dated 9999 in params/land.yaml)
its results are published (`m["land"]`) and not fed back into the household classes or rents: held links hh_rent, hh_class, agri_tenure, finance_price,
politics, budget.
society_core: January of each year, `society_year` on the cohort demography's group totals, with the 1947 policy paths as the legacy engine; the state
at 1961-12 is cached. Literacy (adult) and the agitation hazards are published (`m["literacy"]`). Held: the education-stock link and education spend.
Both are off in a run unless asked: build(land=True, society=True)."""
from __future__ import annotations

import copy
import pickle
from pathlib import Path

import numpy as np

from ..world.levers import _set
from .cuts import DEFAULT, cache

OUT = Path(__file__).resolve().parents[2] / "core_v3_out"
LAND_CACHE = OUT / "land_1961-12.pkl"
SOC_CACHE = OUT / "society_1961-12.pkl"


def load_land(cut: str = DEFAULT):
    path = cache("land", cut, LAND_CACHE)                                  # V3-73: keyed by the cut
    if not path.is_file():
        from .cuts import world as world_at
        w = world_at(cut)
        e = w.by_key["land"]
        hc = w.by_key["households"].cfg
        d = {"st": e.st, "sav_ring": e.sav_ring, "price_ring": e.price_ring, "cost_ring": e.cost_ring,
             "hcfg": {k: hc[k] for k in ("division_order", "community_order", "settlement_order", "rent_share")}}
        OUT.mkdir(parents=True, exist_ok=True)
        path.write_bytes(pickle.dumps(d, protocol=4))
    return pickle.loads(path.read_bytes())


def load_society(cut: str = DEFAULT):
    path = cache("society", cut, SOC_CACHE)                                # V3-73: keyed by the cut
    if not path.is_file():
        from .cuts import world as world_at
        e = world_at(cut).by_key["society"]
        OUT.mkdir(parents=True, exist_ok=True)
        path.write_bytes(pickle.dumps({"st": e.st, "last_lit": e.last_lit}, protocol=4))
    return pickle.loads(path.read_bytes())


class LandCore:
    name = "land_core"

    def __getstate__(self) -> dict:                                  # V3-264: modules are not picklable; the year adapter pickles the whole Sim at each halt
        d = dict(self.__dict__); d.pop("core", None); d.pop("L", None)
        return d

    def __setstate__(self, d: dict) -> None:
        from ..land import core
        from ..world.engines import land as L
        self.__dict__.update(d); self.core, self.L = core, L

    def calibrate(self, sim) -> None:
        from ..land import core
        from ..world.engines import land as L
        self.core, self.L = core, L
        d = load_land(sim.cut)
        self.st, self.hcfg = d["st"], d["hcfg"]
        self.sav_ring, self.price_ring, self.cost_ring = list(d["sav_ring"]), list(d["price_ring"]), list(d["cost_ring"])
        self.dep_prev = float(np.maximum(sim.state.cells.deposits, 0.0).sum())
        sim.ext_params = getattr(sim, "ext_params", {})
        self.st["secure0"] = self.st.get("secure0") or core.secure_share(self.st)
        self.st["rent_pa0"] = None                                    # V3-47: the price base is v3's own first full year of rent (the legacy base came from its household surplus, not v3's income proxy)
        self.st["rent_ring"] = []
        self.sav_ring = []

    def params(self, sim) -> dict:
        p = copy.deepcopy(self.L.base())
        label = sim.state.label
        p["price"]["k_saving"] = float(sim.L("land.k_saving"))      # V3-47: the price elasticity to income growth is a v3 lever (legacy 0.5)
        if "land.hutment.on" in sim.levers.t and float(sim.L("land.hutment.on")) > 0.0:       # V3-430 (A22): the hutment purchase right (Land Reforms (Amendment) Act 1963, from 1965-01)
            p["hutment"]["purchase_share_of_market_value"] = float(sim.L("land.hutment.share"))
            p["hutment"]["apply_rate"] = float(sim.L("land.hutment.apply_rate"))
        for path, ch in (getattr(sim, "ext_params", {}) or {}).items():
            if not path.startswith("land."):
                continue
            val = None
            for start, v in sorted(ch):
                if start <= label:
                    val = v
            if val is not None:
                _set(p, path[len("land."):].split("."), val, ())
        return p

    def step(self, sim) -> None:
        core = self.core
        s, m = sim.state, sim.m
        label = s.label
        p = self.params(sim)
        st = self.st
        divs = self.hcfg["division_order"]
        inc = float(np.asarray(s.cells.gross, float).sum()) if getattr(s.cells, "gross", None) is not None else 0.0
        self.sav_ring = (self.sav_ring + [inc])[-24:]                 # V3-47: land demand follows the growth of nominal household income (the deposit change was volatile)
        s0, s1 = sum(self.sav_ring[:12]), sum(self.sav_ring[-12:])
        sg = min(2.0, max(-1.0, (s1 - s0) / max(abs(s0), 0.5 * abs(s1)))) if len(self.sav_ring) == 24 and max(abs(s0), abs(s1)) > 0 else 0.0
        pr = self.price_ring
        rise = float(np.mean(st["price_index"]) / pr[0] - 1.0) if len(pr) >= 12 and pr[0] > 0 else 0.0
        customary = np.array([float(self.hcfg["rent_share"][d]) for d in divs])
        leg = getattr(sim, "legislature", None)
        pending = bool(leg is not None and any(str(getattr(b, "notes", "")).startswith(("v3:land.", "pinned:land.")) and b.status == "open" for b in leg.leg.bills.values()))
        if pending and st["bill_since"] is None:
            st["bill_since"] = label
        gross_t = np.asarray(s.cells.gross, float)[..., 1] if getattr(s.cells, "gross", None) is not None else np.zeros(s.cells.persons.shape[:3])
        f = core.month(st, p, {"label": label, "customary": customary, "org": float(p["organisation"]["strength_fallback"]), "bill_pending": pending,
                               "tenant_surplus": gross_t * float(sim.L("land.tenant_surplus_share")), "saving_growth": sg, "price_rise_12m": rise,
                               "capacity": float(p["tribunals"]["capacity_cases_month"])}, divs)
        self.price_ring = (pr + [float(np.mean(st["price_index"]))])[-12:]
        if "land.hutment.on" in sim.levers.t and float(sim.L("land.hutment.on")) > 0.0:
            # V3-430 (A22): the landlord is paid `share` of the plot's market value, half by the dweller and `state_share` (0.5) by the Treasury; the legacy 'state pays the rest of
            # the market value' (hutment_state_lakh) is not used. The Treasury's lakh is posted next month with the Acts' spending (legislature_core.apply_due).
            sim.state.hist["land_hutment_lakh"] = float(f["hut_bought_hh"]) * float(p["hutment"]["plot_acres"]) * float(np.mean(st["rs_acre"])) * float(sim.L("land.hutment.share")) * float(sim.L("land.hutment.state_share")) / 1e5
        ten = st["ten_hh"]
        m["land"] = {"secure_share": float(core.secure_share(st)), "tenant_hh": float(ten.sum()), "owner_hh": float(st["own_hh"].sum()),
                     "at_will_share": float(ten[..., 1].sum() / max(ten.sum(), 1e-12)), "evicted_hh": float(f["evicted_hh"].sum()),
                     "purchased_hh": float(f["purchased_hh"].sum()), "price_index": float(np.mean(st["price_index"])),
                     "rent_share": [float(x) for x in np.asarray(f["rent_share"]).ravel()[:5]], "cases_pending": float(st["cases"]["pending"])}
        if float(sim.L("land.feed.on")) > 0:                          # V3-325: the land results feed the household classes and politics (from 1962-01)
            self._feed(sim, f, p, pending)

    def _feed(self, sim, f: dict, p: dict, pending: bool) -> None:
        """V3-325 (1962 build P5, A9: land.links.hh_class and land.links.politics, both held until now). From the month's land flows:
        (hh_class) the tenure moves go into the household classes of the cells the other cores read, as the legacy `_land_moves`: purchase moves tenant households to
        owner, eviction tenant to labourer, surplus land assigned labourer to owner (households x persons_per_household of the cell's persons, capped at the source
        class's share; deposits and expected income travel with the movers, `households._mv`); (politics) the land grievance by division, community and class
        (the legacy `Land._grievance`, A-LD-31) is kept for the next month, when PoliticsCore passes it to the sentiment kernel as `land_hurt` at k_land for tenants
        and labourers and k_landlord for owners (the legacy links.politics values, lever land.feed.k_land / k_landlord). One month's lag, as the legacy lag."""
        from .households import Households
        from .state import CLASSES
        s, h = sim.state, sim.state.hist
        c = s.cells
        pph = float(p["persons_per_household"])
        if float(sim.L("land.feed.hh_class")) > 0:
            N3 = c.persons.sum(axis=-1)
            cs = np.array(c.cs, float)
            ye = h.get("Ye")
            ye = ye if ye is not None else np.zeros_like(cs)
            K = {k: i for i, k in enumerate(CLASSES)}
            moved = {}
            for name, key, src, dst in (("tenant_to_owner", "purchased_hh", "tenant", "owner"), ("tenant_to_labourer", "evicted_hh", "tenant", "labourer"),
                                        ("labourer_to_owner", "assigned_hh", "labourer", "owner")):
                hh = np.asarray(f[key], float)
                if not np.any(hh):
                    continue
                share = np.where(N3 > 0, hh * pph / np.maximum(N3, 1e-9), 0.0)
                took = Households._mv(cs, c.deposits, ye, K[src], K[dst], share)
                moved[name] = float((took * N3).sum())
            if moved:
                cs = np.maximum(cs, 0.0)
                cs = cs / np.maximum(cs.sum(axis=-1, keepdims=True), 1e-300)
                c.cs = cs
                c.persons = N3[..., None] * cs
            sim.m["land"]["class_moves_persons"] = moved
            h["land_moved"] = {k: h.get("land_moved", {}).get(k, 0.0) + v for k, v in moved.items()}
        if float(sim.L("land.feed.politics")) > 0:
            hh = c.persons / pph
            h["land_grievance"] = np.asarray(self.L.Land._grievance(None, self.st, f, p, hh, pending), float)


class SocietyCore:
    name = "society_core"

    def calibrate(self, sim) -> None:
        d = load_society(sim.cut)
        self.st = d["st"]
        self.lit = d["last_lit"]
        self.rows, self.sev = [], []

    def step(self, sim) -> None:
        s, m = sim.state, sim.m
        y, mo = int(s.label[:4]), int(s.label[5:7])
        prev_lit = self.lit                                                          # the society year's own figure before this January's
        if mo == 1:
            from .. import params, periodkit as pk
            from ..world.engines import demography as dm
            from ..world.engines.society import _policy
            core = getattr(sim.demography, "core", None)
            if core is None:
                return
            g = dm.division_groups(core.N)
            sp = params.society()
            rng = np.random.default_rng(y * 10 + 7)
            rows, sev = pk.society_year(sp, self.st, y, g, _policy(g, 0.0), rng)
            pop = sum(sum(v.values()) for v in g.values())
            self.lit = sum(r["lit_total"] * sum(g[r["division"]].values()) for r in rows) / pop
            self.rows, self.sev = rows, sev
        m["literacy"] = self.lit
        self.edu_owner = "society.lit.edu_owner" in sim.levers.t and float(sim.L("society.lit.edu_owner")) > 0.0
        edu = getattr(sim, "education", None)
        if self.edu_owner and edu is not None and getattr(edu, "acting", False):
            # V3-411 (A26): one owner. The published adult literacy is the education core's 15+ stock plus a constant that carries the level the society year had at the switch
            # (its own figure of the month before): the stock moves it, the society year's separate yearly drift no longer does. The campaign shows.
            if getattr(self, "lit_anchor", None) is None:
                self.lit_anchor = float(prev_lit) - float(edu.adult15())
            m["literacy_society"] = float(self.lit)
            m["literacy"] = float(self.lit_anchor) + float(edu.adult15())
        else:
            self.edu_owner = False
        self.pub = float(m["literacy"])
        m["agitations"] = list(self.sev)
