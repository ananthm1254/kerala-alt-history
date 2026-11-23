"""world_prices (V3-257, round 12; Neon section 7 with review points 1 and 8 of NEW-CORES-R12; Hydrogen item 7): world prices that respond to Kerala's own supply.
Switch `wp.on` (1). Off: nothing changes (world_boundary's recorded paths and shocks stand), bit-identical.
Commodities (order cashew, pepper, coir, rubber). World price factor against the price the world boundary gives (recorded or drawn; 1.0 at the cutover):
    f_i = ((s0 qK + (1 - s0) QRref dev) / D)^(-1/eps_d),  D = [s0 qKref + (1 - s0) QRref] exp(-g_synth t)
qK is Kerala's export volume index (a 12-month mean: the world market clears on the year's flow, one bad month does not move the price; cashew and coir sectors: exports over the border price; pepper: crop.spice_idx x the quota; rubber: the plantations' rubber tonnes), qKref the reference
path (1 + gk_ref)^t, QRref the rivals' reference trend (1 + gk_ref + g_r_rel)^t (the rivals' faster growth is read from the falling Kerala share, Hydrogen item 7), so the baseline price is flat and
only Kerala's departure from the reference path (a duty, a quota, a devaluation, a crop shock) and the rivals' response to price move it. Rivals (Nerlove with gestation): dev -> entry x (Pbar(t - tau))^eps_s,
Pbar the 12-month mean price that ended tau months ago (coir 12, pepper 36, cashew 48, rubber 72), adjusting at the annual speed `wp.lam`. The price the core hands on is exogenous x f, clipped (`wp.clamp`).
Rubber is nearly a taker (Kerala 0.1 percent of world exports): the recorded path stays; the Kerala effect is of order 0.1 percent. The coir factor reprices the border of coconut_coir's coir part (no recorded series).
Duty (point 1): the sliding duty is read from m["export_duty_eff"] (pepper channel 1, cashew 3), no second duty: it trims Kerala's offered volume by (1 - duty)^`wp.kel`. A dated quota (`wp.quota`: share of the
exportable surplus released) scales the exports of the sector (cashew, coir) or of the pepper line, and so the world supply. No ledger lines: trade and fiscal carry the money.
Held: pepper's own physical supply response in crop_core (spice_idx is a lever), Kerala's coir volume is the whole coconut_coir sector, the export slide's value weights use the boundary price."""
from __future__ import annotations

import numpy as np

from .common import LagBuffer, nerlove

NAMES = ("cashew", "pepper", "coir", "rubber")
CH = {"cashew": 3, "pepper": 1, "rubber": 0}                    # world_boundary.PRICE_CHANNELS


class WorldPricesCore:
    name = "world_prices"

    def calibrate(self, sim) -> None:
        self.buf = [LagBuffer(96) for _ in NAMES]
        self.qbuf = [LagBuffer(12) for _ in NAMES]                           # the world clears on the year's flow: Kerala's volume is a 12-month mean
        self.dev = np.ones(4)
        self.q0 = None
        self.qk = np.ones(4)
        self.off = np.ones(4)
        sim.state.hist["wp"] = {"f": np.ones(4), "qk": np.ones(4), "dev": np.ones(4)}

    def step(self, sim) -> None:
        """Right after world.step: reprice cashew, pepper, rubber (channels) and coir (the border's coir part)."""
        L, cal, m = sim.L, sim.state.cal, sim.m
        if float(L("wp.on")) <= 0.0:
            return
        n = sim.n_month()
        t = max(n - 1, 0) / 12.0                                              # month 1 is the reference (qK = 1 there)
        s0 = np.asarray(L("wp.share0"), float)
        eps = np.asarray(L("wp.eps_d"), float)
        epss = np.asarray(L("wp.eps_s"), float)
        lag = np.asarray(L("wp.lag"), int)
        lam = np.asarray(L("wp.lam"), float)
        gk = np.asarray(L("wp.gk_ref"), float)
        gr = gk + np.asarray(L("wp.g_r_rel"), float)
        gs = np.asarray(L("wp.g_synth"), float)
        entry = np.asarray(L("wp.rival_entry"), float)
        lo, hi = (float(x) for x in L("wp.clamp"))
        wp = np.asarray(cal["world_price"], float).copy()
        exog = np.array([wp[CH["cashew"]], wp[CH["pepper"]], 1.0, wp[CH["rubber"]]])
        qkref = (1.0 + gk) ** t
        qrref = (1.0 + gr) ** t
        D = (s0 * qkref + (1.0 - s0) * qrref) * np.exp(-gs * t)
        for i in range(4):                                                      # rivals adjust to the price lagged by the gestation time
            pbar = self.buf[i].lagged_mean(int(lag[i]))
            self.dev[i] = nerlove(self.dev[i], entry[i] * pbar ** epss[i], float(lam[i]))
        supply = s0 * self.qk + (1.0 - s0) * qrref * self.dev
        f = np.clip((supply / D) ** (-1.0 / eps), lo, hi)
        if n <= 1:
            f = np.ones(4)                                                      # the cutover month is neutral
        final = exog * f
        for i in range(4):
            self.buf[i].push(final[i])
        for nm, c in CH.items():
            wp[c] = final[NAMES.index(nm)]
        cal["world_price"] = wp
        E = float(m["E"])
        for g, w in cal["export_channel_w"].items():
            cf = float(f[2]) if g == "coconut_coir" else 1.0
            m["border"][g] = (float(w @ wp) + (1.0 - float(w.sum())) * cf) * E
        sim.state.hist["wp"] = {"f": f.copy(), "qk": self.qk.copy(), "dev": self.dev.copy()}
        m["world_prices"] = {"f": f.copy(), "price": final.copy(), "qk": self.qk.copy(), "rival": qrref * self.dev, "share_k": s0 * self.qk / np.maximum(supply, 1e-9),
                             "dev": self.dev.copy(), "D": D, "offered": self.off.copy()}

    def quota(self, sim) -> None:
        """After support.step: the dated quota and the duty's trim on Kerala's offered volume (the duty is read from the sliding duty, not set here)."""
        L, m = sim.L, sim.m
        if float(L("wp.on")) <= 0.0:
            return
        q = np.asarray(L("wp.quota"), float)
        duty = np.asarray(m.get("export_duty_eff", np.zeros(5)), float)
        kel = float(L("wp.kel"))
        w1 = float(sim.state.cal["export_channel_w"]["plantations"][1])
        off = np.array([(1.0 - duty[3]) ** kel * q[0], (1.0 - duty[1]) ** kel * q[1], q[2], 1.0])
        mult = np.ones(13)
        mult[3], mult[2], mult[1] = off[0], off[2], 1.0 - w1 * (1.0 - off[1])
        if np.any(mult != 1.0):
            m["xs_mult"] = np.asarray(m.get("xs_mult", np.ones(13)), float) * mult
        self.off = off

    def after(self, sim) -> None:
        """End of month: Kerala's export volume indices for next month's price."""
        L, m = sim.L, sim.m
        if float(L("wp.on")) <= 0.0:
            return
        bd = np.asarray(m["bd"], float)
        X = np.asarray(m["X_s"], float)
        rub = float(m["crop"]["pl_tonnes"].get("rubber", 1.0)) if "crop" in m else 1.0
        vol = np.array([X[3] / bd[3], float(L("crop.spice_idx")) * float(self.off[1]), X[2] / bd[2], rub])
        if self.q0 is None:
            self.q0 = np.maximum(vol, 1e-12)
        for i in range(4):
            self.qbuf[i].push(float(vol[i] / self.q0[i]))
        self.qk = np.array([b.lagged_mean(0, 12) for b in self.qbuf])
