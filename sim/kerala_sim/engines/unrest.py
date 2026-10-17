"""Agrarian unrest engine (v1, 2026-10-17): the Mappila 'outbreaks' of Malabar.

Real history (data/manual/mappila_outbreaks.csv): from 1836 to 1919 small bands of Mappilas, usually poor tenants
and labourers of Ernad and Valluvanad, killed a jenmi or official and then sought death fighting the troops sent
against them (*shahid*). Historians (Logan 1887, Dale 1980, Panikkar 1989) link them mainly to the British courts'
reading of the jenmi as absolute owner (rack-renting and eviction of Mappila tenants), with religious leadership
and Hindu-landlord / Mappila-tenant hostility as the frame.

Model
-----
Outbreaks in a year are Poisson with rate::

    lambda(t) = lambda_era(t) * tenure_mult * price_mult(t)

* ``lambda_era`` — the real rate under British tenure, counted from the data by era (``fit``). This is a
  measurement, not a fit to a driver: the eviction-suit series that would let us model the driver is too thin
  (see ``data/manual/malabar_eviction_suits.csv``).
* ``tenure_mult`` — assumption for the alternate world: the share of the British-era pressure that remains under
  a given tenure regime (1.0 = British courts' jenmi doctrine). Logged per period (A-Y*).
* ``price_mult`` — optional, 1 + b * (rice price deviation); b = 0 unless a period says otherwise.

Each outbreak draws its size from the real distribution (participants, rebels killed, victims killed), bootstrapped
from the rows that report them.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from ..paths import DATA

ERAS = ((1836, 1856), (1857, 1872), (1873, 1896), (1897, 1920))


def load() -> pd.DataFrame:
    df = pd.read_csv(DATA / "manual" / "mappila_outbreaks.csv", comment="#")
    df = df[pd.to_numeric(df.year, errors="coerce").notna()].copy()
    df["year"] = df.year.astype(int)
    return df[df.year <= 1920]          # the 1921 rebellion is a different kind of event


@dataclass
class UnrestParams:
    rates: dict          # era (a, b) -> outbreaks per year under British tenure
    sizes: pd.DataFrame  # rows with participants / rebels_killed / victims_killed for the bootstrap


def fit(df: pd.DataFrame | None = None) -> UnrestParams:
    df = load() if df is None else df
    rates = {}
    for a, b in ERAS:
        n = int(((df.year >= a) & (df.year <= b)).sum())
        rates[(a, b)] = n / (b - a + 1)
    cols = ["participants", "rebels_killed", "victims_killed"]
    sizes = df[cols].apply(pd.to_numeric, errors="coerce")
    return UnrestParams(rates, sizes)


def era_rate(p: UnrestParams, year: int) -> float:
    for (a, b), r in p.rates.items():
        if a <= year <= b:
            return r
    return 0.0


def year_outbreaks(p: UnrestParams, year: int, rng, tenure_mult: float, price_mult: float = 1.0) -> list[dict]:
    lam = era_rate(p, year) * tenure_mult * price_mult
    n = int(rng.poisson(lam))
    out = []
    for _ in range(n):
        ev = {"year": year, "lambda": lam}
        for c in ("participants", "rebels_killed", "victims_killed"):
            s = p.sizes[c].dropna().to_numpy()
            ev[c] = int(rng.choice(s)) if len(s) else None
        out.append(ev)
    return out
