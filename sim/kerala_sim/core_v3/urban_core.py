"""urban_core (V3-204): a minimal urban REPORTER. It reports the urban population and urban share by taluk slot, by division (the dated slot lookup) and for the kingdom,
for the annual pages. It applies nothing to the economy (the agglomeration productivity term waits for the full urban core, Neon round 4 sections 2 and 4).
Urban people are the town and city settlements of the taluk population (the demography core's cohorts, state on the taluk slots), scaled once so the cutover share is the
1961 census share (lever urban.share_1961: Kerala 15.11 percent of 16.90 M and South Canara about 18 percent of 1.56 M, Neon round 4 section 8, 15.35 percent for the
kingdom), then moved by structural change: logit(u_k) = logit(u_k0) + urban.beta x ln(non-farm share of real output / its cutover value), a one-parameter version of Neon's
in-situ (non-farm) channel; the Harris-Todaro flows, the census-town tests, land and housing are held. Calibration check: beta is set so the kingdom share is about 16.2 percent
in 1971 (the census, 16.24 percent for Kerala). Reporters only: m["urban"] is published every month, the annual figures are the December values."""
from __future__ import annotations

import numpy as np

from ..world.crosswalk import slot_division


class UrbanCore:
    name = "urban_core"

    def calibrate(self, sim) -> None:
        n = np.asarray(sim.state.pop.n, float).sum(axis=(2, 3, 4))                 # (80, 3)
        tot = np.maximum(n.sum(axis=1), 1e-9)
        self.u0 = n[:, 1:].sum(axis=1) / tot
        target = float(sim.L("urban.share_1961"))
        self.kappa = target / max(float(n[:, 1:].sum() / n.sum()), 1e-12)
        self.agri = [int(i) for i in sim.L("urban.agri_sectors")]
        self.nf0 = {}
        self.div = slot_division(sim.cut_year)

    def _nonfarm(self, q, sim) -> float:
        if q is None:
            return 1.0
        q = np.asarray(q, float)
        a = float(q[self.agri].sum() / max(q.sum(), 1e-12))
        return 1.0 - a

    def step(self, sim) -> None:
        if float(sim.L("urban.on")) <= 0:
            return
        s, m = sim.state, sim.m
        n = np.asarray(s.pop.n, float).sum(axis=(2, 3, 4))
        tot = n.sum(axis=1)
        u = np.clip(self.kappa * n[:, 1:].sum(axis=1) / np.maximum(tot, 1e-9), 1e-6, 1 - 1e-6)
        mo = int(s.label[5:7])
        nf = self._nonfarm(m.get("q"), sim)
        ref = self.nf0.setdefault(mo, nf)                                          # the first year's mix of each calendar month is the reference (the season drops out)
        shift = float(sim.L("urban.beta")) * np.log(max(nf, 1e-9) / max(ref, 1e-9))
        lg = np.log(u / (1.0 - u)) + shift
        u = np.where(tot > 0, 1.0 / (1.0 + np.exp(-lg)), 0.0)
        up = u * tot
        d = np.asarray(self.div)
        by_div = {int(k): float(up[d == k].sum()) for k in range(5)}
        by_div_share = {int(k): float(up[d == k].sum() / max(tot[d == k].sum(), 1e-9)) for k in range(5)}
        m["urban"] = {"pop": float(up.sum()), "share": float(up.sum() / max(tot.sum(), 1e-9)), "taluk_pop": up, "taluk_share": u, "division_pop": by_div, "division_share": by_div_share,
                      "nonfarm_share": self._nonfarm(m.get("q"), sim)}
