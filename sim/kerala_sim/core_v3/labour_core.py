"""labour_core (round 3, V3-68; design collab/core-v3/ROUND3-ENGINES.md section 1, Neon round 3 engine 1): labour relations by bargaining unit.

Reuses the legacy bargaining kit (world/kits/bargain.py) and the approved World's units at 1961-12 (wage index W, last and next round, militancy),
cached in core_v3_out/labour_1961-12.pkl, plus three Neon units without rounds (construction, headload, agriculture). Each month and unit:
  * density U moves to a target (literacy, the IR-law lever, the unit's own bloc in office); the bloc shares (Left, Congress, other) give the rivalry
    H = 1 - sum(share^2) and the opposition share;
  * a dispute starts with Neon's logistic hazard (real-wage gap, inflation, U*H, opposition, election, police, unemployment) or a lockout (profit
    squeeze, gheraos, IR law) or a failed bargaining round; it covers S = min(0.35, U*phi) of the unit and settles with hazard
    1 - exp(-lam0 (1 + lam1 mediation) D^lam2);
  * W moves by the sector DA (kappa on the CPI rise with a 3-month lag) and by the legacy settlement at each round (union demand on the real-wage
    erosion since the last settlement, employers' offer, Nash split; a strike buys a little more);
  * gheraos G and the slow militancy reputation M.
Plain run: every hazard enters as its expected value (the probability that a dispute is on); shocks=True: draws on sim.rng("labour").
Effects (only while labour.on = 1), all against the cutover baseline so month 1 is the old path:
  * m["lab_cut"]: the struck share of each sector beyond its 1961 expected level (production cuts output by psi x it and the wage bill by
    (1 - strike pay) x it);
  * m["lab_w"]: each sector's wage factor, the unionised share paid W/W0 in place of the general index (production's wage bill, market_trade's
    unit cost) - it replaces the general index for that share, it does not stack on it; public pay stays with fiscal's pub.pay_index;
  * m["inv_drag"]: exp(-phi_M (M - M0)) on capacity growth; capital flight out of cashew and coir above the M threshold (a capacity loss).
Held (published, not posted): the nokkukooli surcharge, strike pay and capital flight as money flows."""
from __future__ import annotations

import math
import pickle
from pathlib import Path

import numpy as np

from ..world.kits import bargain as bg
from .state import SECTORS
from .cuts import DEFAULT, cache
from .education_core import lit_scale

OUT = Path(__file__).resolve().parents[2] / "core_v3_out"
CACHE = OUT / "labour_1961-12.pkl"
BLOCS = ("left", "congress", "other")
DAYS = 26.0


def load_labour(cut: str = DEFAULT) -> dict:
    path = cache("labour", cut, CACHE)                                     # V3-73: keyed by the cut
    if not path.is_file():
        from .cuts import world as world_at
        e = world_at(cut).by_key["labour"]
        d = {"units": {k: dict(v) for k, v in e.units.items()}, "cfg": e.cfg, "agri_w": float(e.agri_w),
             "cpi": dict(e.cpi), "cpi_base": float(e.cpi_base or 1.0)}
        OUT.mkdir(parents=True, exist_ok=True)
        path.write_bytes(pickle.dumps(d, protocol=4))
    return pickle.loads(path.read_bytes())


def logit(p: float) -> float:
    p = min(max(p, 1e-6), 1 - 1e-6)
    return math.log(p / (1 - p))


def sig(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(-40.0, min(40.0, x))))


class LabourCore:
    name = "labour_core"

    def calibrate(self, sim) -> None:
        s, L = sim.state, sim.L
        d = load_labour(sim.cut)
        self.cfg = d["cfg"]
        self.bp = dict(self.cfg["bargain"])
        spec = L("labour.units")
        self.units: dict[str, dict] = {}
        for name, u in spec.items():
            leg = d["units"].get(name)
            sec = SECTORS.index(u["sector"])
            dens = float(u["density"])
            self.units[name] = {
                "sec": sec, "share": float(u["share"]), "U": dens, "U_t": float(u["density_target"]), "phi": float(u["phi"]),
                "psi": float(u["psi"]), "kappa": float(u["kappa"]), "applied": bool(u.get("applied", True)), "hl": bool(u.get("headload", False)),
                "blocs": np.array(u["blocs"], float) / max(sum(u["blocs"]), 1e-12),
                "W": 1.0, "W0": 1.0, "rounds": True, "mil": float(leg["mil"]) if leg else float(u["mil"]),
                "next": leg["next"] if leg else str(u["first_due"]), "last": leg["last"] if leg else sim.cut, "W_last": 1.0,
                "U0": dens, "a": 0.0, "D": 0.0, "on": False, "G": 0.0, "S": 0.0,
            }
        ch = s.hist["cpi_hist"]
        self.infl0 = float(ch[-1] / ch[-13] - 1.0) if len(ch) >= 13 else float(L("labour.infl_base"))     # the inflation the 1961 baseline carries
        self.cpi_last = {k: float(ch[-1]) for k in self.units}           # CPI at the last settlement (W is renormalised to 1 at the cutover)
        self.lit0 = self._lit(sim)
        self.gov0 = self._gov_blocs(sim)
        # baseline: the expected dispute share each unit carries in the 1961 accounts (no gap, base inflation, cutover density and ministry)
        self.adapt = float(L("labour.adapt")) > 0.0
        lam0, lam1 = float(L("labour.settle_lam0")), float(L("labour.mediation_gain"))
        med = float(L("labour.mediation"))
        self.h1 = 1.0 - math.exp(-lam0 * (1.0 + lam1 * med))
        p0 = float(L("labour.onset0"))
        emp = np.asarray(s.sec.employment, float)
        raw = 0.0
        for u in self.units.values():
            pr = p0 + self.bp["p0"] / self.bp["round_months"] + (float(L("labour.lockout0")) if self.adapt else 0.0)       # V3-256: the baseline carries the lockout onset the run adds
            raw += u["share"] * pr / (pr + self.h1) * min(0.35, u["U"] * u["phi"]) * emp[u["sec"]] * DAYS * 12.0 / 1e6
        self.size = min(1.0, float(L("labour.adapt_mandays0" if self.adapt else "labour.mandays0")) / max(raw, 1e-12))    # dispute size: the baseline mandays lost a year fix the share out in a dispute
        for k, u in self.units.items():
            u["beta0"] = logit(p0) - self._x(sim, u, gap=0.0, infl=0.0, du=0.0, gov=self.gov0)
            pr = p0 + self.bp["p0"] / self.bp["round_months"] + (float(L("labour.lockout0")) if self.adapt else 0.0)
            u["a"] = pr / (pr + self.h1)
            u["S"] = min(0.35, u["U"] * u["phi"] * self.size)
            u["a0"], u["S0"] = u["a"], u["S"]
            u["G"] = u["G0"] = self._g_target(sim, u, u["a"] * u["S"])
        self.base_cut = self._sector_struck()
        self.s_base = sum(u["share"] * u["a"] * u["S"] for u in self.units.values() if u["applied"])
        self.g_base = float(np.mean([u["G"] for u in self.units.values()]))
        self.M = self.M0 = self._m_signal(sim)
        self.flight = 0.0
        self.events: list = []

    # ------------------------------------------------------------------ inputs
    def _lit(self, sim) -> float:
        soc = getattr(sim, "society", None)
        return (float(soc.lit) if soc is not None and getattr(soc, "lit", None) is not None else float(sim.L("labour.literacy_fallback"))) * lit_scale(sim)

    def _gov_blocs(self, sim) -> np.ndarray:
        pol = getattr(sim, "politics", None)
        parties = list(pol.pw.gov.get("parties", [])) if pol is not None and getattr(pol, "pw", None) is not None else list(sim.L("labour.ministry_1961"))
        mp = sim.L("labour.bloc_parties")
        return np.array([1.0 if any(p in parties for p in mp[b]) else 0.0 for b in BLOCS])

    def _x(self, sim, u, gap, infl, du, gov) -> float:
        L = sim.L
        H = 1.0 - float((u["blocs"] ** 2).sum())
        opp = float((u["blocs"] * (1.0 - gov)).sum())
        return (float(L("labour.b_gap")) * gap + float(L("labour.b_infl")) * infl + float(L("labour.b_uh")) * u["U"] * H
                + float(L("labour.b_opp")) * opp + float(L("labour.b_election")) * float(L("labour.election"))
                - float(L("labour.b_police")) * float(L("labour.police")) - float(L("labour.b_unemp")) * du)

    def _g_target(self, sim, u, s_exp) -> float:
        L = sim.L
        dg = float(L("labour.g_decay"))
        hl = 1.0 if u["hl"] else 0.0
        inflow = float(L("labour.g_eta1")) * s_exp * (1.0 - float(L("labour.police"))) + float(L("labour.g_eta2")) * hl * u["U"] * (1.0 - float(L("labour.headload_act")))
        return inflow / dg

    def _sector_struck(self) -> np.ndarray:
        cut = np.zeros(len(SECTORS))
        for u in self.units.values():
            if u["applied"]:
                cut[u["sec"]] += u["share"] * u["a"] * u["S"]
        return cut

    def _m_signal(self, sim) -> float:
        """Neon's reputation signal: the struck share and the gheraos of the firms' sectors against their 1961 levels (1 + omega_G at the baseline)."""
        num = sum(u["share"] * u["a"] * u["S"] for u in self.units.values() if u["applied"])
        g = float(np.mean([u["G"] for u in self.units.values()]))
        return float(np.clip(num / max(self.s_base, 1e-12) + float(sim.L("labour.m_omega_g")) * g / max(self.g_base, 1e-12), 0.0, 5.0))

    # ------------------------------------------------------------------ the month
    def step(self, sim) -> None:
        s, h, m, L = sim.state, sim.state.hist, sim.m, sim.L
        on = float(L("labour.on")) > 0
        label = s.label
        ch = h["cpi_hist"]
        cpi = float(ch[-1])
        infl = float(ch[-1] / ch[-13] - 1.0) if len(ch) >= 13 else 12.0 * float(m.get("pi_lag", 0.0))
        da_rise = max(0.0, float(ch[-3] / ch[-4] - 1.0)) if len(ch) >= 4 else 0.0              # the CPI rise of month t-3 (3-month DA lag)
        u_ref = s.cal.get("u_ref", s.marks["unemployment_rate"])
        du = float(h.get("u_prev", u_ref)) - float(u_ref)
        if float(sim.L("labour.pool.on")) > 0.0:
            u_ref = s.cal.get("u_gen_ref", u_ref)
            du = float(h.get("u_gen_prev", u_ref)) - float(u_ref)
        gov = self._gov_blocs(sim)
        lit = self._lit(sim)
        shocks = bool(sim.shocks)
        rng = sim.rng("labour") if shocks else None
        sec = s.sec
        surplus0 = s.cal.get("lab_surplus0")
        if surplus0 is None:
            s.cal["lab_surplus0"] = surplus0 = np.where(sec.output > 0, sec.surplus / np.maximum(sec.output, 1e-9), 0.0)
        sq_now = np.where(sec.output > 0, sec.surplus / np.maximum(sec.output, 1e-9), 0.0)
        squeeze = np.clip(1.0 - np.where(surplus0 > 0, sq_now / np.maximum(surplus0, 1e-9), 1.0), 0.0, 1.0)
        lam0, lam1, lam2 = float(L("labour.settle_lam0")), float(L("labour.mediation_gain")), float(L("labour.settle_lam2"))
        med = float(L("labour.mediation"))
        a_u, a_b = float(L("labour.density_speed")), float(L("labour.bloc_speed"))
        wi = float(h.get("wi", 1.0))
        rows = []
        for k, u in self.units.items():
            # density and blocs
            tgt = (u["U0"] if (self.adapt and float(L("labour.adapt_anchor")) > 0.0) else u["U_t"]) * (1.0 + float(L("labour.density_lit")) * (lit - self.lit0)) * (1.0 + float(L("labour.density_law")) * float(L("labour.ir_law")))
            u["U"] = float(np.clip(u["U"] + a_u * (tgt - u["U"]), 0.0, 0.95))
            bt = u["blocs"] * (1.0 + float(L("labour.bloc_gov_gain")) * (gov - self.gov0))
            u["blocs"] = u["blocs"] + a_b * (bt / max(bt.sum(), 1e-12) - u["blocs"])
            # real-wage erosion since the last settlement
            gap = max(0.0, (cpi / self.cpi_last[k]) / (u["W"] / u["W_last"]) - 1.0)
            p_strike = sig(u["beta0"] + self._x(sim, u, gap, infl - self.infl0, du, gov))
            p_lock = sig(logit(float(L("labour.lockout0"))) + float(L("labour.l_squeeze")) * float(squeeze[u["sec"]]) + float(L("labour.l_gherao")) * (u["G"] - u.get("G0", u["G"]))
                         - float(L("labour.l_irlaw")) * float(L("labour.ir_law")))
            # bargaining round
            p_round, rise = 0.0, 0.0
            if u["rounds"] and (label >= u["next"] or (gap >= float(L("labour.adapt_trigger_net")) if self.adapt else cpi / self.cpi_last[k] - 1.0 >= self.bp["trigger"])):
                cap = float(sec.util[u["sec"]] / max(s.cal["uref"][u["sec"]], 1e-9)) if s.cal["uref"][u["sec"]] > 0 else 1.0
                dd, oo = bg.demand(self.bp, gap, cap, u["mil"]), bg.offer(self.bp, gap, cap)
                b = bg.power(self.bp, u["U"], u["mil"]) + float(L("labour.prolabour_gain")) * float(gov[0])
                p_round = bg.p_fail(self.bp, dd, oo, u["U"], u["mil"])
                rise = (1 - p_round) * bg.settle(self.bp, dd, oo, b, False) + p_round * bg.settle(self.bp, dd, oo, b, True)
                u["W"] *= 1.0 + rise
                u["W_last"], self.cpi_last[k] = u["W"], cpi
                u["last"] = label
                y, mo = int(label[:4]), int(label[5:7]) - 1 + int(self.bp["round_months"])
                u["next"] = f"{y + mo // 12:04d}-{mo % 12 + 1:02d}"
            # DA between rounds, and the economy's trend real wage growth (the general index carries it too: foodp.g_A)
            u["W"] *= (1.0 + u["kappa"] * float(L("labour.da_rule")) * da_rise) * math.exp(float(L("foodp.g_A")) if float(L("foodp.on")) > 0 else float(L("wage.real_growth")) / 12.0)
            p_on = 1.0 - (1.0 - p_strike) * (1.0 - p_lock) * (1.0 - p_round)
            u["S"] = min(0.35, u["U"] * u["phi"] * self.size)
            if shocks:
                if u["on"]:
                    u["D"] += 1.0
                    if rng.random() < 1.0 - math.exp(-lam0 * (1.0 + lam1 * med) * u["D"] ** lam2):
                        u["on"], u["D"] = False, 0.0
                elif rng.random() < p_on:
                    u["on"], u["D"] = True, 1.0
                    self.events.append({"label": label, "unit": k, "kind": "lockout" if p_lock > p_strike else "strike", "share": u["S"]})
                u["a"] = 1.0 if u["on"] else 0.0
            else:
                hs = 1.0 - math.exp(-lam0 * (1.0 + lam1 * med))
                u["a"] = u["a"] * (1.0 - hs) + (1.0 - u["a"]) * p_on
            u["G"] = u["G"] + float(L("labour.g_decay")) * (self._g_target(sim, u, u["a"] * u["S"]) - u["G"])
            rows.append((k, u["U"], u["a"], u["S"], u["W"], gap, p_on))
        dm = float(L("labour.m_decay"))
        self.M = (1.0 - dm) * self.M + dm * self._m_signal(sim)
        struck = self._sector_struck()
        cut = np.clip(struck - self.base_cut, -0.2, 0.5)
        lab_w = np.ones(len(SECTORS))
        for u in self.units.values():
            if u["applied"]:
                lab_w[u["sec"]] += u["share"] * ((u["W"] / u["W0"]) / max(wi, 1e-9) - 1.0)
        lab_w = np.clip(lab_w, float(L("labour.w_lo")), float(L("labour.w_hi")))
        psi = np.zeros(len(SECTORS))
        for u in self.units.values():
            if u["applied"]:
                psi[u["sec"]] = u["psi"]
        rel = self.M / max(self.M0, 1e-12) - 1.0                                 # the reputation against 1961 (Neon's M is a 0-1 index; ours is relative)
        drag = math.exp(-float(L("labour.phi_m")) * rel)
        flight = float(L("labour.flight_chi")) * max(0.0, rel - float(L("labour.m_thresh")))
        emp = np.asarray(sec.employment, float)
        mandays = float(sum(u["share"] * u["a"] * u["S"] * emp[u["sec"]] for u in self.units.values())) * DAYS / 1e6
        hl = self.units.get("headload")
        m["labour"] = {"struck": struck, "base": self.base_cut, "M": self.M, "M0": self.M0, "mandays_m": mandays,
                       "nokkukooli": float(L("labour.nk_tau")) * (hl["G"] if hl else 0.0), "flight": flight, "drag": drag,
                       "rel": rel, "units": {r[0]: {"U": r[1], "active": r[2], "S": r[3], "W": r[4], "gap": r[5], "p": r[6]} for r in rows},
                       "striking": bool(on and shocks and any(u["on"] for u in self.units.values()))}
        if on:
            m["lab_cut"], m["lab_w"], m["lab_psi"], m["inv_drag"] = cut, lab_w, psi, drag
            m["lab_strike_pay"] = float(L("labour.strike_pay"))
            if flight > 0:
                for nm in ("cashew", "coconut_coir"):
                    sec.cap[SECTORS.index(nm)] *= 1.0 - flight
                self.flight += flight
