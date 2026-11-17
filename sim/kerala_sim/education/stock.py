"""D24 E0: the attainment stock on demography's grid.

C[slot, settlement, age, sex, community, level]: persons (not shares) at each of nine levels (params/education.yaml `levels`),
on demography.N's axes (80 slots, 3 settlements, 101 single ages, sex 0 female / 1 male, 5 communities). Persons, so that
sums tie to demography exactly: each month the stock ages like the cohort kit (A-CO3: 1/12 of each age moves up) and is then
rescaled cell by cell to demography's new N (deaths equal across levels, A-ED-8; births enter at `none`; a cell that was empty
and is now filled takes its division's shares for that age, sex and community, A-ED-9).
"""
from __future__ import annotations

import numpy as np

COMMUNITIES = ("savarna", "avarna", "bonded", "christian", "muslim")
DIVS4 = ("travancore", "cochin", "malabar", "canara")
ROW_FOR = {"islands": "malabar"}
PARENT = {1: 0, 2: 1, 3: 2, 4: 3, 5: 4, 6: 4, 7: 5, 8: 7}     # the level a stage is entered from (technical from secondary)


def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def targets(rows: list[dict]) -> dict:
    """Literacy target by (division, community, sex) from society's rows: men = lit_m_<community>; women = men x the division's
    women/men ratio (the same rule as demography's A-DM2-3 placeholder, since the rows carry women's rates only by division)."""
    out = {}
    for r in rows:
        d = r["division"]
        ratio = float(r["lit_female"]) / max(float(r["lit_male"]), 1e-9)
        for c, key in enumerate(COMMUNITIES):
            m = float(r[f"lit_m_{key}"])
            out[(d, c, 1)] = m
            out[(d, c, 0)] = min(m * ratio, 0.995)
    return out


def age_profile(k: float, cfg: dict) -> np.ndarray:
    """Literacy by single age 0..100 for a cohort level `k` (A-ED-2, A-ED-3): sigma(k - slope x age), ramped from 0 at age
    min_age - 0.5 to full at ramp_to_age, zero below min_age."""
    a = np.arange(101, dtype=float)
    lo, hi = float(cfg["min_age"]), float(cfg["ramp_to_age"])
    ramp = np.clip((a - lo + 0.5) / (hi - lo), 0.0, 1.0)
    ramp[a < lo] = 0.0
    return ramp * _sigmoid(k - float(cfg["cohort_logit_slope"]) * a)


def solve_k(weights: np.ndarray, target: float, cfg: dict) -> float:
    """The cohort level k whose age profile gives `target` literacy over the persons aged min_age+ in `weights` (by age)."""
    a0 = int(cfg["min_age"])
    w = weights[a0:]
    tot = float(w.sum())
    if tot <= 0:
        return 0.0
    lo, hi = -20.0, 20.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if float((age_profile(mid, cfg)[a0:] * w).sum()) / tot < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def level_split(year: int, cfg: dict, n_levels: int) -> np.ndarray:
    """(101, n_levels-1): the split of the literate over the levels above none, by single age (A-ED-5, A-ED-6)."""
    base = np.asarray(cfg["literate_split"], float)
    min_age = np.asarray(cfg["min_age_level"], float)[1:]
    sec = 3                                         # index of `secondary` among the levels above none
    out = np.zeros((101, n_levels - 1))
    for a in range(101):
        w = base.copy()
        w[sec:] *= np.exp(float(cfg["level_cohort_slope"]) * ((year - a) - 1934))
        w /= w.sum()
        # A-ED-6b: a level the cohort is too young to hold passes its mass down to its nearest open ancestor (pupils on the way
        # hold the highest level reached so far), from the top so chains collapse fully
        full = np.concatenate([[0.0], w])
        for lv in range(n_levels - 1, 0, -1):
            if min_age[lv - 1] > a and full[lv] > 0:
                anc = PARENT[lv]
                while anc > 0 and min_age[anc - 1] > a:
                    anc = PARENT[anc]
                if anc > 0:
                    full[anc] += full[lv]
                full[lv] = 0.0
        s = full[1:].sum()
        out[a] = full[1:] / s if s > 0 else 0.0
    return out


def opening(N: np.ndarray, slot_div: np.ndarray, rows: list[dict], cfg: dict, year: int, n_levels: int) -> tuple[np.ndarray, dict]:
    """The stock C (persons) for demography's N at January of `year`, matched to society's rows: exactly by division x sex
    (5+), by community x sex within the division before that scaling (A-ED-1). Returns C and the solved levels {(d, c, s): k}."""
    tg = targets(rows)
    lit = np.zeros(N.shape)                         # literacy share by cell
    ks = {}
    for d, dname in enumerate(DIVS4 + ("islands",)):
        idx = np.where(slot_div == d)[0]
        if not len(idx):
            continue
        Nd = N[idx].sum(axis=(0, 1))                # (101, 2, 5)
        rname = ROW_FOR.get(dname, dname)           # A-ED-10: the islands take Malabar's rates (society has no islands row)
        row = next((r for r in rows if r["division"] == rname), None)
        if row is None:
            continue
        a0 = int(cfg["min_age"])
        for s, key in ((1, "lit_male"), (0, "lit_female")):
            w_c = Nd[a0:, s, :].sum(axis=0)
            base_t = np.array([tg[(rname, c, s)] for c in range(5)])
            f = float(row[key]) / max(float((w_c * base_t).sum() / max(w_c.sum(), 1e-9)), 1e-9)
            for c in range(5):
                t = min(base_t[c] * f, 0.995) if rname == dname else min(base_t[c], 0.995)
                k = solve_k(Nd[:, s, c], t, cfg)
                ks[(dname, c, s)] = k
                lit[idx, :, :, s, c] = age_profile(k, cfg)[None, None, :]
    split = level_split(year, cfg, n_levels)        # (101, L-1)
    C = np.zeros(N.shape + (n_levels,))
    C[..., 0] = N * (1.0 - lit)
    C[..., 1:] = (N * lit)[..., None] * split[None, None, :, None, None, :]
    return C, {f"{d}|{c}|{s}": round(k, 4) for (d, c, s), k in ks.items()}


def age_month(C: np.ndarray) -> np.ndarray:
    """The cohort kit's ageing (A-CO3): 1/12 of each age 0..99 moves up one year; 100+ keeps its people."""
    out = C.copy()
    mv = C[:, :, :100] / 12.0
    out[:, :, :100] -= mv
    out[:, :, 1:101] += mv
    return out


def rescale(C: np.ndarray, N: np.ndarray, slot_div: np.ndarray) -> np.ndarray:
    """C rescaled cell by cell to N (A-ED-8); an empty cell that now has people takes its division's shares (A-ED-9), else none."""
    s = C.sum(axis=-1)
    out = np.where((s > 0)[..., None], C * (N / np.where(s > 0, s, 1.0))[..., None], 0.0)
    gap = (s <= 0) & (N > 0)
    if gap.any():
        for d in np.unique(slot_div):
            idx = np.where(slot_div == d)[0]
            tot = C[idx].sum(axis=(0, 1))                       # (101, 2, 5, L)
            t = tot.sum(axis=-1, keepdims=True)
            sh = np.where(t > 0, tot / np.where(t > 0, t, 1.0), 0.0)
            sh[..., 0] = np.where(t[..., 0] > 0, sh[..., 0], 1.0)
            g = gap[idx]
            sub = out[idx]
            fill = N[idx][..., None] * sh[None, None]
            sub[g] = fill[g]
            out[idx] = sub
    return out


def summary(C: np.ndarray, slot_div: np.ndarray, levels: list[str], years: list[float]) -> dict:
    """The channel education.stock: literacy (5+, 15+, all ages) for the state, by division x sex and by community; persons
    (thousand) by division x level aged 15-59 and 15+; mean years of schooling (15+, 25+)."""
    yrs = np.asarray(years, float)
    tot = C.sum(axis=-1)

    none = C[..., 0]

    def lit(mask_age):
        n = tot[:, :, mask_age]
        l = n - none[:, :, mask_age]
        return float(l.sum() / max(n.sum(), 1e-9))

    a = np.arange(101)
    out = {"lit_5plus": lit(a >= 5), "lit_15plus": lit(a >= 15), "lit_all": lit(a >= 0)}
    p15 = C[:, :, 15:].sum(axis=(1, 2))                         # (80, 2, 5, L)
    p25 = C[:, :, 25:].sum(axis=(1, 2))
    out["mean_years_15plus"] = float((p15.sum(axis=(0, 1, 2)) * yrs).sum() / max(p15.sum(), 1e-9))
    out["mean_years_25plus"] = float((p25.sum(axis=(0, 1, 2)) * yrs).sum() / max(p25.sum(), 1e-9))
    lv15 = p15.sum(axis=(0, 1, 2))
    out["level_share_15plus"] = {lv: float(v / max(lv15.sum(), 1e-9)) for lv, v in zip(levels, lv15)}
    by_div, by_div_level, by_div_level_wa = {}, {}, {}
    for d, dname in enumerate(DIVS4 + ("islands",)):
        idx = np.where(slot_div == d)[0]
        if not len(idx):
            continue
        Cd = C[idx][:, :, 5:].sum(axis=(0, 1, 2))               # (2, 5, L)
        by_div[dname] = {sx: float(1.0 - Cd[s, :, 0].sum() / max(Cd[s].sum(), 1e-9)) for s, sx in ((1, "male"), (0, "female"))}
        by_div[dname]["total"] = float(1.0 - Cd[..., 0].sum() / max(Cd.sum(), 1e-9))
        by_div[dname]["by_community"] = {f"{c}|{sx}": float(1.0 - Cd[s, i, 0] / max(Cd[s, i].sum(), 1e-9))
                                         for i, c in enumerate(COMMUNITIES) for s, sx in ((1, "m"), (0, "f"))}
        by_div_level[dname] = {lv: float(v) / 1e3 for lv, v in zip(levels, C[idx][:, :, 15:].sum(axis=(0, 1, 2, 3, 4)))}
        by_div_level_wa[dname] = {lv: float(v) / 1e3 for lv, v in zip(levels, C[idx][:, :, 15:60].sum(axis=(0, 1, 2, 3, 4)))}
    wl = {}
    for d, dname in enumerate(DIVS4 + ("islands",)):
        idx = np.where(slot_div == d)[0]
        if len(idx):
            W = C[idx][:, :, 15:50, 0].sum(axis=(0, 1, 2))           # (5, L) women 15-49
            wl[dname] = {c: float(1.0 - W[i, 0] / max(W[i].sum(), 1e-9)) for i, c in enumerate(COMMUNITIES)}
            wl[dname]["_weights"] = [float(W[i].sum()) for i in range(5)]
    out["lit_women_15_49_div_comm"] = wl                          # E4 (A-ED-19, 20)
    out["lit_5plus_div_sex"] = by_div
    out["persons_k_15plus_div_level"] = by_div_level
    out["persons_k_15_59_div_level"] = by_div_level_wa
    Cc = C[:, :, 5:].sum(axis=(0, 1, 2, 3))                     # (5, L)
    out["lit_5plus_community"] = {c: float(1.0 - Cc[i, 0] / max(Cc[i].sum(), 1e-9)) for i, c in enumerate(COMMUNITIES)}
    return out
