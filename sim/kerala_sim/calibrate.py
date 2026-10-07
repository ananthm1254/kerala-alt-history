"""Starting conditions for 1757 (run id ``init-1757-s1757``).

Population: back-projected from the first reliable census of each unit with the frozen demography
parameters at pre-transition mortality (PHI irrelevant before ~1850), by community. A low scenario
(growth +0.3 pp/yr faster in 1757–1875, i.e. the early counts were less undercounted) and a high
scenario (-0.15 pp/yr) give the uncertainty band.
Revenue: frozen fiscal rho x population x Southern-India CPI relative to 1810.
Army and pepper: sourced figures (Orme via Wikipedia; VOC auction prices).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import yaml

from . import data, params
from .engines import demography as dm
from .engines import economy as ec
from .paths import STATE
from .runlog import Run

START = 1757
# unit -> (census unit, anchor year, share of that unit inside the alternate division)
ANCHORS = {
    "travancore": ("travancore", 1875, 1.0),
    "cochin": ("cochin", 1881, 1.0),
    "malabar": ("malabar", 1881, 1.0),                 # 1881 = without Nilgiri-Wynad (ceded 1877 here too)
    "canara": ("south_canara", 1891, 682096 / 1056081),  # taluks south of the Mulki (Imperial Gazetteer)
}


def anchor_shares(unit: str) -> tuple:
    c = data.manual("census")

    def sh(u, y):
        r = c[(c.unit == u) & (c.year == y)].iloc[0]
        return np.array([float(r[g]) / float(r.total) for g in ("hindu", "christian", "muslim")])
    return {"travancore": sh("travancore", 1881), "cochin": sh("cochin_shares", 1901),
            "malabar": sh("malabar", 1871), "canara": sh("south_canara_shares", 1951)}[unit]


def back_group(P: float, year_at: int, p: dm.DemogParams, f: float, christian: bool,
               extra_growth: float = 0.0) -> float:
    for y in range(year_at - 1, START - 1, -1):
        fg = 0.0 if (christian and y < p.mission_year) else f
        g = p.cbr * (1 + fg) - p.cdr(y, 0.0) + extra_growth
        P /= (1 + g)
    return P


def initial_population(p: dm.DemogParams, extra_growth: float = 0.0) -> pd.DataFrame:
    rows = []
    for div, (unit, year, share) in ANCHORS.items():
        tot = float(data.census(unit, "medium").set_index("year").loc[year, "total"]) * share
        sh = anchor_shares(div)
        groups = {}
        for g, s, f in zip(dm.GROUPS, sh, p.f):
            groups[g] = back_group(tot * s, year, p, f, g == "christian", extra_growth)
        rows.append({"division": div, **groups, "total": sum(groups.values()),
                     "anchor": f"{unit} {year} x{share:.3f}"})
    return pd.DataFrame(rows)


def run(seed: int = 1757, overwrite: bool = True) -> dict:
    p = params.demography()
    fp = params.fiscal()
    with Run("init", str(START), seed, inputs={"demography": p.__dict__, "fiscal_rho": fp.rho},
             overwrite=overwrite) as run:
        central = initial_population(p)
        low = initial_population(p, extra_growth=0.003)
        high = initial_population(p, extra_growth=-0.0015)
        pop = central.copy()
        pop["low"] = low.total.values
        pop["high"] = high.total.values
        for g in dm.GROUPS:
            pop[f"{g}_share"] = pop[g] / pop.total
        run.save_table("population_1757", pop.round(4))

        cpi = ec.cpi_rel(START)
        trav = float(pop.set_index("division").loc["travancore", "total"])
        coch = float(pop.set_index("division").loc["cochin", "total"])
        rev = {"travancore_rs": fp.rho * trav * cpi, "cochin_rs_if_fully_administered": fp.rho * coch * cpi,
               "cpi_rel_1810": cpi}
        pep = data.processed("pepper_amsterdam").set_index("year")
        pepper = {"amsterdam_fl_per_pond_1757": float(pep.loc[1757, "pepper_fl_per_pond"]),
                  "amsterdam_fl_per_pond_1747_56_mean": float(pep.loc[1747:1756, "pepper_fl_per_pond"].mean()),
                  "voc_qty_pond_1757": float(pep.loc[1757, "pepper_qty_pond"])}
        state = {
            "as_of": "1757-01",
            "run_id": run.run_id,
            "population": {r.division: {"total": int(round(r.total, -3)), "low": int(round(r.low, -3)),
                                        "high": int(round(r.high, -3)),
                                        "shares_pct": {g: round(100 * getattr(r, f"{g}_share"), 1) for g in dm.GROUPS}}
                           for r in pop.itertuples()},
            "revenue": {k: (round(v, -3) if k.endswith("_rs") else round(v, 3)) for k, v in rev.items()},
            "army": {"travancore_total": 50000, "travancore_drilled": 10000,
                     "source": "Wikipedia 'Nair Brigade' / 'Battle of Colachel' (Orme: 10,000 Nairs disciplined "
                               "in the European method); De Lannoy commanding (d. 1777)"},
            "pepper": {k: round(v, 3) for k, v in pepper.items()},
            "phi": {"travancore": 0.0, "cochin": 0.0, "malabar": 0.0, "canara": 0.0},
            "capacity": {"travancore": 1.0, "cochin": 0.5, "malabar": None, "canara": None},
        }
        run.save_json("state_1757", state)
        tot = pop.total.sum()
        run.summary = (f"1757 population: Travancore {trav/1e6:.2f}M, Cochin {coch/1e6:.2f}M; external Malabar "
                       f"{pop.total[2]/1e6:.2f}M, Canara(S) {pop.total[3]/1e6:.2f}M; all four {tot/1e6:.2f}M "
                       f"(range {pop.low.sum()/1e6:.2f}-{pop.high.sum()/1e6:.2f}M). Travancore revenue "
                       f"~Rs {rev['travancore_rs']/1e5:.0f} lakh.")
    (STATE / "initial-1757.yaml").write_text(yaml.safe_dump(state, sort_keys=False), encoding="utf-8")
    return {"pop": pop, "state": state, "summary": run.summary}


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    o = run()
    print(o["pop"].round(3).to_string())
    print(yaml.safe_dump(o["state"], sort_keys=False))
    print(o["summary"])
