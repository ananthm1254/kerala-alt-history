"""A34 (1964 builds, V3-431): the House map on the 1961 census for the early-1966 general election: 160 seats (the canon total), shared among the four divisions by
largest remainder on the model's 1961 division populations (Travancore 74, Cochin 19, Malabar 53, Canara 14; the 1951-census map had 73, 19, 54, 14), cut inside each
(division, district) unit by `geography.delimit` as every map before it. Writes sim/data/politics/geography/seats_1961_census.csv (deterministic: seed 1966).
Run: PYTHONPATH="sim;rust/kerala_econ/target/pymodule" python tools/make_seats_1961.py"""
from pathlib import Path

import numpy as np

from kerala_sim.core_v3.senate_apportion import division_pops, largest_remainder
from kerala_sim.core_v3.tick import build
from kerala_sim.politics import geography

OUT = Path(__file__).resolve().parents[1] / "sim" / "data" / "politics" / "geography" / "seats_1961_census.csv"

if __name__ == "__main__":
    pops = division_pops(build(seed=1))                                   # the cut's (1961-12) persons by division
    split = largest_remainder(pops, 160)
    from kerala_sim.world.engines import demography as dm
    m = geography.at(1961)
    m.taluks["weight"] = np.asarray(dm.real_taluk_shares(dm.Geo(), dm.load_cfg(), 1961, 3), float)       # cut on the real 1961 taluk shares (the rolls' `cut_on`), so rolls.pieces rebuilds it
    seats = geography.delimit(m, pops, seed=1966, div_seats=split, urban_factor=float(np.interp(1961, [1947, 1961], [0.30, 0.35])))
    seats.to_csv(OUT, index=False)
    print(len(seats), split)
