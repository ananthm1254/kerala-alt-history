"""The production layer by taluk (A-PD-32). Derived, not simulated, like econ's regions.py.

The kernel aggregates output, workers and real value added by division x good (out["q_dg"] etc., divisions in the
order Travancore, Cochin, Malabar, Canara, Islands = econ REGIONS5). Each division's figure for a good is shared
among the division's taluks by
    w[t, g] = persons_t x I[district(t), category(sector(g))] x cluster[g][district(t)]
normalised over the division's taluks (so taluks add back exactly to the division, every good). Persons and the
district intensity I come from econ.regions (A-EC4; a processing good can take another category, prod.yaml
taluk_category); the cluster factors from prod.yaml taluk_cluster.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..econ import regions
from .catalog import SECTORS, Catalog


class TalukMap:
    def __init__(self, cat: Catalog, par: dict, year: int, rmap: regions.RegionMap | None = None):
        self.rmap = rmap or regions.build(year)
        t = self.rmap.taluks
        self.taluks = t
        I = regions.district_intensity()
        cl = par.get("taluk_cluster") or {}
        tc = par.get("taluk_category") or {}
        pop = t["pop"].to_numpy(float)
        reg = t["region"].to_numpy()
        cats = sorted(set(regions.CATEGORY.values()))
        inten = {c: t.district.map(I[c]).fillna(1.0).to_numpy(float) for c in cats}
        w = np.zeros((len(t), cat.G))
        for g, name in enumerate(cat.goods):
            f = t.district.map(cl.get(name) or {}).fillna(1.0).to_numpy(float)
            w[:, g] = pop * inten[tc.get(name) or regions.CATEGORY[SECTORS[cat.sector_of[g]]]] * f
        self.share = np.zeros_like(w)
        for r in np.unique(reg):
            k = reg == r
            tot = w[k].sum(axis=0)
            self.share[k] = np.where(tot > 0, w[k] / np.where(tot > 0, tot, 1.0), 0.0)
        self.reg = reg
        self.cat = cat

    def downscale(self, x_dg: np.ndarray) -> np.ndarray:
        """(5, G) by division -> (taluks, G). Division 4 (Islands) has no taluks unless econ's islands switch is on."""
        return self.share * x_dg[self.reg, :]

    def split(self, out: dict, works_taluk: dict | None = None) -> tuple:
        """(q, emp, va) by taluk x good: bins shared by the weights; named works placed whole in their own taluk
        (A-PD-38) when it is known and in its division."""
        x = {k: out[k].copy() for k in ("q_dg", "emp_dg", "va_dg")}
        placed = []
        tid = {str(t): i for i, t in enumerate(self.taluks.taluk_id)}
        tname = {t: i for i, t in enumerate(self.taluks.taluk)}
        for nm, w in (out.get("works") or {}).items():
            i = tname.get((works_taluk or {}).get(nm, ""), tid.get(str((works_taluk or {}).get(nm, "")), None))
            if i is None or self.reg[i] != w["div"]:
                continue
            for k, f in (("q_dg", "q"), ("emp_dg", "emp"), ("va_dg", "va")):
                x[k][w["div"], w["good"]] -= w[f]
            placed.append((i, w))
        q, emp, va = (self.downscale(np.maximum(x[k], 0.0)) for k in ("q_dg", "emp_dg", "va_dg"))
        for i, w in placed:
            q[i, w["good"]] += w["q"]
            emp[i, w["good"]] += w["emp"]
            va[i, w["good"]] += w["va"]
        return q, emp, va

    def table(self, out: dict, top: int = 3, works_taluk: dict | None = None) -> dict:
        """prod.taluk: by taluk, workers and real value added by sector, and its largest goods by output."""
        q, emp, va = self.split(out, works_taluk)
        S = len(SECTORS)
        sec = self.cat.sector_of
        res = {}
        for i, row in enumerate(self.taluks.itertuples()):
            es = np.bincount(sec, weights=emp[i], minlength=S)
            vs = np.bincount(sec, weights=va[i], minlength=S)
            big = np.argsort(-q[i])[:top]
            res[str(row.taluk_id)] = {"taluk": row.taluk, "district": row.district,
                                      "workers_k": round(float(es.sum()), 3), "va_real_lakh": round(float(vs.sum()), 2),
                                      "workers_by_sector_k": {s: round(float(v), 3) for s, v in zip(SECTORS, es) if v > 0},
                                      "va_by_sector_lakh": {s: round(float(v), 2) for s, v in zip(SECTORS, vs) if v > 0},
                                      "main_goods": [self.cat.goods[g] for g in big if q[i, g] > 0]}
        return res

    def frame(self, out: dict, key: str = "emp_dg") -> pd.DataFrame:
        return pd.DataFrame(self.downscale(out[key]), index=self.taluks.taluk_id, columns=self.cat.goods)
