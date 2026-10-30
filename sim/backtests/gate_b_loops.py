"""Gate B loop traces (T-0064 item 1): a native run from the approved end-1951 World (seed 1952) and a perturbed twin with the same seed,
one pair per loop of D4/D11 section 1. Writes backtests/gate_b/<loop>.csv (base, twin and delta per month for the traced columns) and
backtests/gate_b/loops.json (the step-by-step summary the gate report reads).

  loop1  the 1952 monsoon (June-September) at 70% of real          -> crops, food stress, premium, CPI, wages, strikes, approval
  loop2  a cholera focus planted in Travancore in July 1952         -> deaths, population, labour supply (econ's January close)
  loop3  the rubber price +30% from January 1952                    -> duty and fund, projects, power, utilisation, wages
  loop3b loop3 with the default supply path off (A-DV-P1 disabled)  -> the same, where power is short
  loop3c loop3b at a doubled rubber price (the channel check)
  loop4  the education head +20% in every year's budget            -> teachers, literacy, approval

Usage (from sim/, PYTHONPATH=.): python backtests/gate_b_loops.py [loop ...]"""
from __future__ import annotations

import copy
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from kerala_sim.world import runner
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick, labels
from kerala_sim.world.rng import Streams
from kerala_sim.world.state import World

OUT = Path(__file__).parent / "gate_b"
SEED = 1952


def world_1952(seed: int = SEED) -> World:
    w0 = runner.make_world(seed=seed)
    w = World.load(runner.APPROVED_END_1951, w0.engines, w0.modes)
    w.engines, w.owner, w.seed = w0.engines, w0.owner, seed
    w.streams, w.halt, w.run_id = Streams(seed), None, "world-run"
    return w


def wrap_step(world, key: str, before=None, after=None) -> None:
    """Run before(world, tick) and after(world, tick) around engine `key`'s step."""
    eng = world.by_key[key]
    original = eng.step

    def wrapped(w, tick, due, rng):
        if before:
            before(w, tick)
        res = original(w, tick, due, rng)
        if after:
            after(w, tick)
        return res

    eng.step = wrapped


# --- perturbations -------------------------------------------------------------------------------------------------------------

def dry_monsoon(world) -> None:
    def cut(w, tick):
        if tick.year == 1952 and 6 <= tick.month <= 9:
            cm = dict(w.state["climate"]["month"])
            cm["ratio"] = cm["ratio"] * 0.7
            bd = {k: dict(v) for k, v in cm["by_div"].items()}
            for v in bd.values():
                v["ratio"] = v["ratio"] * 0.7
            cm["by_div"] = bd
            w.state["climate"]["month"] = cm
    wrap_step(world, "climate", after=cut)


def cholera_seed(world) -> None:
    """A focus of the 90th-percentile size in Travancore at 1 July 1952, with 50 exposed (the native import seeds `import_seed_cases`)."""
    def plant(w, tick):
        if tick.label != "1952-07":
            return
        eng = w.by_key["health"]
        eng._ensure_init(w)
        n_band, _ = eng._tables(w)
        shares = n_band / np.maximum(n_band.sum(axis=1, keepdims=True), 1.0)
        vacc = eng._programme(w, "vaccination_coverage")
        fp = eng.cfg["diseases"]["focus_pop"]
        pop = float(fp["median"] * np.exp(1.2816 * fp["sigma"]))
        f = eng._new_focus("cholera", 0, vacc, shares[0], 1.0, pop)
        S = np.array(f["S"], float)
        E = 50.0 * shares[0]
        f["S"], f["E"] = (S - E).tolist(), E.tolist()
        eng.focus["cholera/0"] = f
    wrap_step(world, "health", before=plant)


def rubber_up(world) -> None:
    def bump(w, tick):
        w.state["drivers"]["month"]["prices"]["rubber"] *= 1.3
    wrap_step(world, "drivers", after=bump)


def no_default_power(world) -> None:
    eng = world.by_key["development"]
    eng.cfg = copy.deepcopy(eng.cfg)                   # loaded with the World; a copy, so nothing else sees the change
    for e in eng.cfg["power"].get("default_path") or []:
        e["enabled"] = False


def rubber_up_no_default(world) -> None:
    no_default_power(world)
    rubber_up(world)


def rubber_double_no_default(world) -> None:
    """loop3c: the channel check behind loop3b. At +30% the industry account stays at its borrowing limit and nothing new is built, so the
    power step cannot move; a doubled rubber price (the size of the 1950-51 boom) asks whether the step works at all."""
    no_default_power(world)

    def bump(w, tick):
        w.state["drivers"]["month"]["prices"]["rubber"] *= 2.0
    wrap_step(world, "drivers", after=bump)


def education_up(world) -> None:
    def raise_head(w, tick):
        b0 = w.state.get("econ", {}).get("budget") or {}
        if b0.get("year") == tick.year and not b0.get("_gate_raised"):     # each year's budget once, when econ publishes it
            b = dict(w.state["econ"]["budget"])
            heads = dict(b["heads"])
            heads["schools and the university"] *= 1.2
            b["heads"], b["_gate_raised"] = heads, True
            w.state["econ"]["budget"] = b
    wrap_step(world, "econ", after=raise_head)


LOOPS = {
    "loop1": (dry_monsoon, None, "1953-12"),
    "loop2": (cholera_seed, None, "1953-12"),
    "loop3": (rubber_up, None, "1960-12"),
    "loop3b": (rubber_up_no_default, no_default_power, "1960-12"),
    "loop3c": (rubber_double_no_default, no_default_power, "1960-12"),
    "loop4": (education_up, None, "1960-12"),
}


# --- runs -----------------------------------------------------------------------------------------------------------------------

def extract(w, label: str) -> dict:
    rec = dict(w.history[label]["indicators"])
    st = w.state
    food = st.get("agriculture", {}).get("food") or {}
    rec["rice_harvest_t"] = food.get("harvest_t")
    rec["rice_shortfall"] = food.get("shortfall")
    lab = st.get("labour", {}).get("month") or {}
    for k, v in lab.items():
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            rec[f"labour_{k}"] = v
    ev = w.history[label].get("events") or []
    text = " ".join(str(e.get("text", e)) if isinstance(e, dict) else str(e) for e in ev)
    rec["strikes"] = text.count("A strike of about")
    units = getattr(w.by_key.get("labour"), "units", None) or {}
    if units:
        rec["labour_unit_wage_mean"] = float(np.mean([u["W"] for u in units.values()]))       # the organised wage index (L02's settlements)
    rec["strike_p_fail_sum"] = PF.pop(label, 0.0)                                              # the month's strike chances, summed over rounds
    dev = st.get("development", {}).get("power") or {}
    rec["power_shortfall"] = dev.get("shortfall")
    ey = st.get("econ", {}).get("year") or {}
    for k in ("labour_force", "working_age", "population", "employment", "unemployment_pct", "literacy"):
        if isinstance(ey.get(k), (int, float)):
            rec[f"econ_{k}"] = ey[k]
    return rec


PF: dict[str, float] = {}          # label -> the sum of the bargaining rounds' strike probabilities (a strike count is a draw; this is its mean)


def track_p_fail(w) -> None:
    from kerala_sim.world.engines import labour as lab
    original = lab.bg.p_fail if not hasattr(lab.bg.p_fail, "_gate") else lab.bg.p_fail._orig
    current = {"label": None}

    def pf(*a, **k):
        v = original(*a, **k)
        PF[current["label"]] = PF.get(current["label"], 0.0) + float(v)
        return v
    pf._gate, pf._orig = True, original
    lab.bg.p_fail = pf
    wrap_step(w, "labour", before=lambda _w, tick: current.__setitem__("label", tick.label))


def run_one(perturb, end: str) -> pd.DataFrame:
    w = world_1952()
    track_p_fail(w)
    if perturb:
        perturb(w)
    rows = []
    for lb in labels("1952-01", end):
        runner.step_month(w, Tick(int(lb[:4]), int(lb[5:7])), canon_source=CanonSource())
        rows.append(extract(w, lb))
        if w.halt:
            w.halt = None                      # the 1956 election halt (as T-0063's long run): stepped past, recorded
            rows[-1]["halt"] = 1
    return pd.DataFrame(rows).set_index("period")


def trace(name: str) -> dict:
    perturb, base_perturb, end = LOOPS[name]
    t0 = time.time()
    base = run_one(base_perturb, end)
    twin = run_one(perturb, end)
    num = [c for c in base.columns if c in twin.columns and pd.api.types.is_numeric_dtype(base[c]) and pd.api.types.is_numeric_dtype(twin[c])]
    delta = twin[num] - base[num]
    OUT.mkdir(exist_ok=True)
    pd.concat({"base": base[num], "twin": twin[num], "delta": delta}, axis=1).to_csv(OUT / f"{name}.csv")
    moved = {c: {"sum_delta": float(delta[c].fillna(0).sum()), "first": next((str(i) for i, v in delta[c].items() if pd.notna(v) and abs(v) > 1e-9), None)}
             for c in num if delta[c].abs().max() > 1e-9}
    return {"end": end, "seconds": round(time.time() - t0, 1), "moved": moved}


def main(names):
    OUT.mkdir(exist_ok=True)
    path = OUT / "loops.json"
    out = json.loads(path.read_text()) if path.exists() else {}
    for n in names:
        out[n] = trace(n)
        path.write_text(json.dumps(out, indent=1))
        print(n, out[n]["seconds"], "s,", len(out[n]["moved"]), "columns moved", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or list(LOOPS))
