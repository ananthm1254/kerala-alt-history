"""payroll_core (V3-254, round 12; Neon section 4, review points 2, 6, 7; Hydrogen round 12 item 4): the public payroll by six cadres.

Switch `payroll.on` (1). Off: `pub.emp_growth` carries the public wage bill (fiscal.plan) and the public-administration employment (production): bit-identical.
On, six cadres (teachers, police, health, revenue, pwd, clerical), each with filled posts by five communities (General, Ezhava, Muslim, LC_OBC, SC_ST):
  sanctioned posts S_c = norm_c x driver_c, refreshed each April (teachers: enrolment; police: population; health: beds + PHCs; revenue: households; pwd: road km; clerical: the sum of
    the other cadres' posts). The norms are back-solved at the first month from the cutover staff (`payroll.staff0`) and a vacancy rate `payroll.vac0` (6.5 percent, the 5-8 band),
    so month 1 has no hiring jump (point 7);
  hiring H_c = min(lambda_psc x vacancies, the budget room); the room is the cadre's slice of the growing envelope (point 6): the cutover pay slice x the old path's volume growth
    (1 + pub.emp_growth)^(n/12) x the real output index ^ `payroll.env_elast`, less the bill of the staff in post, at the cutover pay per head; a dated freeze lever stops hiring;
  reservation (Kerala State and Subordinate Services Rules 1958, 50 percent of direct recruitment; `payroll.reservation`): the reserved block q_res of hires goes to the groups by their
    quota, plus up to a quarter of their unfilled backlog (NCA), capped by what the group's qualified pool can supply; the shortfall adds to the backlog; the open merit block goes to
    the groups by their qualified pool;
  attrition (retirement + quitting) moves staff out proportionally; retirees join the pensioner stock (published; the pension line stays in `transfers`: held);
  pay: the bill is staff x the cadre's cutover pay per head x the DA stair x the pay-commission step; the DA stair is the old path's pay index (`pub.pay_index` on inflation plus real
    growth) read only each January and July (a half-yearly lag, point 2: no monthly DA-deficit spiral).
The carve-out (point 2): `m["W_pub"]` is rebuilt from the six cadres (the education and health cores' pay deviations are not added: `m["payroll_on"]`), and production's public-administration
employment follows the cadre total in place of (1 + pub.emp_growth)^(n/12). Neutral at the cutover: the bill and the employment are the old path's at month 1.
Read back: m["education"]["ptr_payroll"] (pupils per teacher on the cadre) and m["health"]["payroll_staff"]. The education and health cores keep their own stocks (their training
pipelines) for their quality indicators: held."""
from __future__ import annotations

import numpy as np

CADRES = ("teachers", "police", "health", "revenue", "pwd", "clerical")
GROUPS = ("General", "Ezhava", "Muslim", "LC_OBC", "SC_ST")


class PayrollCore:
    name = "payroll_core"

    def calibrate(self, sim) -> None:
        L = lambda k: sim.L(k, sim.cut)
        w0 = float(sim.state.cal["W_pub0"])
        self.E0 = np.asarray(L("payroll.staff0"), float)
        share = np.asarray(L("payroll.pay_share"), float)
        self.w0 = share / share.sum() * w0 / self.E0                                    # Rs lakh a month per head at the cutover
        self.share0 = share / share.sum()
        g0 = np.asarray(L("payroll.share0"), float)
        sim.state.hist["payroll"] = {"E": self.E0[:, None] * g0[None, :] / g0.sum(), "U": np.zeros((6, 5)), "pen": np.zeros(6), "norm": None, "S": None, "drv0": None, "stair": 1.0,
                                     "hist_bill": [], "cum_hire": np.zeros(6), "cum_attr": np.zeros(6)}
        self.idx_base = float(self.E0.sum())

    # ------------------------------------------------------------------ drivers
    def drivers(self, sim) -> np.ndarray:
        m, s, L = sim.m, sim.state, sim.L
        pop = float(s.cells.persons.sum())
        enrol = float(sum(m["education"]["enrol"].values())) if "education" in m else pop * 0.2
        h_ = m.get("health")
        beds = (float(h_["beds"]) + float(L("payroll.phc_beds")) * float(h_["phc"])) if h_ else pop / 1000.0
        roads = float(getattr(sim.infra, "roads", pop)) if getattr(sim, "infra", None) is not None and float(L("infra.on")) > 0 else pop
        d = np.array([enrol, pop, beds, pop / 5.2, roads, 0.0])
        return d

    def _sanction(self, sim, first: bool) -> None:
        f = sim.state.hist["payroll"]
        d = self.drivers(sim)
        if first:
            vac = float(sim.L("payroll.vac0", sim.cut))
            f["drv0"] = d.copy()
            S0 = self.E0 / (1.0 - vac)
            f["norm"] = S0 / np.maximum(d, 1e-9)
            f["norm"][5] = S0[5] / max(S0[:5].sum(), 1e-9)                          # clerical posts: a ratio to the other cadres' posts
        S = f["norm"] * d
        S[5] = f["norm"][5] * S[:5].sum()
        f["S"] = S

    # ------------------------------------------------------------------ the month (from fiscal.plan, after the old W_pub)
    def plan(self, sim) -> None:
        s, h, m, L = sim.state, sim.state.hist, sim.m, sim.L
        f = h["payroll"]
        lab = s.label
        n = sim.n_month()
        if f["S"] is None:
            self._sanction(sim, True)
        elif lab[5:7] == "04":
            self._sanction(sim, False)
        if lab[5:7] in ("01", "07"):
            f["stair"] = float(h.get("pay_idx", 1.0))                                   # DA reaches the pay scale half-yearly
        E = f["E"]
        Etot = E.sum(axis=1)
        S = f["S"]
        V = np.maximum(S - Etot, 0.0)
        ridx = float(h.get("gdp_ridx", 1.0))
        env = (1.0 + float(L("pub.emp_growth"))) ** (n / 12.0) * ridx ** float(L("payroll.env_elast"))
        room = np.maximum(0.0, self.E0 * env - Etot)                                    # posts the cadre's slice of the envelope can pay for, at the cutover pay per head
        lam = float(L("payroll.lambda_psc"))
        att_rate = (float(L("payroll.ret")) + float(L("payroll.quit"))) / 12.0
        A = att_rate * E
        room = np.maximum(0.0, self.E0 * env - (Etot - A.sum(axis=1)))                  # the room counts the posts that attrition frees this month
        H = np.minimum(lam * V, room) * (1.0 - float(L("payroll.hiring_freeze")))
        ret = float(L("payroll.ret")) / 12.0 * E
        f["pen"] = f["pen"] * (1.0 - float(L("payroll.pen_mort")) / 12.0) + ret.sum(axis=1)
        # reservation and merit
        res = {k: float(v) for k, v in L("payroll.reservation").items()}
        omega = np.array([res.get(g, 0.0) for g in GROUPS])
        q_res = float(omega.sum())
        qual = np.asarray(L("payroll.qual"), float); qual = qual / qual.sum()
        mer = np.asarray(L("payroll.merit"), float)
        new = np.zeros((6, 5))
        for c in range(6):
            Hc = float(H[c])
            if Hc <= 0.0:
                continue
            hm = Hc * (1.0 - q_res) * (qual * mer) / (qual * mer).sum()
            tgt = Hc * omega + np.minimum(f["U"][c], 0.25 * Hc * omega)
            cap = qual * Hc * float(L("payroll.qual_cap"))
            hr = np.minimum(tgt, np.maximum(cap - hm, 0.0)) if q_res > 0 else np.zeros(5)
            f["U"][c] = np.maximum(f["U"][c] + Hc * omega - hr, 0.0)                      # the quota owed less what the pool delivered
            new[c] = hm + hr
            miss = Hc - new[c].sum()                                                    # what the pools could not supply is hired from the open pool
            if miss > 1e-12:
                new[c] += miss * qual
        f["E"] = np.maximum(E - A + new, 0.0)
        f["cum_hire"] += new.sum(axis=1); f["cum_attr"] += A.sum(axis=1)
        Etot1 = f["E"].sum(axis=1)
        pc = float(L("payroll.pay_commission_mult"))
        bill_c = Etot1 * self.w0 * f["stair"] * pc
        wage = float(bill_c.sum())
        m["W_pub"] = wage
        m["payroll_on"] = True
        idx = float(Etot1.sum() / self.idx_base)
        edu, hl = m.get("education"), m.get("health")
        if edu is not None:
            edu["ptr_payroll"] = float(sum(edu["enrol"].values()) / max(Etot1[0], 1e-9))
        if hl is not None:
            hl["payroll_staff"] = float(Etot1[2])
        sh = f["E"].sum(axis=0) / max(f["E"].sum(), 1e-9)
        m["payroll"] = {"E": Etot1.copy(), "E_g": f["E"].copy(), "S": S.copy(), "V": np.maximum(S - Etot1, 0.0), "vac_rate": float(np.maximum(S - Etot1, 0.0).sum() / max(S.sum(), 1e-9)),
                        "hires": new.sum(axis=1), "attr": A.sum(axis=1), "room": room, "bill": bill_c, "W_pub": wage, "idx": idx, "pensioners": f["pen"].copy(), "nca": f["U"].copy(),
                        "group_share": sh, "posts_total": float(Etot1.sum()), "stair": f["stair"], "pen_bill_held": float(f["pen"].sum() * float(L("payroll.pen_ratio")) * float((self.w0 * 1.0).mean()) * f["stair"])}
