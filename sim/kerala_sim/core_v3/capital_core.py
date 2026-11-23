"""capital_core (V3-268; growth build B1, Neon F rank 1): the sector capital stock, its work-in-progress gestation pipeline, and
capacity as A x M x K / (12 nu). Runs after finance.post (the month's investment is decided, financed and posted); production reads
the capacity it leaves for the next month.

Why: in Core v3 no investment built capacity (`prod.cap_pull` pinned the supply-led sectors to the legacy kernel and
`capacity.accelerator` let the demand-led sectors follow their own output), so the Plan, FDI, credit and investment levers did nothing
to growth (audit `collab/core-v3/GROWTH-AUDIT-2026-11-23.md`, faults G1 and G4).

Switch `cap.v2.on` (1). Off (0): the old capacity step in market_trade.DemandCore runs and this core returns immediately, bit-identical.

The monthly model, sectors s in 0..12 except 11 (public administration, payroll-led):
  destination investment  I_s = private I_s^priv (the households' investment split by destination share s_s) + Plan completions to
                          productive sectors + opened named works + FDI completed capital + term-credit-funded investment (credit.term.on;
                          the realised I_s is set by the B2 block in finance._credit)
  destination share       s_s = s0_s exp(g_pi (pi_s/pi_s0 - 1) + g_u (u_s/uref_s - 1)), normalised; s0 = the cutover capital shares
  WIP (private and aid)   W_s += I_s - W_s/tau_s, completions W_s/tau_s (Plan, works and FDI arrive already completed)
  capital                 K_s = (1 - dep_s/12) K_s + completions_s + wedge_s
  capacity                cap_s = A_s M_s K_s / (12 nu_s), M_s = m["infra_M"][s] (V3-271; 1.0 at the cutover)

Neutral cutover: K0_s = 12 nu_s cap0_s; W0_s = tau_s I0_s; the opening capacity growth g_s is frozen once (supply-led 0-5: the older
kernel's 1961 rate, `prod_gm` of prod_core; demand-led 6,7,8,9,10,12: the 1961 real value-added growth of the same kernel cache, there
being no 1961 sector growth in `state.marks`), and a constant real wedge (own-account investment not recorded) is back-solved so that at
1961 levers (completions0 + wedge - dep K0/12)/K0 = g_s/12. Where that wedge would be negative, the wedge is 0 and A_s drifts at a
back-solved constant rate instead. Under `crop_on` sectors 0-2 keep the crop layer's capacity and only their processing capital enters,
with weight `cap.crop_proc` (0.2).

FDI: the month's completed export-class capital in sector 7 is converted at `cap.icor_ftz`, and its output is exported with
`cap.fdi_x` (the export-zone line, applied in market_trade). The labour-militancy drag `m["inv_drag"]` scales private investment.

Publishes m["K"] (13, real lakh), m["cap_v2"] and m["cap_I"] (gross investment by source)."""
from __future__ import annotations

import numpy as np

SUPPLY = np.array([0, 1, 2, 3, 4, 5])
DEMAND = np.array([6, 7, 8, 9, 10, 12])
PAE = 11            # public administration: payroll-led, no capital block
CROP = np.array([0, 1, 2])
Z13 = np.zeros(13)


class CapitalCore:
    name = "capital_core"

    # ------------------------------------------------------------------ cutover
    def calibrate(self, sim) -> None:
        s, cal, h = sim.state, sim.state.cal, sim.state.hist
        self.on = float(sim.L("cap.v2.on", sim.cut)) > 0
        cal["cap_on"] = self.on
        if not self.on:
            return
        sec = s.sec
        cut = sim.cut
        nu = np.asarray(sim.L("cap.icor", cut), float)
        tau = np.asarray(sim.L("cap.lag", cut), float)
        dep = np.asarray(sim.L("cap.dep", cut), float)
        cap0 = np.asarray(sec.cap, float).copy()
        K0 = 12.0 * nu * cap0
        K0[PAE] = 0.0
        tot = float(K0.sum())
        s0 = K0 / max(tot, 1e-12)
        # the private real investment at the cutover, split by destination share; Plan completions arrive completed
        p0 = np.maximum(np.asarray(sec.price, float), 1e-9)
        a_i = np.asarray(cal["alloc_i"], float)
        a_p = np.asarray(cal["alloc_p"], float)
        I_real0 = float(cal["I_hh0"]) / max(float((a_i * p0).sum()), 1e-9)
        I_priv0 = I_real0 * s0
        plan0 = float(cal["Plan0"]) * a_p
        compl0 = I_priv0 + plan0
        compl0[PAE] = 0.0
        # the opening capacity growth g_s (a year), frozen once
        g = np.zeros(13)
        try:
            from .prod_core import load_prod
            d = load_prod(cut)
            va1 = np.asarray(d["va_1961"], float)
            va0 = np.asarray(d["va_1960"], float)
            grow = va1 / np.maximum(va0, 1e-9) - 1.0
            g[SUPPLY] = np.clip(grow[SUPPLY], -0.20, 0.20)                  # the older kernel's 1961 sector rate (h["prod_gm"])
            # the demand-led sectors follow economy-wide demand through the accelerator, whose opening rate is the kernel's 1961 economy-wide growth;
            # the sectors' own 1961 rates are one-year spikes (construction 16.9 percent), not a trend
            g_eco = float(va1.sum() / max(va0.sum(), 1e-9) - 1.0)
            g[DEMAND] = float(np.clip(g_eco, -0.05, 0.10))
        except Exception:                                                   # no kernel cache: hold the cutover capacity (a documented fallback)
            g[:] = 0.0
        crop_on = bool(cal.get("crop_on"))
        wedge = np.zeros(13)
        arate = np.zeros(13)
        for j in range(13):
            if K0[j] <= 0.0:
                continue
            target = g[j] / 12.0
            base = (compl0[j] - dep[j] * K0[j] / 12.0) / K0[j]
            if crop_on and j in CROP:                                       # the crop layer's capacity stands; only the processing factor acts
                continue
            w = target * K0[j] + dep[j] * K0[j] / 12.0 - compl0[j]
            if w > 0.0:
                wedge[j] = w
            else:
                arate[j] = target - base
        out0 = np.maximum(np.asarray(sec.output, float), 1e-9)
        pi0 = np.asarray(sec.surplus, float) / out0
        c = {"nu": nu, "tau": np.maximum(tau, 1e-9), "dep": np.minimum(dep, 0.95), "cap0": cap0, "K0": K0, "s0": s0, "wedge": wedge, "arate": arate,
             "I0": I_priv0, "g": g, "pi0": pi0, "plan0": plan0}
        cal["cap"] = c
        h["K"] = K0.copy()
        h["capA"] = np.ones(13)
        h["capW"] = c["tau"] * I_priv0
        h["cap_formula"] = cap0.copy()
        h["fdiK_prev"] = np.zeros(13)
        h["cap_I_hist"] = []
        h["cap_q_hist"] = []
        if "L_term" not in h:                                               # B2: the loan stock split (working capital, term)
            h["L_term"] = np.zeros(13)
        if "L_wc" not in h:
            h["L_wc"] = sim.ledger.p("bank", "loans")

    # ------------------------------------------------------------------ the private investment split
    def shares(self, sim) -> np.ndarray:
        """The destination shares of private investment this month, s_s = s0_s exp(g_pi (pi_s/pi_s0 - 1) + g_u (u_s - 1)), normalised (cached in m)."""
        s, cal, h, m = sim.state, sim.state.cal, sim.state.hist, sim.m
        if "cap_w" in m:
            return m["cap_w"]
        c, sec = cal["cap"], s.sec
        out = np.maximum(np.asarray(sec.output, float), 1e-9)
        pi = np.asarray(sec.surplus, float) / out
        rel = np.clip(pi / np.maximum(c["pi0"], 1e-9) - 1.0, -1.0, 2.0)
        qsa = np.asarray(h.get("q_sa_ema", cal["n0"]), float)                # V3-90: the deseasonalised output EMA against normal utilisation (1.0 at the cutover)
        u = np.clip(qsa / np.maximum(np.asarray(sec.cap, float) * np.asarray(cal["uref"], float), 1e-9) - 1.0, -1.0, 1.0)
        sm = float(sim.L("cap.u_smooth"))
        if sm > 1.0:                                                          # V3-277 (Neon G2): investors read a year of utilisation, not this month's
            h["cap_u_ema"] = np.asarray(h.get("cap_u_ema", np.zeros(13)), float) + (u - np.asarray(h.get("cap_u_ema", np.zeros(13)), float)) / sm
            u = h["cap_u_ema"]
        w = c["s0"] * np.exp(float(sim.L("cap.g_pi")) * rel + float(sim.L("cap.g_u")) * u)
        gd = float(sim.L("cap.dest_gamma_dir"))
        if gd != 0.0:                                                         # V3-277: directed credit steers where investment goes, not only who gets the loans
            w = w * np.maximum(np.asarray(sim.L("bank.directed"), float), 1e-9) ** gd
        w = np.where(c["K0"] > 0.0, w, 0.0)
        w = w / max(float(w.sum()), 1e-12)
        m["cap_w"] = w
        return w

    # ------------------------------------------------------------------ B2: term credit for the part of desired investment own funds do not cover
    def term(self, sim, want: float) -> float:
        """V3-269 (credit.term.on): allocate this month's term credit against `want` (nominal lakh, the desired investment above own funds;
        households._kaleckian). The room is last month's (finance._credit sets h["term_avail"]); each sector asks want x its destination share,
        capped by leverage L_term_s <= lev_max x K_s; when the asks exceed the room they are rationed by bank.directed x ask. Returns the
        nominal term-funded investment; finance posts the loans and the repayments."""
        s, cal, h, m = sim.state, sim.state.cal, sim.state.hist, sim.m
        w = self.shares(sim)
        pI = max(float((np.asarray(cal["alloc_i"], float) * np.maximum(np.asarray(m["p"], float), 1e-9)).sum()), 1e-9)
        Lterm = np.asarray(h.get("L_term", Z13), float)
        K = np.asarray(h.get("K", Z13), float)
        room = np.maximum(0.0, float(sim.L("credit.term.lev_max")) * K * pI - Lterm)
        G = np.minimum(want * w, room)
        avail = float(h.get("term_avail", 0.0))
        if float(G.sum()) > avail:
            wd = np.asarray(sim.L("bank.directed"), float) * G
            dL = np.minimum(G, wd / max(float(wd.sum()), 1e-12) * avail)
            left = avail - float(dL.sum())                                   # a second pass: what the capped sectors leave goes to the others by ask
            if left > 1e-12:
                more = G - dL
                dL = dL + np.minimum(more, more / max(float(more.sum()), 1e-12) * left)
        else:
            dL = G
        h["term_dL"] = dL
        m["credit_term"] = {"want": float(want), "ask": float(G.sum()), "avail": avail, "gap": float(want - dL.sum()), "bind": bool(float(G.sum()) > avail + 1e-9),
                            "dL": dL.copy(), "L_term": Lterm.copy()}
        return float(dL.sum())

    # ------------------------------------------------------------------ the month
    def step(self, sim) -> None:
        if not self.on:
            return
        s, cal, h, m = sim.state, sim.state.cal, sim.state.hist, sim.m
        sec = s.sec
        c = cal["cap"]
        nu, tau, dep, K0 = c["nu"], c["tau"], c["dep"], c["K0"]
        pI = max(float((np.asarray(cal["alloc_i"], float) * np.maximum(np.asarray(m["p"], float), 1e-9)).sum()), 1e-9)
        I_priv = float(m.get("I_hh", 0.0)) / pI * self.shares(sim)              # own-funded private investment by destination (real)
        if m.get("I_term", 0.0) > 0.0:                                         # V3-269: the term-funded part, by the sector that borrowed it
            I_priv = I_priv + np.asarray(h.get("term_dL", Z13), float) / pI
        if "inv_drag" in m:                                                    # V3-68: the militancy reputation drags investment (it buys less capital), not the stock
            I_priv = I_priv * float(m["inv_drag"])
        # ---- capacity damage carried in during the month (hazards cut sec.cap): move it into K
        prev = np.asarray(h.get("cap_formula", c["cap0"]), float)
        dmg = np.where(prev > 1e-9, np.asarray(sec.cap, float) / np.maximum(prev, 1e-9), 1.0)
        dmg = np.clip(dmg, 0.0, 5.0)
        K = np.asarray(h["K"], float) * dmg
        A = np.asarray(h["capA"], float)
        W = np.asarray(h["capW"], float)
        # ---- arrivals already completed
        arrival = np.zeros(13)
        quality = float(m.get("plan_quality", 1.0))
        share_infra = float(sim.L("infra.plan_share")) if "infra" in m else 0.0
        cj = m.get("gate_compl_j")
        if cj is None and float(sim.L("gate.on")) <= 0:                     # the gate off: the Plan's spending is a flow that still builds capital
            px8 = max(float(np.asarray(m["p"], np.float64)[8]), 1e-9)
            cj = {j: float(m.get("Plan", 0.0)) * float(np.asarray(cal["alloc_p"], float)[j]) / px8 for j in range(13)}
        for j, w in (cj or {}).items():
            j = int(j)
            if j == PAE:
                continue
            f = (1.0 - share_infra) if j in (8, 9) else 1.0
            arrival[j] += float(w) * f * quality
        wk = m.get("works", {}).get("d_cap")
        if wk is not None and float(sim.L("works.on")) > 0:                  # the named works' opened capacity, as capital
            arrival[7] += 12.0 * nu[7] * float(wk)
        fdi_k = np.asarray(m.get("fdi", {}).get("K", Z13), float)            # FDI completed capital: the month's increase
        ex = np.asarray(sim.L("fdi.export_class"), float) > 0 if float(sim.L("fdi.endo.on")) > 0 else np.zeros(13, bool)
        dKf = np.maximum(0.0, fdi_k - np.asarray(h.get("fdiK_prev", Z13), float))
        if dKf.any():
            scale = np.where(ex & (np.arange(13) == 7), nu[7] / max(float(sim.L("cap.icor_ftz")), 1e-9), 1.0)
            arrival += dKf * scale
        h["fdiK_prev"] = fdi_k.copy()
        # ---- the WIP pipeline (private and aid) and the capital stock
        comp = W / tau
        W = W + I_priv - comp
        wedge = np.asarray(c["wedge"], float)
        K = (1.0 - dep / 12.0) * K + comp + arrival + wedge
        K[PAE] = 0.0
        A = A * np.exp(np.asarray(c["arate"], float))
        grid = np.asarray(m["infra_M"], float) if "infra_M" in m else np.ones(13)
        capf = np.zeros(13)
        ok = nu > 0.0
        capf[ok] = A[ok] * grid[ok] * K[ok] / (12.0 * nu[ok])
        crop_on = bool(cal.get("crop_on"))
        if crop_on:                                                          # the crop layer's capacity stands; the processing capital acts with weight crop_proc
            a = float(sim.L("cap.crop_proc"))
            for j in CROP:
                if K0[j] > 0.0:
                    capf[j] = c["cap0"][j] * float(np.maximum(K[j] / K0[j], 1e-9)) ** a * grid[j]
                else:
                    capf[j] = c["cap0"][j]
        capf[PAE] = float(sec.cap[PAE])
        sec.cap = capf
        h["K"], h["capA"], h["capW"] = K, A, W
        h["cap_formula"] = capf.copy()
        # ---- published: the capital stock, the block's own record, and gross investment for the ICOR
        I_gross = I_priv + arrival + wedge
        m["K"] = K.copy()
        m["cap_I"] = {"priv": I_priv, "arrive": arrival, "wedge": wedge, "gross": I_gross}
        h.setdefault("cap_I_hist", []).append(float(I_gross.sum()))
        h.setdefault("cap_q_hist", []).append(float(np.asarray(m.get("q", np.zeros(13)), float).sum()))
        del h["cap_I_hist"][:-13]
        del h["cap_q_hist"][:-13]
        ic0 = 0.0
        if len(h["cap_I_hist"]) >= 2:
            g_q = h["cap_q_hist"][-1] - h["cap_q_hist"][0]
            ic0 = float(np.sum(h["cap_I_hist"])) / g_q if g_q > 1e-9 else 0.0
        m["cap_v2"] = {"I_dest": I_priv.copy(), "wedge": wedge.copy(), "icor_real": ic0, "g": c["g"].copy()}
