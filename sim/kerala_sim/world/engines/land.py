"""K1 land and tenure in the World (sim/design/D26-land-tenure.md, approved 2026-11-18). Phase `social`, after households, monthly.
Off to 1958, shadow from 1959-01 (params/world_modes.yaml): it computes and publishes `land.month` and `land.ledger`; other engines read
it only behind its dated links (params/land.yaml `links`, levers `land.links.*`), each 9999 until the user sets a year:

  hh_rent       households' rent shares by cell (replaces A-HH-4's fixed shares)
  hh_class      tenure moves into the household classes (purchase, eviction, surplus land)
  agri_tenure   agriculture's rice yield x the tenure factor
  finance_price finance G4's land index follows this engine's price
  politics      land hurt by division x community x class into politics
  budget        compensation, the state's share of hutment purchases and tribunal costs as a budget head (econ's ledger)
  channels      tenure channels for the catalogue's `when` (government)
  tribunals     tribunal capacity from the payroll's revenue posts
  organisation  the Karshaka Sangham in the community engine (D26 L-U10)

The model is kerala_sim/land/core.py (expected values, no draws). Assumptions A-LD-* (sim/ENGINES.md).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from ... import paths, yamlcache
from ...land import core
from ..contract import BaseEngine, Result, Tick
from ..levers import overlay

FILE = paths.SIM / "params" / "land.yaml"
ORG = "org:karshaka-sangham"


def base() -> dict:
    return yamlcache.load(FILE) or {}


def par(world, label: str) -> dict:
    eng = getattr(world, "by_key", {}).get("params") if world is not None else None
    p, _ = overlay(base(), getattr(eng, "tree", None), "land", label)
    return p


def live(world, name: str, label: str) -> bool:
    v = ((par(world, label).get("links") or {}).get(name) or {}).get("live_from", 9999)
    return int(label[:4]) >= int(float(v))


def read(world, label: str, name: str, path: str = "land.month"):
    """The lagged value of `path` for a reader whose link `name` is live at `label`, else None (the A-LK-0 pattern)."""
    if world is None or not live(world, name, label):
        return None
    return getattr(world, "lag", {}).get(path)


def _arr(x):
    return np.asarray(x, float)


class Land(BaseEngine):
    key = "land"
    cadence = frozenset({"M"})
    phase = "social"
    after = ("households",)
    reads = ("~households.month", "~legislature.order_paper", "~payroll.year",
             "~land.month", "~land.ledger")         # its own outputs, lagged, so world.lag holds them for the link readers (land.read)
    writes = ("land.month", "land.ledger")
    posts = ()

    def __init__(self) -> None:
        self.st: dict | None = None
        self.log: list = []
        self.sav_ring: list = []
        self.price_ring: list = []
        self.cost_ring: list = []

    # ------------------------------------------------------------------
    def _org(self, world, p, label) -> float:
        if live(world, "organisation", label):
            com = world.by_key.get("community")
            o = (getattr(com, "cfg", None) or {}).get("orgs", {}).get(ORG)
            if o:
                return float(o["membership"]) * float(o["cohesion"]) * (1.0 + float((getattr(com, "stock", {}) or {}).get(ORG, 0.0)))
        return float(p["organisation"]["strength_fallback"])

    def _bill_pending(self, world) -> bool:
        op = getattr(world, "lag", {}).get("legislature.order_paper") or {}
        return any(str(r.get("catalogue", "")).startswith("land.") for r in op.get("bills") or [])

    def _capacity(self, world, p, label) -> float:
        cap = float(p["tribunals"]["capacity_cases_month"])
        if live(world, "tribunals", label):
            py = getattr(world, "lag", {}).get("payroll.year") or {}
            posts = (py.get("posts") or {}).get("revenue")
            if posts:
                cap = float(posts) * float(p["tribunals"]["cases_per_post_month"])
        return cap

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        he = world.by_key.get("households")
        li = getattr(he, "land_inputs", None)
        if not li or li.get("label") != tick.label:
            return Result()
        p = par(world, tick.label)
        hcfg = he.cfg
        divs, comms, sets = hcfg["division_order"], hcfg["community_order"], hcfg["settlement_order"]
        pph = float(p["persons_per_household"])
        hh = _arr(li["persons"]) / pph
        if self.st is None:
            self.st = core.opening(hh, p, comms, sets, divs)
            self.st["opened"] = tick.label
            self.st["secure0"] = core.secure_share(self.st)
        st = self.st
        pending = self._bill_pending(world)
        if pending and st["bill_since"] is None:
            st["bill_since"] = tick.label
        if not pending and core.ceiling_cap(p) <= 0 and st["ceiling_from"] is None:
            st["bill_since"] = None
        # saving growth (12 months) for the price
        hm = getattr(world, "lag", {}).get("households.month") or {}
        self.sav_ring = (self.sav_ring + [float((hm.get("flows") or {}).get("saving_lakh", 0.0) or 0.0)])[-24:]
        s0, s1 = sum(self.sav_ring[:12]), sum(self.sav_ring[-12:])
        # A-LD-28b (2026-11-19, phase-3 pilot: a year of near-zero saving gave a growth of 147 and the price index x148): the growth is
        # measured against the larger of last year's |saving| and half this year's, and bounded to [-1, 2]; unchanged for ordinary growth
        sg = min(2.0, max(-1.0, (s1 - s0) / max(abs(s0), 0.5 * abs(s1)))) if len(self.sav_ring) == 24 and max(abs(s0), abs(s1)) > 0 else 0.0
        pr = self.price_ring
        rise = float(np.mean(st["price_index"]) / pr[0] - 1.0) if len(pr) >= 12 and pr[0] > 0 else 0.0
        customary = np.array([float(hcfg["rent_share"][d]) for d in divs])
        if int(float(p.get("calibrate_opening", 0))):         # A-LD-36: the opening's blended rent equals households' (no double count of the canon acts)
            if st.get("customary") is None:
                st["customary"] = core.calibrate_customary(st, p, customary, self._org(world, p, tick.label), divs).tolist()
            customary = np.asarray(st["customary"], float)
        f = core.month(st, p, {"label": tick.label, "customary": customary, "org": self._org(world, p, tick.label), "bill_pending": pending,
                               "tenant_surplus": li["tenant_surplus"], "saving_growth": sg, "price_rise_12m": rise,
                               "capacity": self._capacity(world, p, tick.label)}, divs)
        self.price_ring = (pr + [float(np.mean(st["price_index"]))])[-12:]
        # ---- what the links read
        secure = core.secure_share(st)
        k_y = float(p["links"]["agri_tenure"]["k_yield"])
        tenure_factor = 1.0 + k_y * (secure - float(st["secure0"]))
        ten = st["ten_hh"]
        will_share = float(ten[..., 1].sum() / max(ten.sum(), 1e-12))
        moves = {"tenant_to_owner": f["purchased_hh"].tolist(), "tenant_to_labourer": f["evicted_hh"].tolist(),
                 "labourer_to_owner": f["assigned_hh"].tolist()}
        griev = self._grievance(st, f, p, hh, pending)
        cost = f["compensation_lakh"] + f["hutment_state_lakh"] + st["cases"]["decided_month"] * float(p["tribunals"]["cost_per_case_rs"]) / 1e5
        self.cost_ring = (self.cost_ring + [cost])[-12:]
        evic12 = f["evicted_hh"].sum()
        rec = {
            "label": tick.label, "opened": st["opened"], "persons_per_household": pph,
            "rent_share": f["rent_share"].tolist(), "moves": moves, "tenure_factor": tenure_factor, "grievance": griev.tolist(),
            "tenure": {"owner_hh": float(st["own_hh"].sum()), "tenant_hh_protected": float(ten[..., 0].sum()), "tenant_hh_at_will": float(ten[..., 1].sum()),
                       "kudikidappu_protected": float(st["kudi"][..., 0].sum()), "kudikidappu_owning": float(st["kudi"][..., 1].sum()),
                       "own_operated_acres": float(st["own_op"].sum()), "leased_acres_protected": float(st["lease_in"][..., 0].sum()),
                       "leased_acres_at_will": float(st["lease_in"][..., 1].sum()), "secure_share": secure, "at_will_share": will_share,
                       "by_division": {d: {"leased_share": float(st["lease_in"][i].sum() / max(st["lease_in"][i].sum() + st["own_op"][i].sum(), 1e-9)),
                                           "tenant_hh": float(ten[i].sum()), "owner_hh": float(st["own_hh"][i].sum())} for i, d in enumerate(divs)}},
            "flows": {"evicted_hh": float(evic12), "evicted_acres": f["evicted_acres"], "purchased_hh": float(f["purchased_hh"].sum()),
                      "purchased_acres": f["purchased_acres"], "surplus_taken_acres": f["surplus_taken_acres"],
                      "assigned_hh": float(f["assigned_hh"].sum()), "hut_bought_hh": f["hut_bought_hh"],
                      "rent_lakh_year": (_arr(f["rent_lakh_year"]).tolist() if "rent_lakh_year" in f else None)},
            "cases": dict(st["cases"]), "surplus": {k: v for k, v in st["surplus"].items() if k != "queue"}, "vested": st["vested"],
            "price": {"index": _arr(st["price_index"]).tolist(), "rs_acre": _arr(st["rs_acre"]).tolist(), "fair_rent_rs_acre": _arr(st["fair_rs_acre"]).tolist()},
            "paid": dict(st["paid"]), "sum_gap_acres": core.sum_gap(st), "bill_pending": pending,
            "channels": {"tenant_share": None, "at_will_share": will_share, "evictions_12m": float(evic12) * 12.0,
                         "rent_burden": float(np.mean(f["rent_share"])), "surplus_potential": float(core.potential_surplus(st, p, 15.0).sum()),
                         "tribunal_backlog": float(st["cases"]["pending"])},
            "events": f["events"],
        }
        world.put("land.month", rec, self.key)
        world.put("land.ledger", self._ledger(tick, p) if live(world, "budget", tick.label) else [], self.key)
        for e in f["events"]:
            self.log.append({"label": tick.label, **e})
        ind = {"ld_tenant_hh_k": round((ten.sum()) / 1e3, 3), "ld_at_will_share": round(will_share, 4), "ld_secure_share": round(secure, 4),
               "ld_evicted_hh": round(float(evic12), 1), "ld_purchased_hh": round(float(f["purchased_hh"].sum()), 1),
               "ld_price_index": round(float(np.mean(st["price_index"])), 3), "ld_tribunal_backlog": round(float(st["cases"]["pending"]), 1)}
        events = [{"engine": self.key, "kind": f"land_{e['kind']}", "text": e["text"], "label": tick.label} for e in f["events"]]
        return Result(indicators=ind, events=events, assumptions=["A-LD-1", "A-LD-10", "A-LD-13", "A-LD-25"])

    def _grievance(self, st, f, p, hh, pending) -> np.ndarray:
        """(D, C, K) land hurt (A-LD-31): tenants by the at-will share, the eviction rate and the rent burden; labourers by landlessness
        (kudikidappukar not owning a plot); owners who let land out by a pending or acting reform."""
        K = hh.shape[-1]
        g = np.zeros((core.D, core.C, K))
        ten = st["ten_hh"].sum(axis=1)                                        # (D, C, 2)
        tot = ten.sum(-1)
        will = np.where(tot > 0, ten[..., 1] / np.maximum(tot, 1e-12), 0.0)
        ev = f["evicted_hh"].sum(axis=1) * 12.0 / np.maximum(tot, 1e-12)
        rb = np.asarray(f["rent_share"]).mean(axis=1)
        g[..., 1] = will * 0.5 + np.minimum(ev, 1.0) + rb * 0.5
        kd = st["kudi"].sum(axis=1)
        lab = hh[..., 2].sum(axis=1)
        g[..., 2] = np.where(lab > 0, kd[..., 0] / np.maximum(lab, 1e-12), 0.0) * 0.5
        lo = st["lease_out"].sum(axis=1)
        own = st["own_op"].sum(axis=1) + lo
        reform = float(pending) + float(st["vested"]) + float(core.ceiling_cap(p) > 0) + float(float(p["tenant"]["purchase_multiple_of_fair_rent"]) > 0)
        g[..., 0] = np.where(own > 0, lo / np.maximum(own, 1e-12), 0.0) * min(reform, 2.0) * 0.5
        return g

    def _ledger(self, tick: Tick, p) -> list[dict]:
        """A-LD-33: next year's land-reform head = the last twelve months' compensation, tribunal and hutment costs (econ's ledger rows)."""
        if tick.month != 12:
            return []
        amt = float(sum(self.cost_ring))
        if amt <= 0:
            return []
        y = tick.year + 1
        return [{"id": f"LAND-{y}", "year": y, "kind": "set_head", "head": "Land reform: compensation and tribunals (K1)", "lakh": round(amt, 2),
                 "rename_to": None, "title": "Land reform (K1)", "source": "land engine (A-LD-33)"}]

    # ------------------------------------------------------------------
    def save(self, folder: Path) -> None:
        if self.st is None:
            return
        folder.mkdir(parents=True, exist_ok=True)
        st = {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in self.st.items()}
        (folder / "land.json").write_text(json.dumps({"st": st, "log": self.log, "sav_ring": self.sav_ring, "price_ring": self.price_ring,
                                                      "cost_ring": self.cost_ring}, indent=1, default=float), encoding="utf-8")

    def load(self, folder: Path) -> None:
        f = Path(folder) / "land.json"
        if not f.exists():
            return
        d = json.loads(f.read_text(encoding="utf-8"))
        st = d["st"]
        for k in ("own_op", "lease_out", "lease_in", "ten_hh", "own_hh", "kudi", "price_index", "rs_acre", "fair_rs_acre"):
            if k in st:
                st[k] = np.asarray(st[k], float)
        self.st = st
        self.log, self.sav_ring = d.get("log", []), d.get("sav_ring", [])
        self.price_ring, self.cost_ring = d.get("price_ring", []), d.get("cost_ring", [])
