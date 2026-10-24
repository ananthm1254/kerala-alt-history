"""Effects of approved K7 outcomes (sim/BUILD-PLAN.md P1-8). A-NG5: the effect sizes in the menu files are Claude's
(weak) and act from the month the outcome is known."""
from __future__ import annotations

import copy
from .news import _validate_spec

KINDS = ("fact", "news", "import_cap", "ledger", "registry")


def validate(effects: dict, menu_key: str, options: dict) -> None:
    """effects: {option string: [effect dict, ...]}. ValueError if an option is not one of the menu's options, a kind is
    not in KINDS, or a required field is missing (fact: name, value; news: months >= 1 and at least one of approval,
    grievance; import_cap: 0 < mult <= 1 and to; ledger: entry with id, year, kind, head; registry: registry, item,
    field, value). News grievance issues and targets are checked with kerala_sim.world.news.load's rules (reuse them)."""
    if not isinstance(effects, dict):
        raise ValueError(f"Menu '{menu_key}': effects must be a dict")

    for opt, eff_list in effects.items():
        if opt not in options:
            raise ValueError(f"Menu '{menu_key}': unknown option '{opt}' in effects")
        if not isinstance(eff_list, list):
            raise ValueError(f"Menu '{menu_key}': effects for option '{opt}' must be a list")

        for e in eff_list:
            if not isinstance(e, dict):
                raise ValueError(f"Menu '{menu_key}': effect item for option '{opt}' must be a dict")
            kind = e.get("kind")
            if kind not in KINDS:
                raise ValueError(f"Menu '{menu_key}': unknown effect kind '{kind}' for option '{opt}'")

            if kind == "fact":
                if "name" not in e or "value" not in e:
                    raise ValueError(f"Menu '{menu_key}': fact effect missing 'name' or 'value'")
            elif kind == "news":
                if "approval" not in e and "grievance" not in e:
                    raise ValueError(f"Menu '{menu_key}': news effect must have at least one of 'approval', 'grievance'")
                _validate_spec(e, is_dated=False)
            elif kind == "import_cap":
                mult = e.get("mult")
                if mult is None or not isinstance(mult, (int, float)) or not (0 < mult <= 1):
                    raise ValueError(f"Menu '{menu_key}': import_cap mult must satisfy 0 < mult <= 1, got {mult}")
                to = e.get("to")
                if not to or not isinstance(to, str):
                    raise ValueError(f"Menu '{menu_key}': import_cap effect missing 'to'")
            elif kind == "ledger":
                entry = e.get("entry")
                if not isinstance(entry, dict):
                    raise ValueError(f"Menu '{menu_key}': ledger effect requires 'entry' dict")
                for req in ("id", "year", "kind", "head"):
                    if req not in entry:
                        raise ValueError(f"Menu '{menu_key}': ledger entry missing required field '{req}'")
            elif kind == "registry":
                for req in ("registry", "item", "field", "value"):
                    if req not in e:
                        raise ValueError(f"Menu '{menu_key}': registry effect missing required field '{req}'")


def effects_of(menu, outcome: str) -> list[dict]:
    """menu.effects.get(outcome, []) (a copy)."""
    if menu is None or not hasattr(menu, "effects") or not isinstance(menu.effects, dict):
        return []
    return copy.deepcopy(menu.effects.get(outcome, []))
