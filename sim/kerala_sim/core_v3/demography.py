"""demography_core (slice): choice V3-20: the population grid is stepped by crude vital rates held at their 1961 values with linear trends (levers), not by
the legacy cohort-component kernel. Ageing moves 1/60 of each 5-year band up each month; births go to the fertile women (bands 15-44) of each
taluk x settlement x community cell; deaths follow a fixed age profile scaled to the crude rate. The cells' persons follow."""
from __future__ import annotations

import pickle
from pathlib import Path

import numpy as np
from .cuts import DEFAULT, cache

CACHE = Path(__file__).resolve().parents[2] / "core_v3_out" / "demog_1961-12.pkl"


def load_core(cut: str = DEFAULT):
    """The World demography engine cohort array (80 taluk slots x 3 settlements x 101 ages x 2 sexes x 5 communities) and its 1961-12 offsets, cached."""
    path = cache("demog", cut, CACHE)                                      # V3-73: keyed by the cut
    if not path.is_file():
        from .cuts import world as world_at
        dm = world_at(cut).by_key["demography"]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(pickle.dumps({"core": dm.core, "off": dm.off}, protocol=4))
    return pickle.loads(path.read_bytes())



class Demography:
    name = "demography_core"

    def calibrate(self, sim) -> None:
        s, cal = sim.state, sim.state.cal
        pop = s.pop.n.sum()
        avg = pop - 0.5 * (s.pop.births_ytd - s.pop.deaths_ytd)
        cal["cbr0"] = s.pop.births_ytd / avg * 1000.0
        cal["cdr0"] = s.pop.deaths_ytd / avg * 1000.0
        cal["pop_w"] = s.cells.cs.copy()
        self.cohort = float(sim.L("demog.cohort")) > 0.0
        if self.cohort:
            d = load_core(sim.cut)
            self.core, self.off = d["core"], d["off"]

    def step_cohort(self, sim) -> None:
        """V3-43: the legacy cohort-component kernel (kits.cohort) steps the single-age array with the 1961-12 offsets; v3 pop bands and cell persons follow."""
        from .export import _bands
        s, m = sim.state, sim.m
        mx, hf = m.get("health_mort"), m.get("health_fert")                  # V3-80: the health core's factors (present only while health.on = 1)
        off = self.off
        if hf is not None:
            from ..world.engines.demography import Offsets
            off = Offsets(self.off.mort, self.off.fert * np.asarray(hf, float)[:, None], self.off.scope)
        if mx is not None and m.get("health_mort_sex") is not None:           # V3-436 (A13): the sex-specific recalibration (health.recal_on): (4, 101) x (101, 2)
            mx = np.asarray(mx, float)[:, :, None] * np.asarray(m["health_mort_sex"], float)[None, :, :]
        out = self.core.step_full(off, mort_extra=mx)
        births, deaths = self.core.births_deaths(out)
        births, deaths = float(np.sum(births)), float(np.sum(deaths))
        s.pop.n = _bands(np.asarray(self.core.N, float))
        s.pop.births_ytd += births
        s.pop.deaths_ytd += deaths
        n_slot = self.core.N.sum(axis=(2, 3))
        n3 = np.zeros(s.cells.persons.shape[:3])
        for d in range(5):
            n3[d] = n_slot[s.pop.div_of_slot == d].sum(axis=0)
        s.cells.persons = n3[..., None] * s.cells.cs
        m["births"], m["deaths"] = births, deaths
        if float(sim.L("labour.age_part")) > 0.0:                          # V3-47: the labour force follows the age and sex structure (1961 Census participation by age)
            n = s.pop.n.sum(axis=(0, 1, 4))                                   # (21 bands, 2 sexes)
            if not hasattr(self, "_part"):
                grp = np.array([0] * 3 + [1] * 4 + [2] * 5 + [3] * 9)
                tab = np.array([[2.24, 1.87], [76.53, 32.64], [94.44, 37.33], [65.64, 14.79]]) / 100.0
                self._part = tab[grp]
                self._lf_ref = float((n * self._part).sum()), float(n.sum())
            lf = float((n * self._part).sum()) / self._lf_ref[0]
            m["lf_age_adj"] = lf / (float(n.sum()) / self._lf_ref[1])

    def apply_extra_deaths(self, sim, dd) -> float:
        """V3-245: persons removed (or, if negative, kept) by a disaster's deviation from the baseline, by division (5), spread over the division's population
        pro rata to age, sex, settlement and community (GUESS: a flood or slide kills across the age range). Returns the persons applied."""
        s, m = sim.state, sim.m
        dd = np.asarray(dd, float)
        lim = float(sim.L("hazard.deaths.max_share"))
        done = 0.0
        if getattr(self, "cohort", False):
            from .export import _bands
            N = self.core.N
            for d in range(5):
                sl = s.pop.div_of_slot == d
                tot = float(N[sl].sum())
                if tot <= 0.0 or dd[d] == 0.0:
                    continue
                f = 1.0 - float(np.clip(dd[d] / tot, -lim, lim))
                N[sl] *= f
                done += tot * (1.0 - f)
            s.pop.n = _bands(np.asarray(N, float))
            n_slot = N.sum(axis=(2, 3))
        else:
            n_arr = s.pop.n
            for d in range(5):
                sl = s.pop.div_of_slot == d
                tot = float(n_arr[sl].sum())
                if tot <= 0.0 or dd[d] == 0.0:
                    continue
                f = 1.0 - float(np.clip(dd[d] / tot, -lim, lim))
                n_arr[sl] *= f
                done += tot * (1.0 - f)
            n_slot = n_arr.sum(axis=(2, 3))
        n3 = np.zeros(s.cells.persons.shape[:3])
        for d in range(5):
            n3[d] = n_slot[s.pop.div_of_slot == d].sum(axis=0)
        s.cells.persons = n3[..., None] * s.cells.cs
        s.pop.deaths_ytd += done
        m["deaths"] = m.get("deaths", 0.0) + done
        return done

    def add_array(self, sim, dN) -> None:
        """V3-248: add a change array dN (same shape as the cohort array, summing to zero for an internal move) to the cohort; bands, cells.persons and the cells' deposits and
        expected income follow: the people who leave a cell take the same share of its money with them, and the money released is shared among the cells that gain in
        proportion to the persons gained (so the money is conserved and the per-person level carries over)."""
        from .export import _bands
        s = sim.state
        c, h = s.cells, s.hist
        Pb = c.persons.copy()
        N = self.core.N
        N += dN
        np.maximum(N, 0.0, out=N)
        s.pop.n = _bands(np.asarray(N, float))
        n_slot = N.sum(axis=(2, 3))
        n3 = np.zeros(c.persons.shape[:3])
        for d in range(5):
            n3[d] = n_slot[s.pop.div_of_slot == d].sum(axis=0)
        c.persons = n3[..., None] * c.cs
        Pa = c.persons
        lose = np.where(Pb > 0, np.maximum(Pb - Pa, 0.0) / np.maximum(Pb, 1e-12), 0.0)
        gain = np.maximum(Pa - Pb, 0.0)
        gs = float(gain.sum())
        if gs > 0:
            for a in (c.deposits, h.get("Ye")):
                if a is None:
                    continue
                rel = a * lose
                a -= rel
                a += rel.sum() * gain / gs

    def repatriates(self, sim) -> float:
        """1965 builds A7: a twelfth of demo.repatriates.annual joins the population (by taluk or division weights; within a taluk its own
        settlement, age, sex and community mix) and the families' grant goes to hist repat_lakh (read into acts_spend). Returns persons."""
        L, s, h = sim.levers, sim.state, sim.state.hist
        if "demo.repatriates.annual" not in L.t:
            return 0.0
        add = float(sim.L("demo.repatriates.annual")) / 12.0
        if add <= 0.0:
            if h.get("repat_lakh"):
                h["repat_lakh"] = 0.0
            return 0.0
        N = np.asarray(self.core.N, float) if getattr(self, "cohort", False) else s.pop.n
        slot = N.sum(axis=(1, 2, 3, 4))
        tw, dw = sim.L("demo.repatriates.taluk_w") or {}, sim.L("demo.repatriates.division_w") or []
        if tw:
            from .urban_data import UrbanGeo
            by = {k.lower(): i for k, i in UrbanGeo().by_name.items()}
            w = np.zeros(len(slot))
            for name, x in tw.items():
                if name.lower() not in by or slot[by[name.lower()]] <= 0.0:
                    raise ValueError(f"demo.repatriates.taluk_w: unknown or empty taluk {name!r}")
                w[by[name.lower()]] = float(x)
        elif len(dw):
            w = np.zeros(len(slot))
            for d in range(5):
                sl = s.pop.div_of_slot == d
                w[sl] = float(dw[d]) * slot[sl] / max(float(slot[sl].sum()), 1e-9)
        else:
            w = slot.copy()
        if w.sum() <= 0.0:
            raise ValueError("demo.repatriates weights sum to nothing")
        dN = N * (add * w / w.sum() / np.maximum(slot, 1e-9)).reshape((-1,) + (1,) * (N.ndim - 1))
        if getattr(self, "cohort", False):
            self.add_array(sim, dN)                                          # they bring no deposits
        else:
            s.pop.n = s.pop.n + dN
            n_slot = s.pop.n.sum(axis=(2, 3))
            n3 = np.zeros(s.cells.persons.shape[:3])
            for d in range(5):
                n3[d] = n_slot[s.pop.div_of_slot == d].sum(axis=0)
            s.cells.persons = n3[..., None] * s.cells.cs
        h["repat_lakh"] = add / float(sim.L("demo.repatriates.family_size")) * float(sim.L("fiscal.repat_grant_rs")) / 1e5
        h["repat_persons"] = h.get("repat_persons", 0.0) + add
        sim.m["repatriates"] = add
        return add

    def step(self, sim) -> None:
        if getattr(self, "cohort", False):
            self.step_cohort(sim)
            self.repatriates(sim)
            return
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
        w = n_arr * np.array(sim.L("demog.mortality_profile"), float)[None, None, :, None, None]
        n_arr = n_arr - w * (deaths / max(w.sum(), 1e-9))
        # births
        wm = (n_arr[:, :, :, 1, :] * np.array(sim.L("demog.fertility_profile"), float)[None, None, :, None]).sum(axis=2)           # women by slot x settlement x community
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
        self.repatriates(sim)
