"""Climate engine (v1.1): south-west monsoon (June–September) anomaly for Kerala and Canara.

* 1901–2015: **real** IMD subdivision rainfall (weather is unchanged by the divergence — global
  trends rule). Kerala subdivision for the Travancore/Cochin/Malabar divisions, Coastal Karnataka
  for Canara.
* Outside 1901–2015: **epoch block bootstrap of real years**. The monsoon has multidecadal epochs
  (backtest: 1901–30 was wetter and more variable than 1931–58; 1959–2015 drier). So each
  30-year block of simulated time first draws one real epoch (1901–30, 1931–60, 1961–90,
  1991–2015), then draws complete real years from it (Kerala, Coastal Karnataka and all-India
  together, keeping their correlation). Years listed in ``famines_india.csv`` as south-Indian
  famine years draw from that epoch's all-India drought years (all-India JJAS < -10%), falling
  back to all drought years if the epoch has none. No rainfall figure is invented.

Outputs per year: ``kerala_anom``, ``canara_anom``, ``india_anom`` (fractions of the 1901–2015
mean), ``source`` ('real' | 'bootstrap:<year>'), ``epoch``, and ``flood`` / ``drought`` flags
(Kerala anomaly > +35% or < -25%; 1924 is a flood year).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .. import data

FLOOD = 0.35
DROUGHT = -0.25
EPOCHS = [(1901, 1930), (1931, 1960), (1961, 1990), (1991, 2015)]
BLOCK = 30


def _table() -> pd.DataFrame:
    r = data.processed("rainfall").set_index("year")
    out = pd.DataFrame(index=r.index)
    out["kerala_anom"] = r.kerala_jjas_mm / r.kerala_jjas_mm.mean() - 1
    out["canara_anom"] = r.coastal_karnataka_jjas_mm / r.coastal_karnataka_jjas_mm.mean() - 1
    out["india_anom"] = r.india_jjas_mm / r.india_jjas_mm.mean() - 1
    return out


def pools():
    t = _table()
    drought = t.index[t.india_anom < -0.10].tolist()
    normal = t.index[t.india_anom >= -0.10].tolist()
    return t, drought, normal


def series(years, rng: np.random.Generator, real_from: int = 1901, real_to: int = 2015,
           epochs: dict[int, tuple] | None = None) -> pd.DataFrame:
    """``epochs``: {block: (start, end)} already drawn for blocks that began in an earlier period's run (v1.2,
    2026-10-17). Without it each call re-draws the epoch, so a 30-year block split across two period scripts
    could change epoch mid-block; use ``carried_epochs`` to read them from earlier runs."""
    t, drought_all, _ = pools()
    south_famine = data.famine_years(south_only=True)
    block_epoch: dict[int, tuple] = dict(epochs or {})
    rows = []
    for y in years:
        if real_from <= y <= real_to:
            src_year, src, ep = y, "real", next(e for e in EPOCHS if e[0] <= y <= e[1])
        else:
            b = y // BLOCK
            if b not in block_epoch:
                block_epoch[b] = EPOCHS[int(rng.integers(len(EPOCHS)))]
            ep = block_epoch[b]
            yrs = [x for x in t.index if ep[0] <= x <= ep[1]]
            dr = [x for x in yrs if x in drought_all]
            if y in south_famine:
                pool = dr or drought_all
            else:
                pool = [x for x in yrs if x not in dr]
            src_year = int(rng.choice(pool))
            src = f"bootstrap:{src_year}"
        r = t.loc[src_year]
        rows.append({"year": y, "kerala_anom": r.kerala_anom, "canara_anom": r.canara_anom,
                     "india_anom": r.india_anom, "source": src, "epoch": f"{ep[0]}-{ep[1]}",
                     "flood": bool(r.kerala_anom > FLOOD), "drought": bool(r.kerala_anom < DROUGHT)})
    return pd.DataFrame(rows)


def carried_epochs(prior: pd.DataFrame) -> dict[int, tuple]:
    """Epoch of each block in an earlier run's monsoon table (the latest year of each block wins)."""
    out = {}
    for r in prior.sort_values("year").itertuples():
        if str(r.source).startswith("bootstrap"):
            a, b = (int(x) for x in r.epoch.split("-"))
            out[r.year // BLOCK] = (a, b)
    return out
