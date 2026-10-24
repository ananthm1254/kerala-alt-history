from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path
from typing import Callable

import pandas as pd

from .. import calendar, paths, runlog
from ..runlog import _plain
from .contract import Result, Tick, labels, parse_label
from .errors import ModeError, SchemaError
from .modes import Modes
from . import order, registry, schema
from .state import World

CADENCE_STEPS = {"M": "every month", "A": "January only", "Q": "Mar/Jun/Sep/Dec", "S/D/T/L": "when due"}


def should_step(engine, tick: Tick, due_for_engine: list) -> bool:
    """True if "M" in cadence; or "A" in cadence and tick.kickoff; or "Q" in cadence and tick.month in (3,6,9,12);
    or any of S, D, T, L in cadence and due_for_engine is non-empty."""
    cad = getattr(engine, "cadence", frozenset())
    if "M" in cad:
        return True
    if "A" in cad and tick.kickoff:
        return True
    if "Q" in cad and tick.month in (3, 6, 9, 12):
        return True
    if any(k in cad for k in ("S", "D", "T", "L")) and bool(due_for_engine):
        return True
    return False


def make_world(
    seed: int,
    engines_path: Path | None = None,
    modes_path: Path | None = None,
    only: list[str] | None = None,
    modes: Modes | None = None,
    run_id: str = "",
    schema_path: Path | None = None,
) -> World:
    """Load engines (registry.load_engines; default path = paths.SIM / "params" / "engines.yaml"), sort them
    (order.sort), load modes (default paths.SIM / "params" / "world_modes.yaml") unless `modes` is given, build
    World, set world.engines to the sorted list, world.owner from check_ownership."""
    eng_p = engines_path or (paths.SIM / "params" / "engines.yaml")
    raw_engines = registry.load_engines(eng_p, only=only)
    sorted_engines = order.sort(raw_engines)
    sch = schema.load(schema_path)
    problems = sch.check_engines(sorted_engines)
    if problems:
        raise SchemaError("; ".join(problems))
    if modes is None:
        m_p = modes_path or (paths.SIM / "params" / "world_modes.yaml")
        modes = Modes.from_yaml(m_p)
    world = World(seed=seed, engines=sorted_engines, modes=modes, run_id=run_id, schema=sch)
    world.engines = sorted_engines
    world.owner = registry.check_ownership(sorted_engines)
    return world


def step_month(world: World, tick: Tick, canon_source=None, dues: list | None = None) -> dict:
    """One month. Steps, in this order:
    1. world.tick = tick; world.snapshot_lag()
    2. dues = calendar.due(tick.year, tick.month) if dues is None; group by d.engine
    3. for each engine in world.engines:
         mode = world.mode_of(engine.key, tick.year)
         if mode == "off": record mode, continue
         if engine.key not in world._initialised: engine.init(world, tick); add it
         rng = world.streams.get(engine.key, tick.year)
         due_e = [d for d in dues if d.engine in engine.answers()]
         if mode == "import":
             if canon_source is None: raise ModeError
             res = engine.load_canon(world, tick, canon_source); world._imported.add(engine.key)
         else:  # native or shadow
             if engine.key in world._imported and engine.key not in world._handed_over:
                 engine.handover(world, tick, canon_source); world._handed_over.add(engine.key)
             res = engine.step(world, tick, due_e, rng) if should_step(engine, tick, due_e) else Result()
         put res into the record: shadow engines -> record["shadow"][key] = asdict(res);
         others -> extend record lists / update indicators; record["by_engine"][key] =
         {"mode": mode, "stepped": bool, "assumptions": res.assumptions, "due": [d.id for d in due_e]}
    4. record["indicators"] = {"period": tick.label, **indicators}  (period first)
    5. world.history[tick.label] = record; return record
    Record keys, always present: events, draws, indicators, proposals, registry, by_engine, shadow."""
    world.tick = tick
    world.snapshot_lag()

    if dues is None:
        dues = calendar.due(tick.year, tick.month)

    record = {
        "events": [],
        "draws": [],
        "indicators": {},
        "proposals": [],
        "registry": [],
        "by_engine": {},
        "shadow": {},
    }
    top_indicators = {}

    for engine in world.engines:
        mode = world.mode_of(engine.key, tick.year)
        if mode == "off":
            record["by_engine"][engine.key] = {
                "mode": "off",
                "stepped": False,
                "assumptions": [],
                "due": [],
            }
            continue

        if engine.key not in world._initialised:
            engine.init(world, tick)
            world._initialised.add(engine.key)

        rng = world.streams.get(engine.key, tick.year)
        due_e = [
            d for d in dues
            if getattr(d, "engine", d.get("engine") if isinstance(d, dict) else "") in engine.answers()
        ]

        stepped = False
        if mode == "import":
            if canon_source is None:
                raise ModeError(f"Engine '{engine.key}' is in import mode but canon_source is None")
            res = engine.load_canon(world, tick, canon_source)
            world._imported.add(engine.key)
            stepped = True
        else:  # native or shadow
            if engine.key in world._imported and engine.key not in world._handed_over:
                engine.handover(world, tick, canon_source)
                world._handed_over.add(engine.key)
            if should_step(engine, tick, due_e):
                res = engine.step(world, tick, due_e, rng)
                stepped = True
            else:
                res = Result()

        if mode == "shadow":
            record["shadow"][engine.key] = asdict(res)
        else:
            record["events"].extend(res.events)
            record["draws"].extend(res.draws)
            top_indicators.update(res.indicators)
            record["proposals"].extend(res.proposals)
            record["registry"].extend(res.registry)

        record["by_engine"][engine.key] = {
            "mode": mode,
            "stepped": stepped,
            "assumptions": res.assumptions,
            "due": [getattr(d, "id", d.get("id") if isinstance(d, dict) else "") for d in due_e],
        }

    record["indicators"] = {"period": tick.label, **top_indicators}
    world.history[tick.label] = record
    return record


def run(
    world: World,
    start: str,
    end: str,
    canon_source=None,
    calendar_fn: Callable[[int, int], list] | None = None,
) -> World:
    """For each label in contract.labels(start, end): step_month(world, Tick(y, m), canon_source,
    dues=calendar_fn(y, m) if calendar_fn else None). Return world. (calendar_fn lets tests avoid the real calendar.)"""
    for lbl in labels(start, end):
        y, m = parse_label(lbl)
        tick = Tick(y, m)
        dues = calendar_fn(y, m) if calendar_fn is not None else None
        step_month(world, tick, canon_source=canon_source, dues=dues)
        if world.halt:
            break
    return world


def write_run(world: World, period: str, tag: str = "", log: bool = True, summary: str = "") -> Path:
    """with runlog.Run(engine="world", period=period, seed=world.seed, tag=tag, log=log, overwrite=True,
                     inputs={"engines": [e.key for e in world.engines], "modes": <rules list>}, summary=summary) as r:
        r.save_json("months", {label: rec without "shadow"})
        r.save_table("indicators", DataFrame([rec["indicators"] for rec in history.values()]))
        r.save_json("proposals", [p for rec in history.values() for p in rec["proposals"]])
        for each shadow engine key: write r.dir/"shadow"/key/"months.json" = {label: rec["shadow"][key]}
        world.save(r.dir / "world")
    world.run_id = r.run_id; return r.dir"""
    inputs = {
        "engines": [e.key for e in world.engines],
        "modes": [dict(r) for r in world.modes.rules],
        "halt": world.halt,
    }
    with runlog.Run(
        engine="world",
        period=period,
        seed=world.seed,
        tag=tag,
        log=log,
        overwrite=True,
        inputs=inputs,
        summary=summary,
    ) as r:
        for rec in world.history.values():          # native events made before the run id existed (legislature)
            for e in rec.get("events", []):
                if e.get("run_id") == "world-run":
                    e["run_id"] = r.run_id
                    e["marker"] = f"(S: {r.run_id})"
            for p in rec.get("proposals", []):
                if p.get("run_id") == "world-run":
                    p["run_id"] = r.run_id
        clean_months = {
            lbl: {k: v for k, v in rec.items() if k != "shadow"}
            for lbl, rec in world.history.items()
        }
        r.save_json("months", clean_months)
        indicators_list = [rec["indicators"] for rec in world.history.values()]
        df = pd.DataFrame(indicators_list)
        r.save_table("indicators", df)
        proposals = [p for rec in world.history.values() for p in rec.get("proposals", [])]
        r.save_json("proposals", proposals)

        for p in proposals:
            if "report_md" in p and p.get("report_md") is not None:
                rep_dir = r.dir / "reports"
                rep_dir.mkdir(parents=True, exist_ok=True)
                (rep_dir / f"{p['id']}.md").write_text(p["report_md"], encoding="utf-8")

        shadow_keys = set()
        for rec in world.history.values():
            shadow_keys.update(rec.get("shadow", {}).keys())

        for skey in shadow_keys:
            sdir = r.dir / "shadow" / skey
            sdir.mkdir(parents=True, exist_ok=True)
            shadow_months = {
                lbl: rec["shadow"][skey]
                for lbl, rec in world.history.items()
                if skey in rec.get("shadow", {})
            }
            (sdir / "months.json").write_text(json.dumps(_plain(shadow_months), indent=1), encoding="utf-8")

        world.save(r.dir / "world")

    world.run_id = r.run_id
    return r.dir
