from __future__ import annotations

from dataclasses import asdict
from datetime import datetime
import json
import math
from pathlib import Path
import shutil
from typing import Callable

import pandas as pd

from .. import calendar, paths, runlog
from ..runlog import _plain
from .canon import CanonSource
from .contract import BaseEngine, PHASES, Result, Tick, labels, parse_label
from .errors import EventError, ModeError, PostError, SchemaError
from .events import is_made, load_taxonomy, reset_counters
from .ledger import INSTITUTIONS, INSTRUMENTS
from .modes import Modes
from . import amendments, order, registry, schema
from . import steer as S
from .diff import diff as diff_runs, report_md as diff_report_md
from .order import _phase_index
from .rng import Streams
from .state import World

CADENCE_STEPS = {"M": "every month", "A": "January only", "Q": "Mar/Jun/Sep/Dec", "S/D/T/L": "when due"}
REQUIRED_POST_FIELDS = ("kind", "frm", "to", "amount_lakh")


def _check_and_record_posts(engine: BaseEngine, res: Result, record: dict, mode: str = "native") -> None:
    """Check each post against the engine's declared kinds and tag it with the engine key. A shadow engine's posts
    are checked but stay in its shadow record only (merged there by _merge_result_into_record). T-0048 item 7: a post
    must name known institutions and a known instrument (if it has one), and its amount must be finite and not below 0."""
    engine_posts = getattr(engine, "posts", ())
    for p in getattr(res, "posts", []):
        if not isinstance(p, dict):
            raise PostError(f"Post must be a dict, got {type(p)}")
        for req in REQUIRED_POST_FIELDS:
            if req not in p:
                raise PostError(f"Engine '{engine.key}' post missing required field '{req}': {p}")
        for end in ("frm", "to"):
            if p[end] not in INSTITUTIONS:
                raise PostError(f"Engine '{engine.key}' post names unknown institution {p[end]!r} ({end}): {p}")
        if p.get("instrument") and p["instrument"] not in INSTRUMENTS:
            raise PostError(f"Engine '{engine.key}' post names unknown instrument {p['instrument']!r}: {p}")
        try:
            amount = float(p["amount_lakh"])
        except (TypeError, ValueError):
            raise PostError(f"Engine '{engine.key}' post amount is not a number: {p}")
        if not math.isfinite(amount) or amount < 0.0:
            raise PostError(f"Engine '{engine.key}' post amount must be finite and at least 0: {p}")
        kind = p["kind"]
        if not any(kind == allowed or kind.startswith(allowed) for allowed in engine_posts):
            raise PostError(
                f"Engine '{engine.key}' declared posts {engine_posts}, "
                f"which does not match post kind '{kind}'"
            )
        p.setdefault("engine", engine.key)
        if mode != "shadow":
            record["posts"].append(p)


def _check_bus(engine: BaseEngine, res: Result) -> None:
    """T-0050 item 1: each bus item was made by world.events.make_event this month, has a kind in the taxonomy,
    and carries every required size key (a value may be None when the source does not know it)."""
    taxonomy = load_taxonomy()
    for item in getattr(res, "bus", []) or []:
        if not is_made(item):
            raise EventError(f"Engine '{engine.key}' bus item was not made with world.events.make_event: {item!r}")
        kind = item.get("kind")
        if kind not in taxonomy:
            raise EventError(f"Engine '{engine.key}' bus item has an unknown kind {kind!r}")
        size = item.get("size")
        if not isinstance(size, dict):
            raise EventError(f"Engine '{engine.key}' bus item {item.get('id')} has no size dict")
        for sk in taxonomy[kind].get("size_keys", []):
            if sk not in size:
                raise EventError(f"Engine '{engine.key}' bus item {item.get('id')} ({kind}) lacks size key '{sk}'")


def _dispatch(world, items, e_phase_idx: int, same_month_events: dict, taxonomy) -> None:
    """D3 4.3: an item emitted in phase p reaches the handles of the engines in later phases the same month
    (same_month_events), and those in phase p or earlier next month (world.queue)."""
    for ev in items:
        if isinstance(ev, dict) and ev.get("kind") in taxonomy:
            served = []
            for other in world.engines:
                if _phase_index(other) > e_phase_idx and ev["kind"] in getattr(other, "handles", ()):
                    same_month_events[other.key].append(ev)
                    served.append(other.key)
            if any(_phase_index(other) <= e_phase_idx and ev["kind"] in getattr(other, "handles", ()) for other in world.engines):
                if not any(q.get("id") == ev.get("id") for q in world.queue):
                    # T-0055 (dispatch check): the next-month copy goes only to the handlers that did not get the item this month
                    world.queue.append({**ev, "_served": served} if served else ev)


def _maybe_v2_handover(world, engine: BaseEngine, tick: Tick) -> None:
    """D11 R2: at the main engine's first v2 month (`World.v2`), its shadow twin `<key>_v2` hands its state over,
    once, before the main engine's step."""
    twin = world.by_key.get(engine.key + "_v2")
    if twin is None or engine.key in world._v2_handed or not world.v2(engine.key, tick.label):
        return
    engine.handover_from_twin(world, twin)
    world._v2_handed.add(engine.key)


def _merge_result_into_record(
    res: Result, record: dict, top_indicators: dict, mode: str, engine_key: str
) -> None:
    if mode == "shadow":
        if engine_key not in record["shadow"]:
            record["shadow"][engine_key] = asdict(res)
            if not res.bus:
                record["shadow"][engine_key].pop("bus")       # shadow records keep their old keys when no bus item
        else:
            s_rec = record["shadow"][engine_key]
            s_rec["events"].extend(res.events)
            s_rec["draws"].extend(res.draws)
            s_rec["indicators"].update(res.indicators)
            s_rec["proposals"].extend(res.proposals)
            s_rec["registry"].extend(res.registry)
            s_rec["assumptions"].extend(res.assumptions)
            s_rec["posts"].extend(res.posts)
            if res.bus:
                s_rec.setdefault("bus", []).extend(res.bus)
    else:
        record["events"].extend(res.events)
        record["draws"].extend(res.draws)
        top_indicators.update(res.indicators)
        record["proposals"].extend(res.proposals)
        record["registry"].extend(res.registry)
        if res.bus:
            record.setdefault("bus", []).extend(res.bus)     # the key exists only when a month has bus items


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
    world.queue = []
    return world


def step_month(world: World, tick: Tick, canon_source=None, dues: list | None = None) -> dict:
    """One month. Steps, in phase order:
    1. world.tick = tick; world.snapshot_lag()
    2. dues = calendar.due(tick.year, tick.month) if dues is None; group by d.engine
    3. for each phase in PHASES:
         non-iterating engines step, handle events, dispatch events
         iterating engines step, handle events, fixed-point loop
    4. record["indicators"] = {"period": tick.label, **indicators}  (period first)
    5. world.history[tick.label] = record; return record
    While the month runs, world.month_record is the record being built (the ledger engine reads its "posts").
    Record keys, always present: events, draws, indicators, proposals, registry, by_engine, shadow, posts, handled."""
    world.tick = tick
    world.snapshot_lag()
    reset_counters(tick.label)
    if not hasattr(world, "queue"):
        world.queue = []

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
        "posts": [],
        "handled": [],
    }
    top_indicators = {}
    world.month_record = record          # the month so far, for close-phase readers such as the ledger (not saved)

    incoming_queue = list(world.queue)
    world.queue = []
    same_month_events: dict[str, list[dict]] = {e.key: [] for e in world.engines}
    taxonomy = load_taxonomy()

    all_phases = list(PHASES) + [""]
    for phase_name in all_phases:
        phase_engines = [e for e in world.engines if getattr(e, "phase", "") == phase_name]
        if not phase_engines:
            continue

        non_iterating = [e for e in phase_engines if not getattr(e, "iterate", False)]
        iterating = [e for e in phase_engines if getattr(e, "iterate", False)]

        for engine in non_iterating:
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

            # 1. Event handling before step
            q_events = [ev for ev in incoming_queue
                        if ev.get("kind") in getattr(engine, "handles", ()) and engine.key not in ev.get("_served", ())]
            s_events = same_month_events[engine.key]
            rng_h = world.streams.get(engine.key + ":handle", tick.year)
            for ev in q_events + s_events:
                record["handled"].append({"event": ev["id"], "engine": engine.key})
                res_h = engine.handle(world, tick, ev, rng_h)
                _check_and_record_posts(engine, res_h, record, mode)
                _check_bus(engine, res_h)
                _merge_result_into_record(res_h, record, top_indicators, mode, engine.key)

            # 2. Engine step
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
                _maybe_v2_handover(world, engine, tick)
                if should_step(engine, tick, due_e):
                    res = engine.step(world, tick, due_e, rng)
                    stepped = True
                else:
                    res = Result()

            _check_and_record_posts(engine, res, record, mode)
            _check_bus(engine, res)
            _merge_result_into_record(res, record, top_indicators, mode, engine.key)

            record["by_engine"][engine.key] = {
                "mode": mode,
                "stepped": stepped,
                "assumptions": res.assumptions,
                "due": [getattr(d, "id", d.get("id") if isinstance(d, dict) else "") for d in due_e],
            }

            # 3. Dispatch res.events
            e_phase_idx = _phase_index(engine)
            _dispatch(world, res.events, e_phase_idx, same_month_events, taxonomy)
            _dispatch(world, res.bus, e_phase_idx, same_month_events, taxonomy)

        for engine in iterating:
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

            # Queued and same-month event handling before step/solve
            q_events = [ev for ev in incoming_queue
                        if ev.get("kind") in getattr(engine, "handles", ()) and engine.key not in ev.get("_served", ())]
            s_events = same_month_events[engine.key]
            rng_h = world.streams.get(engine.key + ":handle", tick.year)
            for ev in q_events + s_events:
                record["handled"].append({"event": ev["id"], "engine": engine.key})
                res_h = engine.handle(world, tick, ev, rng_h)
                _check_and_record_posts(engine, res_h, record, mode)
                _check_bus(engine, res_h)
                _merge_result_into_record(res_h, record, top_indicators, mode, engine.key)

            rng = world.streams.get(engine.key, tick.year)
            due_e = [
                d for d in dues
                if getattr(d, "engine", d.get("engine") if isinstance(d, dict) else "") in engine.answers()
            ]

            stepped = False
            res = Result()
            if mode == "import":
                if canon_source is None:
                    raise ModeError(f"Engine '{engine.key}' is in import mode but canon_source is None")
                res = engine.load_canon(world, tick, canon_source)
                world._imported.add(engine.key)
                stepped = True
            else:
                if engine.key in world._imported and engine.key not in world._handed_over:
                    engine.handover(world, tick, canon_source)
                    world._handed_over.add(engine.key)
                _maybe_v2_handover(world, engine, tick)
                try:
                    if should_step(engine, tick, due_e):
                        res = engine.step(world, tick, due_e, rng)
                        stepped = True
                except NotImplementedError:
                    res = Result()

            _check_and_record_posts(engine, res, record, mode)
            _check_bus(engine, res)
            _merge_result_into_record(res, record, top_indicators, mode, engine.key)

            record["by_engine"][engine.key] = {
                "mode": mode,
                "stepped": stepped,
                "assumptions": res.assumptions,
                "due": [getattr(d, "id", d.get("id") if isinstance(d, dict) else "") for d in due_e],
            }

            e_phase_idx = _phase_index(engine)
            _dispatch(world, res.events, e_phase_idx, same_month_events, taxonomy)
            _dispatch(world, res.bus, e_phase_idx, same_month_events, taxonomy)

        # Fixed point block for this phase
        active_iterating = [e for e in iterating if world.mode_of(e.key, tick.year) != "off"]
        if active_iterating:
            max_sweeps = 12
            tolerance = 1e-6
            converged = False
            last_max_change = 0.0
            for it in range(max_sweeps):
                max_change = 0.0
                for eng in active_iterating:
                    ch = eng.solve(world, tick, it)
                    if ch > max_change:
                        max_change = ch
                last_max_change = max_change
                if max_change < tolerance:
                    converged = True
                    break
            if not converged:
                record["draws"].append({
                    "kind": "nonconvergence",
                    "phase": phase_name,
                    "sweeps": max_sweeps,
                    "max_change": last_max_change,
                })

    record["indicators"] = {"period": tick.label, **top_indicators}
    world.history[tick.label] = record
    _steer_stop(world, tick)
    return record


def _steer_stop(world: World, tick: Tick) -> None:
    """T-0130: `autonomy.stop_at` of the steering file halts the run at the end of the named month (the budget in June, the Planning Board in
    August), as the election halt does, unless the entry carries `accepted` (the working session's decisions are in the file: archive the halted
    run and run again with the same seed, as for an accepted election, A-PO-E4). Another halt drawn in the month is kept."""
    steer = getattr(world, "steer", None)
    stops = ((steer or {}).get("autonomy") or {}).get("stop_at") or []
    if world.halt:
        return
    for st in stops:
        month = st if isinstance(st, str) else st.get("month")
        if month != tick.label or (isinstance(st, dict) and st.get("accepted")):
            continue
        name = "stop" if isinstance(st, str) else st.get("name", "stop")
        why = "" if isinstance(st, str) else st.get("why", "")
        world.halt = {"label": tick.label, "engine": "steer", "reason": f"stop_at {name}: {why or 'a working session of the user'} (the run waits for the session's decisions)"}
        return


def snapshot(world: World, folder: Path) -> Path:
    """A monthly snapshot: World.save into `folder`, and the random streams beside it (streams.json), so a rollback
    restores both and redraws what the original run drew."""
    folder = Path(folder)
    world.save(folder)
    (folder / "streams.json").write_text(json.dumps(world.streams.to_plain()), encoding="utf-8")
    return folder


def run(
    world: World,
    start: str,
    end: str,
    canon_source=None,
    calendar_fn: Callable[[int, int], list] | None = None,
    snapshot_dir: Path | None = None,
    pause_file: Path | None = None,
) -> World:
    """For each label in contract.labels(start, end): step_month(world, Tick(y, m), canon_source,
    dues=calendar_fn(y, m) if calendar_fn else None). Return world. (calendar_fn lets tests avoid the real calendar.)
    With snapshot_dir, each month is snapshotted after its step to snapshot_dir/<label> (see snapshot). With pause_file, the whole World is
    pickled there before each month (write_pause), so a halt can be resumed (resume_steer)."""
    for lbl in labels(start, end):
        y, m = parse_label(lbl)
        tick = Tick(y, m)
        dues = calendar_fn(y, m) if calendar_fn is not None else None
        if pause_file is not None:
            write_pause(world, pause_file, lbl)          # the World before this month: a halt in it resumes from here
        step_month(world, tick, canon_source=canon_source, dues=dues)
        if snapshot_dir is not None:
            snapshot(world, Path(snapshot_dir) / lbl)
        if world.halt:
            break
    return world


def write_run(world: World, period: str, tag: str = "", log: bool = True, summary: str = "",
              folder: Path | None = None) -> Path:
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
    run_obj = runlog.Run(
        engine="world",
        period=period,
        seed=world.seed,
        tag=tag,
        log=log,
        overwrite=True,
        inputs=inputs,
        summary=summary,
    )
    if folder is not None:
        run_obj.dir = Path(folder)              # the reference runs (T-0050 item 6) are written where they are kept
    with run_obj as r:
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


REFERENCE_ROOT = paths.RUNS / "_ref"
APPROVED_END_1951 = paths.RUNS / amendments.APPROVED_1951_RUN / "world_approved"      # the amended World once built (A-CA-*)
REFERENCE_SUMMARY = ("Phase B reference (D11 R3, not canon): native status quo, no steering directives, from the approved "
                     "end-1951 World (" + amendments.APPROVED_1951_RUN + "/world_approved), seed {seed}.")


def reference_dir(year: int, root: Path | None = None) -> Path:
    """The folder of the phase B reference run of `year` (sim/runs/_ref/phaseB-<year>)."""
    return (root or REFERENCE_ROOT) / f"phaseB-{year}"


def run_reference(year: int = 1952, end: str | None = None, out: Path | None = None, log: bool = False) -> Path:
    """`ref <year>` (T-0050 item 6): the native status-quo reference of `year` (D11 R3), from the approved end-1951
    World. Seed = year. Written with write_run to sim/runs/_ref/phaseB-<year> (or `out`). A folder already there is
    moved to sim/runs/_ref/_superseded/ first, never deleted."""
    if year != 1952:
        raise ValueError("the reference starts from the approved end-1951 World, so only 1952 has one")
    seed = year
    w0 = make_world(seed=seed)
    w = World.load(APPROVED_END_1951, w0.engines, w0.modes)
    w.engines = w0.engines
    w.owner = w0.owner
    w.seed = seed
    w.streams = Streams(seed)
    w.halt = None
    w.run_id = "world-run"                    # write_run stamps the real run id on events made during the run
    last = end or f"{year}-12"
    run(w, f"{year}-01", last, canon_source=CanonSource())
    target = Path(out) if out is not None else reference_dir(year)
    if target.exists():
        archive_dir = target.parent / "_superseded"      # next to the old folder (sim/runs/_ref/_superseded)
        archive_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        shutil.move(str(target), str(archive_dir / f"{target.name}-{stamp}"))
    return write_run(w, period=f"{year}-01_{last}", tag="ref", log=log,
                     summary=REFERENCE_SUMMARY.format(seed=seed), folder=target)


def run_steer(steer: dict, start: str | None = None, end: str | None = None, snapshots: bool = True,
              log: bool = True) -> tuple[World, Path]:
    """`run <year>`: the year's canon seed (steer.seeds.canon) from its steering file, month by month from the month
    after start_from to December (or `end`), with monthly snapshots under <run>/snapshots/<YYYY-MM>/ (World.save plus
    streams.json). Writes a new run id, world-<start>_<end>-steer-s<seed>; an existing id is an error (never
    overwritten). Halts as the other runs do. Returns (world, run folder)."""
    w = S.load_world(steer)
    start = start or S.first_label(w)
    end = end or S.default_end(steer)
    period = f"{start}_{end}"
    run_id = f"world-{period}-steer-s{w.seed}"
    if (paths.RUNS / run_id).exists():
        raise FileExistsError(f"run {run_id} exists; steering runs are never overwritten")
    w.run_id = "world-run"                    # write_run stamps the real run id on events made during the run
    snap_root = paths.RUNS / run_id / "snapshots" if snapshots else None
    pause = paths.RUNS / run_id / PAUSE
    run(w, start, end, canon_source=CanonSource(), snapshot_dir=snap_root, pause_file=pause)
    out = write_run(w, period=period, tag="steer", log=log,
                    summary=f"{steer['year']} steering run, {start} to {end} (steer/{steer['year']}.yaml, "
                            f"start_from {steer.get('start_from')})")
    _end_pause(w, out)
    return w, out


# ---------------------------------------------------------------------------------------------- pause and resume (A-RS-1)
PAUSE = "pause.pkl"
KICKOFF_KEYS = ("start_from", "seeds", "reseed", "clear_halt", "redraw_menus", "engine_state")
_FINGERPRINT_DIRS = (("kerala_sim", "*.py"), ("params", "*.yaml"), ("params", "*.csv"), ("policy", "*.yaml"))


def code_fingerprint() -> str:
    """A hash of the code and parameter files a run reads (kerala_sim/**.py, params/**, policy/**): a pause is resumed only under the same."""
    import hashlib
    h = hashlib.sha256()
    for d, pat in _FINGERPRINT_DIRS:
        for f in sorted((paths.SIM / d).rglob(pat)):
            if "__pycache__" in f.parts:
                continue
            h.update(str(f.relative_to(paths.SIM)).encode())
            h.update(f.read_bytes())
    return h.hexdigest()[:16]


def write_pause(world: World, path: Path, label: str) -> None:
    """Pickle the whole World (every engine's attributes, the streams, the history and the steering object) before month `label`: unlike
    World.save, which keeps what each engine chooses to save, the pickle restores the World exactly, so a resumed month equals a rerun's."""
    import pickle
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fp = getattr(world, "_fingerprint", None) or code_fingerprint()
    world._fingerprint = fp
    tmp = path.with_suffix(".tmp")
    with open(tmp, "wb") as f:
        pickle.dump({"label": label, "fingerprint": fp, "world": world}, f, protocol=5)
    tmp.replace(path)


def _end_pause(world: World, folder: Path) -> None:
    """A run that did not halt needs no pause; a halted run keeps it (runs/*/pause.pkl is not committed)."""
    p = Path(folder) / PAUSE
    if not world.halt and p.is_file():
        p.unlink()


def archive_folder(run_dir: Path) -> Path:
    """Move a run to runs/_archive_world-YYYY-steer-sN-rK (the next free K, the year-cycle convention) and return the new path."""
    import re
    run_dir = Path(run_dir)
    m = re.match(r"world-(\d{4})-\d{2}_\d{4}-\d{2}-steer-s(\d+)$", run_dir.name)
    stem = f"_archive_world-{m.group(1)}-steer-s{m.group(2)}" if m else f"_archive_{run_dir.name}"
    k = 1
    while (run_dir.parent / f"{stem}-r{k}").exists():
        k += 1
    dest = run_dir.parent / f"{stem}-r{k}"
    shutil.move(str(run_dir), str(dest))
    return dest


def resume_steer(steer: dict, run_dir: Path | None = None, snapshots: bool = True, log: bool = True) -> tuple[World, Path, Path]:
    """`resume <year>`: carry a halted steering run on from its halt, instead of running the year again (A-RS-1).

    The run pickled the whole World before each month (pause.pkl); a halt keeps the one before the halted month. Resume archives the halted run
    (`_archive_world-YYYY-steer-sN-rK`, without its pause), restores that World with its random streams and history, gives it the steering
    file as edited at the halt (`accepted`, decisions, pins, the parliament block), steps the halted month again and goes on to the run's end,
    under the original run id. Every draw before the halt point is the same, so the result is the one a full rerun with the edited file gives
    (tests/test_resume.py), at the cost of the months from the halt only. Resume refuses when the code or parameters changed since the halt
    (the earlier months would not be what the new code makes) or a kickoff key (start_from, seeds, reseed, clear_halt, redraw_menus,
    engine_state) changed: run the year again then. Returns (world, run folder, archived halted run)."""
    import copy
    import pickle
    import re
    steer = S.validate(copy.deepcopy(steer))
    run_dir = Path(run_dir) if run_dir is not None else paths.RUNS / S.run_id_for(steer)
    pause = run_dir / PAUSE
    if not pause.is_file():
        raise S.SteerError(f"resume: {run_dir.name} has no pause (it did not halt, or was made before pause and resume): run the year again")
    with open(pause, "rb") as f:
        saved = pickle.load(f)
    if saved["fingerprint"] != code_fingerprint():
        raise S.SteerError("resume: the code or parameters changed since the halt (kerala_sim, params, policy); the months before it would "
                           "differ under the new code, so run the year again")
    w = saved["world"]
    old = w.steer or {}
    changed = [k for k in KICKOFF_KEYS if json.dumps(_plain(old.get(k)), sort_keys=True, default=str)
               != json.dumps(_plain(steer.get(k)), sort_keys=True, default=str)]
    if changed:
        raise S.SteerError(f"resume: {', '.join(changed)} changed since the halted run; they act at the start, so run the year again")
    halt = json.loads((run_dir / "world" / "world.json").read_text(encoding="utf-8")).get("halt") or {}
    label = saved["label"]
    m = re.match(r"world-(\d{4}-\d{2})_(\d{4}-\d{2})-", run_dir.name)
    start = m.group(1) if m else min(w.history or {label: 0})
    end = m.group(2) if m else S.default_end(steer)
    src = archive_folder(run_dir)
    (src / PAUSE).unlink()                               # 38 MB; the archived run keeps its records
    w.steer = steer
    S.apply_pins(w, S.pins_of(steer))
    w.halt = None
    w.run_id = "world-run"
    snap_root = None
    if snapshots:
        snap_root = run_dir / "snapshots"
        snap_root.mkdir(parents=True, exist_ok=True)
        for d in sorted((src / "snapshots").glob("*")) if (src / "snapshots").is_dir() else []:
            if d.name < label:
                shutil.copytree(d, snap_root / d.name)
    run(w, label, end, canon_source=CanonSource(), snapshot_dir=snap_root, pause_file=run_dir / PAUSE)
    out = write_run(w, period=f"{start}_{end}", tag="steer", log=log,
                    summary=f"{steer['year']} steering run, {start} to {end}, resumed at {label} from the halted run (archived as {src.name}: "
                            f"halt by {halt.get('engine')}: {halt.get('reason')})")
    _end_pause(w, out)
    (out / "resumed.json").write_text(json.dumps({"from": src.name, "at": label, "halt": halt}, indent=1), encoding="utf-8")
    return w, out, src


def _prev_label(label: str) -> str:
    y, m = parse_label(label)
    return f"{y - 1}-12" if m == 1 else f"{y}-{m - 1:02d}"


def rollback(steer: dict, label: str, run_id: str, directive_id: str, snapshots: bool = True,
             log: bool = True) -> tuple[World, Path]:
    """`rollback <YYYY-MM> --run <run id> --with <directive id>` (D6 §7): restore the snapshot of the month before
    `label` (World and streams), apply the directive (a pin: the menu's outcome), and re-run to December with the same
    seed. The months before `label` are the original run's records. Writes a new run id,
    world-<label>_<YYYY-12>-rollback-<directive>-s<seed>, and the world diff against the original run
    (diff_<original>.md in the new folder). Returns (world, run folder)."""
    year, _ = parse_label(label)
    if year != steer["year"]:
        raise S.SteerError(f"{label} is not in the steering year {steer['year']}")
    directive = next((d for d in steer.get("directives") or [] if d["id"] == directive_id), None)
    if directive is None:
        raise S.SteerError(f"no directive {directive_id} in steer/{steer['year']}.yaml")
    if "pin" not in directive:
        raise NotImplementedError(f"directive {directive_id}: only pin directives can be applied by rollback so far")
    orig = paths.RUNS / run_id
    prev = _prev_label(label)
    snap = orig / "snapshots" / prev
    if not (snap / "world.json").is_file():
        raise FileNotFoundError(f"no snapshot of {prev} in {orig} (run it with snapshots)")
    w0 = make_world(seed=steer["seeds"]["canon"])
    w = World.load(snap, w0.engines, w0.modes)
    w.streams = Streams.from_plain(json.loads((snap / "streams.json").read_text(encoding="utf-8")))
    w.steer = steer
    S.apply_pins(w, {directive["pin"][len("k7."):]: directive["outcome"]})
    w.run_id = "world-run"
    original = json.loads((orig / "months.json").read_text(encoding="utf-8"))
    for lbl, rec in original.items():
        if lbl < label:
            w.history[lbl] = rec
    end = S.default_end(steer)
    period = f"{label}_{end}"
    new_id = f"world-{period}-rollback-{directive_id}-s{w.seed}"
    if (paths.RUNS / new_id).exists():
        raise FileExistsError(f"run {new_id} exists; rollbacks are never overwritten")
    snap_root = paths.RUNS / new_id / "snapshots" if snapshots else None
    run(w, label, end, canon_source=CanonSource(), snapshot_dir=snap_root)
    out = write_run(w, period=period, tag=f"rollback-{directive_id}", log=log,
                    summary=f"rollback of {run_id} to {label} with {directive_id} ({directive['pin']} = "
                            f"{directive['outcome']}), to {end}")
    d = diff_runs(orig, out)
    (out / f"diff_{orig.name}.md").write_text(diff_report_md(d, orig.name, out.name), encoding="utf-8")
    return w, out
