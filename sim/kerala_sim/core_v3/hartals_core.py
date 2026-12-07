"""hartals_core (V3-255, round 12; Neon section 5, review points 3, 5, 9, 10; Hydrogen round 12 item 5): hartals, strikes and what they do to production and investment.

Switch `hartals.on` (1). Off: nothing computed here reaches another core; labour's own strike output loss stays as it is (bit-identical).
Two sub-stocks (point 5):
  * strike reputation: from labour_core's strike and lockout days (mandays lost against their month-1 level, scaled to days per 1,000 organised workers at `fdi.mil.normal`), with
    the hysteresis on excess unrest only (point 9: `fdi.mil.up/dn/band`, the same law as the FDI core's own, `fdi_core.rep_step`), partly offset inside a free-trade zone by the union curb
    (`mil_ftz` = normal + excess x (0.3 + 0.7 (1 - ucurb)));
  * hartal risk: an EWMA (lambda 0.92) of the month's hartal days from facades_core's community events, which decays faster and is not offset by the curb.
Hartal days (statewide, a 1960-69 average of 2.4 a year, Hydrogen item 5, an estimate): `hartals.days0` a year at the cutover x the community-event intensity (expected events over their
cutover level; in an ensemble the draws add `hartals.event_days` per campaign or protest fired).
Lost days are combined once in production (point 3): labour owns strike days; hartals adds only hartal days above the cutover rate, as a loss share phi_s x excess days / workdays by sector
(`hartals.phi`; the essential services act cuts public and transport vulnerability by 40 percent), and production applies lost = clip(labour's strike share + hartal share, -0.2, 0.6) once
(m_work = 1 - min(D, L_strike + L_hartal)/D). Lagged one month (production runs before the facades).
Hurdle premium (domestic): rho = beta_r x (w_strike x (reputation - normal)/sd + w_risk x (risk - risk0)); its output-weighted mean lowers the Kaleckian investment multiple through
`invest.eps_r` (an interest-rate-like term). `hartals.w_strike` is 0 by default: labour's `inv_drag` already carries the strike reputation (no double count; point 5 leaves the weights a lever).
FDI reads both sub-stocks (hist["hartals"]: `mil`, `mil_ftz`, `risk_rel`). Firm entry and exit (Neon): N_s moves by theta_in max(0, e) - theta_out max(0, -e), e = ROIC change - hurdle premium
(+ the industrial incentive offset) - psi x union wage gap, for the footloose sectors only; N^`hartals.n_elast` multiplies their output.
Justice hooks are neutral (point 10): posture 1.0, no clash or arrest emits. Held: the district split (the state is one district), riot days, property-damage repair, layoffs from exits to labour
(employment follows output already), politics' disruption fatigue."""
from __future__ import annotations

import numpy as np

from .fdi_core import rep_step
from .state import SECTORS

N = len(SECTORS)


class HartalsCore:
    name = "hartals_core"

    def calibrate(self, sim) -> None:
        L = lambda k: sim.L(k, sim.cut)
        s = sim.state
        sec = s.sec
        self.ev0 = None
        self.roic0 = np.asarray(sec.surplus, float) / np.maximum(float(L("fdi.k_out")) * np.asarray(sec.cap, float), 1e-9)
        d0 = float(L("hartals.days0")) / 12.0
        self.risk0 = d0 / float(L("hartals.day_scale"))
        s.hist["hartals"] = {"rep_x": 0.0, "risk": self.risk0, "N": np.ones(N), "lost": np.zeros(N), "n_mult": np.ones(N), "rho_bar": 0.0, "mil": float(L("fdi.mil.normal")),
                             "mil_ftz": float(L("fdi.mil.normal")), "risk_rel": 0.0, "days": d0, "mand0": None}

    def after(self, sim) -> None:
        """End of month (after labour and the facades): this month's stocks, read by production, the Kaleckian investment and the FDI core next month."""
        s, h, m, L = sim.state, sim.state.hist, sim.m, sim.L
        if float(L("hartals.on")) <= 0.0:
            return
        z = h["hartals"]
        d0 = float(L("hartals.days0")) / 12.0
        Dw = float(L("hartals.d_work"))
        fac = m.get("society_facades")
        if fac is None:
            days = d0
        elif sim.shocks:
            days = d0 + float(L("hartals.event_days")) * (float(fac["campaigns"]) + float(fac["identity_fired"]))
        else:
            ev = float(fac["exp_campaigns"]) + float(fac["exp_protests"])
            if self.ev0 is None:
                self.ev0 = max(ev, 1e-9)
            days = d0 * float(np.clip(1.0 + float(L("hartals.gain")) * (ev / self.ev0 - 1.0), 0.0, 6.0))
        from .strain_core import food_level                                                       # V3-433 (A32): food agitation adds protest days (food.on, from 1964-01)
        fl = food_level(sim)
        if fl > 0.0:
            days = days + d0 * float(L("food.hartal_gain")) * fl
        post = float(h["justice"]["posture"]) if float(L("justice.on")) > 0.0 else 1.0            # V3-261: last month police posture (1.0 when justice is off)
        if post != 1.0:
            days = days * max(0.0, 1.0 + float(L("hartals.posture_gain")) * (post - 1.0))
        excess = days - d0
        # strike reputation (labour's events), hysteresis on excess unrest only
        lab = m.get("labour")
        normal = float(L("fdi.mil.normal"))
        if lab is not None:
            md = float(lab["mandays_m"])
            if z["mand0"] is None:
                z["mand0"] = max(md, 1e-9)
            S = normal * md / z["mand0"]
        else:
            S = normal
        z["rep_x"] = rep_step(z["rep_x"], S, normal, float(L("fdi.mil.up")), float(L("fdi.mil.dn")), float(L("fdi.mil.band")))
        z["mil"] = normal + z["rep_x"]
        z["mil_ftz"] = normal + z["rep_x"] * (0.3 + 0.7 * (1.0 - float(L("fdi.ftz.ucurb")))) if float(L("fdi.ftz")) > 0.0 else z["mil"]
        # hartal risk: faster decay, no curb
        lam = float(L("hartals.lambda"))
        z["risk"] = lam * z["risk"] + (1.0 - lam) * days / float(L("hartals.day_scale"))
        z["risk_rel"] = z["risk"] - self.risk0
        # lost days by sector, one combined factor in production
        phi = np.asarray(L("hartals.phi"), float).copy()
        if float(L("hartals.essential_services_act")) > 0.0:
            phi = phi * np.where(np.asarray(L("hartals.essential_mask"), float) > 0, 0.6, 1.0)
        z["lost"] = np.clip(phi * excess / Dw, -0.2, 0.6)
        # hurdle premium (domestic), the weighted sum of the two sub-stocks
        rho = float(L("hartals.beta_r")) * (float(L("hartals.w_strike")) * z["rep_x"] / float(L("fdi.mil.sd")) + float(L("hartals.w_risk")) * z["risk_rel"])
        rho_s = np.full(N, max(rho, 0.0)) - float(L("hartals.industrial_offset"))
        w = np.maximum(np.asarray(sim.state.sec.output, float), 0.0)
        z["rho_bar"] = float(max(0.0, (rho_s * w).sum() / max(w.sum(), 1e-9)))
        # entry and exit (footloose sectors)
        sec = s.sec
        roic = np.asarray(sec.surplus, float) / np.maximum(float(L("fdi.k_out")) * np.asarray(sec.cap, float), 1e-9)
        wgap = np.maximum(np.asarray(m.get("lab_w", np.ones(N)), float) - 1.0, 0.0)
        e = (roic - self.roic0) - rho_s - float(L("hartals.psi_wage")) * wgap
        foot = np.asarray(L("hartals.footloose"), float)
        dN = z["N"] * (float(L("hartals.theta_in")) * np.maximum(e, 0.0) - float(L("hartals.theta_out")) * np.maximum(-e, 0.0)) * foot
        z["N"] = np.clip(z["N"] + dN, 0.3, 1.5)
        z["n_mult"] = z["N"] ** float(L("hartals.n_elast"))
        z["days"] = days
        m["hartals"] = {"days": days, "excess_days": excess, "lost_days": excess, "mil": z["mil"], "mil_ftz": z["mil_ftz"], "risk": z["risk"], "risk_rel": z["risk_rel"], "lost": z["lost"].copy(),
                        "rho": rho, "rho_bar": z["rho_bar"], "N": z["N"].copy(), "police_posture": post, "emits": ([{"kind": "protest_days", "days": days}] if float(L("justice.on")) > 0.0 else []), "strike_S": S, "rep_x": z["rep_x"]}
