"""The switch for the Rust engine `kerala_econ` (V3-285; rust/kerala_econ/README.md). Lever `econ_rs.on`, default 0.

Off (the default): nothing here runs and `kerala_econ` is never imported, so the legacy core v3 engine needs no Rust toolchain.
On: the legacy engine still runs the month and stays the engine of record; after it, the Rust engine ticks once in SHADOW and its headlines are
put in the month's record under "econ_rs". Nothing flows back into v3. The shadow is on starter fixtures with synthetic household cells and keeps
its own calendar (its first tick is 1962-01), so its figures are not Kerala estimates. From the v3 month come the rain ratio, the sectors'
hartal losses, and the change since 1961 in the public wage bill and remittances, which scale the lever `econ_rs.flows` (V3-286).

The shadow's state is kept as snapshot bytes on the Sim, so a pickled year run resumes with it."""
from __future__ import annotations

from pathlib import Path

import numpy as np

CONFIG = Path(__file__).resolve().parents[3] / "rust" / "kerala_econ" / "config"
HEADLINES = ("year", "month", "nominal_gdp", "real_gdp", "cpi", "poverty_headcount", "mean_sol", "fiscal_balance", "saving_rate")


def is_on(sim) -> bool:
    # approved pickles from before V3-285 carry a lever table without the switch
    return "econ_rs.on" in sim.levers.t and float(sim.L("econ_rs.on")) > 0.0


def _engine(seed: int):
    try:
        import kerala_econ
    except ImportError as e:
        raise RuntimeError("econ_rs.on is 1 but the module kerala_econ is not installed (rust/kerala_econ/README.md); set econ_rs.on to 0 to run the legacy engine alone") from e
    return kerala_econ.Engine.from_config_dir(str(CONFIG), seed=int(seed))


def shadow(sim) -> dict:
    """Tick the Rust engine one month and return its headlines."""
    eng = _engine(sim.seed)
    blob = getattr(sim, "econ_rs_blob", None)
    if blob is not None:
        eng.restore_bytes(blob)
    flows = sim.L("econ_rs.flows")
    # V3-286: v3's rupees are on another scale than the fixtures, so v3 moves each fixture flow by its own ratio to 1961.
    st = sim.state if hasattr(sim, "state") else sim.st
    src0 = st.cal["src0"]
    wage = float(sim.m["W_pub"]) / float(src0[1])
    remit = float(sim.m["income_sources"][3]) / float(src0[3])
    lost = (sim.m.get("hartals") or {}).get("lost")
    out = eng.tick_month({
        "rain_ratio": float(np.mean(sim.m["rain_ratio"])),
        "public_wage_bill": float(flows["public_wage_bill"]) * wage,
        "gov_purchases_by_good": [("services_retail", float(flows["services_purchases"]))],
        "cell_remittances": [float(flows["remittances"]) * remit * s for s in eng.catalogue()["remittance_shares"]],
        "sector_lost_days": [0.0] * 13 if lost is None else [float(x) for x in lost],
    })
    sim.econ_rs_blob = eng.snapshot_bytes()
    return {k: out[k] for k in HEADLINES}
