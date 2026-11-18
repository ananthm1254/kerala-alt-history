"""Labour block (DESIGN section 4, packet E1-4): the labour force, the educated queue (Harris-Todaro) and wages.

Employment by sector is production.py's (workers = population x participation). Unemployment is on top of it:
    educated labour force  E = edu_share(literacy) x workers
    jobs open to them      F = kappa x sum_s access_s L_s   (formal sectors only); kappa set so F0 = E0 - live-register
                           job seekers at the 1961 real-mode base (A-EC33)
    queue                  U_E(t) = rho U_E(t-1) + (1 - rho) max(0, E - F)                          (A-EC33)
    others                 U_O = (u_other_base + u_other_slack x slack) x (workers - E),  slack = capacity shortfall of the
                           demand-set sectors
    labour force = workers + U_E + U_O.   Wage by sector w_s = beta_s VA_s / L_s x wedge_s (Rs a year; VA in crore, L in thousand).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import yaml

from ..paths import SIM
from .drivers import _ser, _trend
from .state import SECTORS
from kerala_sim import yamlcache

PARAMS = SIM / "params" / "econ_labour_households.yaml"
IX = {s: j for j, s in enumerate(SECTORS)}


def load_params() -> dict:
    return yamlcache.load(PARAMS)


@dataclass
class LabourState:
    year: int
    labour_force: np.ndarray      # (D,) thousand
    unemployed: np.ndarray
    unemployed_educated: np.ndarray
    queue: np.ndarray             # stock behind the educated unemployment
    wage: np.ndarray              # (D, S) Rs a year per worker
    edu_share: np.ndarray
    slack: np.ndarray

    @property
    def rate(self):
        return self.unemployed / self.labour_force


_KAPPA: list = []


def formal_kappa(par: dict) -> float:
    """Organised-sector employment at the 1960-61 base over the access-weighted formal employment the production block
    gives for the same year; one number for both modes (the ratio is structural)."""
    if not _KAPPA:
        from . import inputs, production
        pp = production.load_params()
        _, core = production.calibrate(1960, 1, pp)
        acc = _access(par)
        # F0 = E0 - U_E0: educated labour force less educated job seekers at the base. The Kerala live register (141k in
        # 1961, all job seekers) stands in for their count, an upper bound (A-EC33); the Census-1961 organised-sector
        # count (567k) exceeds E0 and left no queue until literacy passed 54%.
        lit0 = float(_trend(_ser("literacy_rate_persons", "KERALA"), 1961, 95.0)) / 100
        e0 = edu_share(par, lit0) * float(core.L[0].sum())
        live = float(inputs.series("live_register_applicants", "KERALA")[1961])
        _KAPPA.append((e0 - live) / float((core.L[0] * acc).sum()))
    return _KAPPA[0]


def _access(par: dict) -> np.ndarray:
    acc = np.zeros(len(SECTORS))
    for k, v in par["labour"]["access"].items():
        acc[IX[k]] = v
    return acc


def edu_share(par: dict, literacy: float) -> float:
    p = par["labour"]
    return max(0.0, p["edu_slope"] * (literacy - p["edu_floor"]))


def step(par: dict, prev: LabourState | None, year: int, L: np.ndarray, va: np.ndarray, beta: np.ndarray,
         Y: np.ndarray, Ystar: np.ndarray, nt: np.ndarray, literacy: float) -> LabourState:
    """L, va, Y, Ystar: (D, S). ``literacy`` as a fraction."""
    p = par["labour"]
    workers = L.sum(axis=1)
    es = edu_share(par, literacy)
    E = es * workers
    F = formal_kappa(par) * (L * _access(par)).sum(axis=1)
    target = np.minimum(np.maximum(0.0, E - F), p["queue_cap_share"] * E)   # outlet: the educated take informal work beyond the cap
    q = target if prev is None else p["queue_rho"] * prev.queue + (1 - p["queue_rho"]) * target
    q = np.minimum(q, E)
    act = nt & (Ystar.sum(axis=0) > 0)
    slack = np.where(act, np.maximum(0.0, 1 - Y / np.maximum(Ystar, 1e-12)), 0.0).sum(axis=1) / max(int(act.sum()), 1)
    uo = (p["u_other_base"] + p["u_other_slack"] * slack) * (workers - E)
    unemployed = q + uo
    wedge = np.array([float(p["wage_wedge"].get(s, 1.0)) for s in SECTORS])
    wage = np.where(L > 0, beta[None, :] * va / np.maximum(L, 1e-12) * 1e4 * wedge, 0.0)
    return LabourState(year, workers + unemployed, unemployed, q.copy(), q, wage, np.full_like(workers, es), slack)
