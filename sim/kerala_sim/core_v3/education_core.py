"""education_core (step 6b, V3-79 to V3-82; design collab/core-v3/HEALTH-EDUCATION.md, Neon round 8 section 2, data Hydrogen round 8 2A-2D).

State on the 80 taluk slots. Stages LP (ages 6-9), UP (10-12), HS (13-15) by sex:
  net participation p (seeded from Hydrogen 2B enrolment over the model's own age structure, scaled to the model's population; slot differences follow
  the 1961 literacy gap by division), decided each June: logit p_des = logit p0 - phiF dFeeBurden - phiW dChildWage + phiL dLpar + phiR dRexp + gamma t;
  Enr = min(p gmax Elig, teachers x nominal pupils per teacher x shift stretch 1.25) (rationed by seats);
  teachers T' = (1 - delta) T + H, H = min(gap speed, trained pool, payroll room), pools fed by TTC (24 months) and general graduates (B.Ed, 12 months);
  quality q = 1/(1 + (PTR/PTR*)^2) against the cutover, cut by the aided-agitation days factor.
LITERACY is a cohort stock (persons literate by slot x 5-year band x sex): seeded with the legacy education/stock.py age profile on Hydrogen 2A (crude
rates put on the 5+ base), aged by the 1/60 band rule and rescaled to the demography array each month; entry at age 10 = the seed's youngest-cohort level x
the LP completion ratio x quality; an adult campaign lever; deaths take literates in proportion. Mean female schooling years: a second stock, same ageing.
COLLEGES: three streams (arts and science, technical, medical) with intake seats that grow with the Plan (CAP_COL ring), outturn after a lag, skill
stocks S_q with retirement and (lever, default 0) emigration, graduate unemployment u_q = 1 - employment/stock, employment moving with real GDP.
EFFECTS (only while education.on = 1, all against the cutover so month 1 is the old path): m["edu_lit_ratio"] (5+ literacy against the cutover; read through
lit_scale() by labour, diffusion, statecap, culture and groups, which multiply the literacy they already read by it) and the pay bill deviation
(teachers above the reference path T0 (1 + pub.emp_growth)^t, times the aided parity ratio) added to m["W_pub"], which fiscal.settle posts. Published
in m["education"] always: enrolment, GER, teachers, literacy by sex on the 5+ and 7+ bases, graduates, unemployment, the budget heads (held, not posted)."""
from __future__ import annotations

import math

import numpy as np

from .state import DIVISIONS

STAGES = ("lp", "up", "hs")
N_BANDS = 21
SX = ("f", "m")                                    # pop.n sex axis: 0 female, 1 male (the cohort kit's order)


def sig(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -40.0, 40.0)))


def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def lit_scale(sim) -> float:
    """Literacy ratio against the cutover that other cores multiply their literacy by (exactly 1.0 while education is off)."""
    e = getattr(sim, "education", None)
    return 1.0 if e is None or not getattr(e, "acting", False) else float(e.lit_ratio)


def adult_literacy(sim, fallback: float) -> float:
    """V3-411 (A26): the adult literacy the other cores read. With the society core's `edu_owner` on (lever `society.lit.edu_owner`, from 1964-01) it is the published figure,
    which follows the education core's stock; otherwise the society core's own figure times the education core's ratio, as before."""
    soc = getattr(sim, "society", None)
    if soc is not None and getattr(soc, "edu_owner", False) and getattr(soc, "pub", None) is not None:
        return float(soc.pub)
    return (float(soc.lit) if soc is not None and getattr(soc, "lit", None) is not None else float(fallback)) * lit_scale(sim)


class Idx12:
    """A 12-month mean index: 1.0 until a full year is seen, then mean(last 12) over the mean of the first 12 (no seasonal drift)."""

    def __init__(self):
        self.ring, self.base = [], None

    def push(self, x: float) -> None:
        self.ring = (self.ring + [float(x)])[-12:]
        if self.base is None and len(self.ring) == 12:
            self.base = float(np.mean(self.ring))

    def val(self) -> float:
        return 1.0 if self.base is None or len(self.ring) < 12 else float(np.mean(self.ring)) / max(self.base, 1e-12)


def age_share(X: np.ndarray, n_prev: np.ndarray):
    """One month of 1/60 band ageing on a persons-weighted stock X (slots, bands, sex) over the populations n_prev: the aged stock Xa, the aged
    population na and the shares Xa/na (the caller rescales them to the new population)."""
    mv = X / 60.0
    mv[:, -1] = 0.0
    nm = n_prev / 60.0
    nm[:, -1] = 0.0
    Xa, na = X - mv, n_prev - nm
    Xa[:, 1:] += mv[:, :-1]
    na[:, 1:] += nm[:, :-1]
    return Xa, na, np.clip(Xa / np.maximum(na, 1e-9), 0.0, 1.0)


class EducationCore:
    name = "education_core"

    # ------------------------------------------------------------------ set-up
    def calibrate(self, sim) -> None:
        from .. import paths, yamlcache
        from ..education import stock as es
        s, L = sim.state, sim.L
        self.acting = False
        self.dv = np.asarray(s.pop.div_of_slot, int)
        self.ok = (self.dv >= 0) & (self.dv < 5)
        n = np.asarray(s.pop.n, float)
        n2 = n.sum(axis=(1, 4))                                             # (80, 21, 2)
        pop = float(n.sum())
        self.scale = pop / float(L("education.pop_real0"))                  # the model's population over real Kerala's (about 1.35)
        self.n_prev = n2.copy()
        cfg = yamlcache.load(paths.SIM / "params" / "education.yaml")["opening"]
        # ---- literacy seed (Hydrogen 2A crude -> 5+ base), division x sex
        lit = L("education.seed.lit_crude")
        conv = L("education.seed.to5")
        grp = {0: "tc", 1: "tc", 2: "malabar", 3: "canara", 4: "malabar"}
        l_band = np.zeros((len(self.dv), N_BANDS, 2))
        for d in range(5):
            idx = np.where(self.dv == d)[0]
            if not len(idx):
                continue
            for sx, key in ((0, "f"), (1, "m")):
                tgt = min(0.995, float(lit[grp[d]][key]) / 100.0 * float(conv[key]))
                w = np.repeat(n2[idx, :, sx].sum(axis=0) / 5.0, 5)[:101]        # single-age weights: a band's people spread evenly
                k = es.solve_k(w, tgt, cfg)
                prof = es.age_profile(k, cfg)
                b = np.array([prof[5 * i:5 * i + 5].mean() for i in range(20)] + [prof[100]])
                l_band[idx, :, sx] = b[None, :]
        self.LIT = l_band * n2
        self.lit0 = float(self._lit5(self.LIT, n2))
        self.entry_l = l_band[:, 2, :].copy()                               # the youngest seeded cohort's literacy: the entry level at age 10
        self.r1 = np.divide(l_band[:, 1, :], np.maximum(l_band[:, 2, :], 1e-9))
        self.YR = float(L("education.yrs_per_lit")) * l_band * n2            # mean schooling years x persons
        self.y_entry0 = float(L("education.yrs_per_lit")) * l_band[:, 3, :]
        # ---- enrolment seed
        dstage = self._eligible(n2)                                          # (3, slots, 2)
        enr = L("education.seed.enrol_k")
        gmax = np.array([float(L("education.gmax")[k]) for k in STAGES])
        self.gmax = gmax
        lit_d = np.array([float(lit[grp[d]]["t"]) for d in range(5)])
        state_lit = float(lit["state"]["t"])
        self.p0 = np.zeros((3, len(self.dv), 2))
        for i, st in enumerate(STAGES):
            for sx in range(2):
                tot_elig = float(dstage[i, self.ok, sx].sum())
                ger = float(enr[st][sx]) * 1000.0 * self.scale / max(tot_elig, 1e-9)
                p = min(0.98, ger / gmax[i])
                rel = np.where(self.ok, (lit_d[np.clip(self.dv, 0, 4)] / state_lit) ** float(L("education.region_exp")), 1.0)
                rel = rel / (np.sum(rel * dstage[i, :, sx]) / max(dstage[i, :, sx].sum(), 1e-9))
                self.p0[i, :, sx] = np.clip(p * rel, 0.02, 0.985)
        self.p = self.p0.copy()
        self.p_des = self.p0.copy()
        self.ger0 = self._ger(self.p0, dstage)
        tch = L("education.seed.teachers")
        self.T = np.zeros((3, len(self.dv)))
        for i, st in enumerate(STAGES):
            w = np.where(self.ok, dstage[i].sum(axis=1), 0.0)
            self.T[i] = float(tch[st]) * self.scale * w / w.sum()
        self.T0 = self.T.sum(axis=1)
        e0 = np.array([(self.p0[i] * gmax[i] * dstage[i]).sum() for i in range(3)])
        self.ptr0 = e0 / np.maximum(self.T0, 1e-9)
        self.enr = (self.p0 * gmax[:, None, None] * dstage)
        self.q0 = 1.0 / (1.0 + (self.ptr0 / float(L("education.ptr_star"))) ** 2)
        self.qrel = np.ones(3)
        self.days = 1.0
        # ---- completion ring (LP net enrolment x retention), by sex; ring of 48 months at the seed
        ner0 = np.array([min(1.0, self.ger0[0, sx] / (1.0 + float(L("education.overage")))) for sx in range(2)])
        self.comp_ring = [ner0 * float(L("education.ret0"))] * 48
        self.comp0 = ner0 * float(L("education.ret0"))
        self.yr_ring = [self._yidx(self.ger0)] * 60
        self.yr0 = self._yidx(self.ger0)
        # ---- teachers pool, wages
        base_pay = float(L("education.seed.edu_rev_lakh")) * float(L("education.seed.teacher_share")) * self.scale / 12.0
        self.w_unit = base_pay / self.T0.sum()                               # Rs lakh a month per teacher (all managements)
        mg = L("education.seed.teachers_mgmt")
        self.aided_share = float(mg["aided"]) / float(sum(mg.values()))
        self.pool = np.zeros(2)                                              # trained teachers waiting (TTC, B.Ed)
        ttc = float(L("education.ttc_rate")) * (self.T0[0] + self.T0[1]) / 12.0
        bed = float(L("education.ttc_rate")) * self.T0[2] / 12.0
        self.ring_ttc = [ttc] * int(L("education.ttc_lag"))
        self.ring_bed = [bed] * int(L("education.bed_lag"))
        self.pay_share0 = None
        # ---- colleges
        col = L("education.college")
        self.streams = ("arts", "tech", "med")
        self.col = {k: {"intake": float(col[k]["intake"]) * self.scale, "out": float(col[k]["outturn"]) * self.scale, "lag": int(col[k]["lag"])} for k in self.streams}
        for k, c in self.col.items():
            c["seats"] = 1.0
            c["ring_in"] = [c["intake"] / 12.0] * c["lag"]
            c["ring_seat"] = [1.0] * int(L("education.seat_lag"))
            c["out_m"] = c["out"] / 12.0
        car = float(L("education.career_years"))
        u0 = L("education.u0")
        self.skill = {"q1": float(enr["hs"][0] + enr["hs"][1]) * 1000.0 * self.scale / 3.0 * float(L("education.q1_pass")) * car,
                      "q2": self.col["arts"]["out"] * car, "q3": self.col["tech"]["out"] * car, "q4": self.col["med"]["out"] * car}
        self.emp = {q: v * (1.0 - float(u0[q])) for q, v in self.skill.items()}
        self.emp0 = dict(self.emp)
        self.u = {q: float(u0[q]) for q in self.skill}
        self.ubar = dict(self.u)
        self.u_ref = dict(self.u)
        self.rexp = 1.0
        # ---- run-time
        self.idx_y, self.idx_w = Idx12(), Idx12()
        self.lpar0 = self._lpar(self.LIT, n2)
        self.fee_burden0 = None
        self.lit_ratio = self.lit_ratio_new = 1.0
        self.plan_idx = 1.0
        self.apol = {b: 0.0 for b in L("education.apol")["bodies"]}
        self.apol_sum = 0.0
        self.flow = {"entry": 0.0, "campaign": 0.0, "death": 0.0, "dX": 0.0}
        self.pay_extra = 0.0
        self.pub_emp = [1.0]

    # ------------------------------------------------------------------ helpers
    def _eligible(self, n2: np.ndarray) -> np.ndarray:
        """(3, slots, 2): LP = ages 6-9 (4/5 of band 5-9), UP = 10-12 (3/5 of band 10-14), HS = 13-15 (2/5 of band 10-14 and 1/5 of band 15-19)."""
        return np.stack([0.8 * n2[:, 1], 0.6 * n2[:, 2], 0.4 * n2[:, 2] + 0.2 * n2[:, 3]])

    def _ger(self, p: np.ndarray, el: np.ndarray) -> np.ndarray:
        """(3, 2) state GER = sum p gmax elig / sum elig, by sex."""
        return np.array([[float((p[i, :, sx] * self.gmax[i] * el[i, :, sx])[self.ok].sum() / max(el[i, :, sx][self.ok].sum(), 1e-9)) for sx in range(2)] for i in range(3)])

    def _yidx(self, ger: np.ndarray) -> float:
        g = np.minimum(1.0, ger[:, 0])
        return float(4 * g[0] + 3 * g[1] + 3 * g[2])

    def _lit5(self, X: np.ndarray, n2: np.ndarray, base: int = 5) -> float:
        """Literacy of persons aged 5+ (base 5) or 7+ (base 7: band 5-9 counts 3/5, band 1 literacy taken as is)."""
        if base == 5:
            return float(X[self.ok][:, 1:].sum() / max(n2[self.ok][:, 1:].sum(), 1e-9))
        w = np.ones(N_BANDS)
        w[0], w[1] = 0.0, 0.6
        return float((X[self.ok] * w[None, :, None]).sum() / max((n2[self.ok] * w[None, :, None]).sum(), 1e-9))

    def adult15(self) -> float:
        """V3-411 (A26): literacy of persons aged 15+ (bands 3 and up) from the stock: what a literacy campaign and the schools move."""
        n2 = self.n_prev
        return float(self.LIT[self.ok][:, 3:].sum() / max(n2[self.ok][:, 3:].sum(), 1e-9))

    def _lpar(self, X: np.ndarray, n2: np.ndarray) -> np.ndarray:
        """Parents' literacy (ages 25-54: bands 5-10) by slot."""
        return X[:, 5:11].sum(axis=(1, 2)) / np.maximum(n2[:, 5:11].sum(axis=(1, 2)), 1e-9)

    def _lit_sex(self, base: int):
        n2 = self.n_prev
        out = []
        for sx in range(2):
            if base == 5:
                out.append(float(self.LIT[self.ok][:, 1:, sx].sum() / max(n2[self.ok][:, 1:, sx].sum(), 1e-9)))
            else:
                w = np.ones(N_BANDS)
                w[0], w[1] = 0.0, 0.6
                out.append(float((self.LIT[self.ok][:, :, sx] * w).sum() / max((n2[self.ok][:, :, sx] * w).sum(), 1e-9)))
        return out                                                           # [female, male]

    def yf_div(self) -> np.ndarray:
        """Mean schooling years of women 15-49 by division (4) and the same at the seed (set once)."""
        out = np.zeros(4)
        for d in range(4):
            sl = self.dv == d
            out[d] = self.YR[sl][:, 3:10, 0].sum() / max(self.n_prev[sl][:, 3:10, 0].sum(), 1e-9)
        if not hasattr(self, "yf_ref"):
            self.yf_ref = out.copy()
        return out

    def lf_div(self) -> np.ndarray:
        """Literacy of women 15-49 by division."""
        out = np.zeros(4)
        for d in range(4):
            sl = self.dv == d
            out[d] = self.LIT[sl][:, 3:10, 0].sum() / max(self.n_prev[sl][:, 3:10, 0].sum(), 1e-9)
        if not hasattr(self, "lf_ref"):
            self.lf_ref = out.copy()
        return out

    # ------------------------------------------------------------------ the month
    def step(self, sim) -> None:
        """Before demography: aided politics, the June enrolment decision, college and teacher pipelines on last month's drivers."""
        L, s, m = sim.L, sim.state, sim.m
        self.acting = float(L("education.on")) > 0
        self.T_start = self.T.copy()
        lab = s.label
        h = s.hist
        n = sim.n_month()
        # ---- Plan index (real Plan spending against the 1961 rate) and the college seats ring
        self.plan_idx = float(h.get("edu_plan_real", 1.0))
        # ---- aided politics: agitation relative to the cutover rules
        ap = L("education.apol")
        rho, rho0 = float(L("education.rho_appt")), float(L("education.rho_appt", sim.cut))
        gm, gm0 = float(L("education.g_maint")), float(L("education.g_maint", sim.cut))
        tot = 0.0
        for b, v in ap["bodies"].items():
            a = float(v["share"]) * max(0.0, float(ap["lam_appt"]) * (rho - max(rho0, float(v["tol"]))) - float(ap["lam_grant"]) * (gm - gm0))
            self.apol[b] = a
            tot += a
        self.apol_sum = tot
        self.days = 1.0 - min(0.5, float(ap["kdays"]) * max(0.0, tot - float(ap["threshold"])) * self.aided_share)
        # ---- colleges: seats grow with the plan, outturn after the lag
        gcol = L("education.seat_growth")
        for k in self.streams:
            c = self.col[k]
            c["ring_seat"].append(self.plan_idx)
            seats_old = c["seats"]
            c["seats"] *= 1.0 + float(gcol[k]) / 12.0 * c["ring_seat"].pop(0)
            if "education.div_seats.on" in sim.levers.t and float(L("education.div_seats.on")) > 0.0:       # V3-435 (A21): college seats by division; the University of Calicut from June 1965
                self._div_seats(sim, k, c, seats_old)
            c["intake_now"] = c["intake"] * c["seats"]
            c["ring_in"].append(c["intake_now"] / 12.0)
            c["grad"] = c["ring_in"].pop(0) * (c["out"] / c["intake"])       # outturn = intake x the 1961 pass ratio, lag later
        self._skills(sim)
        # ---- teachers: pipeline of trained teachers
        self.ring_ttc.append(float(L("education.ttc_rate")) * (self.T0[0] + self.T0[1]) / 12.0 * float(L("education.ttc_mult")))
        self.pool[0] += self.ring_ttc.pop(0)
        self.ring_bed.append(float(L("education.ttc_rate")) * self.T0[2] / 12.0 * float(L("education.ttc_mult")))
        self.pool[1] += self.ring_bed.pop(0)
        el = self._eligible(self.n_prev)
        if lab[5:7] == "06":
            self._june(sim, el)
        self._teachers(sim, el)

    def _june(self, sim, el) -> None:
        L = sim.L
        y = self.idx_y.val()
        wage = self.idx_w.val() * float(L("education.child_wage_mult"))
        lpar = self._lpar(self.LIT, self.n_prev)
        fee = L("education.fee")
        inc0 = float(L("education.income_month0"))
        phi = L("education.phi")
        yrs = int(sim.state.label[:4]) - sim.cut_year
        self.rexp = float(np.clip((1.0 - float(L("education.psi_u")) * float(np.mean([self.ubar[q] for q in ("q1", "q2")]))) / (1.0 - float(L("education.psi_u")) * float(np.mean([self.u_ref[q] for q in ("q1", "q2")]))), 0.5, 1.5))
        gam = L("education.gamma")
        adj = float(L("education.adjust"))
        # 1965 builds A10 (V3-476, D-306): compulsory schooling to age 14 (`education.compulsory.on` from its date): a logit lift of
        # `education.compulsory.lift` (enforcement, ESTIMATE) on the stages it covers: LP 6-9 and UP 10-12 whole, HS 13-15 two years of three.
        comp = float(L("education.compulsory.lift")) if "education.compulsory.on" in sim.levers.t and float(L("education.compulsory.on")) > 0.0 else 0.0
        cover = {"lp": 1.0, "up": 1.0, "hs": 2.0 / 3.0}
        for i, st in enumerate(STAGES):
            f_rel = (float(fee[st]) - float(L("education.fee", sim.cut)[st])) / (inc0 * max(y, 1e-9))
            lp = logit(self.p0[i]) - float(phi["fee"]) * f_rel \
                - float(phi["child"][st]) * (wage / max(y, 1e-9) - 1.0) \
                + float(phi["par"]) * (lpar - self.lpar0)[:, None] * (1.0 if st != "lp" else 0.5) \
                + float(phi["ret"]) * (self.rexp - 1.0) + float(gam[st]) * yrs + comp * cover.get(st, 0.0)
            self.p_des[i] = np.where(self.ok[:, None], sig(lp), self.p0[i])
            self.p[i] = np.clip(self.p[i] + adj * (self.p_des[i] - self.p[i]), 0.01, 0.995)

    def _teachers(self, sim, el) -> None:
        L, h = sim.L, sim.state.hist
        gm = self.gmax
        dT = float(L("education.delta_t")) / 12.0
        ptr_t = self.ptr0 * float(L("education.ptr_target_mult"))
        slack = float(L("education.seat_slack")) * float(L("education.shift"))
        freeze = self.apol_sum > float(L("education.apol")["freeze_at"])
        des = np.array([(self.p_des[i] * gm[i] * el[i]).sum() for i in range(3)])
        # the payroll ceiling
        rev = h.get("fy", [])
        room = np.inf
        pay = float((self.T.sum(axis=1) * self.w_unit).sum()) * float(h.get("pay_idx", 1.0))
        if len(rev) >= 3:
            rev12 = float(sum(x[0] for x in rev[-12:])) / min(12, len(rev)) * 12.0 / 12.0
            if self.pay_share0 is None:
                self.pay_share0 = pay / max(rev12, 1e-9)
            room = max(0.0, float(L("education.payroll_cap_rel")) * self.pay_share0 * rev12 - pay) / max(self.w_unit * float(h.get("pay_idx", 1.0)), 1e-12)
        # V3-370 (A19): the classroom seats the Rust Plan commissions (school class) carry teacher posts of their own, outside the payroll ceiling.
        if "education.plan_posts_per_seat" in sim.levers.t:
            room = room + float(L("education.plan_posts_per_seat")) * float(h.get("rs_seats_total", 0.0))
        speed = float(L("education.hire_speed"))
        hires = np.zeros(3)
        for i in range(3):
            need = max(0.0, des[i] / ptr_t[i] - self.T[i].sum()) * speed + dT * self.T[i].sum()
            hires[i] = need
        tot_room = room
        for i, k in ((0, 0), (1, 0), (2, 1)):                                    # LP and UP draw on the TTC pool, HS on the B.Ed pool
            hv = min(hires[i], self.pool[k], tot_room)
            tot_room = max(0.0, tot_room - hv)
            hires[i] = hv
            self.pool[k] -= hv
        self.hires = hires
        for i in range(3):
            gap = np.maximum(0.0, (self.p_des[i] * gm[i] * el[i]).sum(axis=1) / ptr_t[i] - self.T[i]) + 1e-9 * self.ok
            w = np.where(self.ok, gap + 1e-3 * self.T[i], 0.0)
            self.T[i] = (1.0 - dT) * self.T[i] + hires[i] * w / w.sum() * (0.0 if freeze else 1.0)
        # seats, enrolment, quality
        e_des = np.array([(self.p[i] * gm[i] * el[i]) for i in range(3)])       # (3, slots, 2)
        cap = (self.T * self.ptr0[:, None] * slack * self.days)[:, :, None]
        tot_el = e_des.sum(axis=2, keepdims=True)
        ratio = np.minimum(1.0, cap / np.maximum(tot_el, 1e-9))
        self.enr = e_des * ratio
        ptr = self.enr.sum(axis=(1, 2)) / np.maximum(self.T.sum(axis=1), 1e-9)
        q = 1.0 / (1.0 + (ptr / float(L("education.ptr_star"))) ** 2) * self.days
        self.qrel = q / self.q0

    def _skills(self, sim) -> None:
        L, h = sim.L, sim.state.hist
        ret = 1.0 / float(L("education.career_years"))
        gdp_idx = float(h.get("edu_gdp_idx", 1.0))
        el = float(L("education.emp_elast"))
        em = float(L("education.emig_rate")) / 12.0
        u0 = L("education.u0")
        lam = float(L("education.lam_r"))
        grads = {"q2": self.col["arts"]["grad"], "q3": self.col["tech"]["grad"], "q4": self.col["med"]["grad"]}
        grads["q1"] = float(self.enr[2].sum()) / 3.0 / 12.0 * float(L("education.q1_pass"))
        # 1965 builds A10 (R7, V3-476): under the Rust engine (mode 2) the matriculate and graduate queues (q1, q2) follow the engine's own
        # educated unemployment (hist `rs_unemp_ed`, last month), against its first value read, so the June decision's expected return sees
        # the labour market the engine clears (`education.u_from_rs`; before it the core's own skill model only).
        rs_u = h.get("rs_unemp_ed")
        link = rs_u is not None and "education.u_from_rs" in sim.levers.t and float(L("education.u_from_rs")) > 0.0
        if link and not hasattr(self, "rs_u_ref"):
            self.rs_u_ref = max(float(rs_u), 1e-6)
        for q in self.skill:
            self.skill[q] = self.skill[q] * (1.0 - ret / 12.0 - em) + grads[q]
            self.emp[q] = self.emp0[q] * gdp_idx ** el
            self.u[q] = float(np.clip(1.0 - self.emp[q] / max(self.skill[q], 1e-9), 0.0, 0.95))
            if link and q in ("q1", "q2"):
                self.u[q] = float(np.clip(float(self.u_ref[q]) * float(rs_u) / self.rs_u_ref, 0.0, 0.95))
            self.ubar[q] += lam * (self.u[q] - self.ubar[q])
        self.grads = grads

    # ---- after demography: the literacy and schooling stocks age against the new population
    def after(self, sim) -> None:
        L, s, m = sim.L, sim.state, sim.m
        n = np.asarray(s.pop.n, float)
        n_new = n.sum(axis=(1, 4))
        el = self._eligible(self.n_prev)
        # LP completion ring and entry level
        ger = np.array([[float((self.enr[0, :, sx])[self.ok].sum() / max(el[0, :, sx][self.ok].sum(), 1e-9))] for sx in range(2)]).ravel()
        ner = np.minimum(1.0, ger / (1.0 + float(L("education.overage"))))
        ret = float(sig(logit(float(L("education.ret0"))) + float(L("education.ret_load")) * float(np.mean(logit(self.p[1][self.ok]) - logit(self.p0[1][self.ok])))))
        self.comp_ring = (self.comp_ring + [ner * ret])[-48:]
        comp = np.mean(self.comp_ring, axis=0)
        qf = 0.75 + 0.25 * float(self.qrel[0])
        ratio = comp / self.comp0 * qf
        ent = np.minimum(0.995, self.entry_l * ratio[None, :])                  # (slots, sex)
        l1 = self.r1 * ent
        # the stock: ageing, the entry across the 10th birthday (`ent`), band 1 held at r1 x ent, deaths in proportion, the campaign
        X = self.LIT
        Xa, na, sh = age_share(X, self.n_prev)
        l_prev1 = X[:, 1] / np.maximum(self.n_prev[:, 1], 1e-9)
        nm1 = self.n_prev[:, 1] / 60.0
        sh[:, 2] = np.clip((Xa[:, 2] + nm1 * (ent - l_prev1)) / np.maximum(na[:, 2], 1e-9), 0.0, 1.0)
        sh[:, 1], sh[:, 0] = l1, 0.0
        X_new = sh * n_new
        add = np.zeros_like(X_new)
        camp = float(L("education.campaign")) / 12.0
        if camp > 0:
            add[:, 3:12] = camp * (n_new[:, 3:12] - X_new[:, 3:12])
            X_new = X_new + add
        self.flow = {"entry": float((sh * na).sum() - X.sum()), "campaign": float(add.sum()), "death": float((sh * (na - n_new)).sum()), "dX": float(X_new.sum() - X.sum())}
        self.LIT = X_new
        # schooling years: same ageing; entry at band 3 follows the cohort's schooling index
        yi = self._yidx(np.array([[float(self.enr[i, :, sx][self.ok].sum() / max(el[i, :, sx][self.ok].sum(), 1e-9)) for sx in range(2)] for i in range(3)]))
        self.yr_ring = (self.yr_ring + [yi])[-60:]
        yr_idx = float(np.mean(self.yr_ring)) / self.yr0
        Ya, nay, shy = age_share(self.YR, self.n_prev)
        shy = Ya / np.maximum(nay, 1e-9)
        mv2 = self.n_prev[:, 2] / 60.0
        shy[:, 3] = (Ya[:, 3] - self.YR[:, 2] / 60.0 + mv2 * self.y_entry0 * yr_idx) / np.maximum(nay[:, 3], 1e-9)
        self.YR = shy * n_new
        self.n_prev = n_new
        # published
        lit5, lit7 = self._lit5(self.LIT, n_new), self._lit5(self.LIT, n_new, 7)
        self.lit5, self.lit7 = lit5, lit7
        self.lit_ratio_new = lit5 / self.lit0
        # the posted deviation: the month's opening teacher stock above the reference path (T0 growing with public employment), times the aided parity ratio
        t = sim.n_month()
        eg = float(L("pub.emp_growth"))
        ref = self.T0 * (1.0 + eg) ** ((t - 1) / 12.0)
        parity = 1.0 + self.aided_share * (float(L("education.pi_parity")) / float(L("education.pi_parity", sim.cut)) - 1.0)
        self.pay_extra = float(((self.T_start.sum(axis=1) * parity - ref).sum()) * self.w_unit) * float(s.hist.get("pay_idx", 1.0))
        self._publish(sim, n_new, el)
        self._heads(sim)

    def money(self, sim) -> None:
        """After fiscal.plan: the pay bill above the reference path joins the public wage bill (education.on only)."""
        if self.acting and not sim.m.get("payroll_on"):                              # V3-254: the payroll core carries the teachers
            sim.m["W_pub"] = sim.m["W_pub"] + self.pay_extra
            sim.m["edu_pay_extra"] = self.pay_extra

    def record(self, sim) -> None:
        """End of month: the drivers the next month reads (income, wages, real GDP, the Plan's real spending)."""
        m, s, h = sim.m, sim.state, sim.state.hist
        pop = float(s.cells.persons.sum())
        cpi = float(m["cpi"])
        self.idx_y.push(float(m["C_total"]) / cpi / pop)
        self.idx_w.push(float(h["wi"]) / cpi if np.ndim(h["wi"]) == 0 else float(np.mean(h["wi"])) / cpi)
        defl = float(h["cpi_hist"][-1] / s.cal["cpi_ref"])
        # the Plan's completed capital against its 1961 rate (the project gate's completions; the budget deflated if the gate is off)
        h["edu_plan_real"] = float(m["gate_compl_real"]) / float(s.cal["Plan0"]) if "gate_compl_real" in m else float(m["Plan"]) / defl / float(s.cal["Plan0"])
        self.gdp_ring = (getattr(self, "gdp_ring", []) + [float(m["gdp"]) / cpi])[-12:]
        if not hasattr(self, "gdp_base") and len(self.gdp_ring) == 12:
            self.gdp_base = float(np.mean(self.gdp_ring))
        h["edu_gdp_idx"] = float(np.mean(self.gdp_ring)) / self.gdp_base if hasattr(self, "gdp_base") else 1.0
        self.lit_ratio = self.lit_ratio_new                                      # the literacy other cores read next month (lagged: month 1 is the cutover value)

    def _div_seats(self, sim, k: str, c: dict, seats_old: float) -> None:
        """V3-435 (A21, `education.div_seats.on`, from 1964-01): the stream's college intake by division (travancore, cochin, malabar, canara; shares `education.div_seats.share`, ESTIMATES): each grows at the
        stream's growth this month (the factor the aggregate just grew by) plus, from the University of Calicut's start (`education.calicut.from`, June 1965; Act 26 of 1963), `education.calicut.boost` a year
        in Malabar and Canara (colleges affiliated to the new University and new ones opened). The aggregate seats index is then the sum of the divisions, so the boost raises outturn and the heads' seat cost."""
        L = sim.L
        if "div" not in c:
            sh = np.asarray(L("education.div_seats.share")[k], float)
            c["div"] = sh / sh.sum() * c["intake"] * c["seats"] / (c["seats"] / seats_old)             # the intake the month began with, split by the shares
        gr = c["seats"] / seats_old - 1.0
        extra = np.zeros(4)
        if "education.calicut.on" in sim.levers.t and float(L("education.calicut.on")) > 0.0 and sim.state.label[:7] >= str(L("education.calicut.from")):
            extra[2:4] = float(L("education.calicut.boost")) / 12.0
        c["div"] = c["div"] * (1.0 + gr + extra)
        c["seats"] = float(c["div"].sum() / c["intake"])

    def _heads(self, sim) -> None:
        """V3-434 (A20, `education.heads.on`, from 1964-01): the budget heads the core used to hold are posted to the Treasury (hist `edu_heads_lakh`, read by legislature_core.apply_due next month with the Acts'
        spending): the adult literacy campaign (new readers x `education.cost.campaign_rs`), the compensation grant to aided managements for the abolished high-school fees
        (`education.comp_grant_lakh` a year; Education (Amendment) Act 1963), the running cost of the college seats added since 1964-01 (extra intake x course years x `education.cost.seat_rs`)
        and, from the unaided schools' deadline (`education.unaided.deadline`, June 1966), the salaries of the unaided teachers taken into aid (`education.unaided.take_aid`) or over by the Government.
        Also the aided managements' agitation index `hist['edu_agit']` (0-1; read by strain_core, A33): the aided-politics index (apol_sum) + the fee-compensation shortfall + the run-up to the
        deadline."""
        L, h, s = sim.L, sim.state.hist, sim.state
        if not self.acting or "education.heads.on" not in sim.levers.t or float(L("education.heads.on")) <= 0.0:
            h.pop("edu_heads_lakh", None)
            h.pop("edu_unaided_conv_lakh", None)
            return
        camp = float(self.flow["campaign"]) * float(L("education.cost.campaign_rs")) / 1e5
        comp = float(L("education.comp_grant_lakh")) / 12.0
        if not hasattr(self, "seat_base"):
            self.seat_base = {k: float(self.col[k]["intake_now"]) for k in self.streams}
        sc, yrs = L("education.cost.seat_rs"), L("education.cost.course_years")
        seats = sum(max(0.0, float(self.col[k]["intake_now"]) - self.seat_base[k]) * float(yrs[k]) * float(sc[k]) / 12.0 / 1e5 for k in self.streams)
        dl = str(L("education.unaided.deadline"))
        n_un = float(L("education.seed.teachers_mgmt")["unaided"]) * float(self.T.sum()) / max(float(self.T0.sum()), 1e-9)
        conv = 0.0
        if s.label[:7] >= dl:
            if not h.get("edu_unaided"):
                tk = float(L("education.unaided.take_aid"))
                h["edu_unaided"] = {"month": s.label, "teachers": n_un, "aided": n_un * tk, "government": n_un * (1.0 - tk)}
                self.aided_share = min(1.0, self.aided_share + n_un * tk / max(float(self.T.sum()), 1e-9))
            h["edu_unaided"].setdefault("share", n_un / max(float(self.T.sum()), 1e-9))     # A10 (V3-476): unaided teachers' share, for the fee relief
            conv = n_un * self.w_unit * float(h.get("pay_idx", 1.0))
        uni = 0.0
        if "education.calicut.on" in sim.levers.t and float(L("education.calicut.on")) > 0.0 and s.label[:7] >= str(L("education.calicut.from")):
            y0 = str(L("education.calicut.from"))
            first = (int(s.label[:4]) * 12 + int(s.label[5:7])) - (int(y0[:4]) * 12 + int(y0[5:7])) < 12
            uni = float(L("education.calicut.annual_lakh")) / 12.0 + (float(L("education.calicut.setup_lakh")) / 12.0 if first else 0.0)
            h["edu_university"] = {"calicut": {"from": y0, "divisions": ["malabar", "canara"], "cost_lakh_month": uni}}
        heads = {"campaign": camp, "fee_compensation": comp, "college_seats": seats, "unaided_conversion": conv, "university": uni}
        h["edu_unaided_conv_lakh"] = float(conv)
        h["edu_heads_lakh"] = float(sum(heads.values()))
        mm = int(dl[:4]) * 12 + int(dl[5:7]) - (int(s.label[:4]) * 12 + int(s.label[5:7]))
        run_up = max(0.0, 1.0 - max(mm, 0) / 12.0) if mm >= 0 else 0.0
        short = max(0.0, 1.0 - float(L("education.comp_grant_lakh")) / max(float(L("education.comp_due_lakh")), 1e-9))
        h["edu_agit"] = float(min(1.0, max(0.0, float(L("education.agit.apol_k")) * self.apol_sum + float(L("education.agit.fee_loss")) * short + float(L("education.agit.deadline")) * run_up)))
        sim.m["education"]["heads"] = {**heads, "total": h["edu_heads_lakh"], "agitation": h["edu_agit"]}
        if all("div" in self.col[k] for k in self.streams):
            sim.m["education"]["college_div"] = {k: {d: float(v) for d, v in zip(("travancore", "cochin", "malabar", "canara"), self.col[k]["div"])} for k in self.streams}

    def _publish(self, sim, n_new, el) -> None:
        L, m = sim.L, sim.m
        ger = self._ger(np.array([self.enr[i] / np.maximum(self.gmax[i] * el[i], 1e-9) for i in range(3)]), el)
        fm = self._lit_sex(5)
        fm7 = self._lit_sex(7)
        yf = self.yf_div()
        base_pay = self.w_unit * float(sim.state.hist.get("pay_idx", 1.0))
        parity = float(L("education.pi_parity"))
        phid = float(L("education.phi_direct"))
        w_aid = float(self.T.sum() * self.aided_share * base_pay * parity)
        m["education"] = {"acting": self.acting, "ger": {st: {"f": float(ger[i, 0]), "m": float(ger[i, 1])} for i, st in enumerate(STAGES)},
                          "enrol": {st: float(self.enr[i].sum()) for i, st in enumerate(STAGES)}, "teachers": {st: float(self.T[i].sum()) for i, st in enumerate(STAGES)},
                          "ptr": {st: float(self.enr[i].sum() / max(self.T[i].sum(), 1e-9)) for i, st in enumerate(STAGES)},
                          "lit5": self.lit5, "lit5_f": fm[0], "lit5_m": fm[1], "lit7": self.lit7, "lit7_f": fm7[0], "lit7_m": fm7[1], "lit_ratio": self.lit_ratio,
                          "yf": [float(x) for x in yf], "q": [float(x) for x in self.qrel], "aided_days": self.days, "apol": dict(self.apol), "apol_sum": self.apol_sum,
                          "grads": {k: float(v) for k, v in self.grads.items()}, "skill": {k: float(v) for k, v in self.skill.items()}, "u": dict(self.u),
                          "rev_edu_aid": w_aid * phid, "rev_edu_gov": float(self.T.sum() * (1 - self.aided_share) * base_pay),
                          "grant_in_aid": w_aid * (1.0 - phid), "pay_extra": self.pay_extra, "pool": [float(x) for x in self.pool], "flow": dict(self.flow),
                          "seats": {k: self.col[k]["seats"] for k in self.streams}}
        if self.acting:
            m["edu_lit_ratio"] = self.lit_ratio
