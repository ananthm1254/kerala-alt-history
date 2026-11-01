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
NAMES = {
    "savarna": {"m": ["Raghavan", "Madhavan", "Gopalakrishnan", "Narayanan", "Kesavan", "Sankaran", "Parameswaran",
                      "Balakrishnan", "Krishnan", "Vasudevan", "Padmanabhan", "Ramachandran", "Unnikrishnan", "Achuthan",
                      "Govindan", "Damodaran", "Sreekumar", "Radhakrishnan"],
                "f": ["Kalyanikutty Amma", "Lakshmikutty Amma", "Saraswathi Amma", "Devaki Amma", "Parvathi Amma",
                      "Kamalam", "Sarojini", "Leela"],
                "sur": ["Nair", "Pillai", "Menon", "Kurup", "Nambiar", "Warrier", "Panicker", "Unnithan", "Kartha", "Nambisan"]},
    "avarna": {"m": ["Kesavan", "Kumaran", "Raghavan", "Gopalan", "Velayudhan", "Sankaran", "Kunhiraman", "Chathu",
                     "Kannan", "Sreedharan", "Bhaskaran", "Prabhakaran", "Divakaran", "Sukumaran", "Karunakaran", "Vijayan"],
               "f": ["Kalyani", "Janaki", "Madhavi", "Devaki", "Gouri", "Sarada", "Bharathi"],
               "sur": ["", "", "", "Panicker", "Vaidyar", "Asan", "Channar"]},
    "bonded": {"m": ["Chathan", "Kunjan", "Ayyappan", "Kandan", "Velayudhan", "Kunhan", "Chadayan", "Kochukunju",
                     "Thevan", "Kumaran", "Raman", "Kali Kannan"],
               "f": ["Kali", "Chirutha", "Neeli", "Kurumba", "Karthiayani", "Thankamma"], "sur": [""]},
    "christian": {"m": ["Thomas", "Joseph", "George", "Mathew", "Varghese", "John", "Chacko", "Ouseph", "Kurian",
                        "Philip", "Abraham", "Jacob", "Itty", "Mani", "Antony", "Paul"],
                  "f": ["Mary", "Annamma", "Achamma", "Thresia", "Elizabeth", "Aleyamma", "Rosamma"],
                  "sur": ["Kurian", "Chacko", "Mathai", "Varkey", "Thomas", "Joseph", "Abraham", "Mathew", "Pothen"]},
    "muslim": {"m": ["Muhammad", "Abdul Khader", "Ahmed", "Moideen", "Kunhi Muhammad", "Ibrahim", "Hassan", "Abdulla",
                     "Ali", "Usman", "Mammu", "Pocker", "Koya", "Abdurahiman", "Seethi"],
               "f": ["Fathima", "Ayisha", "Khadeeja", "Beevi", "Pathumma", "Zainaba"],
               "sur": ["Kutty", "Haji", "Koya", "Sahib", "Musaliar", "Moulavi", ""]},
}
CANARA = {"m": ["Ramanna", "Narayana", "Krishna", "Venkatesha", "Sanjeeva", "Shankara", "Manjunatha", "Annappa",
                "Gopala", "Sadashiva"], "f": ["Sarojini", "Kamala", "Sharada", "Leelavathi"],
          "sur": ["Shetty", "Rai", "Bhat", "Hegde", "Pai", "Poojary", "Alva", "Kamath", "Shenoy", "Ballal"],
          "christian": ["Lobo", "D'Souza", "Pinto", "Fernandes", "Rodrigues", "Saldanha"],
          "muslim": ["Byari", "Saheb", "Haji"]}
TAMIL = {"m": ["Subramaniam", "Thanu", "Kumaraswamy", "Sivan", "Murugan", "Ponnaiah", "Arumugam", "Muthu", "Natesan"],
         "f": ["Meenakshi", "Kamakshi", "Ponnammal"], "sur": ["Nadar", "Pillai", "Chettiar", "Asari", ""],
         "christian": ["Gnanamuthu", "Devadoss", "Selvaraj", "Ponnappan"]}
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


def new_person(reg: pd.DataFrame, rng, community: str, party: str, year: int, region: str = "") -> dict:
    sex = "f" if rng.random() < interp(WOMEN, year) else "m"
    names = set(reg.name) if len(reg) else set()
    for _ in range(20):
        nm = make_name(rng, community, sex, region)
        if nm not in names:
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


def age_out(reg: pd.DataFrame, year: int, rng, dt: float = 1.0) -> list:
    """Deaths and retirements over dt years among active politicians with a known birth year (real people without
    one are left to canon); returns pids of those who died (for by-elections)."""
    died = []
    for i, r in reg[reg.status == "active"].iterrows():
        if r.born in ("", None):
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
