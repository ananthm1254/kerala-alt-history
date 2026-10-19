"""Economy and fiscal engine (v1), pre-1947 agrarian kingdom.

Fiscal core (backtested)
------------------------
Gross revenue of a division in rupees::

    R_u(t) = rho(t) * cap_u(t) * P_u(t) * CPI(t) / CPI_1810

* ``rho`` — real revenue per head (1810 rupees), the state's fiscal reach. It is constant except
  for **reform steps** entered as shocks (``engine: fiscal, target: rho_mult``). The backtest
  calibrates rho on Travancore 1809–1855 and measures the real Madhava Rao reform step (1858–72)
  from the 1875 figure, then tests 1903.
* ``cap_u`` — administrative capacity of a division in [0, 1]: 1 for the Travancore core, lower
  for newly annexed divisions until their revenue survey is complete (assumption A-F2: annexed
  divisions start at 0.5 and close half the gap every 8 years; surveys and policy shocks move it).
* ``CPI`` — Allen & Studer Southern India consumer price index (silver-based), a real series.

Agriculture and food (assumption-based, not yet backtested)
-----------------------------------------------------------
* Rice output per head index ``1 + e_dry*min(anom,0) + e_wet*min(max(anom,0),0.35)
  - flood_loss*max(anom-0.35,0)`` with e_dry=0.6, e_wet=0.1, flood_loss=0.8 (A-E1).
* Local rice price = South India price * (1 - kappa*shortfall), kappa=1.5 (A-E2).
* Food-crisis mortality: excess deaths = mu * max(0, -shortfall-0.15), mu=0.10 (A-E3); passed to
  demography as an ``excess_mortality`` shock in canon runs.

Pepper (export and monopoly)
----------------------------
Pepper monopoly profit = margin * volume * Amsterdam price (VOC series to 1790; after 1790 held
at the 1780–90 mean real price until a 19th-century series is added — data gap D-2).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .. import data
from .. import shocks as shk

E_DRY, E_WET, FLOOD_LOSS = 0.6, 0.1, 0.8   # A-E1
KAPPA = 1.5                                 # A-E2
MU = 0.10                                   # A-E3


_WPI = None


def _wpi() -> pd.Series:
    """All-India wholesale index (1914 = 100), 1914-1947: a few searched anchors, the rest prior knowledge (A-FV1,
    data/manual/india_wpi_1914_1947.csv)."""
    global _WPI
    if _WPI is None:
        _WPI = pd.read_csv(data.MANUAL / "india_wpi_1914_1947.csv").set_index("year")["wpi_1914"]
    return _WPI


def cpi(year: int) -> float:
    """Allen-Studer Southern India CPI to 1920; after 1920 (v2, 2026-10-19) spliced with the all-India wholesale index
    (A-FV1: CPI(y) = CPI(1920) x WPI(y) / WPI(1920)). Earlier periods are unchanged."""
    s = data.processed("south_india_prices").set_index("year")["cpi_south_india"].dropna()
    if year > int(s.index.max()):
        w = _wpi()
        y = min(year, int(w.index.max()))
        return float(s.iloc[-1] * w.loc[y] / w.loc[int(s.index.max())])
    y = max(year, int(s.index.min()))
    return float(np.interp(y, s.index, s.values))


def cpi_rel(year: int, base: int = 1810) -> float:
    return cpi(year) / cpi(base)


def cpi_rel_smooth(year: int, window: int = 5, base: int = 1810) -> float:
    """A-F6 (2026-10-17): trailing ``window``-year mean of the CPI, relative to ``base``. Money assessments and
    pay were revised slowly, so revenue and costs follow the price level with a lag rather than year to year.
    Used from the 1778-87 period on; earlier periods used the annual series."""
    return float(np.mean([cpi(y) for y in range(year - window + 1, year + 1)])) / cpi(base)


def rice_output_index(anom: float) -> float:
    return (1 + E_DRY * min(anom, 0) + E_WET * min(max(anom, 0), 0.35)
            - FLOOD_LOSS * max(anom - 0.35, 0))


def food_shock_excess_mortality(anom: float) -> float:
    shortfall = rice_output_index(anom) - 1
    return MU * max(0.0, -shortfall - 0.15)


@dataclass
class FiscalParams:
    rho: float = 0.40            # real rupees (1810 prices) per head; calibrated in backtest


def revenue(pop: float, year: int, p: FiscalParams, cap: float = 1.0, shocks: list | None = None,
            division: str | None = None, cpi_window: int = 1) -> float:
    rho = shk.apply(p.rho, shocks or [], "fiscal", "rho_mult", year, division)
    return rho * cap * pop * (cpi_rel(year) if cpi_window == 1 else cpi_rel_smooth(year, cpi_window))


def capacity_path(annexed: int, years, start: float = 0.5, half_life: float = 8.0):
    """A-F2: capacity of a division annexed in ``annexed``."""
    return {y: (1.0 if y < annexed else 1 - (1 - start) * 0.5 ** ((y - annexed) / half_life)) for y in years}
