"""PoliticalWorld: the state of the politics engine and its year loop.

State (cell arrays are (S, C, K, L) = seat x community x class x language; X adds the six axes)
    X, sal      ideology positions and axis salience
    G           approval of the government (0-1)
    PID         {party: share of the cell identifying with it}
    griev       {issue: grievance stock}
    parties, movements, fronts, gov, years_in_power
    members     {seat name: {pid, party, community}} sitting members; ``reg`` the politicians registry
    proposals   draws that would make canon (never applied by the engine itself)
    history     elections, governments and yearly signals

Use::

    pw = PoliticalWorld.load(run_dir)
    for y in years:
        sig = pw.step_year(y, inputs, rng, shocks)          # sentiment, movements, parties, government hazard
        if pw.due(y) or sig["early_election"]:
            res = pw.run_election(y, rng)                   # constituency results + government formation
    pw.save(run_dir)

``step(dt)`` is the building block: a session can run months or weeks (``dt = 1/12``) inside a crisis or campaign.
Politics shocks (``engine: politics``) are applied by ``apply_shock``; see README.md for the shock types.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import candidates as cand
from . import community, wings
from . import election, electorate, geography, government, movements, parties, sentiment, systems, vote
from .params import AXES, CLASSES, COMMUNITIES, DIVS, ISSUES, load, load_policies

LEGIT_K = (0.4, 0.5)      # A-PO-G7: legitimacy multiplier = 1 + 0.4 (approval - 0.5) - 0.5 unrest, clipped 0.7-1.3
FOUND_REGIONAL_FROM = 1956  # T-0111 (A-PO-F1): the first year a regional movement is tested on its own people; wings (A-PO-W1) act from the same year
LANG_OFFSET =[0.0, 0.0, -0.25, 0.0, -0.05, 0.0]   # A-PO-I6: Kannada/Tulu/Tamil speakers lean to community identity


class PoliticalWorld:
    def __init__(self, year: float, E: electorate.Electorate, party_list: list, P: dict | None = None,
                 geo_map: geography.Map | None = None, seed: int = 0):
        self.P = P or load()
        self.P_over: dict = {}                 # parameter changes made by shocks (kept across save/load)
        self.year = float(year)
        self.E = E
        self.map = geo_map
        self.parties = party_list
        self.movements: list = []
        self.fronts: list = []
        self.gov: dict = {"parties": [], "type": "none", "seats": 0, "house": len(E.seats), "hung": False}
        self.years_in_power = 0.0
        self.members: dict = {}
        self.reg = cand.load()
        self.reg_pending = None
        self.proposals: list = []
        self.history: list = []
        self.applied_shocks: list = []
        self.cand_comm = None
        self.seat_org: dict = {}
        self.last_election: int | None = None
        self.term_years = self.P["term_years"]
        self.system = "fptp"
        self.mmp_rule: str | None = None
        self.policies_in_force: list = []
        self.seat_err: dict = {}
        self.early_due = False
        self.wing_bump: dict | None = None
        self.camp_G = None                              # T-0111 (A-PO-K6): the campaign's transient approval kick, (S,C,K,L) or None
        self.lists_dissolved: dict | None = None        # T-0111 step 6 (A-PO-D1): {party, into, to_parties, drift, year} once the community lists have dissolved
        self.leaders: dict | None = None       # T-0079 J1: party heads and rivals (None before 1952-01)
        self.boom: dict | None = None          # T-0079 J1: the boom-gap histories
        self.covert: dict | None = None        # T-0079 J2: the hidden actors' state (None before 1952-01)
        self.highrange: dict | None = None     # T-0087: the hidden high-range settlement, exposure and Liberation Day state (None before 1954-01)
        rng = np.random.default_rng(seed)
        self.X = np.clip(self.prior() + rng.normal(0, 0.05, self.prior().shape), -1, 1)
        self.sal = np.broadcast_to(np.array(self.P["salience0"], float) / sum(self.P["salience0"]), self.X.shape).copy()
        self.G = np.full(E.W.shape, 0.5)
        self.N = None                          # A-PO-S1b: the news part of approval (None before news_direct_from)
        self.PID = {p.key: np.zeros(E.W.shape) for p in party_list}
        self.griev = {i: np.zeros(E.W.shape) for i in ISSUES}

    # ------------------------------------------------------------------------------------------- structure
    def prior(self) -> np.ndarray:
        """Structural prior of each cell's position (community, class, literacy, language; A-PO-I1..I3, I6)."""
        P = self.P
        pc = np.array([P["prior_comm"][c] for c in COMMUNITIES])            # (C, A)
        pk = np.array([P["prior_class"][k] for k in CLASSES])               # (K, A)
        base = pc[None, :, None, None, :] + pk[None, None, :, None, :]
        base = base + np.array(P["lit_effect"])[None, None, None, None, :] * (self.E.lit[..., None] - 0.5)
        lang = np.zeros((2, len(AXES)))
        lang[1] = LANG_OFFSET
        base = base + lang[None, None, None, :, :]
        return np.clip(np.broadcast_to(base, self.E.W.shape + (len(AXES),)), -1, 1)

    @property
    def S(self):
        return len(self.E.seats)

    def party(self, key: str) -> parties.Party:
        for p in self.parties:
            if p.key == key:
                return p
        raise KeyError(key)

    def keys(self) -> list:
        return [p.key for p in self.parties]

    def approval(self) -> float:
        return float((self.G * self.E.W).sum() / self.E.W.sum())

    def unrest(self) -> float:
        return float(sum(m.national(self.E.W) * m.radicalism for m in self.movements if m.active))

    def mean_by(self, arr: np.ndarray, by: str = "community") -> dict:
        """Weighted mean of a cell array (or cell x axis array) by community, class, division or language."""
        W = self.E.W
        ax = {"community": 1, "class": 2, "language": 3}
        lab = {"community": COMMUNITIES, "class": CLASSES, "language": ("malayalam", "other")}
        out = {}
        if by in ax:
            for i, name in enumerate(lab[by]):
                idx = [slice(None)] * 4
                idx[ax[by]] = i
                w = W[tuple(idx)]
                a = arr[tuple(idx)]
                if w.sum() > 0:
                    out[name] = (a * (w[..., None] if a.ndim == 4 else w)).sum(tuple(range(3))) / w.sum()
        elif by == "division":
            for d_i, d in enumerate(DIVS):
                m = self.E.div == d_i
                if m.any():
                    w, a = W[m], arr[m]
                    out[d] = (a * (w[..., None] if a.ndim == 5 else w)).sum(tuple(range(4))) / w.sum()
        elif by == "seat":
            w = W
            num = (arr * (w[..., None] if arr.ndim == 5 else w)).sum((1, 2, 3))
            den = w.sum((1, 2, 3))
            out = {n: num[s] / den[s] for s, n in enumerate(self.E.seats.name)}
        return {k: (v.tolist() if np.ndim(v) else float(v)) for k, v in out.items()}

    # ------------------------------------------------------------------------------------------- intention
    def intention_cells(self):
        stand = np.array([p.active for p in self.parties])[None, :].repeat(self.S, 0)
        U = vote.utilities(self, self.parties, stand, None, candidate=False)
        sh, iv = vote.softmax(U)
        voters = self.E.W * vote.turnout(self, iv)
        return sh, voters

    def intention(self, system: str | None = None) -> dict:
        """Expected national vote with no errors, every active party standing everywhere, under the electoral
        system's own voting (FPTP includes strategic desertion), so it is comparable with election results."""
        stand = np.array([p.active for p in self.parties])[None, :].repeat(self.S, 0)
        out = vote.seat_votes(self, self.parties, stand, None, system=system or self.system)
        v = out["const"].sum(0)
        return {p.key: float(v[j] / v.sum()) for j, p in enumerate(self.parties) if p.active}

    # ------------------------------------------------------------------------------------------- stepping
    def step(self, dt: float, inp: dict, rng, auto: bool = True, legitimacy: float = 1.0):
        """Advance sentiment and movements by dt years. Party adaptation and hazards run when ``auto``."""
        sentiment.step(self, dt, inp, self.P, rng)
        for m in self.movements:
            movements.step(m, self, dt, self.P, legitimacy)
        self.years_in_power += dt
        if auto:
            self._adapt_and_hazards(dt, rng)
        self.year += dt

    def _adapt_and_hazards(self, dt: float, rng):
        P, W, y = self.P, self.E.W, int(self.year)
        sh, voters = self.intention_cells()
        sup = (voters[..., None] * sh).sum((0, 1, 2, 3)) / voters.sum()
        largest = self.parties[int(np.argmax(sup))]
        for j, p in enumerate(self.parties):
            if not p.active or p.pos is None:
                continue
            r = parties.adapt(p, self, j, sh, voters, rng, P, dt, largest)
            if r is None:
                continue
            spread, s_ = r
            hz = parties.split_hazard(p, spread, P, h0=wings.cfg()["split_h0"] if y >= FOUND_REGIONAL_FROM else None)     # T-0111 (A-PO-W5): a higher base rate from 1956
            wing = None
            if y >= FOUND_REGIONAL_FROM and p.wings:           # T-0111 (A-PO-W4): wing tension and the bump after a defeat or a leader loss
                hz = min(0.5, hz + wings.hazard(self, p))
                wing = wings.breakaway(p)
            mult = (getattr(self, "hazard_mult", None) or {}).get(p.key)
            if mult:                                           # T-0089 item 1 (S3): a story multiplies one party's split hazard for some months
                hz = min(hz * float(mult[0]), 0.999)
            h = 1 - (1 - hz) ** dt
            if rng.random() < h:
                self.propose("party_split", y, h, f"{p.name} splits (supporter spread {spread:.2f}, "
                             f"{p.years_out} years out of office)" + (f"; the {p.wings[wing]['label']} breaks away" if wing else ""),
                             {"type": "party_split", "party": p.key, **({"wing": wing} if wing else {})})
        if self.lists_dissolved:                               # T-0111 (A-PO-D2): the independents' ties and party ID drift toward the established parties
            self._drift_independents(dt, sh, voters)
        if y >= 1956:                                          # T-0111 (A-PO-L2): community-based parties grow their organisation toward a ceiling
            community.grow_org(self, dt, sh, voters)
        drift = float(getattr(self, "pid_drift", 0.0) or 0.0)
        if drift:                                              # T-0089 item 4 (A-PO-C2): party identification drifts toward the current vote intention
            for j, k in enumerate(self.keys()):
                self.PID[k] = self.PID[k] + drift * dt * (sh[..., j] - self.PID[k])
        # movements: emergence, unrest, founding of a party for unrepresented movements
        held = {m.issue for m in self.movements if m.active}
        for iss in ISSUES:
            if iss in held:
                continue
            h = 1 - np.exp(-movements.emergence_hazard(iss, self, P) * dt)
            if h > 0 and rng.random() < h:
                g = self.mean_by(self.griev[iss], "community")
                top = max(g, key=g.get)
                self.propose("movement_spawn", y, h, f"A {movements.TEMPLATES[iss][0].lower()} emerges "
                             f"(grievance highest among {top}: {g[top]:.2f})",
                             {"type": "movement_spawn", "issue": iss, "key": f"{iss}-{y}"})
        for m in self.movements:
            if not m.active:
                continue
            u = m.national(W) * m.radicalism
            if u > P["mov_unrest_threshold"] and rng.random() < min(0.9, 4 * u * dt):
                self.propose("unrest", y, min(0.9, 4 * u * dt), f"{m.name}: agitation / strikes (support "
                             f"{m.national(W):.1%}, radicalism {m.radicalism:.2f})",
                             {"type": "event", "movement": m.key})
            rep = max((m.endorse.get(p.key, 0) for p in self.parties if p.active), default=0)
            regional = y >= FOUND_REGIONAL_FROM and (m.seats is not None or m.divisions is not None or m.languages is not None)
            if regional:                      # T-0111 (A-PO-F1): a regional movement is tested on its own target population, against a regional threshold
                sup_m, theta = m.own_support(self), P.get("found_theta_regional", 0.10)
            else:
                sup_m, theta = m.national(W), P["found_theta"]
            if rep < 0.3 and sup_m > theta:
                h = 1 - np.exp(-P["found_h0"] * (sup_m - theta) / theta * dt)
                if rng.random() < h:
                    self.propose("party_found", y, h, f"{m.name} founds a party (support {sup_m:.1%}"
                                 f"{' of its own people' if regional else ''}, no party represents it)",
                                 {"type": "party_found", "from_movement": m.key})
        # government
        if self.gov.get("parties"):
            h = 1 - (1 - government.fall_hazard(self.gov, self.approval(), self.unrest(), self.parties, P)) ** dt
            if rng.random() < h:
                self.propose("government_fall", y, h, f"The {'/'.join(self.gov['parties'])} government falls "
                             f"(approval {self.approval():.0%}, majority {self.gov['seats']}/{self.gov['house']})",
                             {"type": "government_fall"})
        # deaths and retirements of members (by-elections)
        if len(self.reg):
            died = cand.age_out(self.reg, y, rng, dt)
            for seat, mem in self.members.items():
                if mem.get("pid") in died:
                    self.propose("byelection", y, 1.0, f"By-election in {seat}: the sitting member died",
                                 {"type": "byelection", "seat": seat})

    def step_year(self, year: int, inp: dict, rng, shocks: list | None = None, auto: bool = True,
                  months: int = 1) -> dict:
        """One year: apply this year's politics shocks, step (in ``months`` sub-steps), return signals."""
        inp = dict(inp)
        inp.setdefault("events", [])
        inp.setdefault("policy_effects", [])
        self.year = float(year)
        for sh in shocks or []:
            self.apply_shock(sh, year, inp)
        for pol in self.policies_in_force:
            inp["policy_effects"].append(pol)
        legit = self.legitimacy()
        dt = 1.0 / months
        for i in range(months):
            self.step(dt, inp, rng, auto=auto, legitimacy=legit)       # hazards scale with dt: monthly-safe
        self.year = float(year)
        sig = self.signals(year)
        self.history.append({"kind": "year", **{k: v for k, v in sig.items() if k != "proposals"}})
        return sig

    # ------------------------------------------------------------------------------------------- signals
    def legitimacy(self) -> float:
        a, b = LEGIT_K
        return float(np.clip(1 + a * (self.approval() - 0.5) - b * self.unrest(), 0.7, 1.3))

    def signals(self, year: int) -> dict:
        W = self.E.W
        g = {i: float((self.griev[i] * W).sum() / W.sum()) for i in ISSUES}
        fall = any(p["kind"] == "government_fall" and p["year"] == year for p in self.proposals)
        early = bool(getattr(self, "early_due", False))
        return {"year": year, "approval": self.approval(), "legitimacy": self.legitimacy(), "unrest": self.unrest(),
                "grievance": g, "agenda": sorted(g, key=g.get, reverse=True)[:4],
                "intention": self.intention(),
                "movements": {m.key: {"support": m.national(W), "radicalism": m.radicalism, "status": m.status}
                              for m in self.movements},
                "government": list(self.gov.get("parties", [])), "early_election": early, "fall_proposed": fall,
                "proposals": [p for p in self.proposals if p["year"] == year]}

    def propose(self, kind: str, year: int, p: float, text: str, shock: dict):
        """Record a draw that would make canon. Repeat draws of the same thing in the same year (monthly steps) are
        merged into the first."""
        key = (kind, year, shock.get("party") or shock.get("issue") or shock.get("seat") or shock.get("movement"))
        for q in self.proposals:
            if (q["kind"], q["year"], q["shock"].get("party") or q["shock"].get("issue") or q["shock"].get("seat")
                    or q["shock"].get("movement")) == key:
                return
        sid = f"pol-{kind}-{year}-{len(self.proposals) + 1}"
        self.proposals.append({"id": sid, "kind": kind, "year": year, "p": round(float(p), 3), "text": text,
                               "shock": {"id": sid, "years": [year + 1 if kind != "byelection" else year],
                                         "engine": "politics", "kind": "alternate", "approved": False,
                                         "reason": text, **shock}})

    def reserve_by_division(self, quotas: dict) -> dict:
        """T-0089 item 1 (B1, A-LG-P1): set the reserved (SC) seats of the electorate by division, ``{division: n}``: in each division the n seats with the
        highest former-slave-caste share ('sc') are reserved, the others not. Divisions not named keep their reservation. Returns {division: [seat names]}.
        (The geography op ``seats_reserved`` sets only the total; the Delimitation and Representation of the People Act 1955 fixes the split by division.)"""
        seats = self.E.seats
        out = {}
        for d, n in quotas.items():
            idx = seats.index[seats.division == d]
            order = seats.loc[idx].sort_values("sc", ascending=False, kind="stable").index
            seats.loc[idx, "reserved"] = ""
            seats.loc[order[:int(n)], "reserved"] = "SC"
            out[d] = [str(seats.at[i, "name"]) for i in order[:int(n)]]
        return out

    def _drift_independents(self, dt: float, sh, voters) -> None:
        """T-0111 (A-PO-D2): each step the independents that took over the dissolved lists move a share ``drift`` x dt of their party ID to the established
        parties, by the cell's own second-preference split, and their community ties toward the established parties' vote-weighted mean tie."""
        d = self.lists_dissolved
        ind = self.party(d["into"])
        est = [q for q in self.parties if q.active and q.pos is not None and q.key not in (d["party"], d["into"])]
        idx = [self.keys().index(q.key) for q in est]
        w = sh[..., idx]
        w = w / np.maximum(w.sum(-1, keepdims=True), 1e-12)
        wn = (voters[..., None] * sh[..., idx]).sum((0, 1, 2, 3))
        wn = wn / max(wn.sum(), 1e-12)
        tie_bar = sum(wn[n] * q.tie for n, q in enumerate(est))
        f = min(1.0, float(d["drift"]) * dt)
        ind.tie = ind.tie + f * (tie_bar - ind.tie)
        moved = f * self.PID[ind.key]
        self.PID[ind.key] = self.PID[ind.key] - moved
        for n, q in enumerate(est):
            self.PID[q.key] = self.PID[q.key] + moved * w[..., n]

    def note_bump(self, party_key: str) -> None:
        """T-0111 (A-PO-W4): record a defeat or a leader loss of a party now; its wing-tension split hazard is raised for `bump_months` after."""
        if getattr(self, "wing_bump", None) is None:
            self.wing_bump = {}
        self.wing_bump[party_key] = float(self.year)

    def due(self, year: int) -> bool:
        return self.last_election is not None and year >= self.last_election + self.term_years

    # ------------------------------------------------------------------------------------------- shocks
    def apply_shock(self, sh: dict, year: int, inp: dict | None = None, force: bool = False):
        """Apply one politics shock if active this year. One-off types apply in their first year only."""
        if sh.get("engine") not in ("politics",):
            return
        if not force and not sh.get("approved", False):
            return
        from ..shocks import _years
        yrs = list(_years(sh))
        if year not in yrs:
            return
        t = sh.get("type") or sh.get("target")
        first = year == yrs[0]
        tgt = sentiment.filt(self, sh.get("target_groups"))
        if t in ("event", "scandal"):
            ev = {k: sh[k] for k in ("grievance", "approval", "salience") if k in sh}
            if t == "scandal" and "approval" not in ev:
                ev["approval"] = -sh.get("size", 0.08)
                ev["grievance"] = {"corruption": sh.get("size", 0.08) * 2}
            ev["target"] = sh.get("target_groups")
            if inp is not None:
                inp.setdefault("events", []).append(ev)
            if first and "shift" in sh:      # direct opinion shift {axis: amount} on the target groups
                for ax, v in sh["shift"].items():
                    self.X[..., AXES.index(ax)] = np.clip(self.X[..., AXES.index(ax)] + v * tgt, -1, 1)
            return
        if t == "policy":
            pol = load_policies().get(sh["policy"])
            if pol is None:
                raise ValueError(f"policy {sh['policy']!r} not in params/politics_policies.yaml ({sh['id']})")
            effs = pol.get("effects") or [{"target": pol.get("target"), "grievance": pol.get("grievance", {}),
                                           "approval": pol.get("approval", 0.0)}]
            if first and sh["id"] not in self.applied_shocks:
                self.applied_shocks.append(sh["id"])
                sc = float(sh.get("scale", 1.0))        # T-0068b: evasion shrinks a land policy's relief (grievance and approval gain)
                for e in effs:
                    gr = {k: (v * sc if v < 0 else v) for k, v in (e.get("grievance", {}) or {}).items()}
                    ap = e.get("approval", 0.0)
                    self.policies_in_force.append({"name": sh["policy"], "target": e.get("target"),
                                                   "grievance": gr,
                                                   "approval": ap * sc if ap > 0 else ap})
                for mk in pol.get("concedes", []):
                    for m in self.movements:
                        if m.issue == mk and m.active:
                            m.conceded = True
            return
        if not first or sh["id"] in self.applied_shocks:
            return
        self.applied_shocks.append(sh["id"])
        W = self.E.W
        if t == "movement_spawn":
            target = tgt if sh.get("target_groups") else None
            m = movements.new_movement(sh.get("key", f"{sh['issue']}-{year}"), sh["issue"], self, year, sh.get("name"),
                                       sh.get("pos"), sh.get("seed_support", 0.03), target)
            if sh.get("divisions"):
                m.divisions = [DIVS.index(d) for d in sh["divisions"]]
            m.endorse = dict(sh.get("endorse", {}))
            m.org = sh.get("org", m.org)
            m.radicalism = sh.get("radicalism", m.radicalism)
            self.movements.append(m)
        elif t in ("movement_endorse", "concede", "repress", "movement_end"):
            m = next(m for m in self.movements if m.key == sh["movement"])
            if t == "movement_endorse":
                m.endorse[sh["party"]] = sh.get("strength", 1.0)
            elif t == "concede":
                m.conceded = True
                for iss in [m.issue] + sh.get("also", []):
                    self.griev[iss] *= (1 - sh.get("relief", 0.5))
                gov = [p for p in self.parties if p.in_gov]
                if gov:
                    self.G = np.clip(self.G + 0.08 * m.support / max(m.national(W), 1e-6) * m.national(W), 0, 1)
            elif t == "repress":
                m.repression = sh.get("strength", 0.6)
                self.griev[m.issue] = np.clip(self.griev[m.issue] + 0.1 * sh.get("strength", 0.6) * (m.support > 0.01), 0, 2)
            else:
                m.status = sh.get("status", "ended")
        elif t == "party_found":
            p = parties.Party.from_dict(sh["party"]) if isinstance(sh.get("party"), dict) else None
            if p is None:
                mv = next(m for m in self.movements if m.key == sh["from_movement"])
                if year >= FOUND_REGIONAL_FROM and (mv.seats is not None or mv.divisions is not None or mv.languages is not None):
                    self.found_from_movement(mv, year, sh)           # T-0111 (A-PO-F2): a regional movement's party, on its own seats
                    return
                pos = np.where(np.isnan(mv.pos), 0.0, mv.pos)
                p = parties.Party(key=sh.get("key", mv.key + "_party"), name=sh.get("name", mv.name + " party"),
                                  short=sh.get("short", mv.key[:4].upper()), pos=pos, anchor=pos.copy(), founded=year,
                                  org={d: 0.1 for d in DIVS})
                mv.endorse[p.key] = 1.0
            p.founded = year
            self._add_party(p, sh.get("pid_from", {}))
        elif t == "party_split":
            old = self.party(sh["party"])
            new = copy.deepcopy(old)
            wing = sh.get("wing") if old.wings and sh.get("wing") in (old.wings or {}) else None     # T-0111 (A-PO-W3): a named wing breaks away
            suffix = "_" + wing if wing else "_split"
            default_key = old.key + suffix
            while any(q.key == default_key for q in self.parties):                 # a second split of the same party
                default_key += "2"
            new.key = sh.get("key", default_key)
            lab = old.wings[wing]["label"] if wing else None
            new.name = sh.get("name", f"{old.name} ({lab})" if wing else old.name + " (dissidents)")
            new.short = sh.get("short", f"{old.short}-{lab.split()[0][:1].upper()}" if wing else old.short + "-D")
            new.wings = None
            frac = sh.get("fraction", old.wings[wing]["share"] if wing else 0.3)
            if wing:
                new.pos = np.array(old.wings[wing]["pos"], float)
                new.anchor = new.pos.copy()
                rest = {k: dict(v) for k, v in old.wings.items() if k != wing}
                tot = sum(v["share"] for v in rest.values())
                old.wings = ({k: {**v, "share": v["share"] / tot} for k, v in rest.items()} if len(rest) > 1 else None)
            if "pos" in sh:
                new.pos = np.array(sh["pos"], float)
                new.anchor = new.pos.copy()
            new.founded = year
            new.in_gov = sh.get("in_gov", False)
            new.leader = sh.get("leader", "")
            new.org = {d: v * frac for d, v in old.org.items()}
            old.org = {d: v * (1 - frac) for d, v in old.org.items()}
            self._add_party(new, {old.key: frac})
            n_mla = int(sh.get("mlas", 0) or 0)                   # A-PO-W4: sitting members who cross with the breakaway (the user's number)
            if n_mla > 0:
                idx = {nm: i for i, nm in enumerate(self.E.seats["name"])}
                def lean(seat):                                   # the breakaway's share of party identification in the seat
                    i = idx.get(seat)
                    if i is None:
                        return 0.0
                    tot = sum(float(self.PID[k][i].sum()) for k in self.PID)
                    return float(self.PID[new.key][i].sum()) / max(tot, 1e-9)
                real = set()                                      # A-PO-W4b (user 2026-11-13): a real person does not follow an invented breakaway
                if len(self.reg) and "real" in self.reg.columns:
                    real = set(self.reg.loc[self.reg["real"].astype(str).str.strip().str.lower().isin(["true", "1", "r"]), "pid"])
                held = [s for s, m in self.members.items() if m.get("party") == old.key and m.get("pid") not in real]
                for seat in sorted(held, key=lean, reverse=True)[:n_mla]:
                    self.members[seat]["party"] = new.key
                if self.gov.get("parties"):
                    gs = sum(1 for m in self.members.values() if m.get("party") in self.gov["parties"])
                    house = int(self.gov.get("house") or len(self.members))
                    self.gov = {**self.gov, "seats": gs, "hung": gs < house // 2 + 1}
        elif t == "party_merge":
            into = self.party(sh["into"])
            for k in sh["parties"]:
                if k == into.key:
                    continue
                q = self.party(k)
                q.active = False
                self.PID[into.key] = self.PID[into.key] + self.PID[k]
                self.PID[k] = np.zeros_like(self.PID[k])
                into.org = {d: min(1.0, into.org[d] + 0.5 * q.org.get(d, 0)) for d in DIVS}
                for mem in self.members.values():
                    if mem["party"] == k:
                        mem["party"] = into.key
        elif t == "policy_repeal":
            self.policies_in_force = [p for p in self.policies_in_force if p["name"] != sh["policy"]]
        elif t == "party_rename":          # T-0111 (A-PO-B4): only the name and short change; the key stays, so nothing keyed on it breaks
            p = self.party(sh["party"])
            p.name, p.short = sh["name"], sh["short"]
        elif t == "lists_dissolve":        # T-0111 step 6 (A-PO-D1): the community lists dissolve into independents and the established parties
            from . import election as _el
            lists, ind = self.party(sh["party"]), self.party(sh["into"])
            stood = _el.contest(self)[:, self.keys().index(lists.key)]
            lists.active = False
            to_parties = float(sh.get("to_parties", 0.5))
            est = [q for q in self.parties if q.active and q.pos is not None and q.key not in (lists.key, ind.key)]
            sh_cell, _ = self.intention_cells()
            idx = [self.keys().index(q.key) for q in est]
            w = sh_cell[..., idx]
            w = w / np.maximum(w.sum(-1, keepdims=True), 1e-12)          # the cell's own second preferences among the established parties
            moved = self.PID[lists.key]
            self.PID[lists.key] = np.zeros_like(moved)
            for n, q in enumerate(est):
                self.PID[q.key] = self.PID[q.key] + to_parties * moved * w[..., n]
            self.PID[ind.key] = self.PID[ind.key] + (1.0 - to_parties) * moved
            ind.tie = np.array(lists.tie, float).copy()
            ind.org = dict(lists.org)
            self.seat_org[ind.key] = stood.astype(float)                  # one non-party candidate in each seat where the lists stood
            self.lists_dissolved = {"party": lists.key, "into": ind.key, "to_parties": to_parties, "drift": float(sh.get("drift", 0.15)), "year": year}
        elif t == "party_dissolve":
            self.party(sh["party"]).active = False
        elif t == "reposition":
            p = self.party(sh["party"])
            for ax, v in sh["pos"].items():
                p.pos[AXES.index(ax)] = v
                if sh.get("anchor", True) and p.anchor is not None:
                    p.anchor[AXES.index(ax)] = v
            if "tie" in sh:
                for c, v in sh["tie"].items():
                    p.tie[COMMUNITIES.index(c)] = v
            if "rule" in sh:
                p.rule = sh["rule"]
        elif t == "leader_change":
            p = self.party(sh["party"])
            p.leader, p.leader_pop = sh["leader"], sh.get("popularity", 0.0)
        elif t == "front_form":
            self.fronts = [f for f in self.fronts if f["name"] != sh["name"]]
            self.fronts.append({"name": sh["name"], "members": list(sh["members"]), "leader": sh.get("leader")})
            for k in sh["members"]:
                self.party(k).front = sh["name"]
        elif t == "front_break":
            for f in self.fronts:
                if f["name"] == sh["name"]:
                    for k in f["members"]:
                        if self.party(k).front == f["name"]:
                            self.party(k).front = None
            self.fronts = [f for f in self.fronts if f["name"] != sh["name"]]
        elif t == "government":
            self._set_government({"parties": sh["parties"], "type": sh.get("gov_type", "coalition"),
                                  "seats": sum(1 for m in self.members.values() if m["party"] in sh["parties"]),
                                  "house": self.gov.get("house", self.S), "hung": False}, year)
        elif t == "franchise":
            self.P["adult_share"] = self.P_over["adult_share"] = sh.get("adult_share", self.P["adult_share"])
        elif t == "system":
            self.system = sh["system"]
            self.mmp_rule = sh.get("rule")
        elif t == "term":
            self.term_years = self.P["term_years"] = self.P_over["term_years"] = int(sh["term_years"])
        elif t == "params":
            self.P.update(sh["values"])
            self.P_over.update(sh["values"])
        elif t == "election":         # an approved early dissolution: the driver holds the election this year
            self.early_due = True
        else:
            raise ValueError(f"unknown politics shock type {t!r} ({sh['id']})")

    def movement_seat_names(self, mv) -> list[str] | None:
        """Names of the seats a movement lives in: its seats, else the seats of its divisions; None when it is not seat-bound."""
        names = self.E.seats["name"].to_numpy()
        if mv.seats is not None:
            return [str(names[i]) for i in mv.seats]
        if mv.divisions is not None:
            return [str(n) for n in names[np.isin(self.E.div, mv.divisions)]]
        return None

    def found_from_movement(self, mv, year: int, sh: dict | None = None, alpha: float | None = None):
        """T-0111 (A-PO-F2): found a party from a regional movement (seats, divisions or languages). Its organisation and its contest are
        limited to the movement's seats; the movement endorses it at 1.0; party identification moves from every party in proportion to the
        movement's support in the cell (the share of that party's identifiers who back the movement), unless the shock gives ``pid_from``.
        A movement with a party config in regional_movements.yaml (`movements.<m>.party`) gets that party (`regional.party_cfg`)."""
        from . import regional
        sh = sh or {}
        seats = self.movement_seat_names(mv)
        cfgp = regional.party_cfg(mv.key)
        if cfgp:
            p = parties.make_regional({**cfgp, **{k: sh[k] for k in ("key", "name", "short") if k in sh}}, contested_seats=seats)
            if mv.language_share:                                              # T-0111 (A-RG19): the language plank leans in only the movement's share of the cell
                p.lang[1] = p.lang[1] * mv.language_share
            if alpha is not None:
                p.alpha = alpha
        else:
            pos = np.where(np.isnan(mv.pos), 0.0, mv.pos)
            divs = sorted({DIVS[d] for d in (mv.divisions if mv.divisions is not None else np.unique(self.E.div[[self.E.seats["name"].tolist().index(n) for n in seats]]))}) if seats else list(DIVS)
            p = parties.Party(key=sh.get("key", mv.key + "_party"), name=sh.get("name", mv.name + " party"),
                              short=sh.get("short", mv.key[:4].upper()), pos=pos, anchor=pos.copy(), rule="sticker",
                              org={d: (0.1 if d in divs else 0.0) for d in DIVS}, contested_seats=seats)
        if any(q.key == p.key for q in self.parties):
            return None
        p.founded = year
        mv.endorse[p.key] = 1.0
        pid_from = sh.get("pid_from") or {q.key: mv.support for q in self.parties if q.active and q.key in self.PID}
        self._add_party(p, pid_from)
        return p

    def _add_party(self, p: parties.Party, pid_from: dict):
        self.parties.append(p)
        self.PID[p.key] = np.zeros_like(self.G)
        for k, frac in pid_from.items():
            moved = self.PID[k] * frac
            self.PID[k] = self.PID[k] - moved
            self.PID[p.key] = self.PID[p.key] + moved

    # ------------------------------------------------------------------------------------------- elections
    def majority_risk(self, year: int, party: str, seed: int, mc: int = 200) -> float:
        """Chance that `party` would NOT win a majority under FPTP at an election held now: 1 - p_majority of `party`
        from election.run(self, year, rng, system="fptp", mc=mc, registry=False), with rng = np.random.default_rng(seed).
        Does not change the world (election.run does not; run_election is NOT called). Returns 1.0 if `party` is not in
        the result."""
        rng = np.random.default_rng(seed)
        res = election.run(self, year, rng, system="fptp", mc=mc, registry=False)
        parties_res = res.get("parties", {})
        if party not in parties_res:
            return 1.0
        p_data = parties_res[party]
        if "seats_mc" not in p_data or "p_majority" not in p_data["seats_mc"]:
            return 1.0
        return float(1.0 - p_data["seats_mc"]["p_majority"])

    def run_election(self, year: int, rng, system: str | None = None, mc: int | None = None, rule: str | None = None,
                     partner: dict | None = None, apply: bool = True, form_government: bool = True) -> dict:
        system = system or self.system
        rl = None
        if system == "mmp":
            name = rule or self.mmp_rule or "germany_2023"
            base = systems.RULES[name]
            house = int(round(self.S / self.P.get("mmp_constituency_share", 0.5)))
            rl = systems.MMPRule(**{**base.__dict__, "seats": house})
        res = election.run(self, year, rng, system=system, mc=mc, rule=rl, partner=partner, registry=apply)
        if apply:
            self._apply_election(res, year, form_government)
        return res

    def _apply_election(self, res: dict, year: int, form_government: bool = True):
        lam = self.P["pid_lambda"]
        shc, voters = res["_shares_cell"], res["_voters"]
        turnout = voters / np.maximum(self.E.W, 1e-9)
        for j, k in enumerate(self.keys()):
            self.PID[k] = self.PID[k] + lam * turnout * (shc[..., j] - self.PID[k])
        tab = res["seats_table"]
        if self.reg_pending is not None:
            self.reg = self.reg_pending
            self.reg_pending = None
        self.members = {}
        for _, r in tab.iterrows():
            self.members[r["name"]] = {"pid": r.winner_pid, "party": r.winner_party, "community": r.winner_community}
            i = self.reg.index[self.reg.pid == r.winner_pid][0]
            self.reg.at[i, "terms"] = int(self.reg.at[i, "terms"] or 0) + 1
            if not str(self.reg.at[i, "first_elected"]).strip():
                self.reg.at[i, "first_elected"] = str(year)
            prev = str(self.reg.at[i, "seats"] or "")
            self.reg.at[i, "seats"] = (prev + ";" if prev else "") + f"{year}:{r['name']}"
        before = next((h_.get("seats", {}) for h_ in reversed(self.history) if h_.get("kind") == "election"), {})
        for k, n in {k: v["seats"] for k, v in res["parties"].items()}.items():       # T-0111 (A-PO-W4): a defeat (seats lost) bumps the wing-tension hazard for a year
            if year >= FOUND_REGIONAL_FROM and before and n < before.get(k, 0):
                self.note_bump(k)
        self.last_election = year
        self.early_due = False
        self.seat_err = {k: res["_err"]["seat"][:, j].copy() for j, k in enumerate(self.keys())}
        seats = {k: v["seats"] for k, v in res["parties"].items()}
        if form_government:
            g = government.form(seats, [p for p in self.parties if p.active], list(self.fronts) + list(getattr(self, "declared_fronts", None) or []), res["house"],
                                vetoes=self.P.get("coalition_vetoes") if int(year) >= int(self.P.get("coalition_vetoes_from", 9999)) else None,
                                exclude_independents=year >= FOUND_REGIONAL_FROM)       # T-0111 (A-PO-D3): independents are no coalition bloc, from 1956
            self._set_government(g, year)
            res["government"] = g
            if g.get("hung"):
                self.propose("hung_assembly", year, 1.0, f"Hung Assembly: {g['type']} of {', '.join(g['parties'])} "
                             f"({g['seats']}/{g['house']}). Does the Maharaja's reserve power come into it?",
                             {"type": "government", "parties": g["parties"]})
        self.history.append({"kind": "election", "year": year, "system": res["system"], "turnout": res["turnout"],
                             "seats": seats, "shares": {k: v["share"] for k, v in res["parties"].items()},
                             "government": res.get("government")})

    def _set_government(self, g: dict, year: int):
        old = set(self.gov.get("parties", []))
        new = set(g.get("parties", []))
        if old != new:
            self.years_in_power = 0.0 if not (old & new) else self.years_in_power
        fm = getattr(self, "formation", None) or {}
        if fm.get("new_ministry") and old and new and not (old & new):          # A-PO-F2 (1961 builds A3): the approval stock is the government's
            b = float(fm.get("blend", 1.0))
            self.G = np.clip((1.0 - b) * self.G + b * float(fm.get("approval", 0.55)), 0.0, 1.0)
            self.history.append({"kind": "change_of_government", "year": int(year), "from": sorted(old), "to": sorted(new),
                                 "approval_reset": float(fm.get("approval", 0.55)), "blend": b})
        self.gov = g
        for p in self.parties:
            was = p.in_gov
            p.in_gov = p.key in new
            p.years_out = 0 if p.in_gov else (p.years_out + 1 if not was else 0)

    def byelection(self, seat: str, year: int, rng) -> dict:
        s = int(np.where(self.E.seats.name.to_numpy() == seat)[0][0])
        res = election.run(self, year, rng, system="fptp", mc=200, registry=True)
        r = res["seats_table"].iloc[s]
        if self.reg_pending is not None:
            self.reg = self.reg_pending
            self.reg_pending = None
        self.members[seat] = {"pid": r.winner_pid, "party": r.winner_party, "community": r.winner_community}
        out = {"year": year, "seat": seat, "winner": r.winner, "party": r.winner_party, "share": r.share_winner,
               "margin": r.margin, "p_win": r.p_win, "turnout": r.turnout}
        self.history.append({"kind": "byelection", **out})
        return out

    # ------------------------------------------------------------------------------------------- electorate / map
    def rebuild_electorate(self, **kw):
        """Rebuild W and literacy on the same seats (new demography, literacy, workers, tenancy or franchise)."""
        self.E = electorate.build(self.E.seats, self.P, **kw)

    def redelimit(self, new_seats: pd.DataFrame, **kw):
        """Move every cell array to a new seat map: each new seat takes the weighted mean of the old seats sharing its
        taluks (or of its division). Sitting members of seats that vanish lose their seats (logged)."""
        old = self.E.seats
        old_t = [set(str(x).split(",")) for x in old.taluks]
        w = np.zeros((len(new_seats), len(old)))
        for i, r in enumerate(new_seats.itertuples()):
            ts = set(str(r.taluks).split(","))
            for j, ot in enumerate(old_t):
                w[i, j] = len(ts & ot)
            if w[i].sum() == 0:
                w[i] = (old.division == r.division).to_numpy()
        w /= w.sum(1, keepdims=True)
        mapc = lambda a: np.tensordot(w, a, axes=(1, 0))
        self.X = mapc(self.X)
        self.sal = mapc(self.sal)
        self.G = mapc(self.G)
        if getattr(self, "N", None) is not None:
            self.N = mapc(self.N)
        self.PID = {k: mapc(v) for k, v in self.PID.items()}
        self.griev = {k: mapc(v) for k, v in self.griev.items()}
        for m in self.movements:
            m.support = mapc(m.support)
        self.seat_err = {k: w @ np.asarray(v) for k, v in (getattr(self, "seat_err", None) or {}).items()}
        for k in list(self.seat_org):
            v = np.asarray(self.seat_org[k])
            self.seat_org[k] = w @ v if v.ndim else v
        gone = set(old.name) - set(new_seats.name)
        self.history.append({"kind": "delimitation", "year": int(self.year), "seats": len(new_seats),
                             "vanished": sorted(gone)})
        self.members = {k: v for k, v in self.members.items() if k in set(new_seats.name)}
        self.E = electorate.build(new_seats, self.P, **kw)

    # ------------------------------------------------------------------------------------------- persistence
    def save(self, folder: Path, registry_path: Path | None = None):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        arr = {"X": self.X, "sal": self.sal, "G": self.G, "W": self.E.W, "lit": self.E.lit,
               "comm_share": self.E.comm_share, "class_share": self.E.class_share}
        if getattr(self, "N", None) is not None:      # A-PO-S1b: only once set, so earlier approved files do not change
            arr["N"] = self.N
        arr.update({f"PID__{k}": v for k, v in self.PID.items()})
        arr.update({f"griev__{k}": v for k, v in self.griev.items()})
        arr.update({f"mov__{m.key}": m.support for m in self.movements})
        arr.update({f"seaterr__{k}": v for k, v in (getattr(self, "seat_err", None) or {}).items()})
        if getattr(self, "camp_G", None) is not None:
            arr["campG"] = self.camp_G
        arr.update({f"candcomm__{k}": np.asarray(v) for k, v in (self.cand_comm or {}).items()})   # T-0054: the last contest's candidates
        np.savez_compressed(folder / "state_arrays.npz", **arr)
        self.E.seats.to_csv(folder / "seats.csv", index=False)
        doc = {"year": self.year, "P_overrides": self.P_over, "parties": [p.to_dict() for p in self.parties],
               "movements": [m.to_dict() for m in self.movements], "fronts": self.fronts, "gov": self.gov,
               "years_in_power": self.years_in_power, "members": self.members, "proposals": self.proposals,
               "history": self.history, "applied_shocks": self.applied_shocks,
               "seat_org": {k: np.asarray(v).tolist() for k, v in self.seat_org.items()},
               "last_election": self.last_election, "term_years": self.term_years, "system": self.system,
               "mmp_rule": self.mmp_rule, "policies_in_force": self.policies_in_force}
        for k in ("leaders", "boom", "covert", "highrange", "hazard_mult", "wing_bump", "lists_dissolved"):             # T-0079 J1: only once set, so the approved 1947-51 files do not change
            if getattr(self, k, None) is not None:
                doc[k] = getattr(self, k)
        (folder / "state.json").write_text(json.dumps(_plain(doc), indent=1, ensure_ascii=False), encoding="utf-8")
        reg = self.reg
        reg.to_csv(folder / "politicians.csv", index=False)
        if registry_path is not None:
            cand.save(reg, registry_path)

    @classmethod
    def load(cls, folder: Path, registry_path: Path | None = None) -> "PoliticalWorld":
        folder = Path(folder)
        doc = json.loads((folder / "state.json").read_text(encoding="utf-8"))
        arr = np.load(folder / "state_arrays.npz")
        seats = pd.read_csv(folder / "seats.csv", keep_default_na=False)
        for c in seats.columns:
            if c not in ("name", "division", "taluks", "taluk_main", "other_language", "reserved"):
                seats[c] = pd.to_numeric(seats[c])
        E = electorate.Electorate(W=arr["W"], lit=arr["lit"], div=np.array([DIVS.index(d) for d in seats.division]),
                                  seats=seats, comm_share=arr["comm_share"], class_share=arr["class_share"])
        pl = [parties.Party.from_dict(d) for d in doc["parties"]]
        w = cls.__new__(cls)
        w.P = load()                                   # frozen calibration + this world's shock-made overrides
        w.P_over = doc.get("P_overrides", {})
        w.P.update(w.P_over)
        w.year, w.E, w.map, w.parties = doc["year"], E, None, pl
        w.X, w.sal, w.G = arr["X"], arr["sal"], arr["G"]
        w.N = arr["N"] if "N" in arr.files else None
        w.PID = {p.key: arr[f"PID__{p.key}"] for p in pl}
        w.griev = {i: arr[f"griev__{i}"] for i in ISSUES}
        w.movements = [movements.Movement.from_dict(d, arr[f"mov__{d['key']}"]) for d in doc["movements"]]
        for k in ("fronts", "gov", "years_in_power", "members", "proposals", "history", "applied_shocks",
                  "last_election", "term_years", "system", "mmp_rule", "policies_in_force"):
            setattr(w, k, doc.get(k))
        w.term_years = int(w.P["term_years"])          # registry / shock value, not the saved copy
        w.seat_org = {k: np.array(v) for k, v in doc.get("seat_org", {}).items()}
        w.seat_err = {f[len("seaterr__"):]: arr[f] for f in arr.files if f.startswith("seaterr__")}
        w.early_due = False
        w.leaders, w.boom, w.covert = doc.get("leaders"), doc.get("boom"), doc.get("covert")
        w.highrange = doc.get("highrange")                    # T-0087: the hidden high-range items (None before 1954-01)
        w.camp_G = arr["campG"] if "campG" in arr.files else None
        w.lists_dissolved = doc.get("lists_dissolved")      # T-0111 step 6
        w.wing_bump = doc.get("wing_bump")                   # T-0111: {party: year of the last defeat or leader loss} (None until one is noted)
        w.hazard_mult = doc.get("hazard_mult")                # T-0089: {party: [multiplier, months left]} (None until a story sets one)
        rp = registry_path or (folder / "politicians.csv")
        w.reg = cand.load(Path(rp)) if Path(rp).exists() else cand.load()
        w.reg_pending = None
        cc = {f[len("candcomm__"):]: arr[f] for f in arr.files if f.startswith("candcomm__")}
        w.cand_comm = cc or None
        return w

    def copy(self) -> "PoliticalWorld":
        return copy.deepcopy(self)


def _plain(o):
    if isinstance(o, dict):
        return {str(k): _plain(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_plain(v) for v in o]
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, pd.DataFrame):
        return o.to_dict("records")
    return o
