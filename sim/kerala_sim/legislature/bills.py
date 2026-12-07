"""Bills: the record, the stage machine's vocabulary, and the routine-bill catalogue.

Stages (Indian and Kerala practice, inherited from the Travancore rules; RESEARCH.md section 3):

    agenda -> introduced (leave and first reading) -> [committee -> reported] (select committee, optional)
           -> considered (motion to take into consideration = second reading; clause-by-clause with amendments)
           -> passed (motion that the bill be passed = third reading) -> council (State Council: delaying power)
           -> assent (the Maharaja) -> act

Terminal states: ``act``, ``withdrawn``, ``defeated``, ``lapsed`` (only on dissolution), and ``adopted`` /
``rejected`` for resolutions. A bill's policy content is ``shift``: how far it moves the status quo on each axis
(econ, social, identity, crown, india, bloc); every party and member votes by comparing the status quo with the
status quo plus the shift (``votes.py``).
"""
from __future__ import annotations

import re

from dataclasses import asdict, dataclass, field

import numpy as np

from .params import AXES

GOV_KINDS = ("government", "money", "appropriation", "finance", "constitutional", "resolution")
MONEY_KINDS = ("money", "appropriation", "finance")
STAGES = ("agenda", "introduced", "committee", "reported", "considered", "passed", "council", "assent", "act")
OPEN = ("agenda", "introduced", "committee", "reported", "considered", "passed", "council", "assent", "deferred")


@dataclass
class Bill:
    key: str
    title: str                                 # "Kerala Citizenship Bill, 1947" (the Act takes the year of assent)
    kind: str = "government"                   # government | private | money | appropriation | finance | constitutional | resolution | private_resolution
    tags: list = field(default_factory=list)   # issue tags (params axis_weights)
    shift: dict = field(default_factory=dict)  # axis -> policy move
    priority: int = 2                          # 1 high .. 3 low
    urgency: float = 0.3                       # 0-1
    controversy: float = 0.2                   # 0-1
    clauses: int = 15
    sponsor: str = ""                          # member in charge (name)
    portfolio: str = ""
    link: str = ""                             # wiki page title of the Act
    earliest: str = ""                         # YYYY-MM: not introduced before this month
    canon_session: str = ""                    # YYYY-MM of the session canon says it passes in (approved canon)
    routine: bool = False
    notes: str = ""
    stage: str = "agenda"
    status: str = "open"
    hours_left: float = 0.0                    # floor time left on the current stage
    select_committee: bool = False
    committee_report_sitting: int = -1         # index into the session's sittings (same-session reports)
    committee_next_session: bool = False
    amendments: dict = field(default_factory=lambda: {"moved": 0, "adopted": 0, "by": {}, "extension": 0})
    divisions: list = field(default_factory=list)
    history: list = field(default_factory=list)   # [{iso, stage, text}]
    dilution: float = 0.0
    guillotined: bool = False
    ordinance: str = ""                        # the ordinance this bill replaces
    council_due: int = -1
    council_delay_until: str = ""
    assent_due: str = ""
    act_title: str = ""
    act_no: str = ""
    introduced_iso: str = ""
    passed_iso: str = ""

    def vec(self) -> np.ndarray:
        return np.array([float(self.shift.get(a, 0.0)) for a in AXES]) * (1 - self.dilution)

    def is_gov(self) -> bool:
        return self.kind in GOV_KINDS

    def is_money(self) -> bool:
        return self.kind in MONEY_KINDS

    def log(self, iso: str, stage: str, text: str):
        self.history.append({"iso": iso, "stage": stage, "text": text})

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Bill":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


def make(d: dict | Bill) -> Bill:
    if isinstance(d, Bill):
        return d
    d = dict(d)
    d.setdefault("key", _slug(d["title"]))
    d.setdefault("link", d["title"].replace(" Bill,", " Act"))
    return Bill.from_dict(d)


def act_title(title: str, year: int) -> str:
    """'Kerala Citizenship Bill, 1947' assented in 1948 -> 'Kerala Citizenship Act 1948' (the wiki's style for Acts,
    e.g. [[Malabar and Canara Tenancy Act 1948]])."""
    base = title.rsplit(",", 1)[0].replace(" Bill", " Act")
    return f"{base} {year}"


_ORD = ("", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth", "Ninth", "Tenth", "Eleventh", "Twelfth")


def numbered_act_title(title: str, year: int, prior: list) -> str:
    """V3-410 (A28): the Act's title numbered in the order of assent within the year. `prior` is the titles of the Acts of the year already assented to. The first Act of a
    name keeps it; an amending Act then reads '(Second Amendment)', '(Third Amendment)' ...; any other repeat reads '(No. 2)', '(No. 3)' ... before 'Act' ('Kerala Finance
    (No. 2) Act 1963'). A draft ordinal in the Bill's own title is dropped first, so the order is the assent's, not the draft's."""
    import re
    def plain(t: str) -> str:
        t = re.sub(r" \((?:" + "|".join(o for o in _ORD if o) + r") Amendment\)", " (Amendment)", t)
        return re.sub(r" \(No\. \d+\)", "", t)
    base = plain(act_title(title, year))
    n = sum(1 for t in prior if plain(t) == base)
    if n == 0:
        return base
    if "(Amendment)" in base:
        return base.replace("(Amendment)", f"({_ORD[n] if n < len(_ORD) else str(n + 1) + 'th'} Amendment)")
    stem, _, yr = base.rpartition(" Act ")
    return f"{stem} (No. {n + 1}) Act {yr}" if stem else base


def weights(bill: Bill, P: dict) -> np.ndarray:
    """Axis weights for the vote: the issue tags' weights plus the axes the bill actually moves."""
    aw = P["axis_weights"]
    w = np.zeros(len(AXES))
    for t in bill.tags or ["general"]:
        w += np.asarray(aw.get(t, aw["general"]), float)
    v = np.abs(bill.vec())
    if v.sum() > 0:
        w += v / v.max()
    return w / max(w.sum(), 1e-9) * len(AXES)


def _slug(s: str) -> str:
    out = "".join(ch.lower() if ch.isalnum() else "_" for ch in s)
    while "__" in out:
        out = out.replace("__", "_")
    return out.strip("_")[:60]


# ---------------------------------------------------------------------------------------------- routine bills
# Generic amendment bills of the kind every Kerala Assembly passes (Kerala Acts lists 1957-79: sales tax, court fees,
# stamps, abkari, municipalities, land tax, irrigation ...). Titles are simulated details (S), not canon.
ROUTINE = [
    ("Kerala General Sales Tax (Amendment)", ["finance"], {"econ": 0.01}, 0.15),
    ("Kerala Court Fees (Amendment)", ["finance"], {}, 0.05),
    ("Kerala Stamp (Amendment)", ["finance"], {}, 0.05),
    ("Kerala Abkari (Amendment)", ["religion", "finance"], {"social": 0.01}, 0.15),
    ("Kerala Municipalities (Amendment)", ["general"], {"social": 0.01}, 0.1),
    ("Kerala District Boards (Amendment)", ["general"], {}, 0.1),
    ("Kerala Village Panchayats (Amendment)", ["general"], {"social": 0.02}, 0.1),
    ("Kerala Land Revenue (Amendment)", ["land", "finance"], {"econ": 0.01}, 0.15),
    ("Kerala Land Tax (Amendment)", ["land", "finance"], {"econ": 0.01}, 0.2),
    ("Kerala Agricultural Income Tax (Amendment)", ["finance", "land"], {"econ": 0.02}, 0.25),
    ("Kerala Irrigation (Amendment)", ["land"], {}, 0.05),
    ("Kerala Forest (Amendment)", ["land"], {}, 0.1),
    ("Kerala Fisheries (Amendment)", ["jobs"], {}, 0.05),
    ("Kerala Co-operative Societies (Amendment)", ["prices"], {"econ": 0.01}, 0.05),
    ("Kerala Motor Vehicles Taxation (Amendment)", ["finance"], {}, 0.05),
    ("Kerala Entertainment Tax (Amendment)", ["finance"], {}, 0.05),
    ("Kerala Registration (Amendment)", ["general"], {}, 0.03),
    ("Kerala Police (Amendment)", ["general"], {"crown": 0.01}, 0.2),
    ("Kerala Prisons (Amendment)", ["general"], {"social": 0.01}, 0.05),
    ("Kerala Public Health (Amendment)", ["general"], {"social": 0.01}, 0.05),
    ("Kerala Primary Education (Amendment)", ["caste", "religion"], {"social": 0.02}, 0.2),
    ("Kerala Hindu Religious Endowments (Amendment)", ["religion"], {"social": 0.01}, 0.3),
    ("Kerala Factories (Amendment)", ["wages"], {"econ": 0.02}, 0.15),
    ("Kerala Industrial Disputes (Amendment)", ["wages"], {"econ": 0.02}, 0.25),
    ("Kerala Essential Commodities (Control)", ["prices"], {"econ": 0.02}, 0.2),
    ("Kerala Buildings (Lease and Rent Control)", ["prices"], {"econ": 0.02}, 0.2),
    ("Kerala Agriculturists' Debt Relief", ["land"], {"econ": 0.03}, 0.3),
    ("Kerala Ports (Amendment)", ["general"], {}, 0.03),
    ("Kerala Electricity Supply (Amendment)", ["general"], {}, 0.05),
    ("Kerala Weights and Measures", ["prices"], {}, 0.03),
    ("Kerala Legislature Members' Salaries and Allowances (Amendment)", ["corruption"], {}, 0.2),
    ("Kerala Legislature (Removal of Disqualifications)", ["general"], {}, 0.1),
]


# B4 (A-LG-B10, 2026-11-21): the levers a routine amendment of each Act could move (exact paths, or prefixes ending '.'). A routine bill is
# paper (a mood shift only) unless the user gives it effects at a halt: a `pinned_bill` shock with `existing: <bill key>` and D28 `effects`
# on these levers (legislature._pinned_acts). Titles with no entry, or an empty list, stay paper and the order paper says so.
ROUTINE_LEVERS = {
    "Kerala General Sales Tax": ["tax.sales."],
    "Kerala Abkari": ["tax.excise.schedule", "excise.prohibition"],
    "Kerala Municipalities": ["localgov."],
    "Kerala Village Panchayats": ["localgov."],
    "Kerala Land Tax": ["tax.land."],
    "Kerala Agricultural Income Tax": ["tax.agri_income.schedule", "tax.ait."],
    "Kerala Essential Commodities (Control)": ["food.ration.", "food.imports."],
    "Kerala Factories": ["labour.min_wage."],
    "Kerala Industrial Disputes": ["labour.min_wage."],
    "Kerala Public Health": ["health.sanitation_index."],
}


def routine_levers(title: str) -> list[str]:
    """B4: the levers of a routine bill's Act (by the longest matching stem of its title), [] when it can only be paper."""
    best = ""
    for stem in ROUTINE_LEVERS:
        if title.startswith(stem) and len(stem) > len(best):
            best = stem
    return list(ROUTINE_LEVERS.get(best, []))


def routine_bill(year: int, rng, used: set, sponsor: str = "", portfolio: str = "") -> Bill:
    """One routine amendment bill, a simulated detail. Repeats in a year become '(Second Amendment)' etc."""
    i = int(rng.integers(len(ROUTINE)))
    base, tags, shift, c = ROUTINE[i]
    if year >= 1954:          # A-LG-B4: count every earlier amendment of the same Act ("(Second Amendment)", "(No. 2)" ...), not only the first
        stem = base.replace(" (Amendment)", "")
        pat = re.compile(re.escape(stem) + r"( \((Amendment|Second Amendment|Third Amendment|Fourth Amendment|Fifth Amendment)\)| \(No\. \d+\))?")
        n = sum(1 for u in used if pat.fullmatch(u))
    else:                     # the approved years 1947-53 keep their titles
        n = sum(1 for u in used if u.startswith(base))
    title = base
    if n:
        title = base.replace("(Amendment)", f"({('Second', 'Third', 'Fourth', 'Fifth')[min(n - 1, 3)]} Amendment)") \
            if "(Amendment)" in base else f"{base} (No. {n + 1})"
    used.add(title)
    t = f"{title} Bill, {year}"
    return Bill(key=_slug(t), title=t, kind="government", tags=list(tags), shift=dict(shift), priority=3,
                urgency=float(rng.uniform(0.05, 0.4)), controversy=float(np.clip(c + rng.normal(0, 0.05), 0, 1)),
                clauses=int(rng.integers(3, 15)), sponsor=sponsor, portfolio=portfolio, routine=True,
                link=act_title(t, year))


# Private members' bills: subjects keyed to grievances (titles simulated).
PMB_SUBJECTS = {
    "land": ["Kerala Agrarian Relations", "Kerala Kudikidappukar (Protection from Eviction)", "Kerala Land Ceiling"],
    "wages": ["Kerala Agricultural Workers' Wages", "Kerala Coir Workers' Welfare Fund"],
    "prices": ["Kerala Rice Procurement (Fair Price)", "Kerala Hoarding Prevention"],
    "jobs": ["Kerala Unemployment Relief"],
    "caste": ["Kerala Removal of Social Disabilities", "Kerala Temple Entry (Extension)"],
    "language": ["Kerala Minority Taluks (Official Languages)"],
    "religion": ["Kerala Places of Worship (Regulation)"],
    "corruption": ["Kerala Public Servants (Inquiries)"],
    "crown": ["Kerala Civil List (Limitation)"],
    "india": ["Kerala Indian Residents (Registration)"],
}


# T-0089 item 6 (G3, A-LG-B9): from 1955 a private member's bill draws its subject WITHOUT replacement from this larger pool (a subject already
# used in the year is not drawn again until the topic's pool is spent; then "(No. n)"). Titles are simulated details (S), generic in the Kerala
# Acts style, not canon. 1947-54 keep PMB_SUBJECTS and replay unchanged.
PMB_POOL_1955 = {
    "land": ["Kerala Agrarian Relations", "Kerala Kudikidappukar (Protection from Eviction)", "Kerala Land Ceiling", "Kerala Tenants' Fixity of Tenure",
             "Kerala Waste Lands (Assignment to the Landless)", "Kerala Land Reforms (Fair Rent)", "Kerala Homestead Rights", "Kerala Forest Cultivators' Settlement"],
    "wages": ["Kerala Agricultural Workers' Wages", "Kerala Coir Workers' Welfare Fund", "Kerala Minimum Wages (Plantations)", "Kerala Cashew Workers' Hours of Work",
              "Kerala Head-load Workers' Regulation", "Kerala Beedi Workers' Welfare", "Kerala Toddy Tappers' Protection"],
    "prices": ["Kerala Rice Procurement (Fair Price)", "Kerala Hoarding Prevention", "Kerala Ration Shops (Regulation)", "Kerala Weights and Measures (Enforcement)",
               "Kerala Cooperative Stores", "Kerala Black-marketing (Special Courts)", "Kerala Essential Foods (Price Display)"],
    "jobs": ["Kerala Unemployment Relief", "Kerala Employment Exchanges", "Kerala Apprentices' Training", "Kerala Graduates' Employment Guarantee",
             "Kerala Village Industries (Protection)", "Kerala Local Recruitment (Preference)"],
    "caste": ["Kerala Removal of Social Disabilities", "Kerala Temple Entry (Extension)", "Kerala Scheduled Castes' Scholarships", "Kerala Public Wells and Roads (Access)",
              "Kerala Reservation in Services (Review)", "Kerala Untouchability (Offences)"],
    "language": ["Kerala Minority Taluks (Official Languages)", "Kerala Tamil Schools (Protection)", "Kerala Kannada Schools (Protection)", "Kerala Official Language (Use in Courts)",
                 "Kerala Court Language (Translation of Records)", "Kerala Textbooks (Minority Languages)"],
    "religion": ["Kerala Places of Worship (Regulation)", "Kerala Religious Endowments (Management)", "Kerala Minority Schools (Aid)", "Kerala Festival Processions (Regulation)",
                 "Kerala Burial Grounds (Provision)", "Kerala Devaswom (Accounts)"],
    "corruption": ["Kerala Public Servants (Inquiries)", "Kerala Ministers' Assets (Declaration)", "Kerala Contractors (Blacklisting)", "Kerala Government Contracts (Publication)",
                   "Kerala Public Accounts (Audit Reports)", "Kerala Police (Complaints Authority)"],
    "crown": ["Kerala Civil List (Limitation)", "Kerala Crown Lands (Accountability)", "Kerala Royal Household (Audit)", "Kerala Reserve Powers (Regulation)",
              "Kerala Ceremonial Expenditure (Limitation)", "Kerala Palace Estates (Public Use)"],
    "india": ["Kerala Indian Residents (Registration)", "Kerala Indian Capital (Disclosure)", "Kerala Indian Employment in Services (Preference)", "Kerala Border Trade (Regulation)",
              "Kerala Indian Newspapers (Registration)", "Kerala Indian Land Purchases (Restriction)"],
}


def pmb(year: int, topic: str, rng, sponsor: str, party: str, party_pos: list | None, sq: np.ndarray, used: set) -> Bill:
    if year >= 1955:          # A-LG-B9 (G3): without replacement, from the larger pool
        pool = PMB_POOL_1955.get(topic) or PMB_POOL_1955["land"]
        subjects = [x for x in pool if x not in used] or pool
    else:
        subjects = PMB_SUBJECTS.get(topic) or PMB_SUBJECTS["land"]
    base = subjects[int(rng.integers(len(subjects)))]
    if year >= 1954:          # A-LG-B4: count every earlier amendment of the same Act ("(Second Amendment)", "(No. 2)" ...), not only the first
        stem = base.replace(" (Amendment)", "")
        n = sum(1 for u in used if u == base or re.fullmatch(re.escape(stem) + r" \((Second|Third|Fourth|Fifth) Amendment\)| \(No\. \d+\)", u[len(stem):] and u) is not None
                and u.startswith(stem))
    else:                     # the approved years 1947-53 keep their titles
        n = sum(1 for u in used if u.startswith(base))
    title = base if not n else f"{base} (No. {n + 1})"
    used.add(title)
    t = f"{title} Bill, {year}"
    target = np.asarray(party_pos if party_pos is not None else sq, float)
    move = 0.25 * (target - sq)
    shift = {a: round(float(v), 3) for a, v in zip(AXES, move) if abs(v) > 0.01}
    return Bill(key=_slug(t) + f"_{party}", title=t, kind="private", tags=[topic], shift=shift, priority=3, urgency=0.1,
                controversy=float(rng.uniform(0.3, 0.7)), clauses=int(rng.integers(3, 12)), sponsor=sponsor,
                notes=f"private member's bill ({party})", link=act_title(t, year))
