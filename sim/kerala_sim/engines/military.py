"""Military engine (v1.3): battle and siege outcome probabilities, 18th–early 19th century South Asia.

Combat power of a side::

    CP = (E * regular + q * irregular) ** alpha * (F if defending fortified works else 1) * mods

with ``regular`` = drilled infantry/cavalry (Company, French, Mysore, Maratha and Travancore drilled
battalions), ``irregular`` = levies, feudal cavalry, undrilled Nair militia, and ``E`` = Qe if the
regular core is European-officered (Company or French), else 1. The backtest showed that without E
the model is no better than a coin flip: outcomes 1746–1803 turned on officering, not headcount.
q, F, Qe and the logistic slope beta are fitted on 17 real engagements 1746–1803
(``sim/data/manual/battles.csv``)::

    P(A wins) = 1 / (1 + exp(-beta * ln(CP_A / CP_B)))

``mods`` are multiplicative modifiers passed by the caller as explicit, logged shocks: monsoon
season (campaigning in Kerala June–September), leadership, supply, surprise. Their default values
are documented assumptions (A-M1..A-M3), not fitted.

Casualties: a draw from the real casualty ratios in the calibration set (loser ~ 10–30% of force,
winner ~ 2–10%), scaled by the margin of victory — a light model (A-M4).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

MONSOON_ATTACKER = 0.6   # A-M1: attacker CP multiplier June–Sept in Kerala (Tipu withdrew 1790)
SUPPLY_POOR = 0.75       # A-M2
SURPRISE = 1.3           # A-M3


@dataclass(frozen=True)
class MilParams:
    q: float = 0.1        # value of one irregular relative to one regular
    Qe: float = 3.0       # European-officered regular relative to other drilled regular
    alpha: float = 1.0    # returns to numbers
    F: float = 3.0        # fortification multiplier for defenders
    beta: float = 2.0     # logistic slope


def combat_power(regular: float, irregular: float, fortified: bool, p: MilParams, mods: float = 1.0,
                 european_led: bool = False, regular_european: float = 0.0) -> float:
    """``regular_european`` (v1.3, 2026-10-17): European-officered regulars serving alongside a non-European-led
    regular core (e.g. Company battalions in Travancore pay from 1788). Counted at Qe; additive to ``regular``."""
    base = max((p.Qe if european_led else 1.0) * regular + p.Qe * regular_european + p.q * irregular, 1.0) ** p.alpha
    return base * (p.F if fortified else 1.0) * mods


def p_win(a: dict, b: dict, p: MilParams) -> float:
    """a, b: dict(regular, irregular, fortified=False, mods=1.0, european_led=False). Returns P(a wins).
    Kerala's own drilled battalions count as European-led only while European officers command
    them (De Lannoy era) — an explicit, logged input."""
    ca = combat_power(a["regular"], a.get("irregular", 0), a.get("fortified", False), p, a.get("mods", 1.0),
                      a.get("european_led", False), a.get("regular_european", 0.0))
    cb = combat_power(b["regular"], b.get("irregular", 0), b.get("fortified", False), p, b.get("mods", 1.0),
                      b.get("european_led", False), b.get("regular_european", 0.0))
    return float(1 / (1 + np.exp(-p.beta * np.log(ca / cb))))


def campaign(attacker: dict, stages: list[dict], p: MilParams, rng: np.random.Generator,
             attrition: float = 0.03, loser_cap: float | None = None) -> dict:
    """A campaign = a sequence of engagements fought by one field force (v1.1, 2026-10-08).

    ``attacker``: dict(regular, irregular, european_led, mods). Each stage: dict(name, regular,
    irregular, fortified, mods) for the defender, plus optional ``attacker_mods`` (e.g. surprise).
    Losses are split pro rata between regulars and irregulars; between stages the force loses
    ``attrition`` (A-M5: sickness, desertion, garrisons left behind). The campaign stops at the
    first defeat (the force falls back). Returns per-stage results and the surviving force."""
    force = {"regular": float(attacker["regular"]), "irregular": float(attacker.get("irregular", 0)),
             "regular_european": float(attacker.get("regular_european", 0))}
    out = []
    for i, st in enumerate(stages):
        if i:
            force = {k: v * (1 - attrition) for k, v in force.items()}
        a = {**force, "european_led": attacker.get("european_led", False),
             "mods": attacker.get("mods", 1.0) * st.get("attacker_mods", 1.0)}
        r = resolve(a, st, p, rng, loser_cap)
        n = force["regular"] + force["irregular"] + force["regular_european"]
        loss_frac = r["casualties_a"] / n if n else 0
        force = {k: v * (1 - loss_frac) for k, v in force.items()}
        out.append({"stage": st["name"], **r, "force_after_regular": round(force["regular"]),
                    "force_after_irregular": round(force["irregular"])})
        if not r["a_won"]:
            break
    return {"stages": out, "completed": all(s["a_won"] for s in out) and len(out) == len(stages),
            "force": force}


def resolve(a: dict, b: dict, p: MilParams, rng: np.random.Generator, loser_cap: float | None = None) -> dict:
    """``loser_cap`` (A-M6, v1.2 2026-10-12): if set, the loser's casualties are capped at ``loser_cap`` x the
    winner's headcount, so a small garrison cannot inflict 40% losses on a much larger attacker. Default None keeps
    v1.1 behaviour (runs before 1768 were made without it)."""
    pa = p_win(a, b, p)
    a_won = bool(rng.random() < pa)
    margin = pa if a_won else 1 - pa          # how expected the result was
    winner_loss = rng.uniform(0.02, 0.10) * (1.5 - margin)
    loser_loss = rng.uniform(0.10, 0.30) * (0.5 + margin)
    na = a["regular"] + a.get("irregular", 0) + a.get("regular_european", 0)
    nb = b["regular"] + b.get("irregular", 0) + b.get("regular_european", 0)
    ca = na * (winner_loss if a_won else loser_loss)
    cb = nb * (loser_loss if a_won else winner_loss)
    if loser_cap is not None:
        if a_won:
            cb = min(cb, loser_cap * na)
        else:
            ca = min(ca, loser_cap * nb)
    return {"p_a": pa, "a_won": a_won, "upset": margin < 0.35,
            "casualties_a": round(ca), "casualties_b": round(cb)}
