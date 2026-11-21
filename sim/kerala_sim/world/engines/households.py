"""Household cells v2 (T-0083/T-0084, sim/design/D13-households.md). Phase `social`.

450 cells = division (5) x settlement (3) x community (5) x class (6). Each month the engine reads the flows econ_m and the other engines already
post (wages by sector, public wages, transfers, remittances, direct tax, interest; surplus by sector from econ_m.sector_month), spreads them over the
cells with the sector x class matrices E and O (params/households.yaml), spends them by a Linear Expenditure System with a subsistence floor
(kits/les.py), and keeps a memo split of the ledger's household deposits. From `flow_posts_from` (params/households.yaml,
1956-01) and in a native month it posts the cells' consumption and the profit drawings (T-0095, D15 phase 1); before that it
posts nothing and creates no money.

Invariants, checked every month and written to households.month["checks"]:
  HH-1  sum of cell income = econ's household income of the month (posts to households less direct tax, plus surplus after retained profit)
  HH-2  sum of cell consumption = econ's consumption of the month (the plan's C scaled by the month's output); the discretionary part of the cells
        is scaled by kappa to meet it (kappa near 1 is the calibration check); the floor-protected part is not scaled
  HH-3  sum of the deposits memo = the ledger's household deposits (the memo is rescaled to the ledger each month; the drift before rescaling is reported).
        From `memo_from` (1956-01, native, T-0096) the memo is the households' money (notes and deposits) and is not rescaled: HH-3 is 0.0 and the drift is reported
Modes (params/world_modes.yaml): off to 1951, shadow 1952-53 (records nothing reads), native from 1954-01. A native violation raises.

Outputs: households.month (checks, aggregates), households.class_share (division x community x class, read by politics from `class_shares_from`),
households.deprivation (the deprived share above its baseline by division x community x class, politics input from `handover_from`),
households.econ_view (econ's 15 cells derived from the cells: quintile x Hindu/Christian/Muslim, Rs lakh a month).
"""
from __future__ import annotations

import functools
import json
from pathlib import Path

import numpy as np
import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick
from ..kits import les
from ..ledger import load_leg_spec, rebase_hh_money
from kerala_sim import yamlcache

PARAMS = paths.SIM / "params" / "households.yaml"
BASELINE = paths.SIM / "params" / "households_baseline.json"


class HouseholdInvariantError(RuntimeError):
    pass


@functools.lru_cache(maxsize=None)
def config() -> dict:
    return yamlcache.load(PARAMS)


def _vec(d: dict, order) -> np.ndarray:
    return np.array([float(d.get(k, 0.0)) for k in order])


def _ipf(rows: np.ndarray, cols: np.ndarray, seed: np.ndarray, iters: int = 60) -> np.ndarray:
    x = seed.astype(float).copy()
    for _ in range(iters):
        x *= (rows / np.maximum(x.sum(1), 1e-300))[:, None]
        x *= (cols / np.maximum(x.sum(0), 1e-300))[None, :]
    return x


def flows_on(cfg: dict, label: str, native: bool) -> bool:
    """T-0095: may the month post the consumption and profit flows? From `flow_posts_from` (params/households.yaml), and
    only when the engine is native, so an approved year (a replay) never posts them."""
    flow_from = cfg.get("flow_posts_from")
    return bool(flow_from) and label >= str(flow_from) and bool(native)


def memo_on(cfg: dict, label: str, native: bool) -> bool:
    """T-0096: is the savings memo the households' money (notes and deposits together), not rescaled? From `memo_from`
    (params/households.yaml) and only when the engine is native, so an approved year (a replay) is untouched."""
    memo_from = cfg.get("memo_from")
    return bool(memo_from) and label >= str(memo_from) and bool(native)


def update_memo(dep: np.ndarray, sav: np.ndarray, led, memo: bool):
    """T-0096: the memo after the month's saving, and the drift before any rescale (None when there is no rescale target).
    Before the switch (`memo` false) the memo is rescaled to the ledger's household deposits `led`, as before; from it
    the memo is only floored at zero and `led` (the household money at the last close) is used for the drift alone."""
    depn = np.maximum(dep + sav, 0.0)
    if memo:
        return depn, (float(dep.sum() - led) if led is not None else None)
    drift = None
    if led is not None and led > 0 and depn.sum() > 0:
        drift = float(depn.sum() - led)
        depn = depn * (led / depn.sum())
    return depn, drift


def flow_posts(cons_total, good_totals, drawings, already_paid, bridge) -> list[dict]:
    """T-0095 (D15 phase 1 items 1 and 2): the month's consumption and profit-drawing posts, Rs lakh.

    `cons_total` is the cells' consumption of the month, `good_totals` the spending by good (any scale: only the shares are
    used), `drawings` the profit and mixed income the cells receive after the retained share, `already_paid` what households
    have already posted this month as current payments other than tax (the firms' agent's sales, the monetary leak), and
    `bridge` the goods-to-sector table (params/households.yaml, A-FL-1).

    Consumption posted is `c = max(cons_total - already_paid, 0)`: the cells' spending that no post covers yet. It is split
    over the goods by their shares of `good_totals` and each good over its bridge row, as `consumption:<good>` from `hh` to
    `firm` with the selling `sector` (a label in this phase). A zero post is left out; a zero basket posts no consumption.
    A positive `drawings` is one `profit:drawings` post from `firm` to `hh`.
    """
    out: list[dict] = []
    total_goods = float(sum(float(v) for v in good_totals.values()))
    c = max(float(cons_total) - float(already_paid), 0.0)
    if c > 0.0 and total_goods > 0.0:
        for good, amount in good_totals.items():
            share = float(amount) / total_goods
            for sector, weight in (bridge.get(good) or {}).items():
                amt = round(c * share * float(weight), 6)
                if amt == 0.0:
                    continue
                out.append({"kind": "consumption:" + good, "frm": "hh", "to": "firm", "sector": sector, "amount_lakh": amt})
    if float(drawings) > 0.0:
        out.append({"kind": "profit:drawings", "frm": "firm", "to": "hh", "amount_lakh": round(float(drawings), 6)})
    return out


class Households(BaseEngine):
    key = "households"
    cadence = frozenset({"M"})
    phase = "social"
    after = ("econ_m", "demography", "money", "agriculture", "investment")
    reads = ("econ_m.sector_month", "money.month", "agriculture.food", "~phase4.month", "~prod.dist", "~education.year", "~prod.goods",
             "money.credit", "~finance.households", "~finance.banks")   # D42 O10: declared (money.credit is read through world.state; the K3 links)   # ~prod.dist: D23 L1, only when links.hh_income is live; ~education.year: A-ED-21
    writes = ("households.month", "households.class_share", "households.deprivation", "households.econ_view", "households.demand_year", "households.c1")
    posts = ("consumption:", "profit:drawings", "hh_credit", "hh_repay", "interest:hh_debt")        # T-0095: from params/households.yaml flow_posts_from, native only

    pov_ring: list = []                                       # T-0112 G5: the last twelve monthly poverty headcounts (percent), from 1956

    def __init__(self) -> None:
        self.pov_ring = []
        self.cfg = config()
        c = self.cfg
        self.D, self.U, self.C, self.K = (len(c["division_order"]), len(c["settlement_order"]), len(c["community_order"]), len(c["class_order"]))
        self.cs: np.ndarray | None = None          # (D, U, C, K) class share inside each (division, settlement, community)
        self.dep: np.ndarray | None = None         # (D, U, C, K) deposits memo, Rs lakh
        self.fin_hist: list = []                   # K3: the last two Decembers of finance.households by class (debt, net worth, interest)
        self.unmet_months = np.zeros((self.D, self.U, self.C, self.K))
        self.base_m: np.ndarray | None = None      # (12, D, C, K) baseline deprived share (3-month mean) by calendar month
        self.base_cap: dict = {}                   # captured while no baseline file exists
        self.ring: list = []
        self.refs: dict = {}
        self.emp_prev: dict | None = None
        self.last_transition: dict = {}
        self.pub: dict = {}                        # this month's values for politics (D-HH-4/5), set before the opinion phase
        self.l1_base: dict = {}                    # D23 L1: production's class mix by sector when the link first acted
        self.c1 = None                             # C1 (D31): the v2 consumption state, from params/households_v2.yaml shadow_from

    # ------------------------------------------------------------------ inputs
    def _pop(self, world, year: int):
        dem = world.by_key.get("demography")
        core = getattr(dem, "core", None)
        if core is None or core.N is None:
            return None
        from ..crosswalk import slot_division
        sd = slot_division(year)
        n_slot = core.N.sum(axis=(2, 3))                         # (80, 3, 5)
        out = np.zeros((self.D, self.U, self.C))
        for d in range(self.D):
            out[d] = n_slot[sd == d].sum(axis=0)
        return out

    def _politics_base(self, world):
        pol = world.by_key.get("politics")
        pw = getattr(pol, "pw", None)
        if pw is None:
            return None
        W, div = pw.E.W, pw.E.div
        base = np.zeros((self.D, self.C, self.K))
        for d in range(4):
            Wd = W[div == d].sum(axis=(0, 3))
            base[d] = Wd / np.maximum(Wd.sum(axis=1, keepdims=True), 1e-300)
        base[4] = base[2]                                         # A-HH-19: the Islands take Malabar's class mix (no seats in politics)
        w = float(self.cfg["anchor_weight"])
        if w > 0:
            for d, name in enumerate(self.cfg["division_order"][:4]):
                a = _vec(self.cfg["anchor_1951"][name], self.cfg["class_order"])
                base[d] = (1 - w) * base[d] + w * a[None, :]
        return base

    def _init_classes(self, base, N) -> None:
        cfg = self.cfg
        tilt = np.array([_vec(cfg["class_settlement_tilt"][u], cfg["class_order"]) for u in cfg["settlement_order"]])      # (U, K)
        self.cs = np.zeros((self.D, self.U, self.C, self.K))
        for d in range(self.D):
            for c in range(self.C):
                pi = N[d, :, c]
                if pi.sum() <= 0:
                    self.cs[d, :, c, :] = base[d, c][None, :]
                    continue
                pi = pi / pi.sum()
                x = _ipf(pi, base[d, c], pi[:, None] * base[d, c][None, :] * tilt)
                self.cs[d, :, c, :] = x / np.maximum(x.sum(1, keepdims=True), 1e-300)

    # ------------------------------------------------------------------ weights
    def _sector_weights(self, which: str, P: np.ndarray, sectors, dist: dict | None = None, lp: dict | None = None) -> np.ndarray:
        """(S, D, U, C, K) allocation weights of each sector's flow, summing to 1 over the cells (E: wages, O: surplus).
        With `dist` (prod.dist, D23 L1 live) a sector production reports is placed by production's composition instead (_prod_adjust)."""
        cfg = self.cfg
        mat = cfg[which]
        D, U, C, K = self.D, self.U, self.C, self.K
        out = np.zeros((len(sectors), D, U, C, K))
        popd = P.sum(axis=(1, 2, 3))
        popd = popd / max(popd.sum(), 1e-300)
        for i, s in enumerate(sectors):
            lam = np.array(cfg["sector_division"].get(s, popd), float)
            uw = np.array(cfg["sector_settlement"].get(s, cfg["sector_settlement"]["default"]), float)
            cw = _vec(cfg["sector_community"].get(s, cfg["sector_community"]["default"]), cfg["community_order"])
            row = _vec(mat.get(s, mat["default"]), cfg["class_order"])
            w = uw[None, :, None, None] * cw[None, None, :, None] * row[None, None, None, :] * P
            if dist is not None:                                          # D23 L1
                plam, fac = self._prod_adjust(which, s, (dist.get("sectors") or {}).get(s), dist, lp or {})
                if plam is not None:
                    b = float((lp or {}).get("blend", 1.0))
                    lam = b * plam + (1.0 - b) * lam / max(lam.sum(), 1e-300)
                    if fac is not None:
                        w = w * fac[:, :, None, :]
            dsum = w.reshape(D, -1).sum(axis=1)
            lam = np.where(dsum > 0, lam, 0.0)                         # a division with nobody to receive the flow gives its share to the others
            if lam.sum() <= 0 or dsum.sum() <= 0:
                w = row[None, None, None, :] * P
                dsum = w.reshape(D, -1).sum(axis=1)
                lam = np.where(dsum > 0, 1.0, 0.0)
            w = w / np.maximum(dsum, 1e-300)[:, None, None, None] * (lam / lam.sum())[:, None, None, None]
            out[i] = w / w.sum()
        return out

    def _class_mix(self, which: str, row: dict, dist: dict, lp: dict) -> np.ndarray | None:
        """(D, U, K) production's class mix of a sector's flow: E from workers by skill tier x the tier wage through
        links.hh_income.tier_class (rural / urban); O from surplus by owner type through owner_class and coop_members. None if empty."""
        cfg = self.cfg
        D, U, K = self.D, self.U, self.K
        classes = cfg["class_order"]
        T = np.zeros((D, U, K))
        if which == "E":
            tiers = dist.get("tiers") or []
            tdk = np.array(row.get("tier_div_k") or np.zeros((D, len(tiers))), float)
            from ...prod import catalog
            tw = np.array(catalog.load_params()["tier_wage"], float)[: tdk.shape[1]]
            tc = lp.get("tier_class") or {}
            for u, uname in enumerate(cfg["settlement_order"]):
                m = tc.get("rural" if uname == "rural" else "urban") or {}
                for j, t in enumerate(tiers):
                    for k, v in (m.get(t) or {}).items():
                        T[:, u, classes.index(k)] += tdk[:, j] * tw[j] * float(v)
        else:
            sdo = row.get("surplus_div_owner")
            if not sdo:
                return None
            sdo = np.array(sdo, float)
            oc = dict(lp.get("owner_class") or {})
            oc["cooperative"] = lp.get("coop_members") or {}
            for j, o in enumerate(dist.get("owners") or []):
                for k, v in (oc.get(o) or {}).items():
                    T[:, :, classes.index(k)] += sdo[:, j][:, None] * float(v)
        return T if T.sum() > 0 else None

    def _prod_adjust(self, which: str, s: str, row: dict | None, dist: dict, lp: dict) -> tuple:
        """D23 L1 (A-LK-2, A-LK-3 revised 2026-11-17): (lam, factor). lam: the sector's division shares from production (wage bill for E,
        household, group and co-operative surplus for O). factor (D, U, K): production's class mix now over its mix when the link first
        acted (stored), so the households engine's own class rows (E, O, which also pay family labour to owners and tenants) hold at the
        start and move only as production's skill and ownership mix moves. (None, None) when production has nothing for the sector."""
        if not row:
            return None, None
        if which == "E":
            lam = np.array(row.get("wage_div") or [], float)
        else:
            sdo = row.get("surplus_div_owner")
            if not sdo:
                return None, None
            sdo = np.array(sdo, float)
            hh_own = [j for j, o in enumerate(dist.get("owners") or []) if o in ("household", "domestic_group", "cooperative")]
            lam = sdo[:, hh_own].sum(axis=1) if hh_own else np.zeros(self.D)
        if lam.size != self.D or lam.sum() <= 0:
            return None, None
        T = self._class_mix(which, row, dist, lp)
        if T is None:
            return lam / lam.sum(), None
        base = self.l1_base.setdefault(which, {})
        if s not in base:
            base[s] = T.tolist()
        T0 = np.array(base[s], float)
        def norm(x):
            t = x.sum(axis=2, keepdims=True)
            return np.where(t > 0, x / np.where(t > 0, t, 1.0), 0.0)
        n, n0 = norm(T), norm(T0)
        factor = np.where(n0 > 0, n / np.where(n0 > 0, n0, 1.0), 1.0)
        return lam / lam.sum(), factor

    # ------------------------------------------------------------------ prices
    def _prices(self, world, first: bool):
        cfg = self.cfg
        money = world.get("money.month", self.key)
        cpi = float(money["cpi_kerala"])
        try:
            prem = float(world.get("agriculture.food", self.key).get("open_market_premium", 0.0))
        except KeyError:
            prem = 0.0
        if "cpi_ref" not in self.refs:
            self.refs["cpi_ref"], self.refs["prem_ref"] = cpi, prem
        idx = cpi / self.refs["cpi_ref"]
        rice = idx * (1.0 + float(cfg["rice_open_share"]) * (prem - self.refs["prem_ref"]))
        p = np.array([rice if g == "rice" else idx for g in cfg["goods"]])
        return p, idx

    def _poverty_line(self, world, year: int, idx: float):
        """The old engine's line in the month's money: its base-year line x survey ratio x its CPI at the first month, moved with Kerala CPI."""
        if "line0" not in self.refs:
            econ = world.by_key["econ"]
            model = getattr(econ, "model", None)
            if model is None:
                return None
            from ...econ import households as eh
            states = econ.states
            ys = [y for y in states if y < year] or list(states)
            cpi_e = float(np.mean(states[max(ys)]["cpi"])) if ys else 1.0
            self.refs["line0"] = eh.poverty_line(model.lpar) * float(model.survey) * cpi_e * float(self.cfg["poverty_line_scale"]) / 12.0
        return self.refs["line0"] * idx

    # ------------------------------------------------------------------ the month
    def step(self, world, tick: Tick, due: list, rng) -> Result:
        cfg = self.cfg
        if tick.label < cfg["active_from"]:
            return Result()
        year = tick.year
        native = world.mode_of(self.key, year) == "native"
        try:
            smonth = world.get("econ_m.sector_month", self.key)
        except KeyError:
            return Result()
        sectors_m = (smonth or {}).get("sectors")
        if not sectors_m:
            return Result()
        N3 = self._pop(world, year)
        base = self._politics_base(world) if self.cs is None else None
        if N3 is None or (self.cs is None and base is None):
            return Result()
        D, U, C, K = self.D, self.U, self.C, self.K
        if self.cs is None:
            self._init_classes(base, N3)
        if tick.month == 1:
            self._january(world, tick, N3)
        land_moved = self._land_moves(world, tick)                    # K1: None while land.links.hh_class is shadow
        sectors = list(sectors_m.keys())
        P = N3[..., None] * self.cs                                   # persons by cell
        Pf = P.reshape(-1)
        sig = np.broadcast_to(_vec(cfg["sigma"], cfg["class_order"]), P.shape)
        first = self.dep is None

        # ---- income map
        from .. import links
        dist = links.read(world, "prod.dist", self.key, tick.label, "hh_income")       # D23 L1: None unless live
        lp = links.par(world, tick.label).get("hh_income") if dist else None
        Ew = self._sector_weights("E", P, sectors, dist, lp)
        Ow = self._sector_weights("O", P, sectors, dist, lp)
        posts = getattr(world, "month_record", {}).get("posts", [])
        wage = np.zeros(P.shape)
        other_inc = np.zeros(P.shape)
        remit = np.zeros(P.shape)                                     # C1 (A-C1-5): the remittance part of other income
        tax_total = 0.0
        inc_total_posts = 0.0
        unclassified: dict = {}
        popw = P / max(P.sum(), 1e-300)
        tw = P * _vec(cfg["transfer_weight"], cfg["class_order"])
        tw = tw / tw.sum()
        rw = (P * _vec(cfg["remit_class"], cfg["class_order"]) * _vec(cfg["remit_community"], cfg["community_order"])[None, None, :, None]
              * _vec(cfg["remit_division"], cfg["division_order"])[:, None, None, None])
        rw = rw / rw.sum()
        if self.dep is None or getattr(self, "_wealth_shape", None) is None:      # also after a load (the 1966 phase-3 pilot crash)
            ww = (P * _vec(cfg["wealth_weight"], cfg["class_order"]) * _vec(cfg["settlement_wealth"], cfg["settlement_order"])[None, :, None, None])
            self._wealth_shape = ww / ww.sum()
        dw = (self.dep / self.dep.sum()) if (self.dep is not None and self.dep.sum() > 0) else self._wealth_shape
        sidx = {s: i for i, s in enumerate(sectors)}
        for p in posts:
            kind, amt = p.get("kind", ""), float(p.get("amount_lakh", 0.0))
            if p.get("to") == "hh" and p.get("frm") != "hh":
                if kind.startswith("wage:"):
                    s = p.get("sector") or ("public_admin_edu_health" if kind == "wage:public" else None)
                    w = Ew[sidx[s]] if s in sidx else Ew[sidx.get("modern_mfg", 0)]
                    wage += amt * w
                elif kind.startswith("transfer:remittance"):
                    other_inc += amt * rw
                    remit += amt * rw
                elif kind.startswith("transfer:"):
                    other_inc += amt * tw
                elif kind.startswith("interest:"):
                    other_inc += amt * dw
                else:
                    unclassified[kind] = unclassified.get(kind, 0.0) + amt
                    continue
                inc_total_posts += amt
            elif p.get("frm") == "hh" and kind.startswith("tax:"):
                tax_total += amt
        value = {s: float(v["value_lakh"]) for s, v in sectors_m.items()}
        surplus = {s: float(v["surplus_lakh"]) for s, v in sectors_m.items() if s != "public_admin_edu_health"}      # A-HH-2b
        retained = float(cfg["retained_share_of_value"]) * sum(v for s, v in value.items() if s != "public_admin_edu_health")
        surp_total = sum(max(v, 0.0) for v in surplus.values())
        retained += self._liquidity_retention(world, tick, cfg, value)        # A-HH-2c: firms keep more profit when their cash runs down
        keep = min(1.0, max(0.0, 1.0 - retained / surp_total)) if surp_total > 0 else 0.0
        surp = np.zeros(P.shape)
        for s, v in surplus.items():
            surp += max(v, 0.0) * keep * Ow[sidx[s]]
        # rent: a share of the tenants' gross surplus goes to the owner cells of the same division
        ti, oi = cfg["class_order"].index("tenant"), cfg["class_order"].index("owner")
        rent = np.zeros(P.shape)
        self.land_inputs = {"tenant_surplus": surp[:, :, :, ti].copy(), "persons": P.copy(), "label": tick.label, "moved": land_moved}      # K1 (D26): the tenants' gross surplus, read by the land engine
        land_rs = self._land_rent(world, tick)                                 # K1 L1 (A-LD-10): rent shares by cell while land.links.hh_rent is live
        for d in range(D):
            rs = float(cfg["rent_share"][cfg["division_order"][d]]) if land_rs is None else land_rs[d]
            pay = rs * surp[d, :, :, ti]
            owner_pop = P[d, :, :, oi]
            if owner_pop.sum() > 0:
                rent[d, :, :, ti] -= pay
                rent[d, :, :, oi] += pay.sum() * owner_pop / owner_pop.sum()
        pre = wage + other_inc + surp + rent                         # before direct tax, Rs lakh
        # direct tax on the tail above the exemption
        tax_link_cls = None
        y_pre = pre.reshape(-1) * 1e5 / np.maximum(Pf, 1e-9)
        sg = sig.reshape(-1)
        t = float(cfg["tax_exemption"]) * 1.0
        with np.errstate(all="ignore"):
            mu = les.mu_of(np.maximum(y_pre, 1e-9), sg)
            a = (np.log(t) - mu) / sg
            from scipy.special import ndtr
            tail = y_pre * (1 - ndtr(a - sg)) - t * (1 - ndtr(a))
        tail = np.maximum(np.nan_to_num(tail), 0.0) * Pf
        if tax_total > 0:
            share = tail / tail.sum() if tail.sum() > 0 else pre.reshape(-1) / max(pre.sum(), 1e-300)
            from . import tax as tax_eng                         # A1 (D43 5, A-TXE-8): while tax.links.households is live each class bears the engine's share
            cs = (tax_eng.read(world, tick.label, "households") or {}).get("direct_share_by_class")
            if cs and sum(cs) > 0 and len(cs) == len(cfg["class_order"]):
                cls = np.arange(Pf.size) % len(cs)
                pre_f = np.maximum(pre.reshape(-1), 0.0)
                den = np.bincount(cls, weights=pre_f, minlength=len(cs))
                share = (np.asarray(cs, float) / float(sum(cs)))[cls] * pre_f / np.maximum(den[cls], 1e-300)
                tax_link_cls = [float(x) for x in np.bincount(cls, weights=tax_total * share, minlength=len(cs))]
        else:
            share = np.zeros_like(tail)
        income = (pre.reshape(-1) - tax_total * share)
        Y = income.reshape(P.shape)

        # ---- HH-1
        econ_total = inc_total_posts - tax_total + keep * surp_total
        hh1 = float(Y.sum() - econ_total)

        # ---- prices, the floor, the LES
        p, idx = self._prices(world, first)
        gam = np.array([float(cfg["gamma_1960"][g]) for g in cfg["goods"]]) * float(cfg["price_1952_to_1960"])        # (G,)
        sp = _vec(cfg["settlement_price"], cfg["settlement_order"])
        s_u = (gam * p).sum() * sp                                     # (U,) subsistence cost per head per month
        s_cell = np.broadcast_to(s_u[None, :, None, None], P.shape).reshape(-1)
        y = income * 1e5 / np.maximum(Pf, 1e-9)
        beta = np.broadcast_to(_vec(cfg["beta"], cfg["class_order"]), P.shape).reshape(-1)
        if first:
            self.dep = (self._wealth_shape * self._ledger_deposits(world, default=0.0)).copy()
        # T-0096: from `memo_from` the memo is the households' money (notes and deposits together) and is not rescaled
        memo = memo_on(cfg, tick.label, native)
        memo_drift_start = None
        if memo:
            lg = getattr(world.by_key.get("ledger"), "ledger", None)
            if lg is not None:
                held = lg.balance("hh", "currency", "main") + lg.balance("hh", "deposits", "main")
                memo_drift_start = float(self.dep.sum() - held)
                if tick.label == str(cfg["memo_from"]):
                    rcfg = load_leg_spec().get("rebase")
                    if rcfg and self.dep.sum() > 0:
                        self.dep = self.dep * (rebase_hh_money(lg, rcfg) / self.dep.sum())
        dep_head = self.dep.reshape(-1) / np.maximum(Pf, 1e-9) * 1e5
        sp_ = les.les_split(s_cell, y, sg, beta, dep_head)
        # HH-2: scale the discretionary part to econ's consumption
        c_econ = self._econ_consumption(world, year, sum(value.values()))
        prot = sp_["protected"] * Pf / 1e5
        disc = sp_["disc"] * Pf / 1e5
        from .. import phase34
        shadow_free = None
        if native and phase34.shadow(year):                  # T-0109 phase 3 (A-EC-P3-5): what the cells spend of their own, with no scaling to the plan's consumption
            shadow_free = {"cons_free_lakh": float(prot.sum() + disc.sum()), "saving_free_lakh": float(income.sum() - prot.sum() - disc.sum()), "income_lakh": float(income.sum())}
            if phase34.live(year):                           # live: kappa goes; saving is income less the cells' spending and feeds the deposits
                c_econ = None
        kappa, clipped = 1.0, False
        if c_econ is not None:
            if disc.sum() > 0:
                kappa = (c_econ - prot.sum()) / disc.sum()
                if kappa < 0:
                    kappa, clipped = 0.0, True
            else:
                clipped = True
        cons = prot + kappa * disc                                     # Rs lakh by cell
        c1 = self._c1(world, tick, native, income, remit, Pf, cons, prot, idx, p, P.shape)     # C1 (D31): shadow beside the LES; None before shadow_from
        c1_live = c1 is not None and c_econ is None and c1["live"]
        if c1_live:                                                    # v2 sets the cells' spending (D31 2.2)
            cons = c1["cons"]
        fin = self._fin_flows(world, tick, cons, P.shape) if c_econ is None else None   # K3 F4-F6: only where the cells set consumption (D30 3)
        if fin is not None:
            cons = np.maximum(cons + fin["cons_add"], prot)
        hh2 = float(cons.sum() - c_econ) if c_econ is not None else 0.0
        if clipped:
            hh2 = 0.0 if c_econ is None else hh2
        # deposits memo: saving = income - consumption; the draw is inside consumption
        sav = (income - cons).reshape(P.shape)
        if fin is not None:                                            # K3: credit received less interest paid (A-FL-6); depositors' losses (A-FL-3)
            sav = sav + fin["sav_add"].reshape(P.shape) - fin["loss"].reshape(P.shape)
        hh_invest = float(sum(float(p.get("amount_lakh", 0.0)) for p in posts if p.get("frm") == "hh" and ((str(p.get("kind", "")).startswith("investment:") and "instrument" not in p) or p.get("kind") == "share_issue")))
        if hh_invest > 0.0:                                            # T-0113 (D16 phase 5, live): housing and reinvested surplus are paid from the cells' saving (pro rata to positive saving, else to income)
            wgt = np.maximum(sav, 0.0)
            if wgt.sum() <= 0.0:
                wgt = np.maximum(income.reshape(P.shape), 0.0)
            sav = sav - hh_invest * wgt / max(float(wgt.sum()), 1e-300)
        overdraft = float(np.maximum(-(self.dep + sav), 0.0).sum())
        led = self._ledger_deposits(world)
        if memo:
            self.dep, _ = update_memo(self.dep, sav, None, True)
            hh3_drift, hh3 = memo_drift_start, 0.0
        else:
            depn, hh3_drift = update_memo(self.dep, sav, led, False)
            self.dep = depn
            hh3 = float(self.dep.sum() - led) if (led is not None and led > 0) else 0.0
        # unmet need and the streak
        unmet = sp_["unmet"] * Pf / 1e5                                # Rs lakh
        self.unmet_months += ((unmet.reshape(P.shape) / np.maximum(s_cell.reshape(P.shape) * P / 1e5, 1e-12)) > 0.01).astype(float)
        checks = {"HH-1": hh1, "HH-2": hh2, "HH-3": hh3, "hh3_drift_before_rescale": hh3_drift, "kappa": kappa, "kappa_clipped": clipped,
                  "overdraft_lakh": overdraft, "unclassified_posts": unclassified}
        tol = float(cfg["tol"])
        bad = [k for k in ("HH-1", "HH-2", "HH-3") if abs(checks[k]) > tol * max(1.0, abs(econ_total) * 1e-3)]
        if bad and native:
            raise HouseholdInvariantError(f"{tick.label}: {bad} {checks}")

        # ---- aggregates: deprived, poverty, Gini, food share, the 15-cell view
        Fshare = sp_["F"]
        deprived = float((Fshare * Pf).sum())
        Chead = np.where(Pf > 0, cons * 1e5 / np.maximum(Pf, 1e-9), 0.0)
        elas = np.clip(beta * y / np.maximum(Chead, 1e-9), 0.3, 1.0)
        sgc = sg * elas
        z = self._poverty_line(world, year, idx)
        live = Pf > 1.0
        pov = None
        if z is not None:
            pov = float((Pf[live] * les.cdf(z, np.maximum(Chead[live], 1e-9), sgc[live])).sum() / Pf[live].sum())
        gini = les.gini_mixture(Pf[live], np.maximum(Chead[live], 1e-9), sgc[live])
        shares_b = np.array([[float(cfg["b_low" if cfg["b_group"][k] == "low" else "b_high"][g]) for g in cfg["goods"]] for k in cfg["class_order"]])    # (K, G)
        cls_index = np.tile(np.arange(K), D * U * C)
        extra = np.maximum(Chead - s_cell, 0.0)
        food_g = [cfg["goods"].index(g) for g in cfg["food_goods"]]
        spend_g = gam[None, :] * p[None, :] * (s_cell[:, None] / (gam * p).sum() / 1.0) + shares_b[cls_index] * extra[:, None]
        if c1 is not None:
            les_v2 = self.c1.to_les(c1["spend"], list(cfg["goods"])) * 1e5 / np.maximum(Pf, 1e-9)[:, None]
            c1["summary"]["food_share_les_v1"] = float((spend_g[:, food_g].sum(axis=1) * Pf).sum() / max((spend_g.sum(axis=1) * Pf).sum(), 1e-300))
            if c1_live:                                                # the group spending, added up into the six LES goods, is the cells' basket
                spend_g = les_v2
            self._c1_publish(world, tick, c1, P.shape)
        food_share = float((spend_g[:, food_g].sum(axis=1) * Pf).sum() / max((spend_g.sum(axis=1) * Pf).sum(), 1e-300))
        self._demand_year(world, tick, spend_g, Pf, p, idx, Y, cls_index)               # D23 L4: nothing unless links.hh_demand is live
        # ---- T-0095 (D15 phase 1): the flow posts the cells' aggregates imply, from the switch month and native only
        flow_on = flows_on(cfg, tick.label, native)
        res_posts: list[dict] = []
        flows = None
        if flow_on:
            already_paid = float(sum(float(p.get("amount_lakh", 0.0)) for p in posts
                                     if p.get("frm") == "hh" and not str(p.get("kind", "")).startswith(("tax:", "investment:"))
                                     and "instrument" not in p and not p.get("capital")))
            good_totals = {g: float((spend_g[:, i] * Pf).sum()) for i, g in enumerate(cfg["goods"])}
            res_posts = flow_posts(float(cons.sum()), good_totals, float(surp.sum()), already_paid, cfg["goods_to_sector"])
            if fin is not None:
                res_posts += fin["posts"]
            flows = {"consumption_posted_lakh": round(float(sum(p["amount_lakh"] for p in res_posts
                                                               if p["kind"].startswith("consumption:"))), 3),
                     "already_paid_lakh": round(already_paid, 3),
                     "drawings_lakh": round(float(surp.sum()), 3),
                     "saving_lakh": round(float(sav.sum()), 3)}
        view = self._econ_view(Pf, y, sg, income, np.tile(np.repeat(np.arange(C), K), D * U))
        # ---- shares for politics, deprivation by (D, C, K)
        pdck = P.sum(axis=1)                                           # (D, C, K) persons
        class_share = (self.cs * N3[..., None]).sum(axis=1) / np.maximum(N3.sum(axis=1)[..., None], 1e-300)
        dep_dck = (Fshare.reshape(P.shape) * P).sum(axis=1) / np.maximum(pdck, 1e-300)
        # deprivation (A-HH-11): the 3-month mean of the deprived share against the same months of the baseline year (1952 replay, params/households_baseline.json),
        # so the harvest season does not read as hardship; with no baseline file the first 12 months are captured and read as 0
        self.ring = (self.ring + [dep_dck])[-3:]
        cur = np.mean(self.ring, axis=0)
        if self.base_m is None:
            self.base_m = self._load_baseline()
        if self.base_m is not None:
            deprivation = np.clip(cur - self.base_m[tick.month - 1], 0.0, 1.0)
        else:
            self.base_cap[str(tick.month)] = cur.tolist()
            deprivation = np.zeros_like(cur)
        self.pub = {"class_share": class_share[:4].tolist(), "deprivation": deprivation[:4].tolist()}
        self.cells_view = (P, Y)                               # D19 (A-LBD-5): this month's persons and income by cell, read by the local-body figures; not saved
        world.put("households.class_share", class_share[:4].tolist(), self.key)
        world.put("households.deprivation", deprivation[:4].tolist(), self.key)
        world.put("households.econ_view", view.tolist(), self.key)
        month = {
            "label": tick.label, "active": True, "checks": checks, "shadow_free": shadow_free, "persons": float(Pf.sum()), "deprived_persons": deprived,
            "unmet_need_lakh": float(unmet.sum()), "poverty_pct": None if pov is None else 100 * pov, "gini": gini, "food_share_pct": 100 * food_share,
            "subsistence_rs_head": float(s_u[0]), "income_lakh": float(Y.sum()), "consumption_lakh": float(cons.sum()),
            "deprived_by_division_pct": [100 * float((Fshare.reshape(P.shape) * P)[d].sum() / max(P[d].sum(), 1e-9)) for d in range(D)],
            "deprived_by_class_pct": [100 * float((Fshare.reshape(P.shape) * P)[..., k].sum() / max(P[..., k].sum(), 1e-9)) for k in range(K)],
            "income_head_by_class": [float(Y[..., k].sum() * 1e5 / max(P[..., k].sum(), 1e-9)) for k in range(K)],
            "income_head_by_division": [float(Y[d].sum() * 1e5 / max(P[d].sum(), 1e-9)) for d in range(D)],
            "income_head_by_community": [float(Y[:, :, c].sum() * 1e5 / max(P[:, :, c].sum(), 1e-9)) for c in range(C)],
            "persons_by_division": [float(P[d].sum()) for d in range(D)],
            "class_share_by_division": [[float(P[d, ..., k].sum() / max(P[d].sum(), 1e-9)) for k in range(K)] for d in range(D)],
            "class_pop_share": [float(P[..., k].sum() / P.sum()) for k in range(K)],
            "income_by_source_lakh": {"wage": float(wage.sum()), "other": float(other_inc.sum()), "surplus": float(surp.sum()), "tax": float(tax_total)},
            **({"direct_tax_by_class_lakh": tax_link_cls} if tax_link_cls is not None else {}),
            "transition": self.last_transition,
        }
        if flows is not None:                                  # T-0095: from the switch month only
            month["flows"] = flows
        world.put("households.month", month, self.key)
        wl = [cfg["class_order"].index("worker"), cfg["class_order"].index("labourer")]
        dep_wl = float((deprivation[:4][:, :, wl] * pdck[:4][:, :, wl]).sum() / max(pdck[:4][:, :, wl].sum(), 1e-9))
        ind = {"hh_check_1": round(abs(hh1), 9), "hh_check_2": round(abs(hh2), 9), "hh_check_3": round(abs(hh3), 9), "hh_deprivation_wl": round(dep_wl, 5), "hh_deprived_k": round(deprived / 1000, 2), "hh_deprived_pct": round(100 * deprived / Pf.sum(), 3), "hh_unmet_lakh": round(float(unmet.sum()), 3),
               "hh_gini": round(gini, 4), "hh_food_share_pct": round(100 * food_share, 2), "hh_kappa": round(kappa, 4),
               "hh_deprivation_max": round(float(deprivation.max()), 4)}
        if pov is not None:
            ind["hh_poverty_pct"] = round(100 * pov, 3)
            if tick.year >= 1956:                              # T-0112 G5: the 12-month mean of the monthly headcount (the December value is that year's annual figure)
                self.pov_ring = (self.pov_ring + [100 * pov])[-12:]
                ind["hh_poverty_pct_12m"] = round(sum(self.pov_ring) / len(self.pov_ring), 3)
        if memo:                                               # T-0096: the memo is the households' money from the switch month
            ind["hh_money_drift_lakh"] = None if memo_drift_start is None else round(memo_drift_start, 3)
            ind["hh_money_lakh"] = round(float(self.dep.sum()), 1)
        if flows is not None:                                  # T-0095: the two flow indicators, from the switch month only
            ind["hh_saving_lakh"] = round(flows["saving_lakh"], 3)
            ind["hh_cons_posted_lakh"] = round(flows["consumption_posted_lakh"], 3)
        return Result(indicators=ind, posts=res_posts, assumptions=["A-HH-1", "A-HH-2", "A-HH-3", "A-HH-5", "A-HH-7"])

    def _demand_year(self, world, tick: Tick, spend_g, Pf, p, idx, Y, cls_index) -> None:
        """D23 L4 (A-LK-9): while links.hh_demand is live, add up the year's real spending by class x LES good (spending / the good's
        price index) and real income and persons by class; in December publish households.demand_year for the production layer."""
        from .. import links
        if not links.live(world, "hh_demand", tick.label):
            return
        K, G = self.K, len(self.cfg["goods"])
        acc = getattr(self, "l4_acc", None)
        if not acc or acc.get("year") != tick.year:
            acc = self.l4_acc = {"year": tick.year, "spend": np.zeros((K, G)).tolist(), "income": [0.0] * K, "persons": [0.0] * K, "months": 0}
        real = spend_g * Pf[:, None] / np.maximum(p[None, :], 1e-12)
        sp = np.array(acc["spend"]) + np.vstack([real[cls_index == k].sum(axis=0) for k in range(K)])
        inc = np.array(acc["income"]) + np.bincount(cls_index, weights=Y.reshape(-1) / max(idx, 1e-12), minlength=K)
        per = np.array(acc["persons"]) + np.bincount(cls_index, weights=Pf, minlength=K)
        acc.update({"spend": sp.tolist(), "income": inc.tolist(), "persons": per.tolist(), "months": acc["months"] + 1})
        if tick.month == 12:
            world.put("households.demand_year", {"year": tick.year, "classes": list(self.cfg["class_order"]), "goods": list(self.cfg["goods"]),
                                                 "real_spend": sp.tolist(), "real_income": inc.tolist(), "persons": per.tolist(),
                                                 "months": acc["months"]}, self.key)

    # ------------------------------------------------------------------ C1 consumption v2 (D31)
    def _c1(self, world, tick: Tick, native: bool, income, remit, Pf, cons, prot, idx, p, shape) -> dict | None:
        """The v2 month from params/households_v2.yaml shadow_from (native months only): the saving decision, durables and the QUAIDS
        split, computed beside the LES. `live` says whether v2 replaces the LES's spending (live_from; the caller also needs phase 3-4)."""
        from ..kits import c1_spend
        cp = c1_spend.par(world, tick.label)
        if not native or not c1_spend.on_from(cp.get("shadow_from", 9999), tick.label):
            return None
        if self.c1 is None:
            self.c1 = c1_spend.C1(cp, list(self.cfg["community_order"]))
        self.c1.set_cfg(cp)
        D, U, C, K = shape
        try:
            money = world.get("money.month", self.key)
            rate = float(money.get("bank_rate", 0.0))
        except KeyError:
            rate = 0.0
        credit = ((world.state.get("money") or {}).get("credit") or {}).get("credit_index", 1.0) if hasattr(world, "state") else 1.0
        goods = (getattr(world, "lag", {}).get("prod.goods") or {}).get("goods")
        les_rel = {g: float(p[i]) / max(float(idx), 1e-12) for i, g in enumerate(self.cfg["goods"])}
        comm_idx = np.tile(np.repeat(np.arange(C), K), D * U)
        out = self.c1.step(label=tick.label, income=np.asarray(income, float), remit=remit.reshape(-1), persons=Pf, cons_v1=np.asarray(cons, float),
                           protected=np.asarray(prot, float), idx=float(idx), bank_rate=rate, comm_idx=comm_idx, goods=goods,
                           deposits=None if self.dep is None else self.dep.reshape(-1), credit_index=float(credit or 1.0), les_rel=les_rel)
        out["live"] = c1_spend.on_from(cp.get("live_from", 9999), tick.label)
        return out

    def _c1_publish(self, world, tick: Tick, c1: dict, shape) -> None:
        """households.c1: the month's v2 summary, spending by group x class and by group x division, saving rate by class, durables per
        100 households by class (nothing reads it while shadow)."""
        D, U, C, K = shape
        sp = c1["spend"].reshape(D, U, C, K, -1)
        names = self.c1.sys["names"]
        own = c1["own"].reshape(D, U, C, K, -1)
        inc = c1["income"].reshape(D, U, C, K).sum(axis=(0, 1, 2))
        con = c1["cons"].reshape(D, U, C, K).sum(axis=(0, 1, 2))
        summ = dict(c1["summary"])
        summ.update({"live": bool(c1["live"]), "groups": names, "classes": list(self.cfg["class_order"]),
                     "spend_group_class_lakh": np.round(sp.sum(axis=(0, 1, 2)).T, 4).tolist(),
                     "spend_group_division_lakh": np.round(sp.sum(axis=(1, 2, 3)).T, 4).tolist(),
                     "durables": list(self.c1.cfg["durables"]),
                     "saving_rate_by_class": np.round(1.0 - con / np.maximum(inc, 1e-12), 4).tolist()})
        Pc = np.asarray(c1.get("persons_cells", []), float)
        if Pc.size:
            w = Pc.reshape(D, U, C, K)
            summ["owners_per_100hh_by_class"] = (100 * (own * w[..., None]).sum(axis=(0, 1, 2)) / np.maximum(w.sum(axis=(0, 1, 2))[:, None], 1e-12)).round(3).tolist()
        world.put("households.c1", summ, self.key)

    # ------------------------------------------------------------------ K1 land links (D26 3.3)
    def _fin_flows(self, world, tick: Tick, cons: np.ndarray, shape) -> dict | None:
        """K3 F4-F6 (D30): the cells' finance flows this month, Rs lakh by flattened cell, or None while all three are shadow.
        F4 (A-FL-6): a class's yearly change in debt (finance.households, December to December) and its interest, a twelfth a month:
        spending gains borrow_share x the new debt and loses service_share x the interest; the cells receive the debt and pay the
        interest. Formal debt (bank, co-operative, government) is a ledger post (`hh_credit` / `hh_repay`, `interest:hh_debt`);
        informal debt is lent by the owner class (inside households; it sums to zero). F5 (A-FL-4): wealth_effect x the class's
        change in net worth, a twelfth a month. F6 (A-FL-3): money's depositors' loss this month falls on the cells' deposits in
        the divisions of the banks finance shows failing, else on all cells by deposits. Classes spread over cells by consumption."""
        from .. import fin_links as fl
        lab = tick.label
        fh = getattr(world, "lag", {}).get("finance.households")          # kept whatever the switches say (a memo: no output reads it while shadow)
        if fh and fh.get("by_class") and fh.get("label") != (self.fin_hist[-1]["label"] if self.fin_hist else None):
            self.fin_hist = (list(self.fin_hist) + [{"label": fh["label"], "debt": list(fh["by_class"]["debt"]),
                             "net_worth": list(fh["by_class"]["net_worth"]), "interest": float(sum((fh.get("interest_paid") or {}).values())),
                             "shares": dict(fh.get("debt_shares") or {})}])[-2:]
        on = {k: fl.live(world, k, lab) for k in ("F4", "F5", "F6")}
        if not any(on.values()):
            return None
        D, U, C, K = shape
        n = D * U * C * K
        out = {"cons_add": np.zeros(n), "sav_add": np.zeros(n), "loss": np.zeros(n), "posts": []}
        kidx = np.tile(np.arange(K), D * U * C)
        hist = getattr(self, "fin_hist", None) or []
        p = fl.par(world, lab)
        w_cls = np.zeros((K, n))
        for k in range(K):
            m = (kidx == k) * np.maximum(cons, 0.0)
            w_cls[k] = m / m.sum() if m.sum() > 0 else 0.0
        if len(hist) == 2:
            a, b = hist
            dD = (np.asarray(b["debt"], float) - np.asarray(a["debt"], float))[:K]
            debt = np.asarray(b["debt"], float)[:K]
            I = b["interest"] * debt / max(debt.sum(), 1e-12)
            formal = sum(float(b["shares"].get(s, 0.0)) for s in ("bank", "coop", "government"))
            if on["F4"]:
                add = (float(p["F4"]["borrow_share"]) * dD - float(p["F4"]["service_share"]) * I) / 12.0
                out["cons_add"] += add @ w_cls
                recv = (dD - I) / 12.0
                out["sav_add"] += recv @ w_cls
                inf_net = float((dD.sum() - I.sum()) * (1 - formal)) / 12.0   # the informal lenders (owners) pay out the net informal flow
                out["sav_add"] -= inf_net * w_cls[0]
                f_debt, f_int = float(dD.sum() * formal) / 12.0, float(I.sum() * formal) / 12.0
                if f_debt > 0:
                    out["posts"].append({"kind": "hh_credit", "frm": "bank", "to": "hh", "amount_lakh": round(f_debt, 6)})
                elif f_debt < 0:
                    out["posts"].append({"kind": "hh_repay", "frm": "hh", "to": "bank", "amount_lakh": round(-f_debt, 6)})
                if f_int > 0:
                    out["posts"].append({"kind": "interest:hh_debt", "frm": "hh", "to": "bank", "amount_lakh": round(f_int, 6)})
            if on["F5"]:
                dW = (np.asarray(b["net_worth"], float) - np.asarray(a["net_worth"], float))[:K]
                out["cons_add"] += (float(p["F5"]["wealth_effect"]) * dW / 12.0) @ w_cls
        if on["F6"]:
            loss = float(((world.state.get("money") or {}).get("credit") or {}).get("deposit_loss_lakh") or 0.0)
            if loss > 0 and self.dep is not None:
                dep = np.maximum(self.dep.reshape(-1), 0.0)
                fb = getattr(world, "lag", {}).get("finance.banks") or {}
                divs = [self.cfg["division_order"].index(f.get("division")) for f in (fb.get("failures_12m") or [])
                        if f.get("label") == fb.get("label") and f.get("division") in self.cfg["division_order"]]
                if divs:
                    dix = np.repeat(np.arange(D), U * C * K)
                    dep = dep * np.isin(dix, divs)
                if dep.sum() > 0:
                    out["loss"] = loss * dep / dep.sum()
        return out

    def _land_rent(self, world, tick: Tick):
        """(D, U, C) rent shares from the land engine (last month's), or None while land.links.hh_rent is shadow."""
        from . import land
        r = land.read(world, tick.label, "hh_rent", "land.month")
        if not r or r.get("rent_share") is None:
            return None
        return np.asarray(r["rent_share"], float)

    def _land_moves(self, world, tick: Tick) -> dict | None:
        """K1 L2-L3 (A-LD-32): last month's tenure moves from the land engine, applied to the class shares while land.links.hh_class is
        live: tenant to owner (purchase), tenant to labourer (eviction), labourer to owner (surplus land). Persons moved."""
        from . import land
        r = land.read(world, tick.label, "hh_class", "land.month")
        if not r or not r.get("moves") or self.cs is None:
            return None
        N3 = self._pop(world, tick.year)
        if N3 is None:
            return None
        ko = {k: i for i, k in enumerate(self.cfg["class_order"])}
        pph = float(r.get("persons_per_household", 5.5))
        out = {}
        for name, (src, dst) in {"tenant_to_owner": ("tenant", "owner"), "tenant_to_labourer": ("tenant", "labourer"),
                                 "labourer_to_owner": ("labourer", "owner")}.items():
            hh = np.asarray(r["moves"].get(name, 0.0), float)
            if not np.any(hh):
                continue
            share = np.where(N3 > 0, hh * pph / np.maximum(N3, 1e-9), 0.0)
            take = np.minimum(share, self.cs[..., ko[src]])
            self.cs[..., ko[src]] -= take
            self.cs[..., ko[dst]] += take
            out[name] = float((take * N3).sum())
        return out

    # ------------------------------------------------------------------ helpers
    def _liquidity_retention(self, world, tick, cfg, value) -> float:
        """A-HH-2c (params/households.yaml firm_liquidity): the firms' notes plus deposits at the last close against `ratio0` x the month's private
        value (ratio0: their own ratio in the first month from `from`); `speed` of the shortfall is retained from the drawings this month, an
        excess is paid out. Without it the firms paid out every rupee of value added while households saved, and ran into overdraft (1959-61 pilot)."""
        fl = cfg.get("firm_liquidity") or {}
        if not fl or tick.label < str(fl.get("from", "9999-99")):
            return 0.0
        lg = getattr(world.by_key.get("ledger"), "ledger", None)
        if lg is None:
            return 0.0
        m = lg.balance("firm", "currency", "main") + lg.balance("firm", "deposits", "main")
        pv = sum(v for s, v in value.items() if s != "public_admin_edu_health")
        if pv <= 0:
            return 0.0
        if getattr(self, "liq0", None) is None:
            self.liq0 = max(0.0, m / pv)
        return float(fl.get("speed", 1.0 / 12.0)) * (self.liq0 * pv - m)

    def _ledger_deposits(self, world, default=None):
        led = getattr(world.by_key.get("ledger"), "ledger", None)
        if led is None:
            return default
        v = abs(led.balance("hh", "deposits", "main"))
        return v if v > 0 else default

    def _econ_consumption(self, world, year: int, value_month: float):
        try:
            view = world.by_key["econ"].plan_view(world, year, replan=True)
        except Exception:
            return None
        if view is None:
            return None
        core = view.plan.core
        c_annual = float(np.asarray(core.macro["C"], float)[0]) * 100.0                  # Rs lakh
        v_annual = float((core.P * core.Y)[0].sum()) * 100.0
        return c_annual / 12.0 * (value_month * 12.0 / max(v_annual, 1e-300))

    def _load_baseline(self):
        if BASELINE.is_file():
            return np.array(json.loads(BASELINE.read_text(encoding="utf-8"))["deprived_3m"], float)      # (12, D, C, K)
        return None

    def _econ_view(self, Pf, y, sg, income, comm_idx) -> np.ndarray:
        """Econ's cells derived from the cells: (quintile, Hindu/Christian/Muslim), Rs lakh. Quintiles are of the pooled income-per-head
        distribution (a mixture of the 450 lognormals); a quintile's income of a cell is its lognormal share between the quintile bounds."""
        live = Pf > 1.0
        w, ym, s = Pf[live], np.maximum(y[live], 1e-9), sg[live]
        inc, ci = income[live], comm_idx[live]
        bounds = les.mixture_quantiles([0.2, 0.4, 0.6, 0.8], w, ym, s)
        edges = [0.0] + list(bounds) + [np.inf]
        grp = np.array([0, 0, 0, 1, 2])
        out = np.zeros((5, 3))
        for q in range(5):
            sh = les.income_share_in_band(edges[q], edges[q + 1], ym, s)
            for c in range(self.C):
                out[q, grp[c]] += float((inc * sh)[ci == c].sum())
        return out

    # ------------------------------------------------------------------ January transitions (T-0084)
    def _january(self, world, tick: Tick, N3) -> None:
        cfg = self.cfg["transitions"]
        self.unmet_prev = self.unmet_months.copy()
        D, U, C, K = self.D, self.U, self.C, self.K
        ko = {k: i for i, k in enumerate(self.cfg["class_order"])}
        g_w = g_m = 0.0
        try:
            from ...econ import pipeline
            econ = world.by_key["econ"]
            y = tick.year
            if (y - 1) in econ.states and (y - 2) in econ.states:
                df = pipeline.annual({y - 2: econ.states[y - 2], y - 1: econ.states[y - 1]})
                a, b = df[df["year"] == y - 2].iloc[0], df[df["year"] == y - 1].iloc[0]
                def tot(r, ss): return sum(float(r[f"emp_{s}"]) for s in ss)
                w0, w1 = tot(a, cfg["worker_growth_sectors"]), tot(b, cfg["worker_growth_sectors"])
                m0, m1 = tot(a, cfg["white_collar_sectors"]), tot(b, cfg["white_collar_sectors"])
                g_w = w1 / w0 - 1.0 if w0 > 0 else 0.0
                g_m = m1 / m0 - 1.0 if m0 > 0 else 0.0
        except Exception:
            g_w = g_m = 0.0
        from .. import phase34
        if phase34.live(tick.year):                           # T-0109 phase 4 (A-LB-P4-4): class transitions follow the jobs by sector that phase 4 measures
            try:
                gr = world.get("~phase4.month", self.key).get("growth") or {}
                g_w, g_m = float(gr.get("worker", g_w)), float(gr.get("middle", g_m))
                world.by_key["phase4"].class_shift_applied()
            except (KeyError, AttributeError):
                pass
        cs = self.cs
        grads = self._graduates(world, tick)                     # A-ED-21: None unless education's graduates_middle link is live
        if grads is not None and grads[1]:
            g_m = 0.0                                              # replace_hh9: graduates take over A-HH-9's white-collar rule
        moved = {"labourer_to_worker": 0.0, "to_middle": 0.0, "distress_sales": 0.0}
        for d in range(D):
            for u in range(U):
                for c in range(C):
                    r = cs[d, u, c]
                    # labourer <-> worker
                    f = g_w * r[ko["worker"]]
                    f = float(np.clip(f, -cfg["labourer_to_worker_cap"] * r[ko["worker"]], cfg["labourer_to_worker_cap"] * r[ko["labourer"]]))
                    r[ko["labourer"]] -= f
                    r[ko["worker"]] += f
                    moved["labourer_to_worker"] += f * N3[d, u, c]
                    # any -> middle
                    fm = min(max(g_m, 0.0) * r[ko["middle"]], cfg["middle_cap"] * r[ko["middle"]] + 1e-12)
                    for src, wt in cfg["middle_from"].items():
                        take = min(fm * wt, r[ko[src]] * 0.5)
                        r[ko[src]] -= take
                        r[ko["middle"]] += take
                        moved["to_middle"] += take * N3[d, u, c]
                    # distress sales
                    if self.unmet_prev[d, u, c, ko["owner"]] >= cfg["distress_months"]:
                        sell = cfg["distress_rate"] * r[ko["owner"]]
                        r[ko["owner"]] -= sell
                        for dst, wt in cfg["distress_to"].items():
                            r[ko[dst]] += sell * wt
                        moved["distress_sales"] += sell * N3[d, u, c]
                    cs[d, u, c] = np.maximum(r, 0.0) / max(np.maximum(r, 0.0).sum(), 1e-300)
        if grads is not None:
            gm = self._graduates_to_middle(grads[0], N3, ko, cfg)
            if gm:
                moved["graduates_to_middle"] = gm
        dl = self._displaced(world, tick, N3, ko)
        if dl:                                                     # D23 L1: recorded only when the link moved anyone (saves unchanged otherwise)
            moved["displaced_to_labourer"] = dl
        self.unmet_months[:] = 0.0
        self.last_transition = {k: round(v, 1) for k, v in moved.items()} | {"g_workers": round(g_w, 5), "g_white_collar": round(g_m, 5)}

    def _graduates(self, world, tick: Tick):
        """A-ED-21 (D24 E4): (persons (D, U, C) to move into the middle class, replace_hh9) from last June's degree and postgraduate
        outturn by division, settlement and community x persons_per_graduate; None unless education's graduates_middle is live."""
        from . import education
        yr = education.read(world, "~education.year", tick.label, "graduates_middle")
        if not yr or int(yr.get("year", 0)) != tick.year - 1 or "graduates_k_div_set_comm" not in yr:
            return None
        lp = (education.par(world, tick.label).get("links") or {}).get("graduates_middle") or {}
        g = np.zeros((self.D, self.U, self.C))
        src = np.asarray(yr["graduates_k_div_set_comm"], float)          # (5, 3, 5) thousands
        n = min(self.D, src.shape[0])
        g[:n] = src[:n, : self.U, : self.C] * 1000.0 * float(lp.get("persons_per_graduate", 1.0))
        return g, bool(float(lp.get("replace_hh9", 0)))

    def _graduates_to_middle(self, g, N3, ko, cfg) -> float:
        """Moves g[d, u, c] persons into the middle class of their cell, taken from the classes A-HH-9 draws on (middle_from),
        at most half of each source class. Persons moved."""
        total = 0.0
        mi = ko["middle"]
        for d, u, c in zip(*np.nonzero(g)):
            n = float(N3[d, u, c])
            if n <= 0:
                continue
            r = self.cs[d, u, c]
            want = g[d, u, c] / n
            for src, wt in cfg["middle_from"].items():
                take = min(want * wt, r[ko[src]] * 0.5)
                r[ko[src]] -= take
                r[mi] += take
                total += take * n
            self.cs[d, u, c] = np.maximum(r, 0.0) / max(np.maximum(r, 0.0).sum(), 1e-300)
        return total

    def _displaced(self, world, tick: Tick, N3, ko) -> float:
        """D23 L1 (A-LK-6): workers production displaced last year (labour-saving switches) pull their households from the worker class
        to the labourer class in their division: displaced_to_labourer x displaced workers x persons per worker, spread over the
        division's worker-class persons by settlement and community. Persons moved; 0 unless links.hh_income is live."""
        from .. import links
        dist = links.read(world, "prod.dist", self.key, tick.label, "hh_income")
        if not dist or int(dist.get("year", 0)) != tick.year - 1:
            return 0.0
        lp = links.par(world, tick.label).get("hh_income") or {}
        sec = dist.get("sectors") or {}
        workers = sum(float(v.get("workers_k") or 0.0) for v in sec.values()) * 1000.0
        if workers <= 0:
            return 0.0
        ppw = float(N3.sum()) / workers
        disp = np.zeros(self.D)
        for v in sec.values():
            disp += np.array(v.get("displaced_div_k") or np.zeros(self.D), float)[: self.D] * 1000.0
        share = float(lp.get("displaced_to_labourer", 0.0))
        wi, li = ko["worker"], ko["labourer"]
        total = 0.0
        for d in range(self.D):
            wp = N3[d] * self.cs[d, :, :, wi]                       # (U, C) worker-class persons
            if disp[d] <= 0 or wp.sum() <= 0:
                continue
            persons = min(share * disp[d] * ppw, 0.5 * float(wp.sum()))
            f = persons / float(wp.sum())                            # the same share of every worker cell
            mv = f * self.cs[d, :, :, wi]
            self.cs[d, :, :, wi] -= mv
            self.cs[d, :, :, li] += mv
            total += persons
        return total

    # ------------------------------------------------------------------ persistence
    def save(self, folder) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        if self.cs is None:
            return
        data = {"cs": self.cs.tolist(), "dep": None if self.dep is None else self.dep.tolist(), "unmet_months": self.unmet_months.tolist(),
                "base_cap": self.base_cap, "ring": [r.tolist() for r in self.ring], "refs": self.refs, "last_transition": self.last_transition}
        if self.pov_ring:                                      # T-0112 G5: saved only once it exists, so earlier saves are unchanged
            data["pov_ring"] = self.pov_ring
        if self.l1_base:                                       # D23 L1, only once the link has acted
            data["l1_base"] = self.l1_base
        if getattr(self, "l4_acc", None):                     # D23 L4, only once the link has acted
            data["l4_acc"] = self.l4_acc
        if self.fin_hist:                                      # K3 F4/F5: the last two Decembers of finance.households
            data["fin_hist"] = self.fin_hist
        if self.c1 is not None and self.c1.st is not None:   # C1: only once v2 has opened
            data["c1"] = self.c1.to_plain()
        if getattr(self, "liq0", None) is not None:           # A-HH-2c: only once the rule has opened
            data["liq0"] = self.liq0
        (folder / "households.json").write_text(json.dumps(data), encoding="utf-8")

    def load(self, folder) -> None:
        p = Path(folder) / "households.json"
        if not p.is_file():
            return
        d = json.loads(p.read_text(encoding="utf-8"))
        self.cs = np.array(d["cs"])
        self.dep = None if d["dep"] is None else np.array(d["dep"])
        self.unmet_months = np.array(d["unmet_months"])
        self.base_cap = d.get("base_cap", {})
        self.ring = [np.array(r) for r in d.get("ring", [])]
        self.refs = d["refs"]
        self.last_transition = d.get("last_transition", {})
        self.pov_ring = list(d.get("pov_ring", []))
        self.l1_base = d.get("l1_base", {})
        self.l4_acc = d.get("l4_acc")
        self.fin_hist = list(d.get("fin_hist", []))
        self.liq0 = d.get("liq0")
        self.c1 = None
        if d.get("c1"):
            from ..kits.c1_spend import C1
            self.c1 = C1(communities=list(self.cfg["community_order"]))
            self.c1.from_plain(d["c1"])

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()
