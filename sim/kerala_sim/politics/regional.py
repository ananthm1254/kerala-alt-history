"""Regional language movements (T-0081 item 3, D2/D3 approved; redone in review round 2).

Uses the movement model in politics/movements.py (support, radicalism, Bass diffusion, endorsements) and the news mechanism.
Off before 1953-01.

- Tamil-taluk movement (seven taluks, eleven seats) and the Travancore Tamil Nadu Congress (TTNC). Its target population is
  the Tamil speakers (the `other` language cell) in those seats; its seed support is the TTNC's real vote of 1951-52 and 1954
  spread over those speakers (A-RG4).
- Canara Kannada and Tulu movement. Its target population is the non-Malayalam cells of the Canara division (A-RG2).
- What feeds them: the taluks' own language grievance, and the Andhra and SRC news. The news acts through the news mechanism
  (`params/news_1953.yaml`, with a `target` for Tamil and Kannada-Tulu speakers, lasting its `months`), not here. The one
  outside push, from Madras's Tamil parties, is a bounded constant grievance event (`events`) from 1953-10.
- Demand ladder: language rights -> regional autonomy -> transfer to the neighbouring state. The step up is a drawn hazard that
  scales with the movement's support among its own target population and its organisation (A-RG10), so a movement with no base
  does not escalate. Autonomy and transfer are proposals for the user, never enacted. Conceding language rights (the
  concession path in movements.py: `conceded`) stops escalation, co-opts support, and lets the demand fall back a stage.
"""
from __future__ import annotations

import math

import numpy as np
import yaml

from ..paths import SIM
from . import movements, parties

CFG_PATH = SIM / "params" / "regional_movements.yaml"
_CFG: dict | None = None


def cfg() -> dict:
    global _CFG
    if _CFG is None:
        _CFG = yaml.safe_load(CFG_PATH.read_text(encoding="utf-8")) or {}
    return _CFG


def keys(c: dict | None = None) -> tuple[str, str]:
    c = c or cfg()
    return c["movements"]["tamil_taluk"]["key"], c["movements"]["canara"]["key"]


def correct_languages(pw, c: dict | None = None) -> list[str]:
    """A-RG13 (2026-11-03): a dated correction of the seats' language shares from 1953-01, where the base table (A-PO-G3) fell back
    to 98% Malayalam (the high ranges). Each seat in `language_corrections` gets its sourced Malayalam share and second language; its
    electorate cells are re-split between the Malayalam and the other-language cell, adults per cell kept. Applied once (the seat
    table records it), so 1947-52 replays are untouched. Returns the seats corrected."""
    c = c or cfg()
    fix = c.get("language_corrections") or {}
    seats = pw.E.seats
    done = []
    for s, name in enumerate(seats["name"]):
        f = fix.get(name)
        if not f or abs(float(seats.at[s, "malayalam"]) - float(f["malayalam"])) < 1e-9:
            continue
        if name in ((getattr(pw, "highrange", None) or {}).get("settled") or {}):
            continue          # T-0087: the settlement has moved this seat's cells since the correction; it is not undone
        tot = pw.E.W[s].sum(axis=-1)
        pw.E.W[s, :, :, 0] = tot * float(f["malayalam"])
        pw.E.W[s, :, :, 1] = tot * (1.0 - float(f["malayalam"]))
        seats.at[s, "malayalam"] = float(f["malayalam"])
        seats.at[s, "other_language"] = f["other_language"]
        done.append(name)
    return done


def ensure_seeded(pw, year: int, c: dict | None = None) -> None:
    """Seed the two regional language movements and the TTNC party from 1953-01 (after the language corrections, A-RG13)."""
    c = c or cfg()
    correct_languages(pw, c)
    existing = {m.key for m in pw.movements}
    S, C, K, L = pw.X.shape[:4]

    # 1. Tamil-taluk movement and its party
    t_cfg = c["movements"]["tamil_taluk"]
    ttnc_seats = t_cfg["seats"]
    seat_mask = np.isin(list(pw.E.seats["name"]), ttnc_seats)
    seat_idx = [int(s) for s in np.where(seat_mask)[0]]
    t_lang = list(t_cfg["languages"])
    if t_cfg["key"] not in existing:
        sup = np.zeros((S, C, K, L), float)
        for s_idx in seat_idx:
            for l in t_lang:
                sup[s_idx, :, :, l] = float(t_cfg["seed_support"])
        pw.movements.append(movements.Movement(
            key=t_cfg["key"], name=t_cfg["name"], issue=t_cfg["issue"],
            pos=np.array(movements.TEMPLATES["language"][1], float), support=sup,
            radicalism=float(t_cfg["seed_radicalism"]), org=float(t_cfg["seed_org"]), demand="language_rights",
            endorse={t_cfg["party"]: 1.0}, status="active", founded=year, divisions=[t_cfg["division_idx"]],
            seats=seat_idx, languages=t_lang))
    if not any(p.key == t_cfg["party"] for p in pw.parties):
        pw.seat_org[t_cfg["party"]] = seat_mask.astype(float)
        pw.PID[t_cfg["party"]] = np.zeros_like(pw.G)
        pw.parties.append(parties.make_ttnc(contested_seats=ttnc_seats))

    # 2. Canara Kannada and Tulu movement (no party yet)
    k_cfg = c["movements"]["canara"]
    if k_cfg["key"] not in existing:
        sup = np.zeros((S, C, K, L), float)
        k_lang = list(k_cfg["languages"])
        for s_idx in np.where(pw.E.div == k_cfg["division_idx"])[0]:
            for l in k_lang:
                sup[s_idx, :, :, l] = float(k_cfg["seed_support"])
        pw.movements.append(movements.Movement(
            key=k_cfg["key"], name=k_cfg["name"], issue=k_cfg["issue"],
            pos=np.array(movements.TEMPLATES["language"][1], float), support=sup,
            radicalism=float(k_cfg["seed_radicalism"]), org=float(k_cfg["seed_org"]), demand="language_rights",
            endorse={}, status="active", founded=year, divisions=[k_cfg["division_idx"]], languages=k_lang))


def events(tick, c: dict | None = None) -> list[dict]:
    """News-style events the regional movements add to the month's politics input (the bounded outside push, A-RG7).
    A constant grievance on Tamil speakers in the eleven seats from `outside_push_start`, in the shape sentiment.step takes
    (grievance, target). It is an input the grievance relaxes toward, so it can neither accumulate nor outlast its source."""
    c = c or cfg()
    t_cfg = c["movements"]["tamil_taluk"]
    if tick.label < c.get("active_from", "1953-01") or tick.label < t_cfg["outside_push_start"]:
        return []
    return [{"grievance": {"language": float(t_cfg["outside_push"])},
             "target": {"seats": list(t_cfg["seats"]), "language": ["other"]}}]


def escalation_multiplier(m, pw, ladder: dict) -> float:
    """A-RG10: the step-up hazard scales with support among the movement's own target population and its organisation,
    each relative to a logged reference level, capped."""
    rel = (m.own_support(pw) / float(ladder["ref_support"])) * (m.org / float(ladder["ref_org"]))
    return float(min(float(ladder["mult_cap"]), max(0.0, rel)))


def step(pw, tick, rng, world=None, c: dict | None = None) -> None:
    """Monthly step for regional language movements: seeding and the demand ladder."""
    c = c or cfg()
    if tick.label < c.get("active_from", "1953-01"):
        return
    ensure_seeded(pw, tick.year, c)
    dt = 1.0 / 12.0
    t_key, k_key = keys(c)
    ladder = c["demand_ladder"]
    stages = ladder["stages"]  # ["language_rights", "regional_autonomy", "transfer"]
    for m in pw.movements:
        if m.key not in (t_key, k_key) or not m.active:
            continue
        cur = m.demand or stages[0]
        if cur not in stages:
            continue
        idx = stages.index(cur)
        if m.conceded:
            # Language rights conceded: no escalation, and a raised demand falls back a stage (the demand is met in part).
            if idx > 0 and rng.random() < 1.0 - math.exp(-float(ladder["fallback_rate"]) * dt):
                m.demand = stages[idx - 1]
            continue
        if idx >= len(stages) - 1:
            continue  # already at the top stage (transfer)
        mult = escalation_multiplier(m, pw, ladder)
        lam = (float(ladder["hazard_base"]) + float(ladder["hazard_radicalism_w"]) * m.radicalism
               + float(ladder["hazard_unmet_w"]) * m.unmet_years) * mult * dt
        p_step = 1.0 - math.exp(-max(0.0, lam))
        if rng.random() < p_step:
            nxt = stages[idx + 1]
            m.demand = nxt
            m.unmet_years = 0.0
            target_state = "Madras" if m.key == t_key else "Mysore"
            text = (f"{m.name}: demand escalates to regional autonomy (radicalism {m.radicalism:.2f})"
                    if nxt == "regional_autonomy"
                    else f"{m.name}: demand escalates to transfer to {target_state} (radicalism {m.radicalism:.2f})")
            # Autonomy or transfer is a PROPOSAL for the user, never enacted by the engine
            pw.propose("regional_demand", tick.year, round(p_step, 4), text,
                       {"movement": m.key, "demand": nxt, "target_state": target_state, "label": tick.label})
