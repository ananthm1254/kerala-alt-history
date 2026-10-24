"""Steering files (D6 §1): one YAML per year in sim/steer/, validated here, and the loader that turns a steering
object into a World (the kickoff-only adjustments of A-51q as generic steps driven by keys of the file).

A steering object is the plain dict that `load(year)` returns. Keys (all optional except year and seeds):
- year, status (draft | proposed | approved), seeds {canon, ensemble};
- start_from: `<run id>/world` (a saved World, relative to paths.RUNS), or {canon_runs: "YYYY-MM..YYYY-MM"} (the
  canon-import start, not implemented here);
- reseed (bool), clear_halt (bool), redraw_menus ([year strings]), engine_state ({engine: {attr: value}});
- autonomy {autonomous: bool, stop_at, list_from} and elections {"YYYY": {month, system, cutoff, mmp_rule}}, which
  replace world_adapters.yaml's politics settings when the steering object is given to the World;
- directives (list), shocks (list), proposals (list), decisions (list of {target, run, proposal, approved, value}).
"""
from __future__ import annotations

import copy
from pathlib import Path

import yaml

from .. import paths
from .rng import Streams
from .state import World

STEER_DIR = paths.SIM / "steer"
STATUSES = ("draft", "proposed", "approved")
TOP_KEYS = {
    "year", "status", "seeds", "start_from", "reseed", "clear_halt", "redraw_menus", "engine_state", "autonomy",
    "elections", "directives", "shocks", "proposals", "decisions",
}
SEED_KEYS = {"canon", "ensemble"}
AUTONOMY_KEYS = {"autonomous", "stop_at", "list_from"}
ELECTION_KEYS = {"month", "system", "cutoff", "mmp_rule"}
SYSTEMS = ("fptp", "mmp", "constitution")
DIRECTIVE_KINDS = {"pin": {"pin", "outcome"}, "forbid": {"forbid", "until"}, "bias": {"bias", "logit"},
                   "set_param": {"set_param", "value", "from"}, "force": {"force", "month"}}
DIRECTIVE_COMMON = {"id", "reason"}
DECISION_KEYS = {"target", "run", "proposal", "approved", "value"}


class SteerError(ValueError):
    """A steering file is malformed, or a steering step cannot be carried out."""


def path_for(year: int) -> Path:
    return STEER_DIR / f"{int(year)}.yaml"


def _keys(d: dict, allowed: set, where: str) -> None:
    bad = sorted(set(d) - allowed)
    if bad:
        raise SteerError(f"{where}: unknown key(s) {bad}; allowed: {sorted(allowed)}")


def _is_label(s) -> bool:
    return isinstance(s, str) and len(s) == 7 and s[4] == "-" and s[:4].isdigit() and s[5:].isdigit()


def validate(data, year: int | None = None) -> dict:
    """Return data if it is a valid steering object; raise SteerError naming the first problem otherwise."""
    if not isinstance(data, dict):
        raise SteerError("a steering file is a mapping")
    _keys(data, TOP_KEYS, "top level")
    for req in ("year", "seeds"):
        if req not in data:
            raise SteerError(f"missing required key '{req}'")
    if not isinstance(data["year"], int):
        raise SteerError("year must be an integer")
    if year is not None and data["year"] != int(year):
        raise SteerError(f"file for {year} says year {data['year']}")
    if data.get("status", "draft") not in STATUSES:
        raise SteerError(f"status must be one of {STATUSES}")

    seeds = data["seeds"]
    if not isinstance(seeds, dict):
        raise SteerError("seeds must be a mapping")
    _keys(seeds, SEED_KEYS, "seeds")
    if not isinstance(seeds.get("canon"), int):
        raise SteerError("seeds.canon must be an integer")
    if "ensemble" in seeds and (not isinstance(seeds["ensemble"], int) or seeds["ensemble"] < 1):
        raise SteerError("seeds.ensemble must be a positive integer")

    sf = data.get("start_from")
    if isinstance(sf, dict):
        _keys(sf, {"canon_runs"}, "start_from")
        span = sf["canon_runs"]
        if not (isinstance(span, str) and ".." in span):
            raise SteerError("start_from.canon_runs must be a 'YYYY-MM..YYYY-MM' span")
    elif sf is not None and not isinstance(sf, str):
        raise SteerError("start_from must be a run id path (string) or {canon_runs: span}")

    for flag in ("reseed", "clear_halt"):
        if flag in data and not isinstance(data[flag], bool):
            raise SteerError(f"{flag} must be true or false")
    if "redraw_menus" in data:
        if not (isinstance(data["redraw_menus"], list) and all(isinstance(y, str) for y in data["redraw_menus"])):
            raise SteerError("redraw_menus must be a list of year strings")
    if "engine_state" in data:
        es = data["engine_state"]
        if not (isinstance(es, dict) and all(isinstance(v, dict) for v in es.values())):
            raise SteerError("engine_state must map engine keys to {attribute: value} mappings")

    if "autonomy" in data:
        _keys(data["autonomy"], AUTONOMY_KEYS, "autonomy")
        if "autonomous" in data["autonomy"] and not isinstance(data["autonomy"]["autonomous"], bool):
            raise SteerError("autonomy.autonomous must be true or false")

    for y, el in (data.get("elections") or {}).items():
        if not str(y).isdigit():
            raise SteerError(f"elections key {y!r} must be a year")
        if not isinstance(el, dict):
            raise SteerError(f"elections.{y} must be a mapping")
        _keys(el, ELECTION_KEYS, f"elections.{y}")
        if not _is_label(el.get("month")):
            raise SteerError(f"elections.{y}.month must be YYYY-MM")
        if el.get("system") not in SYSTEMS:
            raise SteerError(f"elections.{y}.system must be one of {SYSTEMS}")

    ids = set()
    for d in data.get("directives") or []:
        if not isinstance(d, dict) or "id" not in d:
            raise SteerError("each directive is a mapping with an id")
        kinds = [k for k in DIRECTIVE_KINDS if k in d]
        if len(kinds) != 1:
            raise SteerError(f"directive {d.get('id')}: exactly one of {sorted(DIRECTIVE_KINDS)} is needed")
        _keys(d, DIRECTIVE_KINDS[kinds[0]] | DIRECTIVE_COMMON | {"id"}, f"directive {d['id']}")
        if d["id"] in ids:
            raise SteerError(f"directive id {d['id']} is repeated")
        ids.add(d["id"])

    for name in ("shocks", "proposals"):
        for x in data.get(name) or []:
            if not (isinstance(x, dict) and "id" in x):
                raise SteerError(f"each {name} item is a mapping with an id")

    for dec in data.get("decisions") or []:
        if not isinstance(dec, dict):
            raise SteerError("each decision is a mapping")
        _keys(dec, DECISION_KEYS, "decision")
        for req in ("target", "run", "proposal", "approved"):
            if req not in dec:
                raise SteerError(f"decision {dec.get('proposal')}: missing '{req}'")
        if dec["approved"] is not True:
            raise SteerError(f"decision {dec['proposal']}: only approved: true is applied")
        if "value" in dec and not isinstance(dec["value"], dict):
            raise SteerError(f"decision {dec['proposal']}: value must be a mapping of overrides")
    return data


def load_file(path: Path, year: int | None = None) -> dict:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return validate(data, year)


def load(year: int) -> dict:
    """The steering object of `year` (sim/steer/<year>.yaml), validated."""
    p = path_for(year)
    if not p.is_file():
        raise SteerError(f"no steering file for {year}: {p}")
    return load_file(p, year)


def load_world(steer: dict, seed: int | None = None, runs_root: Path | None = None) -> World:
    """The World a steering object starts from, with the A-51q kickoff steps applied in this order:
    1. make_world(seed); World.load(paths.RUNS / start_from), then the fresh engines, owner, seed and streams are set;
    2. reseed: the seed and its streams are replaced by `seed` (default: seeds.canon);
    3. clear_halt: the halt left by the saved run is cleared;
    4. redraw_menus: each listed year is removed from the negotiations engine's drawn years (its menus are drawn again);
    5. engine_state: each value is merged into the engine's attribute (dicts are merged key by key).
    The steering object is kept on the World as world.steer (the politics engine reads elections and autonomy from it).
    """
    from .runner import make_world

    steer = validate(copy.deepcopy(steer))
    year = steer["year"]
    seed = steer["seeds"]["canon"] if seed is None else int(seed)
    start = steer.get("start_from")
    if start is None:
        raise SteerError(f"steering {year} has no start_from")
    if isinstance(start, dict):
        raise NotImplementedError(
            f"start_from {start}: starting from canon runs (the import of 1947-49, as y1950.py does) is not "
            f"implemented; only a saved World (start_from: <run id>/world) can start a steering run")

    w0 = make_world(seed=seed)
    root = Path(runs_root) if runs_root is not None else paths.RUNS
    w = World.load(root / start, w0.engines, w0.modes)
    w.engines = w0.engines
    w.owner = w0.owner
    if steer.get("reseed"):
        w.seed = seed
        w.streams = Streams(seed)
    if steer.get("clear_halt"):
        w.halt = None
    w.run_id = f"kickoff-{year}-s{seed}"
    by = {e.key: e for e in w.engines}
    for y in steer.get("redraw_menus") or []:
        by["negotiations"].drawn_years.discard(str(y))
    for key, attrs in (steer.get("engine_state") or {}).items():
        if key not in by:
            raise SteerError(f"engine_state: no engine '{key}' in this World")
        for attr, value in attrs.items():
            new = _merge(getattr(by[key], attr, None), value)
            if new is not None:
                setattr(by[key], attr, new)
    w.steer = steer
    return w


def _merge(target, value):
    """The value to set for an engine attribute: when both are dicts, the target is updated key by key (recursively)
    and None is returned (nothing to set); otherwise the value itself."""
    if isinstance(target, dict) and isinstance(value, dict):
        for k, v in value.items():
            if isinstance(v, dict) and isinstance(target.get(k), dict):
                _merge(target[k], v)
            else:
                target[k] = v
        return None
    return value


def first_label(world: World) -> str:
    """The month after the World's tick (the first month a steering run simulates)."""
    if world.tick is None:
        raise SteerError("the World has no tick; its start_from run is not a saved month")
    y, m = world.tick.year, world.tick.month
    return f"{y + 1}-01" if m == 12 else f"{y}-{m + 1:02d}"


def default_end(steer: dict) -> str:
    return f"{steer['year']}-12"


__all__ = ["SteerError", "validate", "load", "load_file", "load_world", "path_for", "first_label", "default_end"]
