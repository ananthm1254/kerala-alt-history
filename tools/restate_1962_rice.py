"""A31 (1964 builds, V3-413): 1962's rice and real GDP restated on 1963's season-weighted rain basis (V3-363). A replay of the 1962 steering year in memory (start_sim, the
1962 steer re-applied each month as `resume` does; nothing is written into any run), once on the raw rain ratio (the approved basis: its paddy must equal the approved
run's) and once with `econ_rs.rain_weight_on` 1 from 1962-01. Prints the annual paddy, rice (x the milling ratio 0.67) and real GDP, and 1963's growth against each.
Run from the repo root: PYTHONPATH="sim;rust/kerala_econ/target/pymodule" python tools/restate_1962_rice.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import year_annual as ya
from kerala_sim.core_v3 import year as Y

MILL = 0.67


def replay(weighted: bool) -> tuple[float, float]:
    sim, _ = Y.start_sim(1962, 1962, False)
    steer = Y.load_steer(1962)
    if weighted:
        sim.levers.set("econ_rs.rain_weight_on", 1, "1962-01")
    paddy = gdp = 0.0
    for _ in range(12):
        Y.apply_steer(sim, steer, "approved", 1962)
        sim.m.pop("halts", None)
        sim.step()
        a = sim.m.get("annual_rs") or {}
        paddy, gdp = paddy + float(a.get("rice_tonnes") or 0.0), gdp + float(a.get("real_gdp") or 0.0)
    return paddy, gdp


if __name__ == "__main__":
    R63 = ya.rs_year(ya.v3_months(ya.RUNS / ya.steer_run(1963), 1963), 1963)
    R62 = ya.rs_year(ya.v3_months(ya.RUNS / ya.steer_run(1962), 1962), 1962)
    print(f"approved 1962: paddy {R62['rice_t']:,.0f} t, rice {R62['rice_milled_t']:,.0f} t, real GDP {R62['real_gdp']:,.1f}; 1963: paddy {R63['rice_t']:,.0f} t, rice {R63['rice_milled_t']:,.0f} t, real GDP {R63['real_gdp']:,.1f}")
    for name, w in (("raw rain (replay of the approved basis)", False), ("season-weighted rain", True)):
        p, g = replay(w)
        print(f"{name}: paddy {p:,.0f} t, rice {p * MILL:,.0f} t, real GDP {g:,.1f}; 1963 growth: rice {100 * (R63['rice_milled_t'] / (p * MILL) - 1):+.2f}%, real GDP {100 * (R63['real_gdp'] / g - 1):+.2f}%")
