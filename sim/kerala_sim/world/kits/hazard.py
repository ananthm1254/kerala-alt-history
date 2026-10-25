"""K1 hazard kit v1 (sim/BUILD-PLAN.md P1-1): catalogue and multiplier rules from sim/params/hazards.yaml, the monthly
draw (kits.Hazard, so the probabilities are the canon's), outcomes (hazard_outcomes). Assumptions A-HZ*, A-CM1, A-L13."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import yaml

from ...monthly import kits
from ... import paths
from . import hazard_outcomes


@dataclass(frozen=True)
class HazardSpec:
    key: str
    title: str
    base: float
    section: str
    importance: str
    note: str
    mults: tuple            # tuple of dicts {name, rule, only_if?} exactly as in the YAML
    proposal: bool = False
    native_until: str | None = None      # "YYYY-MM": the last month the catalogue draws it; a later engine owns it (T-0054 item 5)

    def hazard(self) -> kits.Hazard:
        """kits.Hazard(key, title, base, section, note)."""
        return kits.Hazard(self.key, self.title, self.base, self.section, self.note)


@dataclass
class Catalogue:
    valid_from: str          # "YYYY-MM"
    facts: dict              # name -> {"default": v, "changes": [{"from": "YYYY-MM", "value": v}, ...]}
    hazards: dict            # key -> HazardSpec, in YAML order (a plain dict keeps insertion order)


def load_catalogue(path: Path | None = None, tree: ParamTree | None = None) -> Catalogue:
    """Default path paths.SIM / "params" / "hazards.yaml". Open with encoding="utf-8"."""
    if path is None:
        path = paths.SIM / "params" / "hazards.yaml"
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    valid_from = data.get("valid_from", "1949-01")
    if "facts_from" in data:
        from ..params_tree import ParamTree
        facts = (tree or ParamTree.load()).as_fact_specs(data["facts_from"])
    else:
        facts = data.get("facts", {})
    hazards = {}
    for h in data.get("hazards", []):
        spec = HazardSpec(
            key=h["key"],
            title=h["title"],
            base=float(h["base"]),
            section=h["section"],
            importance=h["importance"],
            note=h.get("note", ""),
            mults=tuple(h.get("mults", ())),
            proposal=bool(h.get("proposal", False)),
            native_until=h.get("native_until"),
        )
        hazards[spec.key] = spec

    return Catalogue(valid_from=valid_from, facts=facts, hazards=hazards)


def facts_at(facts: dict, label: str) -> dict:
    """{name: value} for the month `label`: the value of the latest change with change["from"] <= label (string
    comparison of "YYYY-MM" is correct), else the default. A fact without "changes" is its default."""
    result = {}
    for name, spec in facts.items():
        default_val = spec.get("default")
        changes = spec.get("changes", [])
        applicable = [c for c in changes if c.get("from", "") <= label]
        if applicable:
            latest = sorted(applicable, key=lambda c: c.get("from", ""))[-1]
            result[name] = latest.get("value", default_val)
        else:
            result[name] = default_val
    return result


def eval_rule(rule, ctx: dict, y: int, m: int) -> float:
    """Evaluate one rule (forms listed in the YAML header). `then`/`else` may be numbers or nested rules (recurse).
    flag: bool(ctx.get(fact, False)). months: m in list. since: f"{y}-{m:02d}" >= date. window: lo <= label <= hi.
    squeeze: 1 + k * max(0.0, ctx[var] - x0). linear: a + b * float(ctx[var]). var: float(ctx[name]).
    A number returns float(number). Anything else raises ValueError naming the rule."""
    if isinstance(rule, (int, float)) and not isinstance(rule, bool):
        return float(rule)

    if isinstance(rule, dict):
        if "flag" in rule:
            cond = bool(ctx.get(rule["flag"], False))
            target = rule["then"] if cond else rule.get("else", 0.0)
            return eval_rule(target, ctx, y, m)

        if "months" in rule:
            cond = m in rule["months"]
            target = rule["then"] if cond else rule.get("else", 0.0)
            return eval_rule(target, ctx, y, m)

        if "since" in rule:
            label = f"{y}-{m:02d}"
            cond = label >= rule["since"]
            target = rule["then"] if cond else rule.get("else", 0.0)
            return eval_rule(target, ctx, y, m)

        if "window" in rule:
            label = f"{y}-{m:02d}"
            lo, hi = rule["window"]
            cond = (lo <= label <= hi)
            target = rule["then"] if cond else rule.get("else", 0.0)
            return eval_rule(target, ctx, y, m)

        if "squeeze" in rule:
            var_val = float(ctx[rule["squeeze"]])
            k = float(rule["k"])
            x0 = float(rule["x0"])
            return float(1.0 + k * max(0.0, var_val - x0))

        if "linear" in rule:
            var_val = float(ctx[rule["linear"]])
            a = float(rule["a"])
            b = float(rule["b"])
            return float(a + b * var_val)

        if "var" in rule:
            return float(ctx[rule["var"]])

        raise ValueError(f"Unknown rule form: {rule}")

    raise ValueError(f"Invalid rule type: {rule}")


def multipliers(spec: HazardSpec, ctx: dict, y: int, m: int, valid_from: str = "1949-01") -> dict[str, float]:
    """{name: value} in the spec's order; skip a mult whose only_if fact is false in ctx. Raise ValueError if
    f"{y}-{m:02d}" < valid_from (the 1947-48 rules are not ported)."""
    label = f"{y}-{m:02d}"
    if label < valid_from:
        raise ValueError(f"Date {label} is earlier than valid_from {valid_from}")

    mults = {}
    for m_def in spec.mults:
        if "only_if" in m_def:
            fact_name = m_def["only_if"]
            if not ctx.get(fact_name, False):
                continue
        name = m_def["name"]
        val = eval_rule(m_def["rule"], ctx, y, m)
        mults[name] = val

    return mults


def draw_month(cat: Catalogue, ctx: dict, y: int, m: int, rng_hz, rng_out, when: str,
               mults_fn=None) -> dict:
    """One month of K1 draws, exactly as the canon loop (see "Facts" above):
    for each spec in cat.hazards order: mm = mults_fn(key) if mults_fn else multipliers(spec, ctx, y, m, cat.valid_from);
    d = spec.hazard().draw(rng_hz, mm, when); draws.append({"kind": "hazard", **d}); fired[key] = d["fired"];
    if key == "strike": ctx["strike_now"] = d["fired"].
    Then for each key with fired True, in catalogue order: outcomes[key] = hazard_outcomes.outcome(key, rng_out, y, m).
    Return {"draws": draws, "fired": {k: True for fired}, "outcomes": outcomes}. `ctx` is changed in place
    (strike_now). mults_fn is for tests that replay logged multipliers."""
    draws = []
    fired = {}
    for key, spec in cat.hazards.items():
        if spec.native_until and f"{y}-{m:02d}" > spec.native_until:
            # another engine owns this hazard from the next month: no probability, no logged draw and no outcome. The shared
            # stream still advances by the one uniform the draw would take, so that no other hazard's draw moves (T-0054 item 5).
            rng_hz.random()
            continue
        if mults_fn is not None:
            mm = mults_fn(key)
        else:
            mm = multipliers(spec, ctx, y, m, cat.valid_from)
        d = spec.hazard().draw(rng_hz, mm, when)
        draws.append({"kind": "hazard", **d})
        fired[key] = d["fired"]
        if key == "strike":
            ctx["strike_now"] = d["fired"]

    outcomes = {}
    for key in [k for k, v in fired.items() if v]:
        outcomes[key] = hazard_outcomes.outcome(key, rng_out, y, m)

    return {
        "draws": draws,
        "fired": {k: True for k, v in fired.items() if v},
        "outcomes": outcomes,
    }
