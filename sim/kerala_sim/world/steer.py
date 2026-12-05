"""Steering files (D6 §1): one YAML per year in sim/steer/, validated here, and the loader that turns a steering
object into a World (the kickoff-only adjustments of A-51q as generic steps driven by keys of the file).

A steering object is the plain dict that `load(year)` returns. Keys (all optional except year and seeds):
- year, status (draft | proposed | approved), seeds {canon, ensemble};
- start_from: `<run id>/world` (a saved World, relative to paths.RUNS), or {canon_runs: "YYYY-MM..YYYY-MM"} (the
  canon-import start, not implemented here);
- reseed (bool), clear_halt (bool), redraw_menus ([year strings]), engine_state ({engine: {attr: value}});
- autonomy {autonomous: bool, stop_at, list_from} and elections {"YYYY": {month, system, cutoff, mmp_rule}}, which
  replace world_adapters.yaml's politics settings when the steering object is given to the World;
- directives (list), shocks (list), proposals (list), decisions (list of {target, run, proposal, approved, value});
- parliament {role, sessions, halt_sessions}: the user's role in the House (D29, legislature/floor.py); halt_sessions lists the session
  kinds the run halts at (from 1962: [budget], user 2026-11-22; absent: every session).
"""
from __future__ import annotations

import copy
import json
import shutil
from pathlib import Path

import yaml

from .. import paths
from .contract import parse_label
from .rng import Streams
from .state import World
from kerala_sim import yamlcache

STEER_DIR = paths.SIM / "steer"
STATUSES = ("draft", "proposed", "approved")
TOP_KEYS = {
    "year", "status", "seeds", "start_from", "reseed", "clear_halt", "redraw_menus", "engine_state", "autonomy",
    "elections", "directives", "shocks", "proposals", "decisions", "bridge", "plans", "parliament", "budget", "soviet", "credits", "declined", "campaign", "cabinet",
}
CABINET_KEYS = {"id", "from", "portfolio", "name", "replace", "note"}   # A2 (1961 builds, A-PO-F1): a minister named at a halt
SOVIET_KEYS = {"id", "label", "decision", "credit_lakh", "note"}
DECLINED_KEYS = {"id", "kind", "label", "party", "note"}   # B1: a major draw the user declined at its halt
CAMPAIGN_KEYS = {"accepted", "effort", "stand_down", "note"}   # A4 (D44, A-LBD-21): the answer to a local-election campaign stop
CAMPAIGN_DIVISIONS = ("travancore", "cochin", "malabar", "canara")
DECLINABLE = ("party_found", "party_split", "western_quota", "soviet_offer")
CREDIT_KEYS = {"id", "donor", "signed", "amount_lakh", "draw_from", "draw_years", "rate", "term_years", "project", "note"}   # A9 (A-PF-P6b)
BUDGET_PIN_KEYS = {"id", "head", "from", "set", "add", "growth", "note"}
PLAN_KEYS = {"id", "item", "title", "start", "end", "adopt", "review_year", "outlay_lakh", "core_lakh", "reserve_lakh", "shares", "text", "heads", "note"}
PLAN_SECTORS = {"social", "industry", "works"}
SEED_KEYS = {"canon", "ensemble"}
AUTONOMY_KEYS = {"autonomous", "stop_at", "list_from"}
ELECTION_KEYS = {"month", "system", "cutoff", "mmp_rule", "accepted"}   # accepted: the user accepted this election's result at its stop (A-PO-E4)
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


def _is_note(dec) -> bool:
    """T-0125: a decision-log row of the steering file ({date, by, text}), kept for the record; it carries no proposal and applies nothing."""
    return isinstance(dec, dict) and "text" in dec and not ({"target", "run", "proposal"} & set(dec))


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
        for st in data["autonomy"].get("stop_at") or []:             # T-0130: a month, or {month, name, why, accepted}
            m = st if isinstance(st, str) else (st or {}).get("month")
            if not _is_label(m) or not (isinstance(st, str) or isinstance(st, dict) and set(st) <= {"month", "name", "why", "accepted"}):
                raise SteerError("autonomy.stop_at items are 'YYYY-MM' or {month, name, why, accepted}")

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
        if "set_param" in d and not _is_label(d.get("from")):                   # T-0130: applied by the params engine in its month
            raise SteerError(f"directive {d['id']}: set_param needs from: YYYY-MM")
        if "pin" in d and (not isinstance(d["pin"], str) or not d["pin"].startswith("k7.") or "outcome" not in d):
            raise SteerError(f"directive {d['id']}: a pin is {{pin: k7.<menu>, outcome: \"...\"}}")

    for name in ("shocks", "proposals"):
        for x in data.get(name) or []:
            if not (isinstance(x, dict) and "id" in x):
                raise SteerError(f"each {name} item is a mapping with an id")
    for p in data.get("plans") or []:                       # T-0132 (A-J3j): a plan sized in the Planning Board working session
        if not (isinstance(p, dict) and "id" in p):
            raise SteerError("each plans item is a mapping with an id")
        _keys(p, PLAN_KEYS, f"plan {p['id']}")
        for k in ("start", "end", "adopt"):
            if not _is_label(p.get(k)):
                raise SteerError(f"plan {p['id']}: {k} must be YYYY-MM")
        if not isinstance(p.get("review_year"), int):
            raise SteerError(f"plan {p['id']}: review_year must be an integer")
        if not isinstance(p.get("outlay_lakh"), (int, float)) or p["outlay_lakh"] <= 0:
            raise SteerError(f"plan {p['id']}: outlay_lakh must be a positive number")
        sh = p.get("shares")
        if not (isinstance(sh, dict) and set(sh) == PLAN_SECTORS and all(isinstance(v, (int, float)) and v > 0 for v in sh.values())
                and abs(sum(sh.values()) - 1.0) < 1e-6):
            raise SteerError(f"plan {p['id']}: shares must give social, industry and works, positive, summing to 1")
    if "parliament" in data:                     # D29: the user's role in the House
        from ..legislature.floor import validate as _floor_validate
        errs = _floor_validate(data["parliament"])
        if errs:
            raise SteerError(errs[0])
    for sv in data.get("soviet") or []:                     # A-J3p: the user's decision on a drawn Soviet offer, so the stop is passed on the rerun
        if not (isinstance(sv, dict) and "id" in sv):
            raise SteerError("each soviet item is a mapping with an id")
        _keys(sv, SOVIET_KEYS, f"soviet {sv['id']}")
        if not _is_label(sv.get("label")) or sv.get("decision") not in ("signed", "declined"):
            raise SteerError(f"soviet {sv['id']}: label (the month of the offer, YYYY-MM) and decision (signed or declined) are required")
        if sv["decision"] == "signed" and not (isinstance(sv.get("credit_lakh"), (int, float)) and not isinstance(sv["credit_lakh"], bool) and sv["credit_lakh"] > 0):
            raise SteerError(f"soviet {sv['id']}: a signed credit needs credit_lakh > 0")
    for dc in data.get("declined") or []:                   # B1: a drawn party founding or split (or a quota, an offer) the user declined
        if not (isinstance(dc, dict) and "id" in dc):
            raise SteerError("each declined item is a mapping with an id")
        _keys(dc, DECLINED_KEYS, f"declined {dc['id']}")
        if dc.get("kind") not in DECLINABLE or not _is_label(dc.get("label")):
            raise SteerError(f"declined {dc['id']}: kind (one of {list(DECLINABLE)}) and label (the month of the draw, YYYY-MM) are required")
    camp = data.get("campaign") or {}                       # A4 (D44): campaign."<year>-local": the parties' effort and local understandings
    if not isinstance(camp, dict):
        raise SteerError("campaign is a mapping from '<year>-local' to an answer")
    for ck, ca in camp.items():
        if not (isinstance(ck, str) and len(ck) == 10 and ck[:4].isdigit() and ck[4:] == "-local"):
            raise SteerError(f"campaign key {ck!r}: use '<year>-local' (e.g. '1960-local')")
        if not isinstance(ca, dict):
            raise SteerError(f"campaign {ck}: an answer is a mapping")
        _keys(ca, CAMPAIGN_KEYS, f"campaign {ck}")
        if not isinstance(ca.get("accepted"), bool):
            raise SteerError(f"campaign {ck}: accepted (true or false) is required")
        ef = ca.get("effort") or {}
        if not isinstance(ef, dict) or any(not isinstance(k, str) or not isinstance(v, (int, float)) or isinstance(v, bool) or abs(v) > 0.5 for k, v in ef.items()):
            raise SteerError(f"campaign {ck}: effort is {{party: log-share shift}} with each shift a number within +-0.5")
        for sd in ca.get("stand_down") or []:
            if not (isinstance(sd, dict) and isinstance(sd.get("party"), str) and sd.get("division") in CAMPAIGN_DIVISIONS) or set(sd) - {"party", "division"}:
                raise SteerError(f"campaign {ck}: each stand_down is {{party, division}} with division one of {list(CAMPAIGN_DIVISIONS)}")
    for cb in data.get("cabinet") or []:                    # A2 (A-PO-F1): the halt names a Prime Minister or minister (legislature reads it with params/cabinet.yaml)
        if not (isinstance(cb, dict) and "id" in cb):
            raise SteerError("each cabinet item is a mapping with an id")
        _keys(cb, CABINET_KEYS, f"cabinet {cb['id']}")
        if not _is_label(cb.get("from")) or not isinstance(cb.get("portfolio"), str) or not isinstance(cb.get("name"), str):
            raise SteerError(f"cabinet {cb['id']}: from (YYYY-MM), portfolio and name are required")
    for cr in data.get("credits") or []:                    # A9 (A-PF-P6b): a signed foreign credit and its draw schedule through the Annual Plan
        if not (isinstance(cr, dict) and "id" in cr):
            raise SteerError("each credits item is a mapping with an id")
        _keys(cr, CREDIT_KEYS, f"credit {cr['id']}")
        for k in ("signed", "draw_from"):
            if not _is_label(cr.get(k)):
                raise SteerError(f"credit {cr['id']}: {k} (YYYY-MM) is required")
        for k, lo in (("amount_lakh", 0.0), ("draw_years", 0.0), ("rate", -1e-12), ("term_years", 0.0)):
            v = cr.get(k)
            if not isinstance(v, (int, float)) or isinstance(v, bool) or not v > lo:
                raise SteerError(f"credit {cr['id']}: {k} must be a number above {max(lo, 0)}")
    for bp in data.get("budget") or []:                     # T-0145 item 2: a head pinned in a budget month (the June working session writes these)
        if not (isinstance(bp, dict) and "id" in bp):
            raise SteerError("each budget item is a mapping with an id")
        _keys(bp, BUDGET_PIN_KEYS, f"budget pin {bp['id']}")
        if not isinstance(bp.get("head"), str) or not _is_label(bp.get("from")):
            raise SteerError(f"budget pin {bp['id']}: head (a budget head) and from (the budget month, YYYY-MM) are required")
        modes = [k for k in ("set", "add", "growth") if k in bp]
        if len(modes) != 1 or not isinstance(bp[modes[0]], (int, float)) or isinstance(bp[modes[0]], bool):
            raise SteerError(f"budget pin {bp['id']}: give exactly one numeric set (Rs lakh), add (Rs lakh) or growth (a fraction on the head)")
    if "bridge" in data and not isinstance(data["bridge"], bool):
        raise SteerError("bridge must be true or false")
    if bridge_active(data):
        for sh in data.get("shocks") or []:
            _validate_bridged(sh)

    for dec in data.get("decisions") or []:
        if not isinstance(dec, dict):
            raise SteerError("each decision is a mapping")
        if _is_note(dec):
            continue
        _keys(dec, DECISION_KEYS, "decision")
        for req in ("target", "run", "proposal", "approved"):
            if req not in dec:
                raise SteerError(f"decision {dec.get('proposal')}: missing '{req}'")
        if dec["approved"] is not True:
            raise SteerError(f"decision {dec['proposal']}: only approved: true is applied")
        if "value" in dec and not isinstance(dec["value"], dict):
            raise SteerError(f"decision {dec['proposal']}: value must be a mapping of overrides")
    return data


# ---------------------------------------------------------------------------------------------- the shock bridge (T-0089 item 1, A-PO-B1)
BRIDGE_FROM = 1955                     # A-PO-B1: the first year whose politics and legislature shocks the World applies (params/politics_1955.yaml)
BRIDGE_TYPES = ("reposition", "movement_spawn", "event", "story", "pinned_bill", "party_found", "party_split", "party_rename", "lists_dissolve", "front_form")   # T-0111: foundings and splits (A-PO-B2)
BRIDGE_ENGINES = ("politics", "legislature")


def bridge_active(steer: dict) -> bool:
    """True when the World applies this steering file's politics and legislature shocks: year >= 1955, or `bridge: true`. The earlier years' files carry
    shocks that earlier builds already consumed by hand, so they stay recorded only."""
    return bool(steer.get("bridge")) or int(steer.get("year", 0)) >= BRIDGE_FROM


def _bridge_label(sh: dict) -> str | None:
    """The month a bridged shock acts: value.label; a story with p 1.0 and a window acts at the window's start; a pinned bill at its `introduce` month."""
    v = sh.get("value") or {}
    if v.get("type") == "pinned_bill":
        return v.get("introduce")
    if v.get("label"):
        return v["label"]
    if v.get("type") == "story" and v.get("p") == 1.0 and isinstance(v.get("window"), list) and v["window"]:
        return v["window"][0]
    return None


def is_bridged(sh: dict) -> bool:
    """Whether the bridge carries this shock: a politics or legislature engine, a bridged type, and (for a story) a `party_split_hazard_mult`. The stories
    without one (S1, S5, S8 are dated news; S2, S4, S6 are menus; S7 is named from other draws) are skipped."""
    v = sh.get("value")
    if sh.get("engine") not in BRIDGE_ENGINES or not isinstance(v, dict) or v.get("type") not in BRIDGE_TYPES:
        return False
    if v["type"] == "story" and "party_split_hazard_mult" not in v:
        return False
    return True


def _validate_bridged(sh: dict) -> None:
    if not is_bridged(sh):
        return
    v, t = sh["value"], sh["value"]["type"]
    where = f"shock {sh['id']}"
    lab = _bridge_label(sh)
    if not _is_label(lab):
        raise SteerError(f"{where}: needs a YYYY-MM label ({'introduce' if t == 'pinned_bill' else 'label, or a story window'})")
    need = {"reposition": ("party", "pos"), "movement_spawn": ("key", "issue"), "event": ("months",), "story": ("months", "party_split_hazard_mult"),
            "pinned_bill": ("title", "pass_by", "effect"), "party_found": (), "party_split": ("party",), "party_rename": ("party", "name", "short"), "lists_dissolve": ("party", "into"), "front_form": ("name", "members")}[t]
    for k in need:
        if k not in v:
            raise SteerError(f"{where}: {t} needs '{k}'")
    if t == "party_found" and not (v.get("from_movement") or isinstance(v.get("party"), dict)):
        raise SteerError(f"{where}: party_found needs 'from_movement' (a movement key) or 'party' (a party definition)")
    if t == "pinned_bill":
        if sh.get("engine") != "legislature":
            raise SteerError(f"{where}: a pinned_bill belongs to the legislature engine")
        if not _is_label(v["pass_by"]) or v["pass_by"] < v["introduce"]:
            raise SteerError(f"{where}: pass_by must be a YYYY-MM label not before introduce")
        r = (v["effect"] or {}).get("reserved_sc_seats")
        if r is not None and not (isinstance(r, dict) and all(isinstance(n, int) and n >= 0 for n in r.values())):   # A-LG-P2: an Act with no seat effect
            raise SteerError(f"{where}: effect.reserved_sc_seats must map divisions to seat counts")
    elif sh.get("engine") != "politics":
        raise SteerError(f"{where}: a {t} belongs to the politics engine")
    if t == "story" and not all(isinstance(m, (int, float)) and m > 0 for m in v["party_split_hazard_mult"].values()):
        raise SteerError(f"{where}: party_split_hazard_mult must map parties to positive numbers")
    if t in ("event", "movement_spawn") and v.get("target"):
        from . import news
        news._validate_spec({"months": 1, "target": v["target"]})


def bridged(steer: dict, engine: str | None = None) -> list[dict]:
    """The shocks the World applies from this steering file (empty before the bridge year): [{id, item, engine, label, value}] in file order."""
    if not bridge_active(steer):
        return []
    out = []
    for sh in steer.get("shocks") or []:
        if is_bridged(sh) and (engine is None or sh["engine"] == engine):
            out.append({"id": sh["id"], "item": sh.get("item"), "engine": sh["engine"], "label": _bridge_label(sh), "value": sh["value"]})
    return out


def load_file(path: Path, year: int | None = None) -> dict:
    data = yamlcache.load(Path(path))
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
    apply_pins(w, pins_of(steer))
    w.steer = steer
    return w


def pins_of(steer: dict) -> dict:
    """The pins of a steering object: menu key -> outcome, from its pin directives (pin: k7.<menu>)."""
    return {d["pin"][len("k7."):]: d["outcome"] for d in steer.get("directives") or [] if "pin" in d}


def apply_pins(world: World, pins: dict) -> None:
    """Set the negotiations engine's pins (merged). A pin of a menu already drawn and pending takes its outcome now."""
    eng = world.by_key.get("negotiations")
    if eng is None:
        raise SteerError("no negotiations engine in this World: pins cannot be applied")
    eng.set_pins(dict(pins))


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


def run_id_for(steer: dict) -> str:
    """The run id of the year's steering run: world-<first month>_<YYYY-12>-steer-s<canon seed>. The first month is the
    month after the tick of the start_from World."""
    sf = steer.get("start_from")
    if not isinstance(sf, str):
        raise SteerError(f"steering {steer['year']}: start_from must be a saved World to name its run")
    tick = json.loads((paths.RUNS / sf / "world.json").read_text(encoding="utf-8")).get("tick")
    if not tick:
        raise SteerError(f"start_from {sf} has no tick")
    y, m = parse_label(tick)
    start = f"{y + 1}-01" if m == 12 else f"{y}-{m + 1:02d}"
    return f"world-{start}_{default_end(steer)}-steer-s{steer['seeds']['canon']}"


def resolve_decisions(steer: dict) -> list[dict]:
    """The steering file's decisions, each resolved to the proposal it names (in the run's proposals.json), sorted by
    the proposal's iso date: {target, id, run, iso, shock (approved, with the value overrides), when (year, month)}."""
    out = []
    cache: dict[str, list] = {}
    for dec in steer.get("decisions") or []:
        if _is_note(dec):
            continue
        run = dec["run"]
        if run not in cache:
            p = paths.RUNS / run / "proposals.json"
            if not p.is_file():
                raise SteerError(f"decision: proposals of run {run} not found ({p})")
            cache[run] = json.loads(p.read_text(encoding="utf-8"))
        found = [x for x in cache[run] if x.get("id") == dec["proposal"]]
        if len(found) != 1 or "shock" not in found[0]:
            raise SteerError(f"decision: proposal {dec['proposal']} with a shock is not in run {run}")
        x = found[0]
        sh = dict(x["shock"], approved=True)
        if "value" in dec:
            sh["value"] = {**(sh.get("value") or {}), **dec["value"]}
        y, m = int(x["iso"][:4]), int(x["iso"][5:7])
        out.append({"target": dec["target"], "id": x["id"], "run": run, "iso": x["iso"], "shock": sh,
                    "when": (y, m)})
    return sorted(out, key=lambda d: d["iso"])


def approve(steer: dict, run_id: str | None = None, write: bool = False) -> Path:
    """`approve <year>`: copy the steering run's world/ to world_approved/ (a new folder: an existing one is an error),
    load it, apply the steering file's decisions in iso order through each target engine's apply_decision(world,
    decision), and save it back. With write, the canon_runs.yaml row and the world_modes.yaml import rule for the year
    are written too (write_approval). Returns the world_approved folder."""
    from .runner import make_world

    steer = validate(copy.deepcopy(steer))
    run_id = run_id or run_id_for(steer)
    folder = paths.RUNS / run_id
    src = folder / "world"
    dst = folder / "world_approved"
    if not (src / "world.json").is_file():
        raise SteerError(f"no run world at {src}")
    if dst.exists():
        raise FileExistsError(f"{dst} exists; an approved World is never overwritten")
    decisions = resolve_decisions(steer)
    shutil.copytree(src, dst)
    w0 = make_world(seed=steer["seeds"]["canon"])
    w = World.load(dst, w0.engines, w0.modes)
    by = {e.key: e for e in w.engines}
    for d in decisions:
        eng = by.get(d["target"])
        if eng is None or not hasattr(eng, "apply_decision"):
            raise SteerError(f"decision {d['id']}: engine '{d['target']}' has no apply_decision")
        eng.apply_decision(w, d)
        print(d["iso"], d["shock"].get("decision"), json.dumps(d["shock"].get("value"), ensure_ascii=False)[:100])
    w.save(dst)
    if write:
        write_approval(steer, run_id)
    return dst


def write_approval(steer: dict, run_id: str) -> None:
    """approve --write: the canon_runs.yaml row for the year's span (month = the run) and the world_modes.yaml import
    rule for the year, appended or inserted as text so the files' comments stay. Canon: only after the user's approval."""
    import re
    from .canon import CANON_RUNS

    year = steer["year"]
    start = run_id.split("_", 1)[0][len("world-"):]
    row = f'- {{span: "{start}..{year}-12", month: {run_id}}}\n'
    text = CANON_RUNS.read_text(encoding="utf-8")
    if row not in text:
        CANON_RUNS.write_text(text.rstrip("\n") + "\n" + row, encoding="utf-8")
    modes_p = paths.SIM / "params" / "world_modes.yaml"
    lines = modes_p.read_text(encoding="utf-8").splitlines(keepends=True)
    if any(ln.startswith(f'  - {{years: "{year}"') for ln in lines):
        return
    template = next((ln for ln in lines if 'years: "1947-1949"' in ln and "mode: import" in ln), None)
    if template is None:
        raise SteerError("world_modes.yaml has no import rule to copy the engine list from")
    engines = re.search(r"engines: (\[[^\]]*\])", template).group(1)
    new_rule = f'  - {{years: "{year}", engines: {engines}, mode: import}}\n'
    idx = next((k for k, ln in enumerate(lines) if ln.startswith('  - {years: "1950-"')), None)
    if idx is None:
        raise SteerError("world_modes.yaml has no 1950- rule to insert before")
    lines.insert(idx, new_rule)
    modes_p.write_text("".join(lines), encoding="utf-8")


__all__ = ["SteerError", "validate", "load", "load_file", "load_world", "path_for", "first_label", "default_end",
           "approve", "resolve_decisions", "run_id_for", "pins_of", "apply_pins", "bridge_active", "bridged", "is_bridged"]


def declined(world, kind: str, label: str, party: str | None = None) -> dict | None:
    """B1: the steer's `declined` entry for a draw of `kind` in month `label` (and of `party`, when the entry names one), or None."""
    for dc in ((getattr(world, "steer", None) or {}).get("declined") or []):
        if dc.get("kind") == kind and str(dc.get("label")) == label and (not dc.get("party") or dc.get("party") == party):
            return dc
    return None
