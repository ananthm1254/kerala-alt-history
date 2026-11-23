"""abkari (V3-258, round 12; Neon section 3, review points 5-6 of NEW-CORES-R12; Hydrogen item 3): licensed and illicit liquor, prohibition by division, the kist, tappers, methanol.
Switch `abkari.on` (1). Off: nothing computed reaches another core (excise stays tm x kappa x the goods consumption of fiscal.settle); bit-identical.
Demand for toddy T, arrack A and foreign liquor F (indices against the cutover): Q*_j = pop_idx x ridx^eta_j x (p_j/p0_j)^-eps_j; p_j = cs_j cpi + ds_j tau_j + (1 - cs_j - ds_j) cpi (the margin and the kist
per litre ride the price level; tau_j the dated duty lever `abkari.duty_rel`). Wet population share w = 1 - dry (dry = the dated division lever `abkari.dry`, the divisions' dry shares weighted by their
population through the dated slot lookup, 1961 default: the Malabar and Canara divisions and 4 Travancore taluks, lifted 1967-05: Hydrogen item 3, Act 10 of 1967). Wet: licensed Q^L_j = w Q*_j (1 - s_ill), illicit
share s_ill = sigmoid(b0 + b1 (p_A - p_ill) - b2 enf) (b0 solved at the cutover so that s_ill = `abkari.s_ill_wet`); dry: nothing licensed, illicit = sigma_proh (Q*_A + 0.6 Q*_T)(1 - 0.35 enf).
Excise: the revenue index R = sum_j w_j (Q^L_j / Q^L_j0) r_j (r_j: duty and kist per litre relative), weights `abkari.rev_w` (arrack, toddy, foreign: Hydrogen 1970-71 heads 48, 37, 15 percent). The fiscal reclassifier is the ratio
to a reference path (point 6): the same function with the dry share frozen at the cutover and the same drivers; fiscal's excise line is the old line (tm x kappa x consumption of good 5, which carries the growth of the
envelope) x R_actual / R_reference, so the line moves only on a prohibition change, the duty levers and the price response, and is 1.0 at the cutover.
Tappers E = Q^L_T / q_tap (toddy bargaining unit's share in labour_core moves with E / E0); methanol: lambda = kappa Q_I (1 + theta enf) incidents a month (expected value in a plain run, Poisson draws on
sim.rng("abkari") in an ensemble), deaths per incident `abkari.meth_deaths`. Published for justice (excise cases = Q_I enf) and health (methanol deaths). HELD: arrears of the kist (published), households' liquor
spending (inside good 5), politics' prohibition lobby, the district split inside divisions."""
from __future__ import annotations

import math

import numpy as np

DIV = ("travancore", "cochin", "malabar", "canara", "islands")
J = ("toddy", "arrack", "foreign")


def sig(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(-40.0, min(40.0, x))))


class AbkariCore:
    name = "abkari_core"

    def calibrate(self, sim) -> None:
        L = lambda k: sim.L(k, sim.cut)
        from kerala_sim.world.crosswalk import slot_division
        n = np.asarray(sim.state.pop.n, float).sum(axis=(1, 2, 3, 4))
        dv = np.asarray(slot_division(sim.cut_year), int)
        self.w_div = np.array([n[dv == d].sum() for d in range(5)]) / max(n[dv >= 0].sum(), 1e-9)
        self.pop0 = float(sim.state.cells.persons.sum())
        self.dry0 = self._dry(sim, sim.cut)
        self.s0 = float(L("abkari.s_ill_wet"))
        self.b1 = float(L("abkari.b1"))
        self.b2 = float(L("abkari.b2"))
        enf0 = float(L("abkari.enforcement"))
        pill = float(L("abkari.p_ill"))
        self.b0 = math.log(self.s0 / (1.0 - self.s0)) - self.b1 * (1.0 - pill) + self.b2 * enf0              # s_ill = s0 at p_A = 1 (cutover)
        self.base = self._month(sim, self.dry0, 1.0, 1.0, 1.0, np.ones(3), enf0, sim.cut)
        self.lam_m0 = float(L("abkari.meth_per_decade_dry")) / 120.0                                         # incidents a month at the cutover
        self.kappa_m = self.lam_m0 / (max(self.base["QI"], 1e-9) * (1.0 + float(L("abkari.theta_crack")) * enf0))
        self.E0 = float(L("abkari.tappers0"))
        sim.state.hist["abkari"] = {"E": self.E0, "deaths": 0.0, "incidents": 0.0, "events": [], "dry": self.dry0}

    def _dry(self, sim, label: str) -> float:
        d = sim.L("abkari.dry", label)
        return float(sum(self.w_div[i] * float(d.get(DIV[i], 0.0)) for i in range(5)))

    def _month(self, sim, dry: float, pop_idx: float, ridx: float, cpi: float, tau: np.ndarray, enf: float, label: str) -> dict:
        L = lambda k: sim.L(k, label)
        eta, eps = np.asarray(L("abkari.eta"), float), np.asarray(L("abkari.eps"), float)
        cs, ds = np.asarray(L("abkari.cost_sh"), float), np.asarray(L("abkari.duty_sh"), float)
        p = cs * cpi + ds * tau + (1.0 - cs - ds) * cpi
        q0 = np.asarray(L("abkari.q0"), float)
        Q = q0 * pop_idx * ridx ** eta * p ** (-eps)                                  # whole-population demand, arrack-equivalent units
        pill = float(L("abkari.p_ill")) * cpi
        s_ill = sig(self.b0 + self.b1 * (p[1] - pill) - self.b2 * enf) if hasattr(self, "b0") else float(L("abkari.s_ill_wet"))
        w = 1.0 - dry
        QL = w * Q * (1.0 - s_ill)
        QI_wet = w * s_ill * (Q[1] + 0.5 * Q[0])
        QI_dry = dry * float(L("abkari.sigma_proh")) * (Q[1] + 0.6 * Q[0]) * (1.0 - 0.35 * enf)
        r = (ds * tau + (1.0 - cs - ds) * 0.5 * cpi) / (ds + (1.0 - cs - ds) * 0.5)           # duty and kist per litre against the cutover (the kist is half the margin share)
        return {"QL": QL, "QI": QI_wet + QI_dry, "s_ill": s_ill, "p": p, "r": r, "Q": Q}

    def step(self, sim) -> None:
        L, m, h = sim.L, sim.m, sim.state.hist
        if float(L("abkari.on")) <= 0.0:
            return
        z = h["abkari"]
        ch = h["cpi_hist"]
        cpi = float(ch[-1]) / float(sim.state.cal["cpi_ref"])
        pop_idx = float(sim.state.cells.persons.sum()) / self.pop0
        ridx = float(h.get("gdp_ridx", 1.0))
        tau = np.asarray(L("abkari.duty_rel"), float)
        enf = float(L("abkari.enforcement"))
        tgt = self._dry(sim, sim.state.label)
        stp = 1.0 / max(float(L("abkari.ramp_months")), 1.0)
        z["dry"] = z["dry"] + float(np.clip(tgt - z["dry"], -stp, stp))                  # licensed shops open over the first auction cycles (`abkari.ramp_months`)
        dry = z["dry"]
        a = self._month(sim, dry, pop_idx, ridx, cpi, tau, enf, sim.state.label)
        ref = self._month(sim, self.dry0, pop_idx, ridx, cpi, tau, enf, sim.state.label)
        rw = np.asarray(L("abkari.rev_w"), float)                                          # order arrack, toddy, foreign
        order = (1, 0, 2)
        def R(d):
            return float(sum(rw[k] * (d["QL"][j] / max(self.base["QL"][j], 1e-12)) * d["r"][j] for k, j in enumerate(order)))
        Ra, Rr = R(a), R(ref)
        mult = Ra / max(Rr, 1e-12)
        E = float(a["QL"][0] / max(self.base["QL"][0], 1e-12)) * self.E0
        lam = self.kappa_m * a["QI"] * (1.0 + float(L("abkari.theta_crack")) * enf)
        if sim.shocks:
            rng = sim.rng("abkari")
            k = int(rng.poisson(lam))
            deaths = float(sum(rng.poisson(float(L("abkari.meth_deaths"))) for _ in range(k)))
        else:
            k, deaths = lam, lam * float(L("abkari.meth_deaths"))
        z.update(E=E, deaths=z["deaths"] + deaths, incidents=z["incidents"] + k)
        m["abkari_exc"] = mult                                                           # read by fiscal.settle
        tod = getattr(sim, "labour", None)
        if tod is not None and float(L("labour.on")) > 0 and "toddy" in tod.units:
            u = tod.units["toddy"]
            u.setdefault("share0", u["share"])
            u["share"] = u["share0"] * E / self.E0                                       # tappers into labour
        m["abkari"] = {"dry": dry, "dry_target": tgt, "dry0": self.dry0, "mult": mult, "R_idx": Ra, "R_ref": Rr, "QL": a["QL"] / np.maximum(self.base["QL"], 1e-12), "QI_idx": a["QI"] / max(self.base["QI"], 1e-12),
                       "s_ill_wet": a["s_ill"], "tappers": E, "meth_lambda": lam, "meth_deaths": deaths, "meth_deaths_cum": z["deaths"], "excise_cases": a["QI"] / max(self.base["QI"], 1e-12) * enf,
                       "p": a["p"], "licensed_dry": 0.0 if dry >= 1.0 else None}
