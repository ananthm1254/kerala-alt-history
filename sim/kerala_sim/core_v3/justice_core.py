"""justice (V3-261, round 12; Neon section 1, review points 6 and 10 of NEW-CORES-R12; Hydrogen item 1): crime by division and type, reporting, clearance, the courts, the prisons, police firings,
custodial deaths and political killings.
Switch `justice.on` (1). Off: nothing computed reaches another core (hartals' police response stays at posture 1.0 and emits nothing; fiscal's other-revenue line is untouched); bit-identical.
Five divisions (the population, unemployment and poverty of the household cells by division; urban shares and literacy through the dated lookups) x three IPC types (property, violent, other) and the
special-law type (excise, from abkari's illicit volume). True crime C = cbar N/1e5 (u/u0)^alpha (pov/pov0)^beta (p/p0)^-gamma (1 + delta (prot - 1)), every ratio against the first month (so month 1 is the
1961 calibration exactly); reported R = r C, r = clip(r0 + phi_lit (lit - lit0) + phi_urb (urb - urb0), 0.1, 0.95); cleared L = R c0 p/(p + kappa) cap, p police per lakh (payroll_core's police cadre
when `payroll.on`, else the cutover staff x the population index; x the dated `justice.police_mult`), cap the statecap A over its cutover value when present. Fisheries' trawler-country clashes add
`justice.clash_cases` violent cases each (coastal divisions); the excise cases follow abkari's illicit volume x its enforcement.
Courts: inflow = omega x the cleared IPC cases + the other cases (`justice.court_other_yr`, held at a rate per lakh); disposals D = D0 (court budget share / its 1961 value) x real GDP index x cap
(eta solved so that D0 = the cutover inflow: the backlog starts stationary at Hydrogen's 1961 pending cases); delay tau = B / D months. Prisons: undertrials Ju += theta_a x cleared - (bail + 1/max(tau, 1)) Ju;
convicts Jc += theta_conv D - Jc/stay; (theta_a, theta_conv solved at the cutover from Hydrogen's undertrial count and a 60/40 undertrial/convict split); occupancy = (Ju + Jc)/the dated capacity.
State violence: firings lambda = psi0 (days/days0)^1.5 x posture x (p/p0)^-0.3 by division (a month with no protest has none); deaths per firing 1.35 (Hydrogen: 65 deaths in 48 incidents);
custodial deaths lambda = psi1 (Ju + Jc) max(1, J/Jcap) posture. Political killings: discrete Hawkes, H = rho H + K, lambda = mu (1 + k_el election + k_h (hartal excess) + k_lab (strike excess)) + alpha_H H, branching
alpha_H/(1 - rho) asserted below 1 at the build; mu from Hydrogen's 8.5 a year (1957-66), weighted to Malabar and the Cannanore cluster. A plain run takes expected values; an ensemble draws Poisson on sim.rng("justice").
Links: hartals reads last month's posture (`hartals.posture_gain`: a heavy hand lengthens the disruption) and emits its protest days; fiscal's other line x (1 + `justice.fee_share` (D/D0/real GDP - 1)) (fines and court
fees: the reclassifier, tracking the envelope, so only the courts' own capacity moves it); the court budget and police-multiplier deviations post as G_purch (`pay`, after fiscal.plan; zero by default).
Published, not applied: approval hits (firings, custodial deaths, killings) for politics, the rule-of-law index for statecap. Held: the district split inside divisions, prison rations and O&M lines, bail
reform as an act, the Police Act, riot control as a separate type, politics and statecap read-backs."""
from __future__ import annotations

import numpy as np

DIV = 5
T = ("property", "violent", "other")


class JusticeCore:
    name = "justice_core"

    def calibrate(self, sim) -> None:
        L = lambda k: sim.L(k, sim.cut)
        rho, aH = float(L("justice.hawkes_rho")), float(L("justice.hawkes_alpha"))
        if aH / (1.0 - rho) >= 1.0:
            raise ValueError("justice: Hawkes branching ratio alpha/(1-rho) must be below 1")
        self.n_branch = aH / (1.0 - rho)
        self.base = None
        self.st = None
        self.pop0 = float(sim.state.cells.persons.sum())
        self.police0 = float(np.asarray(L("payroll.staff0"), float)[1])
        sim.state.hist["justice"] = {"posture": 1.0, "capex": 0.0, "rev": 1.0, "ytd": {}}

    # ---- drivers by division
    def _drivers(self, sim) -> dict:
        c, m, L = sim.state.cells, sim.m, sim.L
        N = np.asarray(c.persons, float).sum(axis=(1, 2, 3))
        lf = np.asarray(c.labour_force, float).sum(axis=(1, 2, 3))
        u = np.asarray(c.unemployed, float).sum(axis=(1, 2, 3)) / np.maximum(lf, 1e-9)
        pc = m.get("pov_cell")
        pov = (np.asarray(pc, float) * np.asarray(c.persons, float)).sum(axis=(1, 2, 3)) / np.maximum(N, 1e-9) if pc is not None else np.full(DIV, 0.4)
        ur = m.get("urban")
        urb = np.asarray(ur["division_share"], float) if isinstance(ur, dict) and "division_share" in ur else np.zeros(DIV)
        lit = np.clip(np.asarray(L("justice.lit0"), float) * float(m.get("edu_lit_ratio", 1.0)), 0.0, 0.97)
        pol = None
        pay = m.get("payroll")
        if float(L("payroll.on")) > 0.0 and isinstance(pay, dict):
            pol = float(np.asarray(pay["E"], float)[1])
        if pol is None:
            pol = self.police0 * float(N.sum()) / self.pop0
        pol *= float(L("justice.police_mult"))
        hz = m.get("hartals")
        d0 = float(L("hartals.days0", sim.cut)) / 12.0
        days = float(hz["days"]) if isinstance(hz, dict) else d0
        prot = days / max(d0, 1e-9)
        lab = m.get("labour")
        md = float(lab["mandays_m"]) if isinstance(lab, dict) else None
        return {"N": N, "u": np.maximum(u, 1e-6), "pov": np.maximum(pov, 1e-6), "urb": urb, "lit": lit, "pol": pol, "prot": prot, "mandays": md, "days": days}

    def step(self, sim) -> None:
        """End of the month (after the facades and hartals)."""
        L, m, h = sim.L, sim.m, sim.state.hist
        z = h["justice"]
        if float(L("justice.on")) <= 0.0:
            return
        dr = self._drivers(sim)
        N = dr["N"]
        wdiv = N / N.sum()
        p = np.full(DIV, dr["pol"] / (N.sum() / 1e5))                                   # police follow population, so police per lakh is the same in every division
        sa = m.get("statecap")
        cap = float(sa["A"]) / float(L("statecap.A0")) if (isinstance(sa, dict) and float(L("justice.cap_link")) > 0.0) else 1.0
        gdp_prev = float(sim.history[-1]["gdp"]) if sim.history else 0.0
        ridx = float(h.get("gdp_ridx", 1.0))
        if self.base is None:                                                         # the first month is the calibration
            b = self.base = {"u": dr["u"].copy(), "pov": dr["pov"].copy(), "p": p.copy(), "urb": dr["urb"].copy(), "lit": dr["lit"].copy(), "N": N.copy(), "mandays": dr["mandays"], "ridx": ridx}
            tot0 = float(L("justice.reported0")) * float(N.sum()) / self.pop0 / 12.0
            rel = np.asarray(L("justice.div_rel"), float)
            rel = rel / float((rel * wdiv).sum())
            share = np.asarray(L("justice.type_share"), float)
            r0 = np.asarray(L("justice.r0"), float)
            self.cbar = (tot0 * (rel * wdiv)[:, None] * share[None, :] / r0[None, :]) / np.maximum(N[:, None] / 1e5, 1e-9)        # true crimes a month per lakh
            kap = float(L("justice.kappa"))
            cl0 = np.asarray(L("justice.cl0"), float)
            self.c0 = cl0 / np.maximum(p[:, None] / (p[:, None] + kap), 1e-9)
            R0 = tot0 * (rel * wdiv)[:, None] * share[None, :]
            L0 = R0 * cl0[None, :]
            oth = float(L("justice.court_other_yr")) / 12.0 * wdiv
            self.in0 = L0.sum(axis=1) * float(L("justice.omega")) + oth
            self.oth_rate = oth / np.maximum(N / 1e5, 1e-9)
            self.D0 = np.maximum(self.in0, 1e-9)                                                 # the backlog starts stationary
            self.B = float(L("justice.backlog0")) * N.sum() / self.pop0 * wdiv
            tau0 = self.B / self.D0
            self.bail = float(L("justice.bail"))
            ju0 = float(L("justice.undertrial0")) * N.sum() / self.pop0 * wdiv
            self.theta_a = ju0 * (self.bail + 1.0 / np.maximum(tau0, 1.0)) / np.maximum(L0.sum(axis=1), 1e-9)
            self.Ju = ju0.copy()
            self.Jc = ju0 * float(L("justice.convict_ratio"))
            self.stay = float(L("justice.stay"))
            self.theta_c = self.Jc / (self.stay * self.D0)
            self.mu = float(L("justice.pol_yr0")) / 12.0 * (1.0 - self.n_branch) * np.asarray(L("justice.pol_w"), float)
            self.H = np.zeros(DIV)
            self.K_prev = self.mu / (1.0 - self.n_branch)                              # the stationary level at the cutover
            self.H = self.K_prev / (1.0 - float(L("justice.hawkes_rho")))
            self.enf0 = float(L("abkari.enforcement", sim.cut))
            self.court0 = float(L("justice.court_share0"))
        b = self.base
        # ---- incidence, reporting, clearance
        a, be, ga, de = (np.asarray(L(f"justice.{k}"), float) for k in ("alpha", "beta", "gamma", "delta"))
        dm = (dr["u"] / b["u"])[:, None] ** a[None, :] * (dr["pov"] / b["pov"])[:, None] ** be[None, :] * (p / b["p"])[:, None] ** (-ga[None, :]) * (1.0 + de[None, :] * (dr["prot"] - 1.0))
        C = self.cbar * (N / 1e5)[:, None] * dm
        fx = m.get("fisheries")
        clash = float(fx["clashes"]) if isinstance(fx, dict) else 0.0
        C[:, 1] = C[:, 1] + clash * float(L("justice.clash_cases")) * np.asarray(L("justice.clash_w"), float)
        r = np.clip(np.asarray(L("justice.r0"), float)[None, :] + float(L("justice.phi_lit")) * (dr["lit"] - b["lit"])[:, None] + float(L("justice.phi_urb")) * (dr["urb"] - b["urb"])[:, None], 0.1, 0.95)
        R = r * C
        kap = float(L("justice.kappa"))
        Lc = R * self.c0 * (p[:, None] / (p[:, None] + kap)) * cap
        ab = m.get("abkari")
        ex_idx = float(ab["excise_cases"]) / max(self.enf0, 1e-9) if isinstance(ab, dict) else 1.0
        ex_cases = float(L("justice.excise_per_lakh")) / 12.0 * (N / 1e5) * ex_idx
        # ---- courts and prisons
        court = float(L("justice.court_share"))
        D = self.D0 * (court / self.court0) * (ridx / b["ridx"]) * cap
        inflow = Lc.sum(axis=1) * float(L("justice.omega")) + self.oth_rate * N / 1e5
        self.B = np.maximum(self.B + inflow - D, 0.0)
        tau = self.B / np.maximum(D, 1e-9)
        self.Ju = np.maximum(self.Ju + self.theta_a * Lc.sum(axis=1) - (self.bail + 1.0 / np.maximum(tau, 1.0)) * self.Ju, 0.0)
        self.Jc = np.maximum(self.Jc + self.theta_c * D - self.Jc / self.stay, 0.0)
        Jcap = float(L("justice.prison_cap"))
        occ = float(self.Ju.sum() + self.Jc.sum()) / Jcap
        # ---- state violence and political killings
        post = float(L("justice.use_of_force_posture"))
        lam_f = float(L("justice.psi_fire")) / 12.0 * dr["prot"] ** float(L("justice.fire_sev")) * post * (p / b["p"]) ** (-0.3) * wdiv
        lam_c = float(L("justice.psi_cust")) * (self.Ju + self.Jc) * max(1.0, occ) * post
        el = float(L("labour.election"))
        md = dr["mandays"]
        lab_ex = max(0.0, md / b["mandays"] - 1.0) if (md is not None and b["mandays"]) else 0.0
        mu = self.mu * (1.0 + float(L("justice.k_el")) * el + float(L("justice.k_hartal")) * max(0.0, dr["prot"] - 1.0) + float(L("justice.k_lab")) * lab_ex)
        lam_p = mu + float(L("justice.hawkes_alpha")) * self.H
        if sim.shocks:
            rng = sim.rng("justice")
            fire, cust, kill = (rng.poisson(x).astype(float) for x in (lam_f, lam_c, lam_p))
        else:
            fire, cust, kill = lam_f, lam_c, lam_p
        self.H = float(L("justice.hawkes_rho")) * self.H + kill
        # ---- links and reports
        z["posture"] = post
        idx = float(D.sum() / self.D0.sum()) / (ridx / b["ridx"])
        z["rev"] = 1.0 + float(L("justice.fee_share")) * (idx - 1.0)
        m["justice_rev"] = z["rev"]
        pm = float(L("justice.police_mult"))
        pol_cost = (pm - 1.0) * (dr["pol"] / pm) * float(sim.payroll.w0[1]) * float(h.get("payroll", {}).get("stair", 1.0)) if pm != 1.0 else 0.0
        z["capex"] = (court - self.court0) * gdp_prev + pol_cost
        Rs = R.sum(axis=0) * 12.0
        yt = z["ytd"]
        for k, v in (("firings", float(np.sum(fire))), ("deaths_fire", float(np.sum(fire)) * float(L("justice.deaths_per_firing"))), ("custodial", float(np.sum(cust))), ("killings", float(np.sum(kill)))):
            yt[k] = yt.get(k, 0.0) + v
        cl_rate = float(Lc.sum() / max(R.sum(), 1e-9))
        m["justice"] = {"reported_yr": float(Rs.sum()), "reported_by_type_yr": Rs.copy(), "per_lakh": float(Rs.sum() / (N.sum() / 1e5)), "true_yr": float(C.sum() * 12.0), "reporting": float(R.sum() / max(C.sum(), 1e-9)),
                        "clearance": cl_rate, "backlog": float(self.B.sum()), "delay_months": float(self.B.sum() / max(D.sum(), 1e-9)), "delay_d": tau.copy(), "disposals_yr": float(D.sum() * 12.0),
                        "undertrials": float(self.Ju.sum()), "convicts": float(self.Jc.sum()), "occupancy": occ, "firings": float(np.sum(fire)), "firing_deaths": float(np.sum(fire)) * float(L("justice.deaths_per_firing")),
                        "custodial": float(np.sum(cust)), "killings": float(np.sum(kill)), "killings_d": np.asarray(kill, float).copy() * np.ones(DIV), "lambda_pol": float(np.sum(lam_p)), "branching": self.n_branch,
                        "excise_cases_yr": float(ex_cases.sum() * 12.0), "police": dr["pol"], "police_per_lakh": float(dr["pol"] / (N.sum() / 1e5)), "prot": dr["prot"], "posture": post, "rev_mult": z["rev"],
                        "capex_lakh": z["capex"], "approval_hit": 0.02 * float(np.sum(fire)) + 0.05 * float(np.sum(cust)) + 0.01 * float(np.sum(kill)), "rule_of_law": cl_rate / (1.0 + float(self.B.sum() / max(D.sum(), 1e-9)) / 24.0),
                        "ytd": dict(yt)}
        if "politics.unrest_plain_on" in sim.levers.t and float(L("politics.unrest_plain_on")) > 0.0:      # 1965 builds F2: kept for politics_core next month
            z["approval_hit"] = m["justice"]["approval_hit"]
        if sim.state.label[5:7] == "12":
            z["ytd"] = {}

    def pay(self, sim) -> None:
        """After fiscal.plan: last month's court-budget and police-multiplier deviations are posted as government purchases (zero by default)."""
        z = sim.state.hist["justice"]
        if float(sim.L("justice.on")) <= 0.0:
            return
        sim.m["justice_rev"] = z["rev"]
        if z["capex"] == 0.0:
            return
        px = float(np.average(sim.state.sec.price, weights=np.maximum(np.asarray(sim.state.sec.cap, float), 1e-9)))
        sim.m["G_purch"] = sim.m["G_purch"] + z["capex"] * px
