"""The composition of the legislature, read from the politics engine (an adapter: nothing in ``politics/`` changes).

``House.from_politics(pw)`` takes from a ``PoliticalWorld``:
* the sitting members (seat, party, community, division, name from the politicians registry);
* each member's position: (1 - lambda) x party position + lambda x the mean position of the member's community in
  the member's seat (A-LG-V5); independents use the seat-and-community position alone;
* the parties' positions, the government, approval, unrest, the grievance stocks and the movements.

The State Council (37) is built from the canon option ``state_council.mode`` (A-LG-K2). Its members are anonymous
(counted by party): elected by local bodies (seats by Sainte-Laguë on the parties' vote intention, with a tilt to the
notables' parties) and Crown nominees (independent notables, positioned near the Loyalists on the crown axis).
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field

import numpy as np

from .params import AXES


@dataclass
class Member:
    pid: str
    name: str
    party: str
    seat: str
    community: str
    division: str
    pos: list
    real: bool = False
    minister: str = ""            # portfolio, if in the cabinet
    speaker: bool = False
    dead: bool = False            # died in office: the seat keeps its party (by-elections are run outside the World), never named

    @property
    def x(self) -> np.ndarray:
        return np.asarray(self.pos, float)


@dataclass
class House:
    year: float
    members: list
    parties: dict                  # key -> {name, short, pos, seats, gov, line, leader}
    gov: list                      # governing party keys
    pm: str
    approval: float = 0.5
    unrest: float = 0.0
    grievance: dict = field(default_factory=dict)
    agenda: list = field(default_factory=list)
    movements: dict = field(default_factory=dict)
    council: list = field(default_factory=list)    # [{party, pos, kind}]
    council_mode: str = "mixed"
    electorate_mean: list = field(default_factory=lambda: [0.0] * len(AXES))
    speaker_pid: str = ""
    vacancy_rule: bool = False     # A-LG-D3 (T-0114, from 1957-01): a dead member's seat leaves its party's count and the house size

    # ------------------------------------------------------------------------------------------------ build
    @classmethod
    def from_politics(cls, pw, P: dict, cabinet: list | None = None, lines: dict | None = None,
                      speaker: str | None = None, rng=None) -> "House":
        reg = pw.reg.set_index("pid")
        seats = pw.E.seats.reset_index(drop=True)
        idx = {n: i for i, n in enumerate(seats.name)}
        W, X = pw.E.W, pw.X
        comms = ("savarna", "avarna", "bonded", "christian", "muslim")
        lam = P["member_lambda"]
        ppos = {p.key: (None if p.pos is None else np.asarray(p.pos, float)) for p in pw.parties}
        members = []
        for seat, m in pw.members.items():
            s = idx[seat]
            c = comms.index(m["community"]) if m.get("community") in comms else None
            if c is not None and W[s, c].sum() > 0:
                xs, w = X[s, c], W[s, c]
            else:
                xs, w = X[s], W[s]
            loc = (xs * w[..., None]).sum(tuple(range(w.ndim))) / max(float(w.sum()), 1e-12)
            pp = ppos.get(m["party"])
            pos = loc if pp is None else (1 - lam) * pp + lam * loc
            r = reg.loc[m["pid"]] if m["pid"] in reg.index else None
            members.append(Member(pid=m["pid"], name=str(r["name"]) if r is not None else m["pid"], party=m["party"],
                                  seat=seat, community=m.get("community", ""), division=str(seats.division[s]),
                                  pos=[round(float(v), 4) for v in np.clip(pos, -1, 1)],
                                  real=bool(r is not None and str(r.get("real")) == "True"),
                                  dead=bool(r is not None and str(r.get("status", "")).startswith("died"))))
        seats_by = {}
        for mb in members:
            seats_by[mb.party] = seats_by.get(mb.party, 0) + 1
        gov = list(pw.gov.get("parties", []))
        parties = {}
        for p in pw.parties:
            if not p.active:
                continue
            parties[p.key] = {"name": p.name, "short": p.short,
                              "pos": None if p.pos is None else [round(float(v), 4) for v in p.pos],
                              "seats": seats_by.get(p.key, 0), "gov": p.key in gov, "leader": p.leader,
                              "line": (lines or {}).get(p.key, "parliamentary")}
        Wt = W.sum()
        emean = (X * W[..., None]).sum((0, 1, 2, 3)) / Wt
        sig = pw.signals(int(pw.year))
        h = cls(year=float(pw.year), members=members, parties=parties, gov=gov, pm=pw.gov.get("leader", ""),
                approval=float(sig["approval"]), unrest=float(sig["unrest"]), grievance=dict(sig["grievance"]),
                agenda=list(sig["agenda"]), movements=dict(sig["movements"]),
                electorate_mean=[round(float(v), 4) for v in emean])
        h.set_cabinet(cabinet or [])
        h.set_speaker(speaker, rng)
        h.build_council(P, pw, rng)
        return h

    def refresh(self, pw, P: dict, rng=None):
        """New signals (approval, unrest, grievances) and, after an election or by-election, new members."""
        cab = [{"name": m.name, "portfolio": m.minister} for m in self.members if m.minister]
        lines = {k: v.get("line", "parliamentary") for k, v in self.parties.items()}
        new = House.from_politics(pw, P, cab, lines, self.speaker_name() or None, rng)
        new.council, new.council_mode = self.council, self.council_mode
        new.set_vacancy_rule(self.vacancy_rule)
        self.__dict__.update(new.__dict__)

    def set_cabinet(self, cabinet: list):
        names = {c["name"]: c.get("portfolio", "") for c in cabinet}
        for m in self.members:
            m.minister = names.get(m.name, "")

    def set_speaker(self, speaker: str | None, rng=None):
        """The Speaker presides and votes only to break a tie. ``speaker`` is a name in the house; otherwise a
        government back-bencher is chosen (a simulated detail, reported as such)."""
        for m in self.members:
            m.speaker = False
        cand = [m for m in self.members if speaker and m.name == speaker]
        if not cand:
            pool = [m for m in self.members if m.party in self.gov and not m.minister]
            if not pool:
                return
            rng = rng or np.random.default_rng(0)
            cand = [pool[int(rng.integers(len(pool)))]]
        cand[0].speaker = True
        self.speaker_pid = cand[0].pid

    def set_vacancy_rule(self, on: bool):
        """A-LG-D3 (T-0114): from its switch date a vacant seat (a dead member's, until the by-election) leaves its
        party's count and the size of the house; before it the seat kept its party (the approved 1947-1956 runs)."""
        self.vacancy_rule = bool(on)
        if on:
            for k, v in self.parties.items():
                v["seats"] = self.seats().get(k, 0)

    def sitting(self) -> list:
        """The members who hold their seats: all of them, or (A-LG-D3 on) those alive."""
        return [m for m in self.members if not (self.vacancy_rule and m.dead)]

    def size(self) -> int:
        return len(self.sitting())

    def speaker_unfit(self) -> str:
        """Why the Speaker can no longer preside ("minister", "dead"), or "" (A-LG-D4)."""
        for m in self.members:
            if m.speaker:
                return "dead" if m.dead else "minister" if m.minister else ""
        return ""

    def speaker_name(self) -> str:
        for m in self.members:
            if m.speaker:
                return m.name
        return ""

    def build_council(self, P: dict, pw=None, rng=None):
        sc = P["state_council"]
        mode = sc.get("mode", "mixed")
        self.council_mode = mode
        self.council = []
        if mode == "abolished":
            return
        n = int(sc["seats"])
        n_el = {"mixed": int(sc["elected"]), "elected": n, "nominated": 0}.get(mode, int(sc["elected"]))
        n_nom = n - n_el
        if n_el:
            share = dict(pw.intention()) if pw is not None else {k: v["seats"] for k, v in self.parties.items()}
            tilt = float(sc.get("notable_tilt", 0.0))
            for k in ("loyalist", "community_lists"):
                if k in share:
                    share[k] *= 1 + tilt
            share = {k: v for k, v in share.items() if k in self.parties and v > 0}
            alloc = _sainte_lague(share, n_el)
            for k, s in alloc.items():
                pos = self.parties[k]["pos"] or self.electorate_mean
                self.council += [{"party": k, "pos": list(pos), "kind": "elected"} for _ in range(s)]
        if n_nom:
            loy = (self.parties.get("loyalist") or {}).get("pos") or [-0.3, -0.2, 0.1, 0.8, 0.0, 0.3]
            nom = list(0.5 * np.asarray(loy) + 0.5 * np.asarray(self.electorate_mean))
            self.council += [{"party": "crown_nominee", "pos": nom, "kind": "nominated"} for _ in range(n_nom)]

    # ------------------------------------------------------------------------------------------------ queries
    def voting(self) -> list:
        return [m for m in self.members if not m.speaker and not m.dead]       # a dead member's seat is vacant (A-LG-D2)

    def seats(self) -> dict:
        out = {}
        for m in self.sitting():
            out[m.party] = out.get(m.party, 0) + 1
        return out

    def gov_seats(self) -> int:
        return sum(1 for m in self.sitting() if m.party in self.gov)

    def opposition(self) -> list:
        return [k for k, v in self.parties.items() if not v["gov"] and v["seats"] > 0 and k != "independents"]

    def margin(self) -> float:
        """Government seats as a share of the house, minus one half."""
        return self.gov_seats() / max(self.size(), 1) - 0.5

    def council_seats(self) -> dict:
        out = {}
        for c in self.council:
            out[c["party"]] = out.get(c["party"], 0) + 1
        return out

    def short(self, key: str) -> str:
        if key == "crown_nominee":
            return "Crown nominees"
        return (self.parties.get(key) or {}).get("short", key)

    def pname(self, key: str) -> str:
        if key == "crown_nominee":
            return "Crown nominees"
        return (self.parties.get(key) or {}).get("name", key)

    def to_dict(self) -> dict:
        d = {k: v for k, v in self.__dict__.items() if k != "members" and not (k == "vacancy_rule" and not v)}
        # `dead` is saved only when set, so Worlds saved before A-LG-D2 compare equal
        d["members"] = [{k: v for k, v in asdict(m).items() if k != "dead" or v} for m in self.members]
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "House":
        d = dict(d)
        d["members"] = [Member(**m) for m in d["members"]]
        return cls(**d)


def _sainte_lague(votes: dict, n: int) -> dict:
    alloc = {k: 0 for k in votes}
    for _ in range(n):
        k = max(votes, key=lambda q: votes[q] / (2 * alloc[q] + 1))
        alloc[k] += 1
    return {k: v for k, v in alloc.items() if v}
