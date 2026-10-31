"""Foreign relations kit (T-0072, D5 6.6): relation dynamics, leverage, computed K7 weights, menu templates. Pure functions."""
from __future__ import annotations

import math
from pathlib import Path

import yaml

from ... import paths

TEMPLATES = paths.SIM / "params" / "negotiations" / "templates"


def load_config() -> dict:
    return yaml.safe_load((paths.SIM / "params" / "foreign.yaml").read_text(encoding="utf-8"))


def load_impacts() -> dict:
    return yaml.safe_load((paths.SIM / "params" / "impacts" / "foreign.yaml").read_text(encoding="utf-8"))


def clip(x: float) -> float:
    return max(-1.0, min(1.0, x))


def step_relation(level: float, target: float, rate: float, impact: float = 0.0) -> float:
    """r += rate x (target - r) + impact, kept in [-1, 1]."""
    return clip(level + rate * (target - level) + impact)


def leverage(dependence: float, relation: float) -> float:
    """A-FO3: dependence x (1 - relation / 2), in 0..1.5 for dependence 1; a close partner leans less."""
    return dependence * (1.0 - relation / 2.0)


def k7_weights(options: dict, features: dict, betas: dict) -> dict:
    """Computed K7 weights (A-NG10..14): weight_o = base_o x exp(sum_f beta_f x sign_o,f x x_f), normalised to sum 1.
    options {name: {base, features: {f: sign}}}; features {f: value}."""
    raw = {}
    for name, o in options.items():
        z = sum(float(betas.get(f, 0.0)) * float(sign) * float(features.get(f, 0.0)) for f, sign in (o.get("features") or {}).items())
        raw[name] = float(o["base"]) * math.exp(z)
    tot = sum(raw.values())
    return {n: v / tot for n, v in raw.items()}


def load_template(kind: str, folder: Path | None = None) -> dict:
    return yaml.safe_load((Path(folder or TEMPLATES) / f"{kind}.yaml").read_text(encoding="utf-8"))


def instantiate(template: dict, key: str, request_label: str, counterparty: str, subject: str, features: dict, betas: dict) -> dict:
    """A menu in the yearly-file format (key, title, options {name: weight}, month, effects) with the weights computed."""
    y, m = int(request_label[:4]), int(request_label[5:]) + int(template["month_offset"])
    y, m = y + (m - 1) // 12, (m - 1) % 12 + 1
    return {"key": key, "title": template["title"].format(counterparty=counterparty, subject=subject),
            "options": {n: round(w, 6) for n, w in k7_weights(template["options"], features, betas).items()},
            "month": f"{y}-{m:02d}", "effects": dict(template.get("effects") or {}), "template": template["kind"]}
