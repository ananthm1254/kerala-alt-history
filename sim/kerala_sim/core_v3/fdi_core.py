"""fdi_core (V3-253, round 12; design collab/core-v3/FDI-RESPONSE.md, Neon Prompt C, Neon's review points 4, 8, 9): foreign direct investment that responds to conditions.

Switch `fdi.endo.on` (1). Off: the V3-95 hand-set path (`fdi.lakh_pa`, `fdi.repat` x stock) runs as before, bit-identical.

Per sector i (13): a regional pool of export-oriented manufacturing FDI (US + Japan, `fdi.pool`, USD million a year, Hydrogen round 12 item 8) is split by a conditional logit
over Kerala and the six rivals (Malaysia, Singapore, Taiwan, South Korea, Ceylon, India). One sign convention: V = - bw ln RULC - bt tau_eff + be EXP + bz FTZ_eff - beq EQ
- bfx ln(REER/100) + binf ln INF - bL MIL/sd + bP POL + bA ln(1 + Kf/Kbar), the REER in the table's convention (higher = dearer = less attractive). Kerala's share is
s_i = Gamma x exp(V_K + c) / (exp(V_K + c) + sum_j exp(V_j)); Gamma = logistic(POL) x logistic(INF) x (1 - FX ban). The constant c is solved once at the cutover so that the
1962-65 commitments average `fdi.calib_target` (40 lakh a year = the V3-95 path, 0, 0, 80, 80) with Kerala's determinants frozen at the 1961 values; it is a derived
calibration constant (hist["fdi"]["c"]) and `fdi.const_adj` (dated, 0) is the scenario lever on top.
Pipeline (per sector, Neon B): commitments C -> backlog B -> disbursed D = gd B (the balance-of-payments inflow, "transfer:fdi") -> work in progress WIP -> completed capital Kf at gg;
cancellation chi on a jump in the militancy reputation or a fall in POL. Reinvested earnings RE go to WIP (no cash flow); the rest of the profit is remitted
("transfer:fdi_repat"). Footloose exit (export class only): DIVEST = kappa (RULC_K / ((1 + mu) min_j RULC_j) - 1)+ Kf, paid out in foreign exchange ("transfer:fdi_exit").
Only completed capital Kf enters the ownership layer (omega = Kf / sector capital value; V3-242 closed): WIP and the backlog are not owned.
Hysteresis (point 9): the reputation is N + R', R' the excess over the normal level N = `fdi.mil.normal` x (1 + band): up at `fdi.mil.up`, down at `fdi.mil.dn`; a stationary
stream at the normal level leaves it where it started.
Held (published in m["fdi"], nothing posted): the holiday's revenue cost, the zone's build cost through works, the backward-spillover TFP term (diffusion_core), the enclave sourcing share."""
from __future__ import annotations

import numpy as np

from .state import SECTORS

N = len(SECTORS)
YEARS = (1960.0, 1965.0, 1970.0, 1975.0, 1980.0, 1985.0)
RIVALS = ("malaysia", "singapore", "taiwan", "korea", "ceylon", "india")
LAKH_PER_USDM = 47.6                                   # Rs lakh per USD million at the 1961 peg (Rs 4.76 a dollar)
HOURS = 2000.0


def anchor(arr, t: float) -> float:
    return float(np.interp(t, YEARS, np.asarray(arr, float)))


def logistic(x: float, mid: float, k: float = 15.0) -> float:
    return 1.0 / (1.0 + np.exp(-np.clip(k * (x - mid), -40.0, 40.0)))


def tau_eff(stat: float, theta, months: float, rho: float, H: float = 120.0):
    """Present-value effective tax over an H-month horizon with a holiday of `months` for the eligible share theta (Neon A)."""
    h = min(max(months, 0.0), H)
    frac = (1.0 - (1.0 + rho) ** (-h)) / (1.0 - (1.0 + rho) ** (-H)) if h > 0 else 0.0
    return stat * (1.0 - np.asarray(theta, float) * frac)


def rep_step(Rx: float, S: float, normal: float, up: float, dn: float, band: float) -> float:
    """The reputation's excess over normal (point 9): x = unrest above normal x (1 + band); R' rises at `up` towards x, falls at `dn` when above x."""
    x = max(0.0, S - normal * (1.0 + band))
    return Rx + up * max(0.0, x - Rx) - dn * max(0.0, Rx - x)


def pipeline_step(st: dict, C, gd, gg, chi, delta, kdiv, RE=0.0):
    """One month of the pipeline for arrays (any shape). st holds B, WIP, K and the running totals; returns (disbursed, exit, completed). Pure arithmetic on st."""
    D = gd * st["B"]
    canc = chi * st["B"]
    st["B"] = st["B"] - D - canc + C
    comp = gg * st["WIP"]
    st["WIP"] = st["WIP"] - comp + D + RE
    K0 = st["K"]
    dep = delta * K0
    ex = np.minimum(kdiv * K0, K0 - dep)
    st["K"] = K0 - dep + comp - ex
    for k, v in (("cum_commit", C), ("cum_D", D), ("cum_RE", RE), ("cum_dep", dep), ("cum_exit", ex), ("cum_cancel", canc)):
        st[k] = st[k] + v
    return D, ex, comp


def new_pipe() -> dict:
    z = lambda: np.zeros(N)
    return {"B": z(), "WIP": z(), "K": z(), "cum_commit": z(), "cum_D": z(), "cum_RE": z(), "cum_dep": z(), "cum_exit": z(), "cum_cancel": z()}


class FdiCore:
    name = "fdi_core"

    # ------------------------------------------------------------------ levers
    def _cls(self, sim, pair) -> np.ndarray:
        e = np.asarray(sim.L("fdi.export_class"), float)
        p = np.asarray(pair, float)
        return e * p[0] + (1.0 - e) * p[1]

    def rival_V(self, sim, t: float, off: np.ndarray, label: str | None = None):
        """(6, 2) attractiveness of the rivals for the export and domestic classes at year-float t, and their unit labour costs (USD per unit), rival tax offsets applied."""
        L = lambda k: sim.L(k, label) if label else sim.L(k)
        b = {k: np.asarray(L("fdi.beta." + k), float) for k in ("bw", "bt", "be", "bz", "beq", "bfx", "binf", "bL", "bP", "bA")}
        rho, sd = float(L("fdi.rho_m")), float(L("fdi.mil.sd"))
        theta = np.asarray(L("fdi.hol.theta"), float)
        V, U = np.zeros((6, 2)), np.zeros(6)
        for j, nm in enumerate(RIVALS):
            r = L("fdi.rival." + nm)
            a = {k: anchor(v, t) for k, v in r.items() if isinstance(v, (list, tuple))}
            ulc = a["wage"] * HOURS / a["prod"]
            tau = tau_eff(max(0.0, a["tax"] - off[j]), theta, a["hol"], rho)
            ftz = (1.0 if t >= float(r["epz"]) else 0.0) * float(r["qadm"]) * (0.35 + 0.65 * float(r["ucurb"]))
            ftz_c = np.array([ftz, 0.0])
            for c in (0, 1):
                V[j, c] = (-b["bw"][c] * np.log(ulc) - b["bt"][c] * tau[c] + b["be"][c] * a["exp"] + b["bz"][c] * ftz_c[c] - b["beq"][c] * a["eq"]
                           - b["bfx"][c] * np.log(a["reer"] / 100.0) + b["binf"][c] * np.log(a["inf"]) - b["bL"][c] * a["strike"] / sd + b["bP"][c] * a["pol"] + b["bA"][c] * a["agg"])
            U[j] = ulc
        return V, U

    def kerala_V(self, sim, k: dict, label: str | None = None) -> np.ndarray:
        """Kerala's attractiveness by sector (without the constant) from the determinants dict k."""
        L = lambda x: sim.L(x, label) if label else sim.L(x)
        b = {x: self._cls(sim, np.asarray(L("fdi.beta." + x), float)) for x in ("bw", "bt", "be", "bz", "beq", "bfx", "binf", "bL", "bP", "bA")}
        sd = float(L("fdi.mil.sd"))
        return (-b["bw"] * np.log(k["rulc"]) - b["bt"] * k["tau"] + b["be"] * k["exp"] + b["bz"] * k["ftz"] - b["beq"] * k["eq"] - b["bfx"] * np.log(k["reer"] / 100.0)
                + b["binf"] * np.log(k["inf"]) - b["bL"] * k["mil"] / sd + b["bP"] * k["pol"] + b["bA"] * np.log1p(k["Kf"] / k["Kbar"]))

    # ------------------------------------------------------------------ calibration
    def calibrate(self, sim) -> None:
        s, cut = sim.state, sim.cut
        L = lambda k: sim.L(k, cut)
        sec = s.sec
        emp = np.maximum(np.asarray(sec.employment, float), 1.0)
        q0 = np.asarray(sec.output, float) / np.maximum(np.asarray(sec.price, float), 1e-9) / emp
        self.q_ok = np.isfinite(q0) & (q0 > 1e-9) & (np.asarray(sec.employment, float) >= 1.0)               # sectors with no output or workers at the cutover (IT, finance) keep a productivity index of 1
        self.q0 = np.where(self.q_ok, q0, 1.0)
        self.cap0 = np.asarray(sec.cap, float).copy()
        h = s.hist
        f = {"pipe": new_pipe(), "off": np.zeros(6), "pol_shock": 0.0, "rep_x": 0.0, "mil_prev": float(L("fdi.mil.normal")), "mil": float(L("fdi.mil.normal")), "inf": None,
             "mand0": None, "tauK": [], "c": 0.0, "pol_prev": float(L("fdi.pol")), "S": float(L("fdi.mil.normal")), "log": []}
        h["fdi"] = f
        self.Kbar_rel = np.asarray(L("fdi.kbar"), float)
        port0 = 1.0 / (1.0 + np.exp(float(L("fdi.port_kappa")) * (float(L("infra.port.u0")) - 0.85)))
        f["inf"] = float(max(min(1.0, port0), 0.05))
        k0 = self._terms(sim, cut=True)
        target = float(L("fdi.calib_target")) * 4.0                              # lakh over the four years 1962-65 (48 months)
        w = np.asarray(L("fdi.pool.sector"), float)
        t0 = float(cut[:4]) + (float(cut[5:7]) - 0.5) / 12.0

        cl = np.asarray(L("fdi.export_class"), float).astype(int)
        gate = float(logistic(k0["pol"], 0.35) * logistic(float(k0["inf"][0]), 0.30))
        months = []
        for mth in range(1, 49):
            t = t0 + mth / 12.0
            Vr, _ = self.rival_V(sim, t, np.zeros(6), cut)
            months.append((np.where(cl > 0, np.exp(Vr[:, 0]).sum(), np.exp(Vr[:, 1]).sum()), self.pool_lakh(sim, t, w, 1.0, cut)))
        Vk0 = self.kerala_V(sim, k0, cut)

        gd0 = self._cls(sim, L("fdi.gd"))

        def total(c: float) -> float:
            """Disbursements over the 48 months through the backlog (no cancellation: the frozen 1961 conditions), what V3-95's 0, 0, 80, 80 path is."""
            e = np.exp(Vk0 + c)
            B, tot = np.zeros(N), 0.0
            for den, pl in months:
                d = gd0 * B
                tot += float(d.sum())
                B = B - d + gate * e / (e + den) * pl
            return tot

        lo, hi = -60.0, 60.0
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if total(mid) < target:
                lo = mid
            else:
                hi = mid
        f["c"] = 0.5 * (lo + hi)
        f["calib"] = {"target_lakh_4y": target, "disbursed_lakh_4y": total(f["c"]), "c": f["c"]}

    def pool_lakh(self, sim, t: float, w, E: float, label: str | None = None):
        L = (lambda k: sim.L(k, label)) if label else sim.L
        p = L("fdi.pool")
        usd = anchor(p["us"], t) + anchor(p["jp"], t)
        return usd / 12.0 * LAKH_PER_USDM * float(E) * float(L("fdi.pool.scale")) * np.asarray(w, float)

    # ------------------------------------------------------------------ Kerala's determinants
    def _kval(self, sim, now: bool) -> np.ndarray:
        cap = np.asarray(sim.state.sec.cap, float) if now else self.cap0
        kv = float(sim.L("fdi.k_out")) * 12.0 * np.maximum(cap, 1e-9)
        return np.maximum(kv, float(sim.L("fdi.kval_floor")) * float(kv[kv > 1e-6].mean()))                   # a sector with no capacity at the cutover (IT, finance) is sized as a small sector

    def _terms(self, sim, cut: bool = False) -> dict:
        s, h, m = sim.state, sim.state.hist, sim.m
        lab = sim.cut if cut else None
        L = (lambda k: sim.L(k, lab)) if cut else sim.L
        f = h["fdi"]
        sec = s.sec
        ex = np.asarray(L("fdi.export_class"), float)
        if cut:
            wi, E, q_idx, rq = 1.0, 1.0, np.ones(N), 1.0
        else:
            wi = float(np.mean(h["wi"])) if np.ndim(h["wi"]) else float(h["wi"])
            E = float(m.get("E", 1.0))
            q_now = np.maximum(np.asarray(sec.output, float) / np.maximum(np.asarray(sec.price, float), 1e-9) / np.maximum(np.asarray(sec.employment, float), 1.0), 1e-12)
            q_idx = np.where(self.q_ok, np.clip(np.nan_to_num(q_now / self.q0, nan=1.0, posinf=5.0), 0.2, 5.0), 1.0)
            rq = float(h.get("rer_q", 1.0))
        ulc0 = float(L("fdi.k.wage_usd0")) * HOURS / float(L("fdi.k.prod0"))
        rulc = ulc0 * wi * (1.0 + float(L("fdi.s_emp"))) / (E * q_idx)
        theta = np.asarray(L("fdi.hol.theta"), float)
        tau_c = tau_eff(float(L("fdi.tax.stat")), theta, float(L("fdi.hol.months")), float(L("fdi.rho_m")))
        tau = np.where(ex > 0, tau_c[0], tau_c[1])
        capk = float(L("own.cap")) if float(L("own.on")) > 0 else 1.0
        eq = max(float(L("fdi.eq")), float(np.clip((1.0 - capk) / 0.6, 0.0, 1.0)))
        ftz_eff = float(L("fdi.ftz")) * float(L("fdi.ftz.qadm")) * (0.35 + 0.65 * float(L("fdi.ftz.ucurb")))
        mil = np.full(N, float(f["mil"]))
        if float(L("fdi.ftz")) > 0.0:                                                  # inside a zone the union curb offsets the strike reputation (general and port strikes still spill in: 0.3 weight)
            mil = np.where(ex > 0, mil * (0.3 + 0.7 * (1.0 - float(L("fdi.ftz.ucurb")))), mil)
        pol = float(np.clip(float(L("fdi.pol")) * (1.0 - f["pol_shock"]), 0.0, 1.0))
        if not cut and float(L("hartals.on")) > 0 and "hartals" in h:                    # the hartals core owns both unrest stocks when on (last month's)
            hz = h["hartals"]
            mil = np.where(ex > 0, hz["mil_ftz"], hz["mil"]) * np.ones(N)
            pol = float(np.clip(pol - float(L("fdi.risk_pol")) * float(hz["risk_rel"]) / 0.1, 0.0, 1.0))
        kval = self._kval(sim, not cut)
        Kf = np.zeros(N) if cut else f["pipe"]["K"]
        return {"rulc": rulc, "tau": tau, "exp": float(L("fdi.exp")), "ftz": np.where(ex > 0, ftz_eff, 0.0), "eq": eq,
                "reer": float(L("fdi.reer0")) / max(rq, 1e-6), "inf": np.full(N, float(f["inf"] if f["inf"] is not None else 0.8)), "mil": mil, "pol": pol,
                "Kf": Kf, "Kbar": (np.full(N, float(L("fdi.kbar_lakh"))) if float(L("fdi.kbar_lakh")) > 0.0 else self.Kbar_rel * kval), "kval": kval, "ex": ex}    # V3-280 (Neon G6): an absolute scale (lakh) so a big sector does not dilute the cluster pull

    # ------------------------------------------------------------------ the month (from finance.pre)
    def pre(self, sim) -> None:
        s, h, m = sim.state, sim.state.hist, sim.m
        f = h["fdi"]
        L = sim.L
        pipe = f["pipe"]
        label = s.label
        t = float(label[:4]) + (float(label[5:7]) - 0.5) / 12.0
        # politics: a low-compensation sale lowers POL, slow recovery
        f["pol_shock"] *= float(np.exp(-float(L("fdi.pol.recover"))))
        for row in (L("own.sale") or []) if float(L("own.on")) > 0 else []:
            if str(row.get("date")) == label:
                f["pol_shock"] = min(0.9, f["pol_shock"] + float(L("fdi.pol.sale_shock")) * float(np.clip(1.0 - float(row.get("mult", L("own.price_mult"))) / float(L("fdi.pol.mult_ok")), 0.0, 1.0)))
        k = self._terms(sim)
        ex = k["ex"] > 0
        cl = ex.astype(int)
        Vk = self.kerala_V(sim, k) + f["c"] + float(L("fdi.const_adj"))
        Vr, ulc_r = self.rival_V(sim, t, f["off"])
        den = np.exp(Vk) + np.where(ex, np.exp(Vr[:, 0]).sum(), np.exp(Vr[:, 1]).sum())
        gate = float(logistic(k["pol"], 0.35) * logistic(float(k["inf"][0]), 0.30)) * (1.0 - float(L("fdi.fxban")))
        share = gate * np.exp(Vk) / den
        E = float(m.get("E", 1.0))
        w = np.asarray(L("fdi.pool.sector"), float)
        C = share * self.pool_lakh(sim, t, w, E)
        gd, gg = self._cls(sim, L("fdi.gd")), self._cls(sim, L("fdi.gg"))
        delta = self._cls(sim, L("fdi.delta"))
        # cancellation: a jump in the reputation, a fall in POL
        dmil = max(0.0, f["mil"] - f["mil_prev"]) / float(L("fdi.mil.sd"))
        dpol = max(0.0, f["pol_prev"] - k["pol"]) / 0.1
        chi = np.clip(float(L("fdi.chi_mil")) * dmil + float(L("fdi.chi_pol")) * dpol, 0.0, 0.5) * np.ones(N)
        # footloose exit (export class)
        mu = float(L("fdi.exit.mu"))
        kappa = self._cls(sim, L("fdi.exit.kappa"))
        ratio = k["rulc"] / ((1.0 + mu) * float(ulc_r.min()))
        # the rivals' ULC is in USD per unit; Kerala's in the same units (E divides the rupee wage)
        kdiv = np.clip(kappa * np.maximum(0.0, ratio - 1.0), 0.0, float(L("fdi.exit.max")))
        # profit of the completed foreign capital and its split
        sur = np.maximum(np.asarray(s.sec.surplus, float), 0.0)
        omega = np.clip(pipe["K"] / np.maximum(k["kval"], 1e-9), 0.0, 1.0)
        payout = float(L("own.payout"))
        profit = payout * omega * sur
        Vbar = np.where(ex, np.log(np.exp(Vr[:, 0]).mean()), np.log(np.exp(Vr[:, 1]).mean()))
        r = np.clip(float(L("fdi.r0")) + float(L("fdi.psi1")) * (Vk - Vbar) - float(L("fdi.psi3")) * (1.0 - k["pol"]) - float(L("fdi.capctrl")) * float(L("fdi.psi4")), 0.0, 0.85)
        leak = np.where(ex & (k["ftz"] > 0) & (k["tau"] > float(L("fdi.tau_home"))), float(L("fdi.tp_leak")), 0.0)
        RE = r * profit
        REM = (1.0 - r) * profit + leak * profit
        D, EX, comp = pipeline_step(pipe, C, gd, gg, chi, delta, kdiv, RE)
        # tax competition: the rivals' offsets move towards Kerala's effective rate (export class) with a 12-month lag
        f["tauK"].append(float(k["tau"][int(np.argmax(ex))]))
        if len(f["tauK"]) > 13:
            tk = f["tauK"][-13]
            for j, nm in enumerate(RIVALS):
                a = L("fdi.rival." + nm)
                tab = anchor(a["tax"], t)
                f["off"][j] = float(np.clip(f["off"][j] + float(L("fdi.comp.phi")) * max(0.0, (tab - f["off"][j]) - tk), 0.0, float(L("fdi.comp.max"))))
        m["fdi_in"] = float(D.sum())
        m["fdi_repat"] = float(REM.sum())
        m["fdi_exit"] = float(EX.sum())
        m["fdi_endo"] = True
        m["fdi"] = {"C": C, "D": D, "K": pipe["K"].copy(), "WIP": pipe["WIP"].copy(), "B": pipe["B"].copy(), "omega": omega, "rem_i": REM, "RE": RE, "exit": EX, "share": share, "gate": gate,
                    "V_K": Vk, "mil": f["mil"], "pol": k["pol"], "inf": float(k["inf"][0]), "tau": k["tau"], "rulc": k["rulc"], "ratio": ratio, "chi": chi, "r": r,
                    "offsets": f["off"].copy(), "holiday_cost_held": float((profit * np.where(ex, float(L("fdi.tax.stat")) - k["tau"], 0.0)).sum()), "kf_total": float(pipe["K"].sum()), "wip_total": float(pipe["WIP"].sum()), "b_total": float(pipe["B"].sum())}
        f["mil_prev"], f["pol_prev"] = f["mil"], k["pol"]

    # ------------------------------------------------------------------ end of month: next month's reputation and infrastructure
    def after(self, sim) -> None:
        h, m = sim.state.hist, sim.m
        f = h.get("fdi")
        if f is None or float(sim.L("fdi.endo.on")) <= 0:
            return
        L = sim.L
        lab = m.get("labour")
        if lab is not None:
            md = float(lab["mandays_m"])
            if f["mand0"] is None:
                f["mand0"] = max(md, 1e-9)
            S = float(L("fdi.mil.normal")) * md / f["mand0"]
        else:
            S = float(L("fdi.mil.normal"))
        f["S"] = S
        if "hartals" not in h or float(L("hartals.on")) <= 0:
            f["rep_x"] = rep_step(f["rep_x"], S, float(L("fdi.mil.normal")), float(L("fdi.mil.up")), float(L("fdi.mil.dn")), float(L("fdi.mil.band")))
            f["mil"] = float(L("fdi.mil.normal")) + f["rep_x"]
        else:
            f["mil"] = float(h["hartals"]["mil"])
        inf = m.get("infra")
        if inf is not None:
            port = 1.0 / (1.0 + np.exp(float(L("fdi.port_kappa")) * (float(inf["port_util"]) - 0.85)))
            f["inf"] = float(max(min(float(inf["rho_ind"]), port), 0.05))
