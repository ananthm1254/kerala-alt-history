"""Feeds (DESIGN section 4, packet E1-6): what the economic engine hands to the other engines and to the writers.

    politics_inputs(states, year)   -> the dict ``politics/sentiment.py`` reads (growth, inflation, food, unemployment ...)
    demography_shocks(states, year) -> shocks for ``engines/demography.py`` (excess mortality in a food crisis; usually empty)
    budget_document(model, year)    -> ``Budget`` whose ``.inputs()`` goes to ``Legislature.set_fiscal(year, ...)``
    division_gdp(state)             -> GDP by division (Travancore, Cochin, Malabar, Canara), Rs crore, derived by the 1948
                                       regional mix (the divisions are not simulated: DESIGN section 2)
    indicators_frame(states)        -> annual indicators; ``write_indicators`` saves them to ``state/econ-indicators.csv``
                                       (annual, kept apart from the monthly ``state/indicators.csv`` so neither is disturbed)
    wiki_tables(states)             -> markdown tables for article writers
    run_canon(to_year)              -> the sovereign run from the 1948 benchmark: the canon pipeline's entry point

Nothing here writes canon. Crisis proposals (``Model.proposals``) are returned for the user to approve.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..paths import ROOT
from . import benchmark, fiscal, pipeline
from .state import SECTORS

IX = {s: j for j, s in enumerate(SECTORS)}
EDU_LABEL = "unemployment is the educated job-seeker rate (the sentiment engine weights it by literacy)"


def _row(states: dict, year: int, key: str) -> float:
    return float(np.mean(states[year][key]))


def politics_inputs(states: dict, year: int) -> dict:
    """Annual inputs for ``sentiment.hurts`` / ``step``: growth and inflation as fractions, food stress as the rice-food price
    rise beyond 5% a year, unemployment as the educated job-seeker rate (A-EC48)."""
    s, p = states[year], states.get(year - 1)
    if p is None:
        return {"growth": 0.02, "inflation": 0.04, "food": 0.0, "unemployment": 0.10, "source": "no previous year"}
    g = float(np.mean((p["price"] * s["output_real"][:, 0]).sum(1) / p["gva_nat"].sum(1)) - 1)
    infl = float(np.mean(s["cpi"] / p["cpi"]) - 1)
    rice = float(np.mean(s["price"][:, IX["rice_food"]] / p["price"][:, IX["rice_food"]]) - 1)
    edu_lf = s.meta["edu_share"] * s["employment"][:, 0].sum(1)
    return {"growth": g, "inflation": infl, "food": max(0.0, rice - 0.05),
            "unemployment": float(np.mean(s["unemployed_educated"][:, 0] / np.maximum(edu_lf, 1e-9))),
            "poverty": float(np.mean(s["poverty"])), "gini": float(np.mean(s["gini"])), "note": EDU_LABEL,
            "source": f"econ engine {year}"}


def demography_shocks(states: dict, year: int, divisions=("travancore", "cochin", "malabar", "canara")) -> list:
    """Excess mortality when the food price rise is extreme (> 35% a year) and poverty is high; otherwise none (A-EC49)."""
    pi = politics_inputs(states, year)
    if pi.get("food", 0.0) > 0.35 and pi.get("poverty", 0.0) > 50:
        return [{"engine": "demography", "target": "excess_mortality", "years": [year], "division": d,
                 "value": 0.002 * (pi["food"] - 0.35) / 0.35, "phi_scaling": 0.5, "source": "econ feeds"} for d in divisions]
    return []


def budget_document(model, year: int) -> fiscal.Budget:
    """The budget for ``year`` (the model must have run to it)."""
    if model.core.year < year:
        raise ValueError(f"model has run to {model.core.year}, not {year}")
    # the model keeps only its last fiscal state; rebuild a Budget from the stored state fields otherwise
    if model.core.year == year:
        return fiscal.budget(model.fs)
    raise ValueError("budget_document needs the model stopped at the requested year; use run_canon(year)")


def division_gdp(state, year: int = 1948) -> dict:
    c = benchmark.canon()
    g = benchmark.regional_gva(state["gva_nat"][0], c["pop"], benchmark.regions.build(1948, n=5))
    return {d: float(g[i].sum()) for i, d in enumerate(benchmark.DIVS)}


def indicators_frame(states: dict) -> pd.DataFrame:
    df = pipeline.annual(states)
    keep = ["year", "gdp_crore", "real_growth_pct", "cpi", "tax_gdp_pct", "rev_spend_gdp_pct", "debt_gdp_pct",
            "overall_gdp_pct", "exports_gdp_pct", "imports_gdp_pct", "remit_gdp_pct", "ca_gdp_pct", "reserves",
            "unemployment_pct", "educated_unemployed_k", "poverty_pct", "gini"]
    out = df[keep].copy()
    out["source"] = "econ engine (E1)"
    return out


def write_indicators(states: dict, path=None) -> str:
    path = path or ROOT / "state" / "econ-indicators.csv"
    indicators_frame(states).to_csv(path, index=False)
    return str(path)


def wiki_tables(states: dict, years=None) -> str:
    df = pipeline.annual(states)
    if years:
        df = df[df.year.isin(years)]
    cols = ["year", "gdp_crore", "real_growth_pct", "cpi", "tax_gdp_pct", "debt_gdp_pct", "poverty_pct", "reserves"]
    d = df[cols].round(2)
    rows = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    rows += ["| " + " | ".join(f"{v:g}" for v in r) + " |" for r in d.itertuples(index=False)]
    return "\n".join(rows)


def run_canon(to_year: int, D: int = 1, seed: int = 0, policy: dict | None = None, ledger: list | None = None):
    """The sovereign run 1948 -> ``to_year`` from the approved benchmark. Returns the ``Model``.
    ``ledger``: policy-ledger entries (econ.ledger.load()); None = E1 alone, as the canon scripts use it."""
    return pipeline.run("sovereign", 1948, to_year, D=D, seed=seed, policy=policy, ledger=ledger)
