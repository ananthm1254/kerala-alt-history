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
from kerala_sim import yamlcache

CFG_PATH = SIM / "params" / "regional_movements.yaml"
_CFG: dict | None = None


def cfg() -> dict:
    global _CFG
    if _CFG is None:
        _CFG = yamlcache.load(CFG_PATH) or {}
    return _CFG


def keys(c: dict | None = None) -> tuple[str, str]:
    c = c or cfg()
    return c["movements"]["tamil_taluk"]["key"], c["movements"]["canara"]["key"]


def party_cfg(movement_key: str, c: dict | None = None) -> dict | None:
    """T-0111: the party config (a dict) of the regional movement with this key in regional_movements.yaml, or None."""
    c = c or cfg()
    for m in c["movements"].values():
        if m["key"] == movement_key and isinstance(m.get("party"), dict):
            return m["party"]
    return None


def dated_corrections(pw, label: str, c: dict | None = None) -> list[str]:
    """T-0111 (A-RG16..A-RG18): from `corrections_from` (1956-01) three dated corrections, each applied once (recorded in pw.applied_shocks):
    (a) Kasaragod and Manjeshwaram language shares (`language_corrections_1956`); (b) the Canara movement is re-seeded at `canara_reseed_support`
    in its target cells; (c) the Canara division's Muslim and Christian shares are set to the 1951 census (`community_corrections`; adults kept per
    seat, the Hindu communities take the difference in proportion to their cells). Earlier states are untouched. Returns what was done."""
    c = c or cfg()
    if label < c.get("corrections_from", "1956-01"):
        return []
    done = []
    if "A-RG18:language" not in pw.applied_shocks:
        pw.applied_shocks.append("A-RG18:language")
        got = correct_languages(pw, c, "language_corrections_1956")
        if got:
            done.append(f"language shares corrected in {', '.join(got)}")
    if "A-RG16:reseed" not in pw.applied_shocks:
        pw.applied_shocks.append("A-RG16:reseed")
        k_cfg = c["movements"]["canara"]
        mv = next((m for m in pw.movements if m.key == k_cfg["key"]), None)
        if mv is not None:
            ks = float(k_cfg["kannada_share"])            # A-RG19: the movement is the Kannada speakers' only, a fraction of the other-language cell
            mv.language_share = ks
            if k_cfg.get("rename_1956"):
                mv.name = k_cfg["rename_1956"]
            mask = mv.target_mask(pw) > 0
            mv.support = np.where(mask, float(c["canara_reseed_support"]) * ks, mv.support)
            done.append(f"{mv.name} re-seeded at {float(c['canara_reseed_support']):.2f} of the Kannada speakers ({ks:.3f} of the other-language cell)")
    if "A-RG18:community" not in pw.applied_shocks:
        pw.applied_shocks.append("A-RG18:community")
        from .params import COMMUNITIES, DIVS
        settled = (getattr(pw, "highrange", None) or {}).get("settled") or {}
        names = pw.E.seats["name"].to_numpy()
        ci = {k: i for i, k in enumerate(COMMUNITIES)}
        hindu = [ci["savarna"], ci["avarna"], ci["bonded"]]
        for d, tgt in (c.get("community_corrections") or {}).items():
            idx = [s for s in np.where(pw.E.div == DIVS.index(d))[0] if names[s] not in settled]
            if not idx:
                continue
            W = pw.E.W
            seat_tot = W[idx].sum(axis=(1, 2, 3, 4)) if W.ndim == 5 else W[idx].sum(axis=(1, 2, 3))
            tot = seat_tot.sum()
            for comm, share in tgt.items():                 # scale the named communities' cells so the division total matches
                cur = W[idx][:, ci[comm]].sum() / tot
                for s in idx:
                    W[s, ci[comm]] *= share / cur
            for n, s in enumerate(idx):                     # the Hindu communities take what is left of the seat, in proportion to their cells
                named = sum(W[s, ci[k]].sum() for k in tgt)
                hin = sum(W[s, h].sum() for h in hindu)
                need = max(seat_tot[n] - named, 0.0)
                for h in hindu:
                    W[s, h] *= need / max(hin, 1e-12)
                pw.E.comm_share[s] = W[s].sum(axis=(1, 2)) / max(W[s].sum(), 1e-12)
            done.append(f"{d} community mix set to the 1951 census ({', '.join(f'{k} {v:.2%}' for k, v in tgt.items())})")
    return done


def correct_languages(pw, c: dict | None = None, key: str = "language_corrections") -> list[str]:
    """A-RG13 (2026-11-03): a dated correction of the seats' language shares from 1953-01, where the base table (A-PO-G3) fell back
    to 98% Malayalam (the high ranges). Each seat in `language_corrections` gets its sourced Malayalam share and second language; its
    electorate cells are re-split between the Malayalam and the other-language cell, adults per cell kept. Applied once (the seat
    table records it), so 1947-52 replays are untouched. Returns the seats corrected."""
    c = c or cfg()
    fix = c.get(key) or {}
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


def fit_regional_alpha(pw, movement_key: str, target: float | None = None, label: str = "1956-01", lo: float = -6.0, hi: float = 3.0,
                       iters: int = 30) -> float:
    """T-0111 (A-RG17, the method of A-RG8): the valence intercept at which the movement's party takes ``target`` (default its `fit_target`) of the
    votes of the movement's target population (its seats and language cells) on this state, after the dated corrections of ``label`` and with the
    party founded as the shock would found it. Bisection on a copy; the state is not changed."""
    pc = party_cfg(movement_key)
    if target is None:                                  # share of the target cells' vote = the share of the movement's own people x their fraction of the cells
        ks = float(next(m for m in cfg()["movements"].values() if m["key"] == movement_key).get("kannada_share", 1.0))
        target = float(pc["fit_target_kannada"]) * ks
    target = float(target)

    def share(alpha: float) -> float:
        w = pw.copy()
        dated_corrections(w, label)
        mv = next(m for m in w.movements if m.key == movement_key)
        p = w.found_from_movement(mv, int(label[:4]), alpha=alpha)
        sh, voters = w.intention_cells()
        j = [q.key for q in w.parties].index(p.key)
        m = mv.target_mask(w) > 0
        return float((voters * sh[..., j])[m].sum() / voters[m].sum())

    for _ in range(iters):
        mid = (lo + hi) / 2
        if share(mid) < target:
            lo = mid
        else:
            hi = mid
    return round((lo + hi) / 2, 3)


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
