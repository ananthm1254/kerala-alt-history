"""Links that v3's cores read and that the Rust engine owns under econ_rs.mode 2 (V3-347; 1963 builds A3, the A9 link recheck).

`ECON_STEPS` are skipped under mode 2, so two quantities that other, still-running cores read stood still at their cutover value: the wage index `hist["wi"]`
(set by production.step; the education core's wage signal reads it) and `m["ration_frac"]` (set by fiscal.ration_costs; the health core's ration driver reads
it). `own_fed` is the mode-2 month: the Rust month with its outputs kept in `m["rs_out"]` (a read-only wrapper on `econ_rs_core._write`, as `year.rs_capture`),
then, from lever `mode2.links.on`, the feeds (V3-361 adds the Plan's commissioned stocks, road km, MW, irrigated land and port, to v3's infra stocks under
`mode2.infra.on`, and the hospital beds and school seats totals for the health core under `health.rust_beds.on`); the first two: `hist["wi"]` = the Rust wage index and `m["ration_frac"]` = ration issued over entitled (capped at 1.5, as
v3's above-1 supply). Nothing else changes: with the lever off the month is the Rust month alone."""
from __future__ import annotations

import contextlib

import numpy as np

from . import econ_rs_core


@contextlib.contextmanager
def capture():
    orig = econ_rs_core._write

    def wrapped(s, eng, out):
        orig(s, eng, out)
        d = {k: float(v) for k, v in dict(out).items() if isinstance(v, (int, float, np.floating, np.integer)) and not isinstance(v, bool)}
        banks = out.get("banks") or []
        d["banks"] = {k: float(sum(b.get(k, 0.0) for b in banks)) for k in sorted({k for b in banks for k, v in b.items() if isinstance(v, (int, float, np.floating))})}
        s.m["rs_out"] = d
    econ_rs_core._write = wrapped
    try:
        yield
    finally:
        econ_rs_core._write = orig


def feed(sim) -> None:
    out = sim.m.get("rs_out")
    if not out:
        return
    h = sim.state.hist
    h["wi"] = float(out["wage_index"])
    h["rs_beds_total"] = float(out.get("plan_hospital_beds_added", 0.0))                     # V3-361: read by the health core under health.rust_beds.on
    h["rs_seats_total"] = float(out.get("plan_school_seats_added", 0.0))                     # recorded for the education pages; no capacity hook (V3-361)
    h["rs_infra_mult"] = [float(out.get(k, 1.0)) for k in ("infra_mult_agri", "infra_mult_mfg", "infra_mult_serv")]
    inf = getattr(sim, "infra", None)
    if "mode2.infra.on" in sim.levers.t and float(sim.L("mode2.infra.on")) > 0.0 and inf is not None and getattr(inf, "on", False):
        L = lambda k: float(sim.L(k, sim.cut))
        inf.roads = L("infra.roads.km0") + float(out.get("plan_road_km_added", 0.0))
        inf.mw = L("infra.power.mw0") + float(out.get("plan_mw_added", 0.0))
        inf.nia = L("infra.irrig.kha0") + float(out.get("plan_irrigated_ha_added", 0.0)) / 1000.0
        inf.port = 1.0 / L("infra.port.u0") + float(out.get("plan_port_kt_added", 0.0)) / L("infra.port.traffic0_kt")
    ent = float(out.get("ration_entitled", 0.0))
    if ent > 1e-12:
        sim.m["ration_frac"] = float(np.clip(float(out["ration_issued"]) / ent, 0.0, 1.5))


def own_fed(sim) -> None:
    with capture():
        econ_rs_core.own(sim)
    if "mode2.links.on" in sim.levers.t and float(sim.L("mode2.links.on")) > 0.0:
        feed(sim)
