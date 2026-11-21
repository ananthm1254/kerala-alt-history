"""Candidates and the persistent politicians registry (``state/politicians.csv``).

Real people enter only where canon names them (marker R/◇, ``real = True``). Everyone else is a generated (◆) person,
named by the naming customs of their community and region (lists below are common given names and family names, not
real individuals). Incumbents re-stand for their party while alive and not retired; retirement and death follow age
(death: Gompertz, A-PO-C1; retirement after 65, A-PO-C2). A candidate's community is the incumbent's, or a draw
weighted by the seat's mix and the party's community ties; reserved seats field former-slave-caste candidates.
Women's share of candidates is A-PO-C3.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..paths import STATE
from .params import COMMUNITIES, interp

REG = STATE / "politicians.csv"
COLS = ["pid", "name", "community", "sex", "born", "party", "region", "real", "marker", "status", "first_elected",
        "terms", "seats", "note"]
INIT = list("KPCMTVEANRSOG")
from ..names import NAMES, CANARA, TAMIL   # the lists live in kerala_sim/names.py (T-0110)
WOMEN = {1947: 0.03, 1970: 0.05, 2000: 0.10, 2020: 0.16}


def load(path=None) -> pd.DataFrame:
    """The registry with every column as plain Python objects (years and counts may be blank)."""
    p = path or REG
    if p.exists():
        reg = pd.read_csv(p, dtype=str, keep_default_na=False).astype(object)
        for c in ("terms",):
            reg[c] = [int(x) if str(x).strip() not in ("", "nan") else 0 for x in reg[c]]
        reg["real"] = reg.real.map(lambda x: str(x) == "True")
        return reg
    return pd.DataFrame(columns=COLS).astype(object)


def save(reg: pd.DataFrame, path=None):
    (path or REG).parent.mkdir(parents=True, exist_ok=True)
    reg[COLS].to_csv(path or REG, index=False)


def make_name(rng, community: str, sex: str, region: str = "") -> str:
    ini = ". ".join(rng.choice(INIT, size=int(rng.integers(1, 3)), replace=False)) + ". "
    if region == "canara":
        given = rng.choice(NAMES[community][sex] if community in ("christian", "muslim") else CANARA[sex])
        sur = rng.choice(CANARA["christian"]) if community == "christian" else (
            rng.choice(CANARA["muslim"]) if community == "muslim" else rng.choice(CANARA["sur"]))
        return f"{ini}{given} {sur}".strip()
    if region == "tamil":
        given = rng.choice(NAMES[community][sex] if community in ("christian", "muslim") else TAMIL[sex])
        sur = rng.choice(TAMIL["christian"]) if community == "christian" else (
            rng.choice(NAMES["muslim"]["sur"]) if community == "muslim" else rng.choice(TAMIL["sur"]))
        return f"{ini}{given} {sur}".strip()
    n = NAMES[community]
    given = rng.choice(n[sex])
    sur = rng.choice(n["sur"]) if sex == "m" else ""
    return f"{ini}{given} {sur}".strip()


def next_pid(reg: pd.DataFrame) -> str:
    """T-0078 item 6: one above the highest pid, not len + 1 (a roster missing a real person gave the next person that person's pid)."""
    top = max((int(p[1:]) for p in reg.pid), default=0) if len(reg) else 0
    return f"P{max(top, len(reg)) + 1:05d}"


CORE_UNIQUE_FROM = 1961     # C14 (1961 builds, A-PO-C2): from this year a new name differs from every registered name without the initials


def name_core(name: str) -> str:
    """A name without its leading initials ("K. O. Vasudevan Unnithan" -> "vasudevan unnithan")."""
    parts = [p for p in str(name).split() if not (len(p) <= 3 and p.endswith("."))]
    return " ".join(parts).lower()


def new_person(reg: pd.DataFrame, rng, community: str, party: str, year: int, region: str = "") -> dict:
    sex = "f" if rng.random() < interp(WOMEN, year) else "m"
    names = set(reg.name) if len(reg) else set()
    live = reg[~reg["status"].astype(str).str.startswith("died")].name if len(reg) and "status" in reg else (reg.name if len(reg) else [])
    cores = {name_core(n) for n in live} if int(year) >= CORE_UNIQUE_FROM else set()     # the living (sitting members, leaders); the pool is small
    for _ in range(20 if not cores else 60):
        nm = make_name(rng, community, sex, region)
        if nm not in names and name_core(nm) not in cores:
            break
    pid = next_pid(reg)
    return {"pid": pid, "name": nm, "community": community, "sex": sex, "born": int(year - rng.integers(30, 58)),
            "party": party, "region": region, "real": False, "marker": "◆", "status": "active", "first_elected": "",
            "terms": 0, "seats": "", "note": ""}


def add_real(reg: pd.DataFrame, name: str, community: str, party: str, born: int | None = None, note: str = "") -> pd.DataFrame:
    if len(reg) and (reg.name == name).any():
        return reg
    row = {"pid": next_pid(reg), "name": name, "community": community, "sex": "m", "born": born or "",
           "party": party, "region": "", "real": True, "marker": "R", "status": "active", "first_elected": "",
           "terms": 0, "seats": "", "note": note}
    return pd.concat([reg, pd.DataFrame([row])], ignore_index=True)


def death_prob(age: float) -> float:
    return float(min(0.5, 0.0006 * np.exp(0.085 * (age - 30))))     # A-PO-C1


REAL_NO_DRAW_FROM = 1958


def age_out(reg: pd.DataFrame, year: int, rng, dt: float = 1.0) -> list:
    """Deaths and retirements over dt years among active politicians with a known birth year (real people without
    one are left to canon); returns pids of those who died (for by-elections)."""
    died = []
    for i, r in reg[reg.status == "active"].iterrows():
        if r.born in ("", None):
            continue
        if year >= REAL_NO_DRAW_FROM and bool(r.get("real", False)):      # T-0129: a real person leaves only on the registry's real date (A-J1i, extended to every real member from 1958)
            continue
        age = year - int(r.born)
        if rng.random() < 1 - (1 - death_prob(age)) ** dt:
            reg.at[i, "status"] = f"died {year}"
            died.append(r.pid)
        elif age > 65 and rng.random() < 1 - (1 - min(0.9, 0.06 * (age - 65) / 5)) ** dt:      # A-PO-C2
            reg.at[i, "status"] = f"retired {year}"
    return died


def pick_community(rng, seat_comm: np.ndarray, tie: np.ndarray, reserved: str) -> int:
    if reserved == "SC":
        return COMMUNITIES.index("bonded")
    w = seat_comm * np.exp(1.5 * tie)
    return int(rng.choice(len(w), p=w / w.sum()))
