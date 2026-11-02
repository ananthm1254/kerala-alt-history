"""Regional language movements (T-0081 item 3, D2/D3 approved).

Uses the movement model in politics/movements.py (support, radicalism, Bass diffusion, endorsements)
and identity engine division values. Off before 1953-01.

- Tamil-taluk movement (south Travancore and high ranges taluks) and Travancore Tamil Nadu Congress (TTNC).
- Canara Kannada and Tulu movement.
- Feeds: taluks' own language grievance, Andhra State (1953-10) and SRC (1953-12) news receptiveness steps,
  Madras Tamil parties outside push from 1953-10.
- Demand ladder: language rights -> regional autonomy -> transfer to neighbouring state.
  Demands reaching autonomy or transfer are proposals for the user, never enacted by the engine.
- Conceding language rights co-opts; repression raises radicalism.
"""
from __future__ import annotations

import math
from pathlib import Path
import numpy as np
import yaml

from ..paths import SIM
from . import movements, parties
from .params import AXES

CFG_PATH = SIM / "params" / "regional_movements.yaml"
_CFG: dict | None = None


def cfg() -> dict:
    global _CFG
    if _CFG is None:
        _CFG = yaml.safe_load(CFG_PATH.read_text(encoding="utf-8")) or {}
    return _CFG


def ensure_seeded(pw, year: int, c: dict | None = None) -> None:
    """Seed the two regional language movements and the TTNC party from 1953-01."""
    c = c or cfg()
    existing_movs = {m.key: m for m in pw.movements}
    S, C, K, L = pw.X.shape[:4]

    # 1. Tamil-taluk movement
    t_cfg = c["movements"]["tamil_taluk"]
    ttnc_seats = t_cfg["seats"]
    seat_names = list(pw.E.seats["name"])
    tamil_seat_mask = np.isin(seat_names, ttnc_seats)
    tamil_seat_indices = [int(s) for s in np.where(tamil_seat_mask)[0]]

    if t_cfg["key"] not in existing_movs:
        pos = np.array(movements.TEMPLATES["language"][1], float)
        sup = np.zeros((S, C, K, L), float)
        sup_val = float(t_cfg["seed_support"])
        for s_idx in tamil_seat_indices:
            sup[s_idx, :, :, 1] = sup_val * 1.5
            sup[s_idx, :, :, 0] = sup_val * 0.2

        m_tamil = movements.Movement(
            key=t_cfg["key"],
            name=t_cfg["name"],
            issue=t_cfg["issue"],
            pos=pos,
            support=sup,
            radicalism=float(t_cfg["seed_radicalism"]),
            org=float(t_cfg.get("seed_org", 0.25)),
            demand="language_rights",
            endorse={"ttnc": 1.0},
            status="active",
            founded=year,
            divisions=[t_cfg["division_idx"]],
            seats=tamil_seat_indices,
        )
        pw.movements.append(m_tamil)

    # TTNC party
    if not any(p.key == "ttnc" for p in pw.parties):
        p_ttnc = parties.make_ttnc(contested_seats=ttnc_seats)
        pw.seat_org["ttnc"] = tamil_seat_mask.astype(float)
        pw.PID["ttnc"] = np.zeros_like(pw.G)
        pw.parties.append(p_ttnc)

    # 2. Canara Kannada and Tulu movement
    can_cfg = c["movements"]["canara"]
    if can_cfg["key"] not in existing_movs:
        pos = np.array(movements.TEMPLATES["language"][1], float)
        sup = np.zeros((S, C, K, L), float)
        can_mask = pw.E.div == can_cfg["division_idx"]
        sup_val = float(can_cfg["seed_support"])
        for s_idx in np.where(can_mask)[0]:
            sup[s_idx, :, :, 1] = sup_val * 1.5
            sup[s_idx, :, :, 0] = sup_val * 0.2

        m_canara = movements.Movement(
            key=can_cfg["key"],
            name=can_cfg["name"],
            issue=can_cfg["issue"],
            pos=pos,
            support=sup,
            radicalism=float(can_cfg["seed_radicalism"]),
            org=float(can_cfg.get("seed_org", 0.15)),
            demand="language_rights",
            endorse={},
            status="active",
            founded=year,
            divisions=[can_cfg["division_idx"]],
        )
        pw.movements.append(m_canara)


def step(pw, tick, rng, world=None, c: dict | None = None) -> None:
    """Monthly step for regional language movements: feeds, unrest, demand ladder."""
    c = c or cfg()
    if tick.label < c.get("active_from", "1953-01"):
        return

    ensure_seeded(pw, tick.year, c)
    dt = 1.0 / 12.0
    t_cfg = c["movements"]["tamil_taluk"]
    ttnc_seats = t_cfg["seats"]
    seat_names = list(pw.E.seats["name"])
    tamil_seat_mask = np.isin(seat_names, ttnc_seats)

    # Regional loyalty from identity engine (if present)
    id_eng = world.by_key.get("identity") if world else None
    if id_eng is not None and hasattr(id_eng, "n"):
        canara_loyalty = 1.0 - id_eng.n.get("canara", 0.35)
        trav_loyalty = 1.0 - id_eng.n.get("travancore", 0.70)
    else:
        canara_loyalty = 0.65
        trav_loyalty = 0.30

    # Check news events active in this tick
    active_sources = set()
    if world is not None:
        pol_eng = world.by_key.get("politics")
        if pol_eng is not None:
            active_sources = {item.get("id") or item.get("source") for item in getattr(pol_eng, "news_active", [])}

    andhra_boost = c["news_receptiveness_boost"]["andhra_state"] if (
        "andhra_state" in active_sources or tick.label >= "1953-10"
    ) else 0.0
    src_boost = c["news_receptiveness_boost"]["src_announced"] if (
        "src_announced" in active_sources or tick.label >= "1953-12"
    ) else 0.0
    total_news_boost = andhra_boost + src_boost

    # Outside push from Madras Tamil parties from 1953-10
    outside_push = float(t_cfg["outside_push"]) if tick.label >= t_cfg["outside_push_start"] else 0.0

    # Apply feeds to movements
    for m in pw.movements:
        if m.key == t_cfg["key"]:
            # Boost grievance in target seats (modulated by regional loyalty)
            if outside_push > 0 or total_news_boost > 0:
                feed = (outside_push + total_news_boost * 0.1) * (trav_loyalty / 0.30)
                pw.griev["language"][tamil_seat_mask] += feed * dt
        elif m.key == c["movements"]["canara"]["key"]:
            if total_news_boost > 0:
                can_mask = pw.E.div == c["movements"]["canara"]["division_idx"]
                feed = (total_news_boost * 0.05) * (canara_loyalty / 0.65)
                pw.griev["language"][can_mask] += feed * dt

    # Check demand ladder step-up
    ladder = c["demand_ladder"]
    stages = ladder["stages"]  # ["language_rights", "regional_autonomy", "transfer"]
    h_base = float(ladder["hazard_base"])
    h_rad_w = float(ladder["hazard_radicalism_w"])
    h_unmet_w = float(ladder["hazard_unmet_w"])

    for m in pw.movements:
        if m.key not in (t_cfg["key"], c["movements"]["canara"]["key"]) or not m.active:
            continue

        cur_demand = m.demand or "language_rights"
        if cur_demand not in stages:
            continue
        cur_idx = stages.index(cur_demand)
        if cur_idx >= len(stages) - 1:
            continue  # Already at top stage (transfer)

        # Hazard of stepping up
        lam = (h_base + h_rad_w * m.radicalism + h_unmet_w * m.unmet_years) * dt
        p_step = 1.0 - math.exp(-max(0.0, lam))
        if rng.random() < p_step:
            next_demand = stages[cur_idx + 1]
            m.demand = next_demand
            m.unmet_years = 0.0

            # Autonomy or transfer is a PROPOSAL for the user, never enacted by engine
            target_state = "Madras" if m.key == t_cfg["key"] else "Mysore"
            text = (
                f"{m.name}: demand escalates to regional autonomy (radicalism {m.radicalism:.2f})"
                if next_demand == "regional_autonomy"
                else f"{m.name}: demand escalates to transfer to {target_state} (radicalism {m.radicalism:.2f})"
            )
            pw.propose(
                "regional_demand",
                tick.year,
                round(p_step, 4),
                text,
                {"movement": m.key, "demand": next_demand, "target_state": target_state, "label": tick.label},
            )
