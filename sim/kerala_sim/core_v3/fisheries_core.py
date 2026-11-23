"""fisheries (V3-259, round 12; Neon section 6; Hydrogen item 6): three Schaefer stocks (pelagic, demersal, prawns), three fleets (country craft, motorised boats, trawlers), a monsoon trawl ban,
a cold chain that caps frozen-prawn exports, and trawler-country clashes.
Switch `fish.on` (1). Off: nothing computed reaches another core; the fisheries sector follows its capacity as before; bit-identical.
Stocks X_g in units of the carrying capacity K_g, X(t+1) = clip(X + r_g/12 X (1 - X) - sum_f H_fg, 0.05, 1.2); catch H_fg = q_fg V_f d_f(m) u_fg X_g, capped at the stock's harvest ceiling `fish.hbar` x X_g
(shared by effort). q_fg is solved at the cutover from the catch shares (`fish.share0`) and the cutover landings (`fish.landings0`, Hydrogen item 6: 344.7 thousand tonnes in 1960). Fleets: dV_f = (iota_f
max(0, pi_f - r_fin) V_f + S_f - delta_f V_f)/12, pi_f = pi0_f x CPUE_f/CPUE_f0 + the dated subsidy rate. Effort days fall in the monsoon (June-August) for country and motorised craft; the trawlers' days are x (1 - ban(m)),
ban(m) = `fisheries.ban_days`/92 in June-August (a dated policy lever, default 0: the real Kerala ban came in 1988). Cold chain C: dC = (iota_c max(0, util - 0.85) C + public capex - delta_c C)/12; prawn exports
Qexp = min(theta x prawn catch, C); the surplus is sold at home.
No double count (BRIEF section 14 point 5): a twin run of the same stocks with the fleets held at the cutover size x the sector's capacity growth, no ban and no cold-chain cap is the reference path; the sector's output
and exports are multiplied by catch / reference catch (1.0 at the cutover): m["fish_vol"] (production, supply-led sector 4) and the prawn cap in xs_mult[4].
Clashes: lambda = kappa (V_t / V_t0) max(0, 1 - CPUE_country / CPUE_0)(1 - 0.5 ban), published for justice (expected value in a plain run, Poisson in an ensemble on sim.rng("fisheries")).
HELD: the environment link (prawn_est: the multiplier is 1), hazards' rough-sea days, diesel and the world frozen-prawn price, the fiscal subsidy lines (the subsidy only raises the fleets' returns), coastal crew income, politics."""
from __future__ import annotations

import numpy as np

from .common import BoundedStock

G = ("pelagic", "demersal", "prawns")
F = ("country", "motorised", "trawler")
SEC = 4


class _Water:
    """One set of stocks and fleets (the actual or the reference path)."""

    def __init__(self, X, V):
        self.X = np.array(X, float)
        self.V = np.array(V, float)


class FisheriesCore:
    name = "fisheries_core"

    def calibrate(self, sim) -> None:
        L = lambda k: sim.L(k, sim.cut)
        X0 = np.asarray(L("fish.x0"), float)
        V0 = np.asarray(L("fish.v0"), float)
        self.V0 = V0
        self.u = np.asarray(L("fish.u"), float)                                           # fleet x group targeting
        sh = np.asarray(L("fish.share0"), float)                                          # catch share by fleet x group (rows fleets)
        grp = np.asarray(L("fish.group_share0"), float)
        land = float(L("fish.landings0")) / 12.0
        d0 = np.asarray(L("fish.days"), float)
        self.d0 = d0
        H0 = land * grp[None, :] * sh / sh.sum(axis=0, keepdims=True)                    # tonnes a month by fleet x group at the cutover (annual-mean season)
        self.H0 = H0
        self.q = H0 / np.maximum(V0[:, None] * d0[:, None] * self.u * X0[None, :] * self.season_mean(L), 1e-9)       # a fleet of zero vessels catches nothing
        self.r = np.asarray(L("fish.r"), float)
        self.K = H0.sum(axis=0) * 12.0 / (self.r * (1.0 - X0) * X0)                     # equilibrium at the cutover: the exploitation rate = r (1 - X0)
        self.act, self.ref = _Water(X0, V0), _Water(X0, V0)
        self.cap0 = None
        self.cpue0 = None
        self.C = BoundedStock(float(L("fish.cold0_x")) * float(H0[:, 2].sum()) * float(L("fish.theta")), 0.0)
        self.cold0 = self.C.s
        self.qexp0 = float(L("fish.theta")) * float(H0[:, 2].sum())
        sim.state.hist["fisheries"] = {}

    @staticmethod
    def season_mean(L) -> float:
        s = np.asarray(L("fish.season"), float)
        return float(s.mean())

    def _catch(self, w: _Water, month: int, ban: float, sim) -> np.ndarray:
        L = sim.L
        sea = np.asarray(L("fish.season"), float)[month - 1]
        mons = 1.0 if month in (6, 7, 8) else 0.0
        days = self.d0 * sea
        days = days * np.array([1.0, 1.0, 1.0 - ban * mons])
        E = w.V[:, None] * days[:, None] * self.u * self.q                                # catchability x effort, per unit stock
        raw = E * w.X[None, :]
        cap = float(L("fish.hbar")) * w.X * self.K                                            # a month's catch cannot exceed this share of the stock
        tot = raw.sum(axis=0)
        scale = np.where(tot > cap, cap / np.maximum(tot, 1e-12), 1.0)
        return raw * scale

    def step(self, sim) -> None:
        L, m, h = sim.L, sim.m, sim.state.hist
        if float(L("fish.on")) <= 0.0:
            return
        month = int(sim.state.label[5:7])
        cap = float(sim.state.sec.cap[SEC])
        if self.cap0 is None:
            self.cap0 = max(cap, 1e-9)
        ban = min(1.0, float(L("fisheries.ban_days")) / 92.0) if month in (6, 7, 8) else 0.0
        # reference fleets follow the sector's capacity; the actual fleets invest
        self.ref.V = self.V0 * cap / self.cap0
        Ha = self._catch(self.act, month, ban, sim)
        Hr = self._catch(self.ref, month, 0.0, sim)
        r_act = self.r * np.array([1.0, 1.0, float(m.get("env_prawn_est", 1.0))])                   # V3-260: the bund and the backwater prawn nursery (environment core; 1.0 when off)
        for w, H, rr_ in ((self.act, Ha, r_act), (self.ref, Hr, self.r)):
            w.X = np.clip(w.X + rr_ / 12.0 * w.X * (1.0 - w.X) - H.sum(axis=0) / self.K, 0.05, 1.2)         # Schaefer in units of K (catch in tonnes a month)
        cp = Ha / np.maximum(self.act.V[:, None] * self.d0[:, None] * np.maximum(self.u, 1e-9), 1e-9)
        cpue = cp.sum(axis=1)
        if self.cpue0 is None:
            self.cpue0 = np.maximum(cpue, 1e-12)
        rel = cpue / self.cpue0
        # fleets invest on their returns
        pi = np.asarray(L("fish.pi0"), float) * rel + np.asarray(L("fisheries.subsidy_rate"), float)
        iota = np.asarray(L("fish.iota"), float)
        dl = np.asarray(L("fish.delta"), float)
        rfin = float(L("fish.r_fin"))
        self.act.V = np.maximum(self.act.V + (iota * np.maximum(0.0, pi - rfin) - dl) * self.act.V / 12.0, 0.0)
        # cold chain and the prawn cap
        th = float(L("fish.theta"))
        prawn = float(Ha[:, 2].sum())
        qexp = min(th * prawn, self.C.s)
        util = th * prawn / max(self.C.s, 1e-9)
        self.C.step((float(L("fish.iota_c")) * max(0.0, util - 0.85) * self.C.s + float(L("fisheries.cold_capex")) * self.cold0) / 12.0, float(L("fish.delta_c")) * self.C.s / 12.0)
        qref = th * float(Hr[:, 2].sum())
        exp_mult = (qexp / self.qexp0) / max(qref / self.qexp0, 1e-9) if self.qexp0 > 0 else 1.0
        tot_a, tot_r = float(Ha.sum()), float(Hr.sum())
        vol = float(np.clip(tot_a / max(tot_r, 1e-12), 0.5, 1.5))
        m["fish_vol"] = vol
        xm = np.asarray(m.get("xs_mult", np.ones(13)), float).copy()
        xm[SEC] *= float(np.clip(exp_mult, 0.0, 1.5))
        if np.any(xm != 1.0):
            m["xs_mult"] = xm
        lam = float(L("fish.kappa_c")) * (self.act.V[2] / max(self.V0[2], 1e-9)) * max(0.0, 1.0 - float(rel[0])) * (1.0 - 0.5 * (ban > 0))
        if sim.shocks:
            k = float(sim.rng("fisheries").poisson(lam))
        else:
            k = lam
        m["fisheries"] = {"landings": Ha.sum(axis=1) * 12.0, "landings_ref": Hr.sum(axis=1) * 12.0, "total": tot_a * 12.0, "X": self.act.X.copy(), "Xref": self.ref.X.copy(), "V": self.act.V.copy(),
                          "cpue_rel": rel.copy(), "ban": ban, "trawl_catch": float(Ha[2].sum()), "prawn_catch": prawn * 12.0, "prawn_export": qexp * 12.0, "cold": self.C.s, "util": util,
                          "export_mult": exp_mult, "vol": vol, "clashes": k, "lambda": lam}
