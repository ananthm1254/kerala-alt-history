"""The policy catalogue (D5 section 1, task T-0066): policies held as data, for the government agent (T-0069).

`Catalogue.load()` reads every `*.yaml` in `sim/policy/catalogue/` (names starting with `_` are not entry files), then
generates the parametric families of `_families.yaml` (origin `family`). Nothing in the engines reads it yet.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

import yaml

from .. import paths, yamlcache
from . import india_calendar
from .params_tree import ParamTree

CATALOGUE_DIR = paths.SIM / "policy" / "catalogue"
POLITICS_POLICIES = paths.SIM / "params" / "politics_policies.yaml"
MATRIX_CSV = paths.SIM / "design" / "interaction_matrix.csv"

KINDS = ("act", "money_measure", "executive", "institution", "treaty_initiative", "programme")
ORIGINS = ("canon", "transplant", "mirror", "analogue", "user", "family")
IMPORTANCE = ("minor", "normal", "major", "critical")
DOMAINS = ("land", "labour", "tax", "spending", "education", "health", "food", "industry", "money", "trade",
           "foreign", "defence", "language", "community", "constitution", "media", "science", "social",
           "transport", "power")
REQUIRED = ("id", "title", "domain", "kind", "origin", "importance")
_LABEL = re.compile(r"^\d{4}-\d{2}$")


class CatalogueError(Exception):
    pass


# ---------------------------------------------------------------- the `when` parser (no eval)
_TOKEN = re.compile(r"\s*(?:(\d+(?:\.\d+)?)|([A-Za-z_][A-Za-z_0-9.]*)|(<=|>=|==|!=|<|>|\(|\)))")
_CMP = {"<", "<=", ">", ">=", "==", "!="}


def _tokenise(text: str) -> list[tuple[str, object]]:
    out: list[tuple[str, object]] = []
    pos = 0
    text = text.rstrip()
    while pos < len(text):
        m = _TOKEN.match(text, pos)
        if not m or m.end() == pos:
            raise CatalogueError(f"when: cannot parse {text!r} at {pos}")
        num, name, op = m.groups()
        if num is not None:
            out.append(("num", float(num)))
        elif name is not None:
            low = name.lower()
            out.append(("kw", low) if low in ("and", "or", "not") else ("name", name))
        else:
            out.append(("op", op))
        pos = m.end()
    return out


class _Missing(Exception):
    """A name has no value in the context: the whole condition is false."""


class _Parser:
    def __init__(self, tokens, ctx):
        self.t, self.i, self.ctx = tokens, 0, ctx

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None)

    def take(self):
        tok = self.peek()
        self.i += 1
        return tok

    def parse(self):
        v = self.or_()
        if self.i != len(self.t):
            raise CatalogueError("when: trailing tokens")
        return v

    def or_(self):
        v = self.and_()
        while self.peek() == ("kw", "or"):
            self.take()
            r = self.and_()
            v = bool(v) or bool(r)
        return v

    def and_(self):
        v = self.not_()
        while self.peek() == ("kw", "and"):
            self.take()
            r = self.not_()
            v = bool(v) and bool(r)
        return v

    def not_(self):
        if self.peek() == ("kw", "not"):
            self.take()
            return not self.not_()
        return self.cmp_()

    def cmp_(self):
        left = self.atom()
        kind, val = self.peek()
        if kind == "op" and val in _CMP:
            self.take()
            right = self.atom()
            return {"<": left < right, "<=": left <= right, ">": left > right, ">=": left >= right,
                    "==": left == right, "!=": left != right}[val]
        return left

    def atom(self):
        kind, val = self.take()
        if kind == "num":
            return val
        if kind == "name":
            if val not in self.ctx:
                raise _Missing(val)
            return self.ctx[val]
        if kind == "op" and val == "(":
            v = self.or_()
            if self.take() != ("op", ")"):
                raise CatalogueError("when: missing )")
            return v
        raise CatalogueError(f"when: unexpected {val!r}")


def eval_when(text: str, ctx: dict | None) -> bool:
    """Evaluate a `when` string over ctx with the small grammar: names, numbers, < <= > >= == != and or not, brackets.
    A missing name makes the condition false. Anything outside the grammar raises CatalogueError. Never `eval`."""
    tokens = _tokenise(str(text))
    try:
        return bool(_Parser(tokens, ctx or {}).parse())
    except _Missing:
        return False
    except TypeError as e:
        raise CatalogueError(f"when: bad operand in {text!r}: {e}")


# ---------------------------------------------------------------- families
def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def spending_heads(ledger_path: Path | None = None, fiscal_path: Path | None = None) -> list[str]:
    """The budget heads: E1's fiscal heads (econ_fiscal.yaml spend_eps) with the policy ledger applied in year order
    (set_head adds, add_to_head with rename_to renames, drop_head removes; revenue entries are ignored)."""
    fiscal_path = Path(fiscal_path) if fiscal_path else paths.SIM / "params" / "econ_fiscal.yaml"
    ledger_path = Path(ledger_path) if ledger_path else paths.SIM / "params" / "policy_ledger.yaml"
    heads: list[str] = []
    if fiscal_path.exists():
        data = yamlcache.load(fiscal_path) or {}
        heads = list((data.get("spend_eps") or {}).keys())
    if ledger_path.exists():
        data = yamlcache.load(ledger_path) or {}
        rows = sorted(data.get("entries") or [], key=lambda e: (e.get("year", 0), str(e.get("id"))))
        for e in rows:
            k, h = e.get("kind"), e.get("head")
            if k == "set_head" and h not in heads:
                heads.append(h)
            elif k == "add_to_head":
                if e.get("rename_to") and h in heads:
                    heads[heads.index(h)] = e["rename_to"]
                elif h not in heads:
                    heads.append(h)
            elif k == "drop_head" and h in heads:
                heads.remove(h)
    return heads


def generate_family_entries(families: dict, tree: ParamTree, heads: list[str]) -> tuple[list[dict], dict]:
    """Entries of the three families and a {family: count} report. A family that finds no param generates nothing."""
    out: list[dict] = []
    counts: dict[str, int] = {}
    for fam, spec in (families or {}).items():
        spec = spec or {}
        base = {"domain": spec.get("domain", "tax"), "kind": spec.get("kind", "money_measure"), "origin": "family",
                "importance": spec.get("importance", "minor"),
                "available": {"from": spec.get("available_from", "1952-01")},
                "controversy": spec.get("controversy"), "stances": spec.get("stances"), "shift": spec.get("shift"),
                "repeatable": spec.get("repeatable"), "cooldown_months": spec.get("cooldown_months"), "politics": spec.get("politics"),
                "reverse_cooldown_months": spec.get("reverse_cooldown_months"),
                "evidence": [f"_families.yaml {fam}: weak assumption A-CT (ENGINES.md)"]}
        n = 0
        if fam == "disaster_relief":
            out.append({"id": "family.disaster_relief.relief", "title": "Relief after a disaster", "domain": "spending", "kind": "executive",
                        "origin": "family", "importance": spec.get("importance", "normal"), "relief": True, "repeatable": True,
                        "available": {"from": spec.get("available_from", "1952-01"), "when": "disaster_damage > 0.05"},
                        "cost": {"setup_lakh": 0.0, "annual_lakh": float(spec.get("annual_lakh", 20.0))}, "controversy": spec.get("controversy", 0.1),
                        "evidence": ["_families.yaml disaster_relief: weak assumption A-CT10 (a relief cost of Rs 20 lakh, a placeholder)"]})
            counts[fam] = 1
            continue
        if fam == "spending_head_growth":
            for head in heads:
                for var, g in (spec.get("variants") or {}).items():
                    e = dict(base, domain="spending", id=f"family.{fam}.{_slug(head)}.{var}",
                             title=f"{head}: {g:+.0%}", instrument=[{"head": head, "growth": g}])
                    e["controversy"] = (spec.get("controversy_by_variant") or {}).get(var, spec.get("controversy"))
                    out.append({k: v for k, v in e.items() if v is not None})
                    n += 1
        else:
            if fam == "tax_rate_step":
                targets = [p for p in (spec.get("params") or []) if tree.has(p)]
            else:  # wage_floor_step and any other prefix family
                prefix = spec.get("prefix", "labour.min_wage.")
                targets = sorted(p for p in tree.params if p.startswith(prefix))
            for p in targets:
                step = (spec.get("param_steps") or {}).get(p, spec.get("step"))     # T-0068b: one rupee an acre, a tenth of a schedule
                for var, sign in (spec.get("variants") or {"raise": 1}).items():
                    cur = tree.params[p].default
                    delta = sign * step
                    ins = {"param": p, "delta": delta, "from_value": cur}
                    if spec.get("relative"):
                        ins["relative"] = True              # a share of the current value (a wage floor raised by 10%)
                    e = dict(base, id=f"family.{fam}.{p}.{var}", title=f"{p}: {var} by {step}",
                             instrument=[ins])
                    if (spec.get("politics_by_variant") or {}).get(var):
                        e["politics"] = spec["politics_by_variant"][var]
                    out.append({k: v for k, v in e.items() if v is not None})
                    n += 1
        counts[fam] = n
    return out, counts


# ---------------------------------------------------------------- weak priors (T-0069b item 11)
PRIORS_PATH = paths.SIM / "params" / "catalogue_priors.yaml"


def apply_priors(entries: list[dict], cfg: dict | None = None) -> None:
    """Fill shift, cost, controversy, stances and politics of transplant, mirror, analogue and family entries from
    params/catalogue_priors.yaml by a rule on domain, kind, importance and the sign of the instrument (A-CT6..A-CT9). A field the
    entry sets is never changed; filled fields are listed in `prior_fields`. Canon entries are untouched (A-CT4)."""
    if cfg is None:
        cfg = yamlcache.load(PRIORS_PATH) if PRIORS_PATH.exists() else None
    if not cfg:
        return
    for e in entries:
        if e.get("origin") not in cfg["origins"] or e.get("canon"):
            continue
        scale = float(cfg["importance_scale"].get(e.get("importance"), 1.0))
        sign = 1.0
        growth = None
        for ins in e.get("instrument") or []:
            if isinstance(ins, dict):
                g = ins.get("growth", ins.get("delta"))
                if isinstance(g, (int, float)):
                    growth = float(g)
                    sign = -1.0 if g < 0 else 1.0
        filled = []
        if not e.get("shift"):
            base = (cfg["shift"].get(e.get("domain")) or {})
            if base:
                e["shift"] = {a: round(sign * float(v) * scale, 4) for a, v in base.items()}
                filled.append("shift")
        cst = e.get("cost")
        if not cst or (isinstance(cst, dict) and set(cst) <= {"lead_months"}):      # T-0068b: a cost block with only lags still takes the prior
            if growth is not None and e.get("domain") == "spending":
                e["cost"] = {"setup_lakh": 0.0, "annual_lakh": round(abs(growth) * float(cfg["family_head_scale_lakh"]) * (1.0 if growth > 0 else 0.0), 3)}
                filled.append("cost")
            else:
                c = cfg["cost"].get(e.get("kind")) or {}
                if c:
                    e["cost"] = {**(cst or {}), **{k: round(float(v) * scale, 3) for k, v in c.items()}}
                    filled.append("cost")
        if e.get("controversy") is None:
            e["controversy"] = float(cfg["controversy"].get(e.get("importance"), 0.3))
            filled.append("controversy")
        if not e.get("stances"):
            st = cfg["stances"].get(e.get("domain"))
            if st:
                e["stances"] = {k: dict(v) for k, v in st.items()}
                filled.append("stances")
        if not e.get("politics") and e.get("kind") in ("act", "programme"):
            k = (cfg.get("politics") or {}).get(e.get("domain"))
            if k:
                e["politics"] = k
                filled.append("politics")
        if filled:
            e["prior_fields"] = filled


# ---------------------------------------------------------------- the catalogue
class Catalogue:
    def __init__(self, entries: list[dict], folder: Path | None = None, family_counts: dict | None = None):
        self.entries = list(entries)
        self.folder = folder
        self.family_counts = family_counts or {}
        self.by_id: dict[str, dict] = {}
        self.duplicates: list[str] = []
        for e in self.entries:
            i = e.get("id")
            if i in self.by_id:
                self.duplicates.append(i)
            else:
                self.by_id[i] = e

    @classmethod
    def load(cls, folder: Path | None = None, tree: ParamTree | None = None,
             heads: list[str] | None = None, priors: bool = True) -> "Catalogue":
        folder = Path(folder) if folder is not None else CATALOGUE_DIR
        entries: list[dict] = []
        for f in sorted(folder.glob("*.yaml"), key=lambda p: p.name):
            if f.name.startswith("_"):
                continue
            data = yamlcache.load(f) or []
            if isinstance(data, dict):
                data = data.get("entries") or []
            for e in data:
                if isinstance(e, dict):
                    e = dict(e)
                    e["_file"] = f.name
                    entries.append(e)
        from . import acts_contract
        acts_contract.merge_effects(entries, folder / "_effects.yaml")   # D28 (P1-U6): effects of entries written before the contract
        rows = india_calendar.load()
        for e in entries:   # a mirror entry opens on the real India date of its calendar row
            if e.get("mirror") and e["mirror"] in rows:
                e["available"] = dict(e.get("available") or {}, **{"from": rows[e["mirror"]]["date"]})
        counts: dict = {}
        fam_file = folder / "_families.yaml"
        if fam_file.exists():
            fam = (yamlcache.load(fam_file) or {}).get("families") or {}
            tree = tree if tree is not None else ParamTree.load()
            gen, counts = generate_family_entries(fam, tree, heads if heads is not None else spending_heads())
            for e in gen:
                e["_file"] = "_families.yaml"
            entries.extend(gen)
        if priors:
            apply_priors(entries)
        return cls(entries, folder, counts)

    def get(self, entry_id: str) -> dict:
        return self.by_id[entry_id]

    # -- time
    def in_force(self, label: str) -> set[str]:
        """Canon entries adopted on or before label and not repealed by it."""
        out = set()
        for e in self.entries:
            c = e.get("canon")
            if not isinstance(c, dict) or not c.get("adopted"):
                continue
            rep = e.get("repealed")
            if str(c["adopted"]) <= label and not (rep and str(rep) <= label):
                out.add(e["id"])
        return out

    def available(self, label: str, in_force, when_ctx: dict | None = None, include_decoys: bool = False) -> list[str]:
        """Entry ids open at label: from/until include it, every `requires` in force, no `excludes` in force, not
        itself in force, and the `when` condition (if any) true over when_ctx."""
        in_force = set(in_force)
        out = []
        for e in self.entries:
            i = e.get("id")
            if i in in_force or e.get("canon") or ((e.get("decoy") or e.get("origin") == "analogue") and not include_decoys):
                continue  # canon entries are history: in force, or repealed and not re-offered; decoys and analogues (other
                          # states' own laws, e.g. Ceylon's citizenship acts) exist only for the backtests
            a = e.get("available") or {}
            if str(a.get("from") or "0000-00") > label or str(a.get("until") or "9999-99") < label:
                continue
            if any(r not in in_force for r in a.get("requires") or []):
                continue
            if any(x in in_force for x in a.get("excludes") or []):
                continue
            if a.get("when") and not eval_when(a["when"], when_ctx):
                continue
            out.append(i)
        return out

    # -- the validator
    def validate(self, tree: ParamTree | None = None, politics_keys: set | None = None,
                 matrix_ids: set | None = None, root: Path | None = None) -> list[str]:
        tree = tree if tree is not None else ParamTree.load()
        if politics_keys is None:
            politics_keys = set((yamlcache.load(POLITICS_POLICIES) or {}).keys()) \
                if POLITICS_POLICIES.exists() else set()
        if matrix_ids is None:
            matrix_ids = set()
            if MATRIX_CSV.exists():
                with open(MATRIX_CSV, newline="", encoding="utf-8") as fh:
                    matrix_ids = {r["id"] for r in csv.DictReader(fh)}
        root = Path(root) if root is not None else paths.ROOT
        ids = set(self.by_id)
        errs: list[str] = []
        rows = india_calendar.load()
        errs.extend(india_calendar.check(rows))
        for d in self.duplicates:
            errs.append(f"{d}: duplicate id")
        for e in self.entries:
            i = e.get("id", "?")
            for f in REQUIRED:
                if e.get(f) in (None, ""):
                    errs.append(f"{i}: missing required field '{f}'")
            for f, allowed in (("kind", KINDS), ("origin", ORIGINS), ("importance", IMPORTANCE), ("domain", DOMAINS)):
                if e.get(f) is not None and e[f] not in allowed:
                    errs.append(f"{i}: unknown {f} '{e[f]}'")
            if e.get("mirror") and e["mirror"] not in rows:
                errs.append(f"{i}: mirror row '{e['mirror']}' not in india_policies.csv")
            if e.get("origin") == "mirror" and not e.get("mirror"):
                errs.append(f"{i}: origin mirror needs a `mirror` calendar row")
            if e.get("origin") in ("transplant", "mirror", "analogue") and not e.get("evidence"):
                errs.append(f"{i}: {e['origin']} entry needs `evidence`")
            a = e.get("available") or {}
            for f in ("from", "until"):
                if a.get(f) is not None and not _LABEL.match(str(a[f])):
                    errs.append(f"{i}: available.{f} '{a[f]}' is not YYYY-MM")
            for f in ("requires", "excludes"):
                for ref in a.get(f) or []:
                    if ref not in ids:
                        errs.append(f"{i}: {f} '{ref}' does not exist")
            if a.get("when"):
                try:
                    eval_when(a["when"], {})
                except CatalogueError as ex:
                    errs.append(f"{i}: bad when: {ex}")
            new_params = {(np.get("param") if isinstance(np, dict) else np) for np in e.get("new_params") or []}
            for ins in e.get("instrument") or []:
                p = ins.get("param") if isinstance(ins, dict) else None
                if p and not tree.has(p) and p not in new_params:
                    errs.append(f"{i}: instrument param '{p}' is not in the param tree or new_params")
            if e.get("politics") and e["politics"] not in politics_keys:
                errs.append(f"{i}: politics key '{e['politics']}' not in politics_policies.yaml")
            for m in e.get("matrix") or []:
                if m not in matrix_ids:
                    errs.append(f"{i}: matrix row '{m}' not in interaction_matrix.csv")
            c = e.get("canon")
            if e.get("origin") == "canon" or c is not None:
                c = c if isinstance(c, dict) else {}
                for f in ("adopted", "decision", "source"):
                    if not c.get(f):
                        errs.append(f"{i}: canon.{f} missing")
                if c.get("adopted") and not _LABEL.match(str(c["adopted"])):
                    errs.append(f"{i}: canon.adopted '{c['adopted']}' is not YYYY-MM")
                if c.get("source") and not (root / str(c["source"]).split(" ")[0]).exists():
                    errs.append(f"{i}: canon.source '{c['source']}' does not exist")
                rep = e.get("repealed")
                if rep and (not _LABEL.match(str(rep)) or (c.get("adopted") and str(rep) < str(c["adopted"]))):
                    errs.append(f"{i}: repealed '{rep}' is not a month on or after adoption")
            if e.get("controversy") is not None and not (0 <= float(e["controversy"]) <= 1):
                errs.append(f"{i}: controversy {e['controversy']} outside 0..1")
            errs.extend(_check_stances(i, e.get("stances")))
        if self.folder is not None:          # D28 applies to a loaded catalogue (an in-memory one is a test fixture)
            errs.extend(self.contract_errors(tree))
        return errs

    def contract_errors(self, tree: ParamTree | None = None, contract_from: str | None = None) -> list[str]:
        """D28: the act effects contract. Every declared effect is checked; every entry that can still be enacted (acts_contract.must_carry)
        carries at least one effect that changes the World. contract_from: the lever acts.contract_from (default 1959-01)."""
        from . import acts_contract as ac
        tree = tree if tree is not None else ParamTree.load()
        if contract_from is None:
            contract_from = str(tree.value("acts.contract_from", "9999-12")) if tree.has("acts.contract_from") else "1959-01"
        readers, register = ac.Readers.load(), ac.builds()
        errs = [f"_effects.yaml: '{i}' names no catalogue entry" for i in ac.unknown_effect_ids(self.entries, Path(self.folder) / "_effects.yaml")]
        for e in self.entries:
            if e.get("origin") == "family":
                continue
            errs.extend(ac.check_entry(e, tree, readers, register, contract_from))
        return errs


def _check_stances(i: str, stances) -> list[str]:
    errs = []
    if not stances:
        return errs
    for group, d in stances.items():
        if isinstance(d, dict):
            for k, v in d.items():
                if not isinstance(v, (int, float)) or not (-1 <= v <= 1):
                    errs.append(f"{i}: stance {group}.{k}={v} outside -1..1")
        elif not isinstance(d, (int, float)) or not (-1 <= d <= 1):
            errs.append(f"{i}: stance {group}={d} outside -1..1")
    return errs


def when_names(text: str) -> list[str]:
    """The names a `when` string reads (for the government's channel builder and the agenda's event test)."""
    return [str(v) for k, v in _tokenise(str(text)) if k == "name"]
