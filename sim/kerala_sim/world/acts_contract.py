"""The act effects contract (D28, packet P1 of D27): every entry that can still be enacted carries effects that change the World.

    effects_of(entry)                 -> [effect]   the entry's effects; legacy `instrument` items become set_param effects (via: instrument)
    merge_effects(entries)                          entries written before P1 take their effects from policy/catalogue/_effects.yaml
    Readers.load().reads(path)        -> engine | None   who reads a lever (policy/readers.yaml)
    builds()                          -> {id: row}  policy/builds.yaml
    check_entry(e, ...)               -> [error]    the contract's checks for one entry
    must_carry(e, contract_from, in_force) -> bool  the entry falls under the contract
    substantive(e, ...)               -> bool       at least one effect that does something in its own right
    effect_label(base_label, commence, at) -> "YYYY-MM"   when an effect comes into force
"""
from __future__ import annotations

import copy
import re
from functools import lru_cache
from pathlib import Path

from .. import paths, yamlcache
from .levers import _set

POLICY = paths.SIM / "policy"
READERS_PATH = POLICY / "readers.yaml"
BUILDS_PATH = POLICY / "builds.yaml"
EFFECTS_PATH = POLICY / "catalogue" / "_effects.yaml"
TYPES = ("set_param", "switch", "institution", "programme", "build")
_LABEL = re.compile(r"^\d{4}-\d{2}$")


# ---------------------------------------------------------------- dates
def add_months(label: str, n: int) -> str:
    t = int(label[:4]) * 12 + int(label[5:7]) - 1 + int(n)
    return f"{t // 12:04d}-{t % 12 + 1:02d}"


def _when(spec, base: str) -> str:
    if spec is None:
        return base
    if isinstance(spec, str):
        return spec
    if isinstance(spec, dict):
        if spec.get("date"):
            return str(spec["date"])
        return add_months(base, int(spec.get("months_after", 0)))
    return base


def effect_label(base_label: str, commence=None, at=None) -> str:
    """A-AC-1: the act commences at `base_label` (the month its enactment is handled) unless `commence` moves it; an effect's own `at`
    is counted from the commencement (`{months_after: n}`) or is a month ("YYYY-MM"). Never earlier than the base."""
    c = _when(commence, base_label)
    lab = _when(at, c)
    return max(lab, base_label)


# ---------------------------------------------------------------- effects of an entry
def effects_of(entry: dict) -> list[dict]:
    """The entry's effects: its `effects` list, then each legacy `instrument` item as a set_param effect marked `via: instrument`
    (the params engine applies those, as before P1). A spending-family instrument ({head, growth}) is the budget pass's, not an effect."""
    out = [dict(f) for f in (entry.get("effects") or []) if isinstance(f, dict)]
    for i in entry.get("instrument") or []:
        if isinstance(i, dict) and i.get("param"):
            f = {"type": "set_param", "param": i["param"], "via": "instrument"}
            for k in ("value", "delta", "relative"):
                if k in i:
                    f[k] = i[k]
            out.append(f)
        elif isinstance(i, dict) and i.get("head"):
            out.append({"type": "budget_step", "head": i["head"], "growth": i.get("growth"), "via": "instrument"})
    return out


def merge_effects(entries: list[dict], path: Path | None = None) -> None:
    """D28 P1-U6: effects for entries written before P1 live in _effects.yaml {id: {effects, commence, since_in_force}}; an entry's own
    `effects` win. Ids in the file that name no entry are kept out (the validator reports them)."""
    p = Path(path) if path is not None else EFFECTS_PATH
    if not p.is_file():
        return
    data = (yamlcache.load(p) or {}).get("entries") or {}
    by_id = {e.get("id"): e for e in entries}
    for i, spec in data.items():
        e = by_id.get(i)
        if e is None or not isinstance(spec, dict):
            continue
        if not e.get("effects") and spec.get("effects"):
            e["effects"] = [dict(f) for f in spec["effects"]]
        for k in ("commence", "since_in_force"):
            if k in spec and k not in e:
                e[k] = spec[k]
        e["_effects_file"] = True


def unknown_effect_ids(entries: list[dict], path: Path | None = None) -> list[str]:
    p = Path(path) if path is not None else EFFECTS_PATH
    if not p.is_file():
        return []
    ids = {e.get("id") for e in entries}
    return sorted(i for i in ((yamlcache.load(p) or {}).get("entries") or {}) if i not in ids)


# ---------------------------------------------------------------- readers
class Readers:
    def __init__(self, data: dict, root: Path | None = None):
        self.root = Path(root) if root is not None else paths.SIM
        self.engines = data.get("engines") or {}
        self.overlays = data.get("overlay") or {}
        self._bases: dict = {}

    @classmethod
    def load(cls, path: Path | None = None) -> "Readers":
        p = Path(path) if path is not None else READERS_PATH
        return cls(yamlcache.load(p) or {})

    def _base(self, prefix: str) -> dict:
        if prefix not in self._bases:
            spec = self.overlays[prefix]
            self._bases[prefix] = yamlcache.load(self.root / spec["params"]) or {}
        return self._bases[prefix]

    def reads(self, path: str) -> str | None:
        """The engine that reads lever `path`, or None."""
        for eng, spec in self.engines.items():
            if path in (spec.get("paths") or []) or any(path.startswith(p) for p in spec.get("prefixes") or []):
                return eng
        for prefix, spec in self.overlays.items():
            if path.startswith(prefix + "."):
                d = copy.deepcopy(self._base(prefix))
                for m in spec.get("open_maps") or []:
                    d.setdefault(m, {})
                if _set(d, path[len(prefix) + 1:].split("."), 1, tuple(spec.get("open_maps") or ())):
                    return prefix
        return None


@lru_cache(maxsize=1)
def _builds_cached(path: str) -> dict:
    return dict((yamlcache.load(Path(path)) or {}).get("builds") or {})


def builds(path: Path | None = None) -> dict:
    return _builds_cached(str(Path(path) if path is not None else BUILDS_PATH))


def open_builds(entry: dict, register: dict | None = None) -> list[str]:
    reg = register if register is not None else builds()
    return [f["id"] for f in effects_of(entry) if f.get("type") == "build" and (reg.get(f["id"]) or {}).get("status") != "done"]


# ---------------------------------------------------------------- the contract
def must_carry(entry: dict, contract_from: str, in_force: set | None = None) -> bool:
    """D28 section 2: every entry except analogues and decoys, unless it is history (a canon entry adopted before the contract, or in
    force in the approved World). `available.until` before the contract also exempts it."""
    if entry.get("origin") in ("analogue", "family") or entry.get("decoy"):
        return False
    c = entry.get("canon")
    if isinstance(c, dict) and str(c.get("adopted") or "9999-99") < contract_from:
        return False
    if in_force and entry.get("id") in in_force and not entry.get("since_in_force"):
        return False
    until = (entry.get("available") or {}).get("until")
    if until and str(until) < contract_from:
        return False
    return True


def _known(tree, path: str, new_params: set) -> bool:
    return (tree is not None and tree.has(path)) or path in new_params


def substantive(entry: dict, tree=None, readers: Readers | None = None) -> bool:
    """At least one effect that does something in its own right: a read set_param, a switch, a build, a spending step, or an institution
    or programme that costs something. A treaty initiative also passes with a `negotiation` (K7 outcomes carry effects) or with its own
    (not prior-filled) foreign stances, which move the foreign engine's relations."""
    readers = readers or Readers.load()
    if entry.get("kind") == "treaty_initiative":
        if entry.get("negotiation"):
            return True
        if ((entry.get("stances") or {}).get("foreign")) and "stances" not in (entry.get("prior_fields") or []):
            return True
    for f in effects_of(entry):
        t = f.get("type")
        if t in ("switch", "build", "budget_step"):
            return True
        if t in ("institution", "programme"):
            s, a, _ = cost_of(entry, f)
            if s > 0 or a > 0:
                return True
        if t == "set_param" and readers.reads(f["param"]):
            return True
    return False


def check_entry(entry: dict, tree=None, readers: Readers | None = None, register: dict | None = None,
                contract_from: str = "1959-01", in_force: set | None = None) -> list[str]:
    """The contract's errors for one entry (D28 sections 2-4). Every declared effect is checked whatever the entry's status; the
    requirement to carry a substantive effect applies only when must_carry."""
    readers = readers or Readers.load()
    register = register if register is not None else builds()
    i = entry.get("id", "?")
    errs: list[str] = []
    new_params = {(n.get("param") if isinstance(n, dict) else n) for n in entry.get("new_params") or []}
    effs = effects_of(entry)
    mc = must_carry(entry, contract_from, in_force)
    has_build = any(f.get("type") == "build" for f in effs)
    if entry.get("commence") is not None:
        c = entry["commence"]
        if not (isinstance(c, dict) and (("months_after" in c) or _LABEL.match(str(c.get("date", ""))))):
            errs.append(f"{i}: commence must be {{months_after: n}} or {{date: YYYY-MM}}")
    for n, f in enumerate(effs):
        t = f.get("type")
        where = f"{i}: effect {n + 1} ({t})"
        at = f.get("at")
        if at is not None and not (isinstance(at, dict) and "months_after" in at) and not _LABEL.match(str(at)):
            errs.append(f"{where}: at must be {{months_after: n}} or YYYY-MM")
        if t == "budget_step":
            continue
        if t not in TYPES:
            errs.append(f"{where}: unknown effect type (one of {', '.join(TYPES)})")
            continue
        if t == "set_param":
            p = f.get("param")
            if not p or ("value" not in f and "delta" not in f):
                errs.append(f"{where}: needs param and value (or delta)")
                continue
            if not _known(tree, p, new_params):
                errs.append(f"{where}: lever '{p}' is not in the param tree or new_params")
            elif mc and not readers.reads(p) and not has_build:     # history (canon before the contract) keeps its paper instruments
                errs.append(f"{where}: no engine reads '{p}' (policy/readers.yaml) and the entry has no build that will")
        elif t == "switch":
            link = f.get("link")
            if not link or not _known(tree, f"{link}.live_from", new_params):
                errs.append(f"{where}: '{link}.live_from' is not a lever")
        elif t in ("institution", "programme"):
            if not f.get("name") or not f.get("head"):
                errs.append(f"{where}: needs name and head")
            for k in ("setup_lakh", "annual_lakh"):
                if f.get(k) is not None and float(f[k]) < 0:
                    errs.append(f"{where}: {k} is negative")
            if t == "programme":
                if float(f.get("build_up_years", 1) or 1) <= 0:
                    errs.append(f"{where}: build_up_years must be positive")
                d = f.get("drives")
                if d:
                    if not d.get("param") or "to" not in d:
                        errs.append(f"{where}: drives needs param and to")
                    elif not _known(tree, d["param"], new_params) or not readers.reads(d["param"]):
                        errs.append(f"{where}: driven lever '{d['param']}' is not a read lever")
        elif t == "build":
            if f.get("id") not in register:
                errs.append(f"{where}: build '{f.get('id')}' is not in policy/builds.yaml")
    if mc and not substantive(entry, tree, readers):
        errs.append(f"{i}: carries no effect that changes the World (D28: an act is never just paper)")
    return errs


def cost_of(entry: dict, effect: dict) -> tuple[float, float, bool]:
    """(setup_lakh, annual_lakh, from_prior): the effect's own costs, else the entry's cost block (P1-U5: priors flagged)."""
    s, a = effect.get("setup_lakh"), effect.get("annual_lakh")
    prior = False
    c = entry.get("cost") or {}
    if s is None:
        s = c.get("setup_lakh")
        prior = prior or "cost" in (entry.get("prior_fields") or [])
    if a is None:
        a = c.get("annual_lakh")
        prior = prior or "cost" in (entry.get("prior_fields") or [])
    return float(s or 0.0), float(a or 0.0), bool(prior)
