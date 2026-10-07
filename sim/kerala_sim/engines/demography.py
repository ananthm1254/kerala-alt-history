"""Demography engine (v1): annual crude-rate model by division and religious community.

Model
-----
For division *u*, community *g* (hindu, christian, muslim), year *t*::

    births_g  = P_g * CBR * (1 + f_g)
    deaths_g  = P_g * CDR_u(t) * M_u(t)
    conv      = P_hindu * c_u                       (Hindu -> Christian conversion, net)
    CDR_u(t)  = floor + (pre - floor) / (1 + exp((t - tmid_u) / w))
    tmid_u    = T0 - D * PHI_u(t)

* ``PHI`` is a **public-health index** in [0, 1]: how strongly the state invests in vaccination,
  hospitals, sanitation and schooling. In the real-world backtest Travancore and Cochin (reforming
  princely states) are given PHI = 1 and 0.9, British Malabar and South Canara 0. The fitted D says
  how many years earlier a reforming state begins its mortality transition; in the alternate world
  PHI comes from the fiscal engine (spending on health and education).
* ``M_u(t)`` is the product of mortality shocks (famine, epidemic, war) from ``sim/shocks``.
* CBR is held at a pre-transition level (assumption A-D1). Fertility decline only matters after
  ~1950 and will be added when the simulation gets there.

Assumptions (logged in ENGINES.md): A-D1 CBR constant 1757–1947; A-D2 no net migration between
divisions; A-D3 religion differential and conversion rates constant over time and fitted on
Travancore 1881–1941; A-D4 the early counts (1816–1857) are undercounts and act as lower bounds only;
A-D5 Cochin 1881 composition = 1901 shares, South Canara = 1951 shares (no earlier figures found);
A-D6 the Christian differential starts with the 1813 Charter Act (mission era).
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np
import pandas as pd

from .. import shocks as shk

GROUPS = ("hindu", "christian", "muslim")
UNITS = ("travancore", "cochin", "malabar", "canara")


@dataclass(frozen=True)
class DemogParams:
    cbr: float = 0.040            # crude birth rate (A-D1)
    cdr_pre: float = 0.034        # pre-transition crude death rate
    cdr_floor: float = 0.012      # asymptotic post-transition CDR
    T0: float = 1960.0            # transition midpoint with PHI = 0
    D: float = 25.0               # years earlier per unit PHI
    w: float = 18.0               # transition width (years)
    f: tuple = (0.0, 0.05, 0.08)  # fertility differential by group (hindu, christian, muslim)
    conv: float = 0.001           # Hindu->Christian net conversion, per year (Travancore/Cochin)
    conv_units: tuple = ("travancore", "cochin")
    mission_year: int = 1813      # A-D6: Christian fertility/conversion differential applies from the
                                  # 1813 Charter Act (mission era); before it, Christians grow like Hindus

    def cdr(self, t, phi):
        tmid = self.T0 - self.D * phi
        return self.cdr_floor + (self.cdr_pre - self.cdr_floor) / (1.0 + np.exp((t - tmid) / self.w))


@dataclass
class Division:
    name: str
    pop: dict                      # group -> persons
    phi: float = 0.0

    @property
    def total(self) -> float:
        return float(sum(self.pop.values()))


def step(div: Division, year: int, p: DemogParams, shocks: list[dict], rng=None) -> dict:
    """Advance one division by one year. Returns flows. Deterministic unless rng is given
    (then births/deaths are Poisson-perturbed)."""
    m = shk.apply(1.0, shocks, "demography", "deaths_mult", year, div.name)
    excess = sum(s["value"] * (1 - s.get("phi_scaling", 0.0) * div.phi)
                 for s in shk.active(shocks, "demography", "excess_mortality", year, div.name))
    cdr = p.cdr(year, div.phi) * m + excess
    cbr_mult = shk.apply(1.0, shocks, "demography", "births_mult", year, div.name)
    flows = {"births": 0.0, "deaths": 0.0}
    new = {}
    for g, fg in zip(GROUPS, p.f):
        if g == "christian" and year < p.mission_year:
            fg = 0.0
        P = div.pop[g]
        b = P * p.cbr * (1 + fg) * cbr_mult
        d = P * cdr
        if rng is not None:
            b, d = rng.poisson(b), rng.poisson(d)
        new[g] = P + b - d
        flows["births"] += b
        flows["deaths"] += d
    if div.name in p.conv_units and year >= p.mission_year:
        c = div.pop["hindu"] * p.conv
        new["hindu"] -= c
        new["christian"] += c
        flows["conversions"] = c
    mig = shk.apply(0.0, shocks, "demography", "net_migration", year, div.name)
    if mig:
        tot = sum(new.values())
        for g in GROUPS:
            new[g] += mig * new[g] / tot
        flows["migration"] = mig
    div.pop = {g: max(v, 0.0) for g, v in new.items()}
    flows["cdr"] = cdr
    return flows


def project(divs: dict[str, Division], years: range, p: DemogParams, shocks: list[dict] | None = None,
            phi_path: dict | None = None, rng=None) -> pd.DataFrame:
    """Run divisions through ``years`` (each year's step takes the population at the start of the
    year to the start of the next). ``phi_path[unit](year) -> PHI`` overrides fixed PHI."""
    shocks = shocks or []
    rows = []
    for y in years:
        for u, d in divs.items():
            if phi_path and u in phi_path:
                d.phi = float(phi_path[u](y))
            rec = {"year": y, "unit": u, "phi": d.phi, **{g: d.pop[g] for g in GROUPS}, "total": d.total}
            fl = step(d, y, p, shocks, rng)
            rec.update({k: v for k, v in fl.items()})
            rows.append(rec)
    return pd.DataFrame(rows)


def back_project(total_at: float, year_at: int, year_to: int, phi: float, p: DemogParams,
                 shocks: list[dict] | None = None, unit: str = "") -> float:
    """Invert the deterministic model to estimate population at an earlier year (used for the
    1757 starting conditions)."""
    shocks = shocks or []
    P = total_at
    for y in range(year_at - 1, year_to - 1, -1):
        m = shk.apply(1.0, shocks, "demography", "deaths_mult", y, unit)
        excess = shk.apply(0.0, shocks, "demography", "excess_mortality", y, unit)
        growth = p.cbr - p.cdr(y, phi) * m - excess
        P = P / (1 + growth)
    return P
