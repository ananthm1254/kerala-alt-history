from __future__ import annotations

from pathlib import Path
import yaml

from .errors import ModeError
from kerala_sim import yamlcache

VALID = ("import", "native", "shadow", "off")


def parse_years(s: str | int) -> tuple[int, int]:
    """\"1947-1949\" -> (1947, 1949); \"1950-\" -> (1950, 9999); \"1951\" or 1951 -> (1951, 1951)."""
    if isinstance(s, int):
        return s, s
    s_str = str(s).strip()
    if "-" in s_str:
        p1, p2 = s_str.split("-", 1)
        y1 = int(p1.strip())
        y2 = int(p2.strip()) if p2.strip() else 9999
        return y1, y2
    y = int(s_str)
    return y, y


class Modes:
    def __init__(self, rules: list[dict], default: str = "off"):
        if default not in VALID:
            raise ModeError(f"Invalid default mode: {default}")
        for r in rules:
            if "mode" not in r or r["mode"] not in VALID:
                raise ModeError(f"Invalid mode in rule: {r.get('mode')}")
            if "condition" in r and not isinstance(r["condition"], bool):
                raise ModeError(f"Rule 'condition' must be true or false: {r}")
        self.rules = list(rules)
        self.default = default

    @classmethod
    def from_yaml(cls, path: Path) -> Modes:
        data = yamlcache.load(path) or {}
        rules = data.get("rules", [])
        default = data.get("default", "off")
        return cls(rules, default=default)

    def _rule(self, key: str, year: int) -> dict | None:
        """The first rule whose years contain `year` and whose engines is \"*\" or a list containing `key`."""
        for r in self.rules:
            y1, y2 = parse_years(r["years"])
            if y1 <= year <= y2:
                engs = r.get("engines")
                if engs == "*" or (isinstance(engs, (list, tuple, set)) and key in engs):
                    return r
        return None

    def resolve(self, key: str, year: int) -> str:
        """First rule whose years contain `year` and whose engines is \"*\" or a list containing `key` wins;
        else the default. Validate modes on construction (ModeError for an unknown mode)."""
        r = self._rule(key, year)
        return r["mode"] if r is not None else self.default

    def conditioned(self, key: str, year: int) -> bool:
        """True if the rule that `resolve` picks for (key, year) carries `condition: true` (D11 R2, D7 section 3)."""
        r = self._rule(key, year)
        return bool(r.get("condition", False)) if r is not None else False

    def with_override(self, keys: list[str], years: str, mode: str) -> Modes:
        """Return a NEW Modes with {years, engines: keys, mode} inserted as the first rule (used by `rerun --shadow`)."""
        if mode not in VALID:
            raise ModeError(f"Invalid mode: {mode}")
        new_rule = {"years": years, "engines": list(keys), "mode": mode}
        return Modes([new_rule] + [dict(r) for r in self.rules], default=self.default)
