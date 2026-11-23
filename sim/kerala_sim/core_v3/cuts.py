"""The cutover date of core v3 as a parameter (V3-73). The default cut is 1961-12 (the approved 1961 World, run from 1962-01); cut 1960-12 starts
from the approved 1960 World and reruns 1961 (BRIEF section 13). Every core reads the cut from `cut_of(sim)`; caches are keyed by the cut label,
with the default cut keeping its old file names (so the default path loads the same pickles and stays bit-identical).

Cut overlays: calibration values that are specific to a cutover month and that the lever tree holds at their 1961-12 value. They are applied as
dated lever changes from the cut label (`Levers.set(name, value, cut)`), so they hold until the lever's next dated change. Each is logged (V3-73)."""
from __future__ import annotations

from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "core_v3_out"
DEFAULT = "1961-12"
RUNS = {
    "1961-12": "world-1961-01_1961-12-steer-s1961",
    "1960-12": "world-1960-01_1960-12-steer-s1960",
}
_WORLDS: dict = {}
V3_PREFIX = "v3:"                                                # V3-264: the cut kind of a year approved on v3, "v3:1962-12" (from 1963 the start is v3's own approved December)


APPROVED = OUT.parent / "runs" / "v3-approved"                    # where `core_v3.year approve` writes (uncommitted pickles)


def is_v3_cut(cut: str) -> bool:
    return str(cut).startswith(V3_PREFIX)


def v3_cut_path(cut: str) -> Path:
    """The approved pickle of a `v3:YYYY-12` cut (the whole Sim, written by core_v3.year approve)."""
    return APPROVED / str(cut)[len(V3_PREFIX):] / "sim.pkl"


def load_v3_cut(cut: str):
    """The approved v3 Sim of a `v3:YYYY-12` cut. The sim keeps the cutover label of the World cut it started from (every core's baselines are relative to it)."""
    import pickle
    p = v3_cut_path(cut)
    if not p.is_file():
        raise FileNotFoundError(f"no approved v3 state for {cut} ({p}); approve that year first (python -m kerala_sim.core_v3.year approve RUN)")
    return pickle.loads(p.read_bytes())


def cut_of(x) -> str:
    """The cutover label of a Sim or a V3State (states exported before V3-73 carry no mark: they are the 1961-12 cut)."""
    st = getattr(x, "state", x)
    return str((getattr(st, "marks", None) or {}).get("cut_label") or DEFAULT)


def cut_year(x) -> int:
    return int(cut_of(x)[:4])


def cache(name: str, cut: str = DEFAULT, default: Path | None = None, year_only: bool = False) -> Path:
    """The cache file of `name` at this cut; the default cut keeps the file name it had before V3-73 (`default`)."""
    if cut == DEFAULT and default is not None:
        return default
    return OUT / f"{name}_{cut[:4] if year_only else cut}.pkl"


def world(cut: str = DEFAULT):
    """The approved World at the cut, loaded once per process (the cache builders share it)."""
    if cut not in _WORLDS:
        from .export import MAIN_RUNS, load_world
        _WORLDS.clear()                                         # one World in memory at a time
        _WORLDS[cut] = load_world(MAIN_RUNS, RUNS[cut], cut=cut)
    return _WORLDS[cut]


def months_since(cut: str, label: str) -> int:
    """Months from the cut to `label` (1 for the first simulated month)."""
    return (int(label[:4]) - int(cut[:4])) * 12 + int(label[5:7]) - int(cut[5:7])


def apply_overlay(levers, state) -> list:
    """Cut-specific calibration values (V3-73) as dated lever changes from the cut. Nothing for the default cut."""
    cut = cut_of(state)
    done = []
    if cut == DEFAULT:
        return done
    sc = state.sc
    # the ration issue price in force at the cut (the World's own; the lever's base value is the 1961-07 cost-recovery price)
    levers.set("ration.price", float(sc["ration_price"]), cut); done.append(("ration.price", float(sc["ration_price"])))
    # the statutory sales tax rate in force at the cut (the World's tax engine; 0.05 in the lever is the rate after the July 1961 budget)
    tp = state.marks.get("tax_levers") or {}
    if "tax.sales.rate" in tp:
        levers.set("tax.sales.rate", float(tp["tax.sales.rate"]), cut); done.append(("tax.sales.rate", float(tp["tax.sales.rate"])))
    return done
