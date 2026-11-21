"""demography_core (slice): choice V3-20: the population grid is stepped by crude vital rates held at their 1961 values with linear trends (levers), not by
the legacy cohort-component kernel. Ageing moves 1/60 of each 5-year band up each month; births go to the fertile women (bands 15-44) of each
taluk x settlement x community cell; deaths follow a fixed age profile scaled to the crude rate. The cells' persons follow."""
from __future__ import annotations

import numpy as np

MORT_W = np.array([3.0, 0.5, 0.3, 0.3, 0.4, 0.5, 0.7, 0.9, 1.1, 1.5, 2.0, 2.8, 4.0, 5.5, 7.5, 10.0, 13.0, 16.0, 20.0, 25.0, 30.0])
FERT = np.zeros(21); FERT[3:9] = [0.9, 2.5, 2.6, 2.0, 1.3, 0.4]


class Demography:
    name = "demography_core"

    def calibrate(self, sim) -> None:
        s, cal = sim.state, sim.state.cal
        pop = s.pop.n.sum()
        avg = pop - 0.5 * (s.pop.births_ytd - s.pop.deaths_ytd)
        cal["cbr0"] = s.pop.births_ytd / avg * 1000.0
        cal["cdr0"] = s.pop.deaths_ytd / avg * 1000.0
        cal["pop_w"] = s.cells.cs.copy()

    def step(self, sim) -> None:
        s, cal, m = sim.state, sim.state.cal, sim.m
        n = sim.n_month()
        n_arr = s.pop.n
        tot = n_arr.sum()
        cbr = cal["cbr0"] + float(sim.L("demog.cbr_trend")) * n / 12.0
        cdr = cal["cdr0"] + float(sim.L("demog.cdr_trend")) * n / 12.0
        births = cbr / 1000.0 / 12.0 * tot
        deaths = cdr / 1000.0 / 12.0 * tot
        # ageing
        move = n_arr / 60.0
        move[:, :, -1] = 0.0
        n_arr = n_arr - move
        n_arr[:, :, 1:] += move[:, :, :-1]
        # deaths
        w = n_arr * MORT_W[None, None, :, None, None]
        n_arr = n_arr - w * (deaths / max(w.sum(), 1e-9))
        # births
        wm = (n_arr[:, :, :, 1, :] * FERT[None, None, :, None]).sum(axis=2)           # women by slot x settlement x community
        wm = wm / max(wm.sum(), 1e-9)
        n_arr[:, :, 0, 0, :] += births * 0.512 * wm
        n_arr[:, :, 0, 1, :] += births * 0.488 * wm
        s.pop.n = n_arr
        s.pop.births_ytd += births
        s.pop.deaths_ytd += deaths
        n_slot = n_arr.sum(axis=(2, 3))
        n3 = np.zeros(s.cells.persons.shape[:3])
        for d in range(5):
            n3[d] = n_slot[s.pop.div_of_slot == d].sum(axis=0)
        s.cells.persons = n3[..., None] * s.cells.cs
        m["births"], m["deaths"] = births, deaths
