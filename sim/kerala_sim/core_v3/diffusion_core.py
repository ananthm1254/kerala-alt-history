"""diffusion_core (round 3, V3-70; design collab/core-v3/ROUND3-ENGINES.md section 3, Neon round 3 engine 3): the spread of new methods.

Methods (diffusion.methods): HYV rice, fertiliser, pumps, tractors, rubber clones, mechanised boats, electronics. The adoption state is per method
and taluk SLOT (80 slots, BRIEF section 11: never state by division): a0 is seeded from the method's division value through the 1961 slot-to-division
lookup, each slot weighs region_weight[division] x its share of the division's 1961 population (so the statewide sums are V3-70's), and the
Travancore, Cochin, Malabar, Canara figures are reports through the dated lookup (crosswalk.slot_division). Each month and slot, Neon's equations:
  profitability pi = gamma P_out - c_in P_in (1 - subsidy) - k r_cred (6-month averages of prices against 1961, c_in and k from the table);
  ceiling A_bar = A_phys x avail x (theta0 + (1 - theta0) tenancy security) x min(1, fx share / q_min);
  pi >= pi_min: p_ext = (alpha0 + alpha1 extension + alpha2 research) Lit^gL Cred^gC sigma(kappa (pi - pi_min)), da = min(0.25, p_ext + q a) max(0, A_bar - a);
  pi < pi_min: da = -min(0.05, delta_dis (pi_min - pi)) a (zero for tree crops).
THE BASELINE (no double count): the real rice series (rice.crop_real), the legacy plantations curve and prod_core's catch-up already carry the
real spread of methods and trend TFP. So two adoption states run side by side: `pol` with the kingdom's policy inputs (extension, research,
subsidy, credit rate, FX licence share, tenancy security) and `ref` with the 1961 policy inputs; both see the model's own prices. The sector
multiplier is prod_m (1 + gamma_m a_pol(t - L_m)) / prod_m (1 + gamma_m a_ref(t - L_m)): exactly 1 while the policy inputs equal 1961's. The reserve
rule's licence cuts (h["lic"]) and Bank Rate adds count as policy (the kingdom's own instruments), so a default run moves by about 0.1%.
It acts (diffusion.on = 1) through m["diff_tfp"] on production's output of rice_food (the paddy share), plantations (the rubber share),
fisheries (with the fish-stock factor 1 - theta_fish a_boats against the reference) and modern_mfg and it_business (electronics: unavailable until
a project or Act sets diffusion.avail.electronics; canon-facing). Adoption capex, subsidies and imported inputs are published, not posted (held)."""
from __future__ import annotations

import math

import numpy as np

from .education_core import lit_scale

from .state import DIVISIONS, SECTORS

REGIONS = ("travancore", "cochin", "malabar", "canara")


def sig(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(-40.0, min(40.0, x))))


class DiffusionCore:
    name = "diffusion_core"

    def calibrate(self, sim) -> None:
        L = sim.L
        self.spec = {k: dict(v) for k, v in L("diffusion.methods").items()}
        rw = np.array([float(L("diffusion.region_weights")[r]) for r in REGIONS])
        dv = np.asarray(sim.state.pop.div_of_slot, int)
        ps = np.asarray(sim.state.pop.n, float).reshape(len(dv), -1).sum(axis=1)
        ok = (dv >= 0) & (dv < len(REGIONS))                 # the four regions' slots; islands and inactive slots carry no weight
        w = np.zeros(len(dv))
        for d in range(len(REGIONS)):
            sl = dv == d
            if ps[sl].sum() > 0:
                w[sl] = rw[d] * ps[sl] / ps[sl].sum()
        self.w = w / w.sum()
        self.ps, self.dv_year = ps, (None, None)
        self.pol = {k: np.where(ok, np.asarray(v["a0"], float)[np.clip(dv, 0, len(REGIONS) - 1)], 0.0) for k, v in self.spec.items()}
        self.ref = {k: v.copy() for k, v in self.pol.items()}
        self.ring = {k: [] for k in self.spec}                # (a_pol, a_ref) statewide, for the lags
        self.px = []
        self.pol0 = self._policy(sim, base=True)

    def _policy(self, sim, base: bool = False) -> dict:
        L, s, m = sim.L, sim.state, sim.m
        t0 = float(L("diffusion.tenure0"))
        if base:
            return {"ext": float(L("diffusion.extension0")), "res": float(L("diffusion.research0")), "sub": float(L("diffusion.subsidy0")), "rate": 1.0, "fx": 1.0, "ten": t0}
        land = getattr(sim, "land", None)
        sec = t0
        if land is not None and getattr(land, "st", None) is not None and land.st.get("secure0"):      # tenancy security against its 1961 value (land core)
            sec = t0 * float(land.core.secure_share(land.st)) / float(land.st["secure0"])
        r0 = float(s.cal.get("bank_rate0", L("rbk.bank_rate")))
        br = float(L("rbk.bank_rate")) + float(s.hist.get("bank_rate_add", 0.0)) + float(L("rbk.bank_rate_add"))
        return {"ext": float(L("diffusion.extension")), "res": float(L("diffusion.research")), "sub": float(L("diffusion.subsidy")),
                "rate": br / max(r0, 1e-9), "fx": 1.0 - float(s.hist.get("lic", 0.0)), "ten": min(1.0, sec)}

    def _step_state(self, sim, a: np.ndarray, sp: dict, k: str, P: dict, prices: tuple) -> np.ndarray:
        L = sim.L
        pout, pin = prices
        pi = sp["gamma"] * pout - sp["c_in"] * pin * (1.0 - P["sub"]) - sp["k"] * P["rate"]
        avail = float(L(f"diffusion.avail.{k}"))
        abar = sp["a_phys"] * avail * (sp["theta0"] + (1.0 - sp["theta0"]) * P["ten"]) * min(1.0, P["fx"] / sp["q_min"]) if sp["fx"] else sp["a_phys"] * avail * (sp["theta0"] + (1.0 - sp["theta0"]) * P["ten"])
        lit = float(L("labour.literacy_fallback"))
        soc = getattr(sim, "society", None)
        if soc is not None and getattr(soc, "lit", None) is not None:
            lit = float(soc.lit)
        lit = lit * lit_scale(sim)
        if pi >= sp["pi_min"]:
            p_ext = (sp["alpha0"] + float(L("diffusion.alpha_ext")) * P["ext"] + float(L("diffusion.alpha_res")) * P["res"]) * lit ** float(L("diffusion.g_lit")) \
                * (1.0 / max(P["rate"], 1e-9)) ** float(L("diffusion.g_cred")) * sig(float(L("diffusion.kappa")) * (pi - sp["pi_min"]))
            return a + np.minimum(0.25, p_ext + sp["q"] * a) * np.maximum(0.0, abar - a)
        if sp["tree"]:
            return a
        return a - np.minimum(0.05, float(L("diffusion.delta_dis")) * (sp["pi_min"] - pi)) * a

    def _by_region(self, sim, a: np.ndarray) -> dict:
        """Population-weighted adoption by division through the dated slot-to-division lookup (cached per year)."""
        yr = int(sim.state.label[:4])
        if self.dv_year[0] != yr:
            try:
                from kerala_sim.world.crosswalk import slot_division
                dv = np.asarray(slot_division(yr), int)
            except Exception:
                dv = np.asarray(sim.state.pop.div_of_slot, int)
            self.dv_year = (yr, dv)
        dv = self.dv_year[1]
        out = {}
        for d, r in enumerate(REGIONS):
            sl = dv == DIVISIONS.index(r)
            out[r] = float(self.ps[sl] @ a[sl] / self.ps[sl].sum()) if self.ps[sl].sum() > 0 else 0.0
        return out

    def step(self, sim) -> None:
        s, h, m, L = sim.state, sim.state.hist, sim.m, sim.L
        # prices: 6-month means of the sector output price and the landed input price against 1961 (last month's, so this core runs first)
        p = np.asarray(h.get("p_dom", np.ones(len(SECTORS))), float)
        pin = float(m.get("E", 1.0)) * float(m.get("import_world", 1.0)) if "E" in m else float(h.get("pin_prev", 1.0))
        self.px = (self.px + [(p.copy(), pin)])[-6:]
        pbar = np.mean([x[0] for x in self.px], axis=0)
        pinb = float(np.mean([x[1] for x in self.px]))
        Pp, Pr = self._policy(sim), self.pol0
        out = {}
        for k, sp in self.spec.items():
            pr = (float(pbar[SECTORS.index(sp["sector"])]), pinb)
            self.pol[k] = np.clip(self._step_state(sim, self.pol[k], sp, k, Pp, pr), 0.0, 1.0)
            self.ref[k] = np.clip(self._step_state(sim, self.ref[k], sp, k, Pr, pr), 0.0, 1.0)
            self.ring[k] = (self.ring[k] + [(float(self.w @ self.pol[k]), float(self.w @ self.ref[k]))])[-(int(sp["lag"]) + 1):]
            out[k] = {"pol": float(self.w @ self.pol[k]), "ref": float(self.w @ self.ref[k]), "by_region": self._by_region(sim, self.pol[k])}
        tfp = np.ones(len(SECTORS))
        for k, sp in self.spec.items():
            r = self.ring[k]
            a_p, a_r = r[0] if len(r) > int(sp["lag"]) else (r[0][1], r[0][1])      # until the lag has passed, no effect
            f = (1.0 + sp["gamma"] * a_p) / (1.0 + sp["gamma"] * a_r)
            if k == "boats":
                f *= (1.0 - float(L("diffusion.theta_fish")) * a_p) / (1.0 - float(L("diffusion.theta_fish")) * a_r)
            i = SECTORS.index(sp["sector"])
            tfp[i] *= 1.0 + float(sp["share"]) * (f - 1.0)
        m["diffusion"] = {"methods": out, "tfp": tfp.copy()}
        if float(L("diffusion.on")) > 0:
            m["diff_tfp"] = tfp
