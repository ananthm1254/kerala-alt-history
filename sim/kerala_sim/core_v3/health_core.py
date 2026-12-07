"""health_core (step 6b, V3-79 to V3-82; design collab/core-v3/HEALTH-EDUCATION.md, Neon round 8 section 1, data Hydrogen round 8 1A-1D).

State on the 80 taluk slots: beds, PHCs, doctors, nurses, safe water and sanitation, campaign effectiveness E for cholera, smallpox and malaria.
Seeds are Hydrogen's Kerala 1961 counts (1C, interpolated 1960-65) per head, scaled to the model's population and tilted by division (levers).
Each month, BEFORE demography (on last month's drivers), mortality factors by taluk slot and bracket against the cutover:
  F_B = (A/A0)^-bA (W/W0)^-bW (N/N0)^-bN exp(-bL (L_F - L_F0)) (y/y0)^-by x (1 + (epidemic deaths - their 1961 level)/base deaths);
  access A = psi_drug x K_cap per head (Leontief min(beds + aP PHCs, aD doctors + aN nurses), a share of it pooled over the division);
  nutrition N = Neon's logistic in calories around C* = 1850 kcal (calories move with real rice and other food per head, market plus ration);
  L_F = literacy of women 15-49 (education core); y = real consumption per head. Bounded to [f_min, f_max], pooled to the four divisions by population.
Fertility factor by division: exp(-(gY + kM aM) dY_F - gS dS - gFP dln(1 + FP)), S the perceived infant survival (48-month lag), floor TFR 0.8.
Capital arrives as completions of the Plan's real spending (time-to-build rings; gross adds at plan index 1 = Hydrogen's 1960-70 net pace plus depreciation);
doctors come from the education core's medical graduates; the staff pay bill above the reference path joins m["W_pub"] (health.on only).
Epidemics: endemic expected deaths always (cholera, smallpox, malaria: D0 x season x risk x (1 - E)/(1 - E0)); outbreak waves (3 to 6 months, capped) are drawn
only with shocks=True on sim.rng("health"). Smallpox is zero once E > 0.95 in all slots for 24 months.
EFFECTS (health.on = 1 only): m["health_mort"] (4 divisions x 101 ages, the kernel's A-HE-5 intake) and m["health_fert"] (4,), read by demography.step_cohort.
Off: nothing leaves this core (reports in m["health"]). Held: the provider logit and fees, imported drugs as a money flow (published: drug_fx_lakh), filaria
disability and h_prod, the travel-decay matrix (a catchment mix replaces it)."""
from __future__ import annotations

import math

import numpy as np

from .education_core import Idx12, sig

BR = ("inf", "chd", "mat", "adu")
DISEASES = ("cholera", "smallpox", "malaria")
SEASON = {"cholera": [0.5, 0.4, 0.4, 0.6, 0.9, 1.6, 1.8, 1.6, 1.4, 1.0, 0.6, 0.5], "smallpox": [1.7, 1.8, 1.9, 1.7, 1.0, 0.5, 0.4, 0.4, 0.5, 0.6, 0.7, 0.8],
          "malaria": [0.4, 0.4, 0.5, 0.6, 0.9, 1.5, 1.8, 1.7, 1.5, 1.2, 0.8, 0.5]}


def life_expectancy(mx: np.ndarray) -> float:
    q = 1.0 - np.exp(-np.asarray(mx, float))
    l = np.concatenate([[1.0], np.cumprod(1.0 - q)])
    return float(((l[:-1] + l[1:]) / 2.0).sum() + l[-1] / max(float(mx[-1]), 1e-6))


class HealthCore:
    name = "health_core"

    def calibrate(self, sim) -> None:
        s, L = sim.state, sim.L
        self.acting = False
        self.dv = np.asarray(s.pop.div_of_slot, int)
        self.ok = (self.dv >= 0) & (self.dv < 5)
        self.d4 = self.dv < 4
        n = np.asarray(s.pop.n, float)
        pop_s = n.sum(axis=(1, 2, 3, 4))
        scale = float(n.sum()) / float(L("health.pop_real0"))
        self.scale = scale
        tilt = np.array([float(x) for x in L("health.region_tilt")] + [1.0])[np.clip(self.dv, 0, 4)]
        w = np.where(self.ok, pop_s * tilt, 0.0)
        w = w / w.sum()
        k = L("health.seed")
        self.B, self.P, self.D, self.N = (float(k[x]) * scale * w for x in ("beds", "phc", "doctors", "nurses"))
        self.B0, self.P0, self.D0, self.N0 = (a.copy() for a in (self.B, self.P, self.D, self.N))
        self.pop0 = pop_s.copy()
        # Leontief arms: staff arm = (1 + slack) x physical arm at the seed
        aP = float(L("health.a_phc"))
        phys = self.B + aP * self.P
        wd, wn = float(L("health.staff_w")[0]), float(L("health.staff_w")[1])
        slack = 1.0 + float(L("health.staff_slack"))
        self.aD = wd * slack * phys.sum() / self.D.sum()
        self.aN = (1.0 - wd) * slack * phys.sum() / self.N.sum()
        self.aP = aP
        wat = L("health.seed.water")
        self.water = np.where(self.ok, np.array([float(x) for x in wat] + [float(wat[2])])[np.clip(self.dv, 0, 4)], 0.5)
        self.san = np.full(len(self.dv), float(L("health.seed.san")))
        self.water0, self.san0 = self.water.copy(), self.san.copy()
        self.E0 = {v: float(L("health.epi")[v]["E0"]) for v in DISEASES}
        self.E = {v: np.full(len(self.dv), self.E0[v]) for v in DISEASES}
        self.epi_months = 0
        self.eradicated = False
        self.waves: list = []
        self.cdr0 = float(s.cal["cdr0"])
        self.base = self._access(sim, 1.0)
        # indices of the drivers (12-month means, 1.0 until a year is seen)
        self.i_rice, self.i_other, self.i_ration, self.i_y = Idx12(), Idx12(), Idx12(), Idx12()
        # capital rings
        lag = L("health.lag")
        self.ring = {kk: [1.0] * int(lag[kk]) for kk in ("beds", "phc", "water", "nurses")}
        a0 = L("health.adds0")
        dK = float(L("health.dK"))
        self.gross = {"beds": (float(a0["beds"]) / 12.0 + dK * float(k["beds"])) * scale, "phc": (float(a0["phc"]) / 12.0 + dK * float(k["phc"])) * scale,
                      "nurses": (float(a0["nurses"]) / 12.0 + float(L("health.dN")) * float(k["nurses"])) * scale}
        self.doc_share = (float(a0["doctors"]) / 12.0 + float(L("health.dN")) * float(k["doctors"])) / (float(L("education.college")["med"]["outturn"]) / 12.0)
        self.support0 = float(L("health.support_per_bed")) * self.B.sum()
        w_total = float(L("health.seed.rev_lakh")) * scale * float(L("health.wage_share")) / 12.0
        hv = L("health.pay_rel")                                                  # doctor : nurse : support pay
        den = float(hv[0] * self.D.sum() + hv[1] * self.N.sum() + hv[2] * self.support0)
        self.w_unit = np.array([hv[0], hv[1], hv[2]]) * w_total / den             # Rs lakh a month per head
        # perceived infant survival and fertility
        self.imr0 = float(L("health.imr0"))
        self.S_bar = np.full(4, 1.0 - self.imr0 / 1000.0)
        self.S0 = self.S_bar.copy()
        self.F = {b: np.ones(4) for b in BR}
        self.f_fert = np.ones(4)
        self.mort_extra = np.ones((4, 101))
        self.births_ring, self.deaths_ring, self.pop_ring = [], [], []
        self.pay_extra = 0.0
        self.psi = 1.0
        self.epi_deaths = {v: 0.0 for v in DISEASES}
        self.epi_extra = np.zeros(4)
        a = sim.demography
        self.tfr0 = 5.0 * float(np.asarray(getattr(getattr(a, "core", None), "rates_full", None).asfr[0]).mean(axis=1).sum()) if getattr(a, "core", None) is not None else 5.1
        self.drug_fx = 0.0

    # ------------------------------------------------------------------ drivers
    def _psi(self, sim) -> float:
        L = sim.L
        alloc = max(float(L("health.drug_floor")), 1.0 - float(sim.state.hist.get("lic", 0.0)))
        return 1.0 - float(L("health.omega_imp")) * (1.0 - min(1.0, alloc))

    def _access(self, sim, psi: float) -> np.ndarray:
        """Per-head access by slot: psi x K_cap / population, a share pooled over the slot's division."""
        L = sim.L
        pop = np.maximum(np.asarray(sim.state.pop.n, float).sum(axis=(1, 2, 3, 4)), 1.0)
        kc = psi * np.minimum(self.B + self.aP * self.P, self.aD * self.D + self.aN * self.N)
        pc = kc / pop
        mix = float(L("health.catchment_mix"))
        out = pc.copy()
        for d in range(5):
            sl = (self.dv == d)
            if sl.any():
                out[sl] = (1.0 - mix) * pc[sl] + mix * kc[sl].sum() / pop[sl].sum()
        return out

    def _agg(self, x: np.ndarray, pop: np.ndarray) -> np.ndarray:
        out = np.ones(4)
        for d in range(4):
            sl = self.dv == d
            if sl.any():
                out[d] = float((x[sl] * pop[sl]).sum() / max(pop[sl].sum(), 1e-9))
        return out

    # ------------------------------------------------------------------ before demography
    def rates(self, sim) -> None:
        L, s, m, h = sim.L, sim.state, sim.m, sim.state.hist
        self.acting = float(L("health.on")) > 0
        self.open(sim)
        lab = s.label
        mo = int(lab[5:7]) - 1
        pop = np.maximum(np.asarray(s.pop.n, float).sum(axis=(1, 2, 3, 4)), 1.0)
        self.psi = psi = self._psi(sim)
        # ---- capital completions (start of the month: the stocks the factors below use are last month's)
        A = self._access(sim, psi)
        ratio_A = np.where(self.ok, A / np.maximum(self.base, 1e-12), 1.0)
        ratio_W = np.where(self.ok, (0.6 * self.water + 0.4 * self.san) / (0.6 * self.water0 + 0.4 * self.san0), 1.0)
        # nutrition: calories index (rice from the market and the ration, other food), Neon's logistic against the cutover
        kc0, eta, cstar = float(L("health.kcal0")), float(L("health.eta_n")), float(L("health.kcal_star"))
        rw = float(L("health.rice_cal_share"))
        rs = float(L("health.ration_cal_share"))
        cal_idx = rw * ((1.0 - rs) * self.i_rice.val() + rs * self.i_ration.val()) + (1.0 - rw) * self.i_other.val()
        N_ratio = float(sig(eta * (kc0 * cal_idx - cstar)) / sig(eta * (kc0 - cstar)))
        y = self.i_y.val()
        edu = getattr(sim, "education", None)
        lf = edu.lf_div() if edu is not None else np.zeros(4)
        lf_ref = getattr(edu, "lf_ref", lf) if edu is not None else lf
        yf = edu.yf_div() if edu is not None else np.zeros(4)
        yf_ref = getattr(edu, "yf_ref", yf) if edu is not None else yf
        bA, bW, bN, bL, by = (L(f"health.beta.{x}") for x in ("access", "water", "nutrition", "literacy", "income"))
        fmin, fmax = float(L("health.f_min")), float(L("health.f_max"))
        i_b = {"inf": 0, "chd": 1, "mat": 2, "adu": 3}
        for b in BR:
            j = i_b[b]
            slot = ratio_A ** (-float(bA[j])) * ratio_W ** (-float(bW[j])) * N_ratio ** (-float(bN[j]))
            f = self._agg(slot, pop) * np.exp(-float(bL[j]) * (lf - lf_ref)) * y ** (-float(by[j]))
            self.F[b] = np.clip(f, fmin, fmax)
        # ---- epidemics (expected endemic deaths; outbreak waves only with shocks)
        epi = L("health.epi")
        base_dm = self.cdr0 / 1000.0 / 12.0 * self._pop_div(pop)
        ex = np.zeros(4)
        wat_w = 0.6 * self.water + 0.4 * self.san
        for v in DISEASES:
            e = epi[v]
            eff = float(L("health.campaign")[v]) * (np.where(self.ok, self.P / np.maximum(self.P0, 1e-9) * self.pop0 / pop, 1.0)) ** 0.3 * psi
            eq = 1.0 - (1.0 - self.E0[v]) / np.maximum(eff, 1e-9)
            self.E[v] = np.clip(self.E[v] + float(e["delta"]) * (np.clip(eq, 0.0, 0.99) - self.E[v]), 0.0, 0.99)
            risk = (1.0 - wat_w) / (1.0 - (0.6 * self.water0 + 0.4 * self.san0)) if v == "cholera" else np.ones(len(self.dv))
            d0 = float(e["deaths0"]) * self.scale * pop / self.pop0.sum() / 12.0               # per slot a month at the 1961 level
            cur = d0 * SEASON[v][mo] * risk * (1.0 - self.E[v]) / (1.0 - self.E0[v])
            ref = d0 * SEASON[v][mo]
            if v == "smallpox":
                if bool(np.all(self.E[v][self.ok] > 0.95)):
                    self.epi_months += 1
                else:
                    self.epi_months = 0
                if self.epi_months >= 24:
                    self.eradicated = True
                if self.eradicated:
                    cur = cur * 0.0
            self.epi_deaths[v] = float(np.where(self.ok, cur, 0.0).sum())
            ex += self._agg_sum(cur - ref)
        if sim.shocks:
            ex += self._outbreaks(sim, epi, pop)
        self.epi_extra = ex
        epi_f = 1.0 + ex / np.maximum(base_dm, 1e-9)
        # ---- mortality by single age and division
        me = np.ones((4, 101))
        wm = float(L("health.maternal_w"))
        for d in range(4):
            me[d, 0] = self.F["inf"][d]
            me[d, 1:5] = self.F["chd"][d]
            me[d, 5:] = self.F["adu"][d]
            me[d, 15:50] = self.F["adu"][d] ** (1.0 - wm) * self.F["mat"][d] ** wm
            me[d, :] *= epi_f[d]
        self.mort_extra = np.clip(me, fmin, fmax)
        # ---- fertility
        g = L("health.fert")
        self.imr_d = self.imr0 * self.F["inf"] * epi_f
        # V3-386 (health.rebase_on, from 1963-01; user 2026-12-06 "yes fix it now"): the base schedule is the World's 1951-60 life table scaled to
        # 1961's approved deaths, so v3's death rate (16-17) sat far above real Kerala's (Census actuary 1961-70 mean 10.4, SRS 1971 9.0). A level
        # reset by age (infants; ages 1 and over) and a yearly drift (the medical advances the core does not model: antibiotics, BCG, maternal and
        # child care) bring the plain path onto the real one; the modelled drivers above still move it.
        # Mode 2 only (econ_rs.mode 2, the year cycle from 1962): the mode-0 paths and their bit-identical tests keep the old schedule.
        lv = 1.0
        if "health.rebase_on" in sim.levers.t and float(L("health.rebase_on")) > 0.0 and float(L("econ_rs.mode")) >= 2.0:
            t = float(getattr(self, "rebase_months", 0)) / 12.0
            self.rebase_months = int(getattr(self, "rebase_months", 0)) + 1
            r_inf = float(L("health.rebase_inf")) * math.exp(-float(L("health.drift_inf")) * t)
            r_adu = float(L("health.rebase_adu")) * math.exp(-float(L("health.drift_adu")) * t)
            self.mort_extra[:, 0] *= r_inf
            self.mort_extra[:, 1:] *= r_adu
            self.imr_d = self.imr_d * r_inf
            lv = float(L("health.rebase_adu"))                                 # the level reset alone (no drift): readers of morbidity divide it out
            self.sex_f = None
            if "health.recal_on" in sim.levers.t and float(L("health.recal_on")) > 0.0:       # V3-436 (A13): the 1964 recalibration of adult mortality by sex, ramped in
                y0 = str(L("health.recal_from"))
                r = min(1.0, max(0.0, ((int(sim.state.label[:4]) * 12 + int(sim.state.label[5:7])) - (int(y0[:4]) * 12 + int(y0[5:7])) + 1.0) / max(float(L("health.recal_ramp")), 1.0)))
                fm, ff = float(L("health.recal_m")) ** r, float(L("health.recal_f")) ** r
                self.sex_f = np.ones((101, 2))
                self.sex_f[1:, 0], self.sex_f[1:, 1] = ff, fm                     # sex 0 = women, 1 = men (the kernel's order)
                lv *= math.sqrt(fm * ff)                                         # a calibration, not less sickness: the work-capacity reader divides it out (V3-387)
        self.level_ring = (list(getattr(self, "level_ring", [])) + [lv])[-12:]
        lam = float(g["lam_s"])
        self.S_bar = self.S_bar + lam * ((1.0 - self.imr_d / 1000.0) - self.S_bar)
        dY = yf - yf_ref
        expo = (float(g["gY"]) + float(g["kM"]) * float(g["aM"])) * dY + float(g["gS"]) * (self.S_bar - self.S0)
        fp_term = float(g["gFP"]) * (math.log1p(float(L("health.fp_index")) * float(g["fp_scale"])) - math.log1p(float(L("health.fp_index", sim.cut)) * float(g["fp_scale"])))
        f = np.exp(-(expo + fp_term))
        self.f_fert = np.clip(f, float(g["floor"]) / max(self.tfr0, 1e-9), 1.5)
        # ---- drugs: imported share, published (held)
        self.drug_fx = float(L("health.drug_cost0")) * self.scale * (pop.sum() / self.pop0.sum()) / 12.0 * float(L("health.drug_fx_share")) * float(m.get("E", 1.0)) * float(m.get("import_world", 1.0))
        if self.acting:
            m["health_mort"] = self.mort_extra
            if getattr(self, "sex_f", None) is not None:
                m["health_mort_sex"] = self.sex_f
            m["health_fert"] = self.f_fert

    def _level_mean(self) -> float:
        """V3-387: the mortality reset's level averaged over the death ring's months (1.0 for months before it), so a reader can put the
        12-month death rate back on the old schedule."""
        n = len(self.deaths_ring)
        ring = list(getattr(self, "level_ring", []))[-n:] if n else []
        return float((sum(ring) + (n - len(ring)) * 1.0) / n) if n else 1.0

    def _pop_div(self, pop: np.ndarray) -> np.ndarray:
        return np.array([float(pop[self.dv == d].sum()) for d in range(4)])

    def _agg_sum(self, x: np.ndarray) -> np.ndarray:
        return np.array([float(x[self.dv == d].sum()) for d in range(4)])

    def _outbreaks(self, sim, epi, pop) -> np.ndarray:
        """Ensemble only: Poisson outbreak starts per disease; each wave is a gamma-sized death toll spread over 3 to 6 months in one division, capped by a share of it."""
        rng = sim.rng("health")
        L = sim.L
        ex = np.zeros(4)
        popd = self._pop_div(pop)
        new = []
        for v in DISEASES:
            e = epi[v]
            if v == "smallpox" and self.eradicated:
                continue
            risk = float((1.0 - self.E[v][self.ok].mean()) / (1.0 - self.E0[v]))
            k = rng.poisson(float(e["outbreak_rate"]) * risk)
            for _ in range(int(k)):
                d = int(rng.integers(0, 4))
                size = float(e["outbreak_deaths"]) * self.scale * rng.gamma(2.0, 0.5)
                size = min(size, float(L("health.outbreak_cap")) * popd[d])
                dur = int(rng.integers(3, 7))
                new.append([d, size, dur, 0])
        self.waves += new
        keep = []
        for wv in self.waves:
            d, size, dur, t = wv
            wgt = np.sin(math.pi * (t + 0.5) / dur) / sum(np.sin(math.pi * (u + 0.5) / dur) for u in range(dur))
            ex[d] += size * wgt
            wv[3] += 1
            if wv[3] < dur:
                keep.append(wv)
        self.waves = keep
        return ex

    # ------------------------------------------------------------------ after demography and the plan: stocks, vitals, pay
    def after(self, sim) -> None:
        L, s, m, h = sim.L, sim.state, sim.m, sim.state.hist
        pop = np.maximum(np.asarray(s.pop.n, float).sum(axis=(1, 2, 3, 4)), 1.0)
        pidx = float(h.get("edu_plan_real", 1.0))
        dK, dN = float(L("health.dK")), float(L("health.dN"))
        tilt = float(L("health.need_tilt"))
        pc = (self.B + self.aP * self.P) / pop
        pcm = float(pc[self.ok].sum() / max(self.ok.sum(), 1)) if self.ok.any() else 1.0
        w = np.where(self.ok, pop * (np.maximum(pc, 1e-9) / max(pcm, 1e-9)) ** (-tilt), 0.0)
        w = w / w.sum()
        wp = np.where(self.ok, pop, 0.0) / pop[self.ok].sum()
        a0 = L("health.adds0")
        # the completions of the plan spending a time-to-build earlier
        for kk in ("beds", "phc", "nurses"):
            self.ring[kk].append(pidx)
        cb, cp, cn = (self.ring[kk].pop(0) for kk in ("beds", "phc", "nurses"))
        if "health.rust_beds.on" in sim.levers.t and float(L("health.rust_beds.on")) > 0.0 and "rs_beds_total" in h:
            # V3-361 (mode 2): the beds the Rust Plan commissioned this month, spread by need; the Plan-index term is dropped (counted once)
            tot = float(h["rs_beds_total"])
            d_beds = max(tot - float(h.get("rs_beds_seen", 0.0)), 0.0)
            h["rs_beds_seen"] = tot
            self.B = (1.0 - dK) * self.B + self.gross["beds"] * w + d_beds * w
        else:
            self.B = (1.0 - dK) * self.B + self.gross["beds"] * cb * w
        self.P = (1.0 - dK) * self.P + self.gross["phc"] * cp * w
        self.N = (1.0 - float(L("health.dN"))) * self.N + self.gross["nurses"] * cn * wp
        edu = getattr(sim, "education", None)
        grads = float(edu.grads["q4"]) if edu is not None and hasattr(edu, "grads") else 0.0
        self.D = (1.0 - float(L("health.dN"))) * self.D + self.doc_share * grads * wp
        # water and sanitation: points of households a year at plan index 1, to where the gap is largest
        self.ring["water"].append(pidx)
        cw = self.ring["water"].pop(0)
        gap = np.where(self.ok, 1.0 - self.water, 0.0)
        self.water = np.minimum(1.0, self.water + float(a0["water"]) / 12.0 * cw * gap / max(float(gap[self.ok].mean()), 1e-9))
        gaps = np.where(self.ok, 1.0 - self.san, 0.0)
        self.san = np.minimum(1.0, self.san + float(a0["san"]) / 12.0 * cw * gaps / max(float(gaps[self.ok].mean()), 1e-9))
        # vitals (12-month rolling)
        self.births_ring = (self.births_ring + [float(m["births"])])[-12:]
        self.deaths_ring = (self.deaths_ring + [float(m["deaths"])])[-12:]
        self.pop_ring = (self.pop_ring + [float(pop.sum())])[-12:]
        mean_pop = float(np.mean(self.pop_ring))
        cbr = sum(self.births_ring) / mean_pop * 1000.0 * 12.0 / len(self.births_ring)
        cdr = sum(self.deaths_ring) / mean_pop * 1000.0 * 12.0 / len(self.deaths_ring)
        e0 = self._e0(sim)
        pw = self._pop_div(pop)
        imr = float((self.imr_d * pw).sum() / pw.sum())
        sum_hdr = lambda x: float(np.where(self.ok, x, 0.0).sum())
        # the staff pay bill above the reference path (opening stocks of the month against the seed growing with public employment)
        t = sim.n_month()
        eg = float(L("pub.emp_growth"))
        g_ref = (1.0 + eg) ** ((t - 1) / 12.0)
        sup = float(L("health.support_per_bed")) * self.B_start
        self.pay_extra = float(((self.D_start - self.D0.sum() * g_ref) * self.w_unit[0] + (self.N_start - self.N0.sum() * g_ref) * self.w_unit[1]
                                + (sup - self.support0 * g_ref) * self.w_unit[2])) * float(h.get("pay_idx", 1.0))
        m["health"] = {"acting": self.acting, "imr": imr, "imr_d": [float(x) for x in self.imr_d], "cbr": cbr, "cdr": cdr, "rebase_level": self._level_mean(), "e0_m": e0[1], "e0_f": e0[0],
                       "mmr": float(L("health.mmr0")) * float(np.average(self.F["mat"], weights=pw)), "tfr": self.tfr0 * float(np.average(self.f_fert, weights=pw)),
                       "beds": sum_hdr(self.B), "phc": sum_hdr(self.P), "doctors": sum_hdr(self.D), "nurses": sum_hdr(self.N),
                       "beds_per_100k": sum_hdr(self.B) / pop.sum() * 1e5, "water": float(np.average(self.water[self.ok], weights=pop[self.ok])),
                       "san": float(np.average(self.san[self.ok], weights=pop[self.ok])), "psi_drug": self.psi, "epi_deaths_year": {v: self.epi_deaths[v] * 12.0 for v in DISEASES},
                       "smallpox_free": self.eradicated, "F": {b: [float(x) for x in self.F[b]] for b in BR}, "f_fert": [float(x) for x in self.f_fert],
                       "drug_fx_lakh": self.drug_fx, "pay_extra": self.pay_extra, "rev_health": float(self.w_unit[0] * self.D.sum() + self.w_unit[1] * self.N.sum() + self.w_unit[2] * float(L("health.support_per_bed")) * self.B.sum()),
                       "waves": len(self.waves)}

    def money(self, sim) -> None:
        if self.acting and not sim.m.get("payroll_on"):                              # V3-254: the payroll core carries the health staff
            sim.m["W_pub"] = sim.m["W_pub"] + self.pay_extra
            sim.m["health_pay_extra"] = self.pay_extra

    def open(self, sim) -> None:
        """Start of the month snapshot of the staff stocks (the pay deviation uses opening stocks, so month 1 is exactly the seed)."""
        self.B_start, self.D_start, self.N_start = float(self.B.sum()), float(self.D.sum()), float(self.N.sum())

    def record(self, sim) -> None:
        m, s = sim.m, sim.state
        pop = float(s.cells.persons.sum())
        cpi = float(m["cpi"])
        self.i_y.push(float(m["C_total"]) / cpi / pop)
        fr = m.get("food_real")
        if fr is not None and "health.food_rs" in sim.levers.t and float(sim.L("health.food_rs")) > 0.0:
            if getattr(self, "food_basis", "D_real") != "food_real":         # V3-385: restart the indices on the households' food series
                self.i_rice, self.i_other, self.food_basis = Idx12(), Idx12(), "food_real"
            self.i_rice.push(float(fr[0]) / pop)
            self.i_other.push(float(fr[1]) / pop)
        else:
            self.i_rice.push(float(m["D_real"][0]) / pop)
            self.i_other.push(float(m["D_real"][1]) / pop)
        self.i_ration.push(float(m.get("ration_frac", 1.0)))

    def _e0(self, sim) -> tuple:
        d = getattr(sim.demography, "core", None)
        if d is None:
            return (float("nan"), float("nan"))
        mx = np.asarray(d.rates_full.mx[0], float)                            # (101, 2, 5)
        off = float(np.mean(sim.demography.off.mort))
        pw = self._pop_div(np.asarray(sim.state.pop.n, float).sum(axis=(1, 2, 3, 4)))
        f = (self.mort_extra * pw[:, None]).sum(axis=0) / pw.sum() if self.acting else np.ones(101)
        sf = getattr(self, "sex_f", None)
        return tuple(life_expectancy(mx[:, sx, 0] * off * f * (sf[:, sx] if sf is not None else 1.0)) for sx in range(2))
