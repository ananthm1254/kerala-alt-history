"""rer_core (V3-56, Neon round 2 section 2): the real exchange rate and the Dutch-disease channels.
Reported every month: q = e P*_T / P_NT (relative to the cutover; P_NT the cutover-output-weighted price of the non-tradable sectors 8-12, P*_T the world price index of imports)
and the tradable margin mu_T = surplus / output of the tradable sectors 0-7 (relative to the cutover value).
Channels (rer.on):
  exports        volume factor (q / q0)^eps_X on the exported share of output (market_trade, from last month's q);
  investment     the household investment demand moves from the tradable to the non-tradable sectors when mu_T falls below its cutover level:
                 tradable weight x max(0, mu_T - mu_min) / (mu_T0 - mu_min), the total unchanged;
  wages          relative sector wages: NT wages follow NT utilisation, tradable wages follow NT wages above psi-bar (spillover); the sector wage bill carries the relative wage;
  labour         employment composition moves at lambda_L towards L_s rel_s^sigma_L (total unchanged);
  remittances    the non-tradable share of remittance-financed spending (0.68 against 0.45), a deviation from the cutover remittance share (dormant before 1973).
Off by default (canon question for the user): the managed crawl of the rate (rer.crawl_on) and sterilisation of reserve inflows (rer.zeta)."""
from __future__ import annotations

import numpy as np

T_IDX = np.arange(0, 8)
NT_IDX = np.arange(8, 13)
PAE = 11


class RealRate:
    name = "rer_core"

    def calibrate(self, sim) -> None:
        s, cal, h = sim.state, sim.state.cal, sim.state.hist
        sec = s.sec
        out0 = np.maximum(sec.output.copy(), 1e-9)
        cal["rer"] = {"w_nt": out0[NT_IDX] / out0[NT_IDX].sum(), "mu0": float(sec.surplus[T_IDX].sum() / out0[T_IDX].sum())}
        h["rel"] = np.ones(13)
        h["rer_q"] = 1.0
        h["rer_f"] = 1.0
        h["E_crawl"] = 1.0
        h["P_NT_prev"] = 1.0
        h["g_realloc"] = np.ones(13)
        h["ster"] = 0.0

    def pre(self, sim) -> None:
        """After the world boundary: the managed crawl (off by default) acts on the rate the month's prices see."""
        h, m = sim.state.hist, sim.m
        lv = lambda k: float(sim.L(k))
        if lv("rer.crawl_on") > 0:
            pi_nt = h.get("pi_nt", 0.0)
            cover = h.get("cover_prev", lv("rer.res_target"))
            d = lv("rer.chi1") * (pi_nt - lv("rer.pi_star")) - lv("rer.chi2") * (cover - lv("rer.res_target"))
            h["E_crawl"] *= float(np.exp(np.clip(d, -lv("rer.band"), lv("rer.band"))))
        if h["E_crawl"] != 1.0:
            m["E"] = m["E"] * h["E_crawl"]
            m["border"] = {k: v * h["E_crawl"] for k, v in m["border"].items()}

    def post(self, sim) -> None:
        """After production: q, mu_T, relative wages, employment composition (used by next month's wages and demand)."""
        s, cal, h, m = sim.state, sim.state.cal, sim.state.hist, sim.m
        c = cal["rer"]
        sec = s.sec
        lv = lambda k: float(sim.L(k))
        on = lv("rer.on") > 0
        p = np.asarray(m["p"], float)
        P_NT = float((c["w_nt"] * p[NT_IDX]).sum())
        pi_nt = float(np.log(P_NT / h["P_NT_prev"]))
        h["pi_nt"], h["P_NT_prev"] = pi_nt, P_NT
        q_rer = float(m["E"] * m["import_world"] / P_NT)
        mu = float(m["surplus"][T_IDX].sum() / max(m["out"][T_IDX].sum(), 1e-9))
        h["rer_q"] = q_rer
        h["cover_prev"] = float(m.get("cover12", lv("rer.res_target")))
        mu_min = lv("rer.mu_min")
        f_T = max(0.0, mu - mu_min) / max(c["mu0"] - mu_min, 1e-9)
        h["rer_f"] = min(1.0, f_T) if on else 1.0
        if on:
            # relative wages: NT wages follow NT utilisation against the cutover; the tradable wage follows NT above psi-bar
            ut = np.asarray(sec.util, float) / np.maximum(cal["uref"], 1e-9)
            u_nt = float((c["w_nt"] * ut[NT_IDX]).sum())
            rel = h["rel"].copy()
            rel[NT_IDX] *= np.exp(lv("rer.omega_u") * (u_nt - 1.0))
            rel[PAE] = 1.0
            rel_nt = float((c["w_nt"] * rel[NT_IDX]).sum())
            gap = max(0.0, rel_nt / float(rel[T_IDX].mean()) - lv("rer.psi_bar"))
            rel[T_IDX] *= np.exp(lv("rer.omega_spill") * gap)
            h["rel"] = rel
            # employment composition (total unchanged)
            L = np.asarray(m["L_s"], float)
            f_star = rel ** lv("rer.sigma_L")
            f_star = f_star / float((L * f_star).sum() / max(L.sum(), 1e-9))
            g = h["g_realloc"] + lv("rer.lambda_L") * (f_star - h["g_realloc"])
            g[PAE] = 1.0
            g = g / float((L * g).sum() / max(L.sum(), 1e-9))
            h["g_realloc"] = g
            m["L_s"] = L * g
            sec.employment = m["L_s"]
        m["rer"] = {"q": q_rer, "mu_T": mu, "mu_T0": c["mu0"], "f_T": h["rer_f"], "P_NT": P_NT, "rel_nt": float(h["rel"][NT_IDX].mean()), "rel_t": float(h["rel"][T_IDX].mean()), "E_crawl": h["E_crawl"]}
