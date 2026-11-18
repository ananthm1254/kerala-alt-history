"""Named entities in the World (T-0110, D14 sections 5-6): the `actors` engine.

From 1956-01 (user U2) it binds names to what the owner engines already do and changes no quantity of theirs:
  * activation: the registry (T-0106 importers) is built from the approved World's roster and the repo's registries, the firm and
    agency candidate lists are back-filled, traits are drawn once, tiers are set;
  * mirrors: politics roster deaths and retirements, the House's cabinet, the party heads;
  * vacancies: an office whose holder left runs the appointment rule (D14 5.2); the choice of Prime Minister is a fork (U5: a
    proposal, no change); ministers are filled by the rule and the legislature reads them with `cabinet_roles`;
  * life events: a real person with a real death year dies in that year; others by the life table (A-NE-L1);
  * casting (5.1): strikes bind a union and an employer firm; campaigns bind the leader who fronts them; firm entries and exits
    (from `firms_agent.stock`) name the firm; opened projects and founded boards become institutions and agencies;
  * sizes (5.3): each January named firms grow by Gibrat's rule inside the sector's worker total (the sum rule, principle 1);
  * feedback channels A-NE1..7 are computed and published as `actors.mod`, every one OFF unless params/actors.yaml says so (U3).
Everything it draws uses its own stream, so no other engine's draws move. Entities live in `world.entities` (saved with the World).
"""
from __future__ import annotations

import json
import math
import zlib
from pathlib import Path

import numpy as np
import yaml

from ... import paths
from ...names import NameBook
from .. import entities as E
from ..contract import BaseEngine, Result, Tick
from ..entities_import import Importer
from ..events import make_event
from kerala_sim import yamlcache

MN = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
      "November", "December"]
SECTORS = ("modern_mfg", "plantations", "cashew", "coconut_coir", "light_mfg")


def cfg() -> dict:
    return dict(yamlcache.load((paths.SIM / "params" / "actors.yaml"))["values"])


def candidates(name: str) -> dict:
    return yamlcache.load((paths.SIM / "params" / "actors" / f"candidates_{name}.yaml")) or {}


def alive(e: E.Entity, label: str) -> bool:
    """Alive (or existing) in month `label`: no end, or an end later than the month (a bare year ends in that year, in a month fixed by the id)."""
    if not e.end:
        return True
    s = str(e.end)
    if len(s) == 4:
        return label[:4] < s or (label[:4] == s and int(label[5:7]) < death_month(e.id, s))
    return s[:7] > label


_REAL_DEATHS: dict | None = None


def real_deaths() -> dict:
    """T-0129: person id -> "YYYY-MM" of a real person's real death (params/actors/real_deaths.yaml)."""
    global _REAL_DEATHS
    if _REAL_DEATHS is None:
        p = paths.SIM / "params" / "actors" / "real_deaths.yaml"
        _REAL_DEATHS = {str(k): str(v) for k, v in ((yamlcache.load(p) or {}).get("deaths") or {}).items()} if p.is_file() else {}
    return _REAL_DEATHS


def death_month(eid: str, year: str | int | None = None) -> int:
    """The month a registry person with a bare end year dies in: the real month where known and the year agrees (T-0129), else a hash of the id."""
    d = real_deaths().get(eid)
    if d and (year is None or str(year) == d[:4]):
        return int(d[5:7])
    return zlib.crc32(eid.encode("utf-8")) % 12 + 1


def zipf_sizes(rng, n: int, z: dict) -> np.ndarray:
    """n sizes in [min, max] with P(size >= s) ~ s^-alpha (a Pareto law, the continuous Zipf), by inverse transform."""
    lo, hi, a = float(z["min_workers"]), float(z["max_workers"]), float(z["alpha"])
    u = rng.random(n)
    top = 1.0 - (lo / hi) ** a
    return lo * (1.0 - u * top) ** (-1.0 / a)


def hold_byelection(pw, seat: str, year: int, month: int, k: int = 1) -> dict:
    """One by-election inside the World: PoliticalWorld.byelection with the seed the outside runs used, YYYYMMNN (Kochi 1955-06 = 19550601)."""
    out = pw.byelection(seat, year, np.random.default_rng(year * 10000 + month * 100 + k))
    out["winner_pid"] = (pw.members.get(seat) or {}).get("pid")
    return out


class Actors(BaseEngine):
    key = "actors"
    cadence = frozenset({"M"})
    phase = "social"
    writes = ("actors.month", "actors.mod")
    handles = ("strike", "protest", "hartal", "riot", "act_passed")

    def __init__(self) -> None:
        self.s: dict = {}
        self._book: NameBook | None = None

    # ------------------------------------------------------------------ state
    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "actors.json").write_text(json.dumps(self.s, sort_keys=True), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "actors.json"
        self.s = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}

    def active(self, world, tick: Tick) -> bool:
        return tick.label >= cfg()["active_from"] and bool(self.s.get("activated"))

    def book(self, world) -> NameBook:
        if self._book is None:
            self._book = NameBook({e.name for e in world.entities})
        return self._book

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    # ------------------------------------------------------------------ helpers
    def _ev(self, tick: Tick, text: str, run_id: str, ids: list[str], importance: str = "minor", section: str = "politics") -> dict:
        return {"date": f"1 {MN[tick.month]}", "iso": f"{tick.year}-{tick.month:02d}-01", "section": section, "marker": f"(S: {run_id})",
                "text": text, "run_id": run_id, "importance": importance, "links": [], "entities": ids}

    @staticmethod
    def _stock(world) -> dict:
        return dict((world.state.get("firms_agent") or {}).get("stock") or {})

    @staticmethod
    def _light_n(world) -> float:
        return float(((world.state.get("firms_agent") or {}).get("light") or {}).get("n") or 0.0)

    def _units(self, world) -> dict:
        u = {k: float(v) for k, v in self._stock(world).items()}
        u["light_mfg"] = self._light_n(world)
        return u

    def _draw_traits(self, rng, e: E.Entity, c: dict) -> None:
        a, b = float(c["traits"]["a"]), float(c["traits"]["b"])
        for k in ("ability", "charisma", "integrity", "ambition"):
            if k not in e.traits or e.traits.get(k) is None:
                e.traits[k] = round(float(rng.beta(a, b)), 4)

    # ------------------------------------------------------------------ activation (D14 U2)
    def _activate(self, world, tick: Tick, rng, res: Result, c: dict) -> None:
        reg = world.entities
        roster = None
        if world.folder is not None and (Path(world.folder) / "politics" / "politicians.csv").is_file():
            roster = Path(world.folder) / "politics" / "politicians.csv"
        if len(reg) == 0:
            imp = Importer(reg=reg)
            imp.import_all(roster)
        for e in reg:
            if e.kind == "person" and e.tier in ("A", "B"):
                self._draw_traits(rng, e, c)
        zc = c["zipf"]
        named0 = {s: 0.0 for s in SECTORS}
        for f in candidates("firm").get("firms", []):
            if f["status"] != "existing":
                continue
            eid = f"firm:{f['id']}"
            if eid in reg:
                continue
            owner = f.get("owner", "private")
            sub = "state enterprise" if owner in ("state", "central", "state_partnered") else ("agency house" if owner == "foreign" else "private company")
            end = str(f["closed"]) if f.get("closed") else None
            workers = f.get("workers")
            if workers is None:
                workers = float(np.clip(zipf_sizes(rng, 1, zc)[0] * 4.0, 100.0, 1500.0))      # a named firm is a large one: draw above the small units
            e = reg.add(E.Entity(id=eid, kind="firm", name=f["name"], subtype=sub, aka=[f["name"]], source="real", marker="R",
                                 canon="approved", tier="C", start=str(f["founded"]) if f.get("founded") else None, end=end,
                                 end_reason="failure" if end else None, sector=f["sector"], seat=f.get("place"),
                                 state={"workers": float(workers), "workers_from_research": f.get("workers") is not None},
                                 traits={"foreign": owner == "foreign", "owner": owner, "head_ability": None}))
            self._draw_traits(rng, e, c)
            e.traits["head_ability"] = e.traits.pop("ability")
            if f.get("state_from"):
                e.history.append({"label": f["state_from"], "type": "state_takeover", "text": "state management (R-ACT-1)", "run_id": "", "draw": None})
            if not end:
                named0[f["sector"]] += float(workers)
        for a in candidates("agency").get("agencies", []):
            eid = f"agency:{a['id']}"
            if eid in reg:
                continue
            e = reg.add(E.Entity(id=eid, kind="agency", name=a["name"], subtype="department", aka=[a["name"]], source="real", marker="R",
                                 canon="approved", tier=a.get("tier", "B"), start=str(a["founded"]) if a.get("founded") else None,
                                 traits={"mandate": [a["domain"]], "budget_head": None}))
            e.state.update({"staff": None, "budget": None, "capability": 0.5, "autonomy": 0.5, "backlog": 0.0})
        if "office:rbk-governor" not in reg:                          # A-NE5: the Governor of the RBK, a generated person with a stance (hawk +1 to dove -1)
            off = reg.add(E.Entity(id="office:rbk-governor", kind="office", name="Governor of the Reserve Bank of Kerala", subtype="governor",
                                   parent="agency:rbk", tier="A"))
            nm = self.book(world).person(rng, "savarna")
            gov = reg.add(E.Entity(id=reg.unique_id("person", E.slugify(nm)), kind="person", name=nm, aka=[nm], source="engine", marker="◆",
                                   canon="proposed", tier="A", start=str(tick.year - int(rng.integers(48, 60))), community="savarna",
                                   traits={"sex": "m", "field": "finance", "stance": round(float(rng.uniform(-1.0, 1.0)), 3)}))
            self._draw_traits(rng, gov, c)
            reg.link(gov.id, "holds", off.id, tick.label, by="actors")
        units = self._units(world)
        tot0 = {}
        for s in SECTORS:
            tot0[s] = max(float(c["sector_workers"][s]), named0[s] / float(c["named_share_cap"]))
        self.s.update({"activated": tick.label, "units0": units, "units_prev": units, "total0": tot0, "total_prev": dict(tot0),
                       "projects_seen": sorted(k for k, v in self._projects(world).items() if v == "open"),
                       "founded_seen": sorted(self._founded(world)), "cast": [], "notfounded": []})
        E.apply_tiers(reg, {**E.params(), "as_of": tick.label})
        self._retier_firms(reg, tick.label, c)
        res.events.append(self._ev(tick, f"The registry of named people and bodies opens with {len(reg)} entities.", world.run_id, [], "minor", "government"))
        res.assumptions += ["A-NE-C2", "A-NE-S1", "A-NE-S2"]

    @staticmethod
    def _retier_firms(reg, label: str, c: dict) -> None:
        """D14 4.4: the 20 largest firms are tier A, firms over about 100 workers tier B, the rest C."""
        firms = sorted((f for f in reg.by_kind("firm") if alive(f, label)), key=lambda f: (-float(f.state.get("workers") or 0.0), f.id))
        for i, f in enumerate(firms):
            w = float(f.state.get("workers") or 0.0)
            f.tier = "A" if i < int(c.get("firm_tier_a", 20)) and w >= 100 else ("B" if w >= 100 else "C")

    @staticmethod
    def _projects(world) -> dict:
        return dict(((world.state.get("development") or {}).get("month") or {}).get("projects") or {})

    @staticmethod
    def _founded(world) -> list:
        return list(((world.state.get("builds") or {}).get("institutions") or {}).get("founded") or [])

    # ------------------------------------------------------------------ the step
    def step(self, world, tick: Tick, due: list, rng) -> Result:
        c = cfg()
        res = Result()
        if tick.label < c["active_from"]:
            return res
        reg = world.entities
        if not self.s.get("activated"):
            self._activate(world, tick, rng, res, c)
        run = world.run_id
        self._mirror_roster(world, tick, res, run)
        vac = self._mirror_cabinet(world, tick, res, run)
        self._mirror_heads(world, tick, run)
        self._heads(world, tick, rng, res, c, run)
        self._story_effects(world, tick, rng, res, run, vac)
        self._life(world, tick, rng, res, c, run, vac)
        for office_id, reason in vac:
            self._fill(world, tick, rng, res, c, run, office_id, reason)
        self._byelections(world, tick, res, c, run)
        self._stories(world, tick, res, run)
        self._firms(world, tick, rng, res, c, run)
        self._institutions(world, tick, rng, res, c, run)
        blob = self._sizes(world, tick, rng, res, c)
        if tick.month == 1:
            self._retier_firms(reg, tick.label, c)
        world.put("actors.month", {"label": tick.label, "sectors": blob, "entities": len(reg)}, self.key)
        world.put("actors.mod", self.feedback(world, tick, c), self.key)
        res.indicators = {"actors_entities": len(reg), "actors_named_workers": round(sum(b["named"] for b in blob.values()), 1),
                          "actors_residual_min": round(min(b["residual"] for b in blob.values()), 1)}
        res.assumptions += ["A-NE-C1", "A-NE-L1", "A-NE-S3", "A-NE-F1"]
        return res

    # ------------------------------------------------------------------ mirrors
    def _mirror_roster(self, world, tick: Tick, res: Result, run: str) -> None:
        """Deaths and retirements the politics engine drew, copied into the registry (the politics engine owns them)."""
        pw = getattr(world.by_key.get("politics"), "pw", None)
        if pw is None or not len(pw.reg):
            return
        reg = world.entities
        for r in pw.reg[pw.reg.status != "active"].itertuples():
            e = reg.by_legacy(r.pid)
            if e is None or e.end:
                continue
            kind, _, yr = str(r.status).partition(" ")
            e.end, e.end_reason = tick.label, ("death" if kind == "died" else "retirement")
            reg.append_history(e.id, tick.label, e.end_reason, f"{e.name}: {r.status} (politics roster)", run)
            seat = next((s for s, m in pw.members.items() if m.get("pid") == r.pid), None)
            if seat and e.end_reason == "death":                    # step 5: a sitting member's death opens a seat; the by-election is held inside the World
                self.s.setdefault("byel", []).append({"seat": seat, "pid": r.pid, "vacated": tick.label})

    def _office(self, world, portfolio: str) -> E.Entity | None:
        reg = world.entities
        if portfolio.startswith("Prime Minister"):
            return reg.get("office:prime-minister")
        return reg.get("office:minister-" + E.slugify(portfolio))

    def _mirror_cabinet(self, world, tick: Tick, res: Result, run: str) -> list[tuple[str, str]]:
        """The House's cabinet into `holds` links. Returns the vacancies: (office id, reason) for an office that had a holder and now has none."""
        leg = getattr(world.by_key.get("legislature"), "leg", None)
        if leg is None:
            return []
        reg = world.entities
        house = leg.house
        seated = {mb.minister: mb for mb in house.members if mb.minister}
        vac = []
        for off in reg.by_kind("office"):
            if off.subtype not in ("minister", "prime_minister"):
                continue
            title = off.name if off.subtype == "minister" else next((p for p in seated if p.startswith("Prime Minister")), "Prime Minister")
            mb = seated.get(title)
            open_ = [(p, ln) for p in reg.by_kind("person") for ln in p.links if ln["type"] == "holds" and ln["to"] == off.id and not ln.get("end")]
            if mb is not None:
                person = reg.by_legacy(mb.name)
                if person is None:
                    continue
                for p, ln in open_:
                    if p.id != person.id:
                        ln["end"] = tick.label
                if not any(p.id == person.id for p, _ in open_):
                    reg.link(person.id, "holds", off.id, tick.label)
            else:
                for p, ln in open_:
                    ln["end"] = tick.label
                    reason = "death" if p.end_reason == "death" else ("retirement" if p.end_reason == "retirement" else "left the House or the cabinet")
                    if ln.get("by") != "actors" or True:
                        vac.append((off.id, reason))
        return sorted(set(vac))

    def _mirror_heads(self, world, tick: Tick, run: str) -> None:
        """Party heads from the leaders module (A-J1; it keeps the rule, the registry follows: A-NE4 has no new number)."""
        pw = getattr(world.by_key.get("politics"), "pw", None)
        leaders = getattr(pw, "leaders", None) or {}
        reg = world.entities
        for pkey, d in sorted(leaders.items()):
            off = reg.get(f"office:party-head-{E.slugify(pkey)}")
            head = (d.get("head") or {})
            if off is None or not head.get("pid"):
                continue
            person = reg.by_legacy(head["pid"])
            if person is None:
                continue
            holders = [(p, ln) for p in reg.by_kind("person") for ln in p.links if ln["type"] == "holds" and ln["to"] == off.id and not ln.get("end")]
            if any(p.id == person.id for p, _ in holders):
                continue
            for p, ln in holders:
                ln["end"] = tick.label
            reg.link(person.id, "holds", off.id, tick.label, by="leaders")
            reg.append_history(person.id, tick.label, "party head", f"{person.name} becomes head of {off.parent}", run)

    def _score_person(self, p: E.Entity, tick: Tick, rng, ap: dict, bal: float = 0.0) -> float:
        fe = p.traits.get("first_elected")
        sen = min(1.0, max(0.0, (tick.year - int(fe)) / 20.0)) if fe else 0.25
        ab = float(p.traits.get("ability") if p.traits.get("ability") is not None else 0.5)
        return (float(ap["b_fit"]) + float(ap["b_ab"]) * ab + float(ap["b_sen"]) * sen + float(ap["b_link"]) + float(ap["b_bal"]) * bal
                + float(ap["noise"]) * float(rng.gumbel()))

    def _party_head_holder(self, world, off_id: str):
        for p in world.entities.by_kind("person"):
            for ln in p.links:
                if ln["type"] == "holds" and ln["to"] == off_id and not ln.get("end") and ln.get("by") == "actors":
                    return p
        return None

    def _heads(self, world, tick: Tick, rng, res: Result, c: dict, run: str) -> None:
        """Party heads by role id (T-0110): `leaders` reads the holder of office:party-head-<party> from the registry when its own head is
        missing or gone. Here the appointment rule names one for a party whose head is vacant (three parties have none) or gone."""
        import re as _re
        pw = getattr(world.by_key.get("politics"), "pw", None)
        if pw is None or not getattr(pw, "leaders", None):
            return
        reg = world.entities

        pw.role_reader = _RoleReader(self, world, tick.label)     # a class, not a closure, so the World pickles (resume)
        ap = c["appoint"]
        for pkey in sorted(pw.leaders):
            off = reg.get(f"office:party-head-{E.slugify(pkey)}")
            if off is None:
                continue
            head = pw.leaders[pkey]["head"]
            hp = reg.by_legacy(head["pid"]) if head.get("pid") else None
            if head.get("pid") and (hp is None or alive(hp, tick.label)):
                continue
            cur = self._party_head_holder(world, off.id)
            if cur is not None and alive(cur, tick.label):
                continue
            party = f"org:party-{E.slugify(pkey)}"
            cands = [p for p in reg.by_kind("person") if alive(p, tick.label) and p.tier in ("A", "B")
                     and any(ln["type"] == "member_of" and ln["to"] == party for ln in p.links)
                     and int(p.traits.get("last_seat_year") or 0) >= 1951 and any(_re.fullmatch(r"P\d+", k) for k in p.aka)]
            if not cands:
                continue
            sc = sorted(((self._score_person(p, tick, rng, ap), p) for p in cands), key=lambda t: (-t[0], t[1].id))
            top = [{"id": p.id, "score": round(s, 3)} for s, p in sc[: int(ap["top_n"])]]
            win = sc[0][1]
            res.draws.append({"kind": "appointment", "office": off.id, "reason": "vacant party head", "winner": win.id, "top": top})
            reg.link(win.id, "holds", off.id, tick.label, by="actors", draw=top[0]["score"])
            reg.append_history(win.id, tick.label, "appointment", f"{win.name} becomes head of {pkey}", run, draw=top[0]["score"])
            res.events.append(self._ev(tick, f"{win.name} is chosen to lead the {reg.get(party).name if reg.get(party) else pkey}.", run, [win.id, off.id], "medium", "politics"))

    # ------------------------------------------------------------------ life events (5.2)
    def _life(self, world, tick: Tick, rng, res: Result, c: dict, run: str, vac: list) -> None:
        reg = world.entities
        lf = c["life"]
        roster_pids = None
        for e in reg.by_kind("person"):
            if e.end and len(str(e.end)) == 4 and e.end_reason in ("death", None) and e.id and str(e.end) == str(tick.year) and death_month(e.id, e.end) == tick.month:
                e.end = tick.label
                e.end_reason = "death"
                reg.append_history(e.id, tick.label, "death", f"{e.name} dies (natural death on its real date)", run)
                res.events.append(self._ev(tick, f"{e.name} dies.", run, [e.id], "minor", "society"))
                self._vacate(world, tick, e, vac)
                self._roster_death(world, tick, e, run)
                continue
            if e.tier not in ("A", "B") or e.end or e.source == "real" or not e.start or any(k.startswith("P0") for k in e.aka):
                continue
            if e.tier == "B" and tick.month != 1:
                continue
            age = tick.year - int(str(e.start)[:4])
            q = min(float(lf["cap"]), float(lf["a"]) * math.exp(float(lf["b"]) * (age - float(lf["from_age"]))))
            p = q if e.tier == "B" else 1.0 - (1.0 - q) ** (1.0 / 12.0)
            u = float(rng.random())
            res.draws.append({"kind": "life", "id": e.id, "p": round(p, 5), "draw": round(u, 5), "age": age})
            if u < p:
                e.end, e.end_reason = tick.label, "death"
                reg.append_history(e.id, tick.label, "death", f"{e.name} dies (life table, age {age})", run, draw=round(u, 5))
                res.events.append(self._ev(tick, f"{e.name} dies.", run, [e.id], "minor", "society"))
                self._vacate(world, tick, e, vac)

    def _roster_death(self, world, tick: Tick, e: E.Entity, run: str) -> None:
        """T-0129: a real person with a politics-roster pid who dies here on the registry's date is marked dead in the roster too, and a sitting member's
        seat goes to a by-election (the roster, not the registry, is what the House reads)."""
        pw = getattr(world.by_key.get("politics"), "pw", None)
        pid = next((k for k in e.aka if len(k) == 6 and k[0] == "P" and k[1:].isdigit()), None)
        if pw is None or pid is None or not len(pw.reg):
            return
        hit = pw.reg.index[pw.reg.pid == pid]
        if not len(hit) or str(pw.reg.at[hit[0], "status"]) != "active":
            return
        pw.reg.at[hit[0], "status"] = f"died {tick.year}"
        seat = next((s for s, m in pw.members.items() if m.get("pid") == pid), None)
        if seat:
            self.s.setdefault("byel", []).append({"seat": seat, "pid": pid, "vacated": tick.label})

    def _vacate(self, world, tick: Tick, person: E.Entity, vac: list) -> None:
        for ln in person.links:
            if ln["type"] == "holds" and not ln.get("end"):
                ln["end"] = tick.label
                vac.append((ln["to"], "death"))

    # ------------------------------------------------------------------ the appointment rule (5.2)
    def _fill(self, world, tick: Tick, rng, res: Result, c: dict, run: str, office_id: str, reason: str) -> None:
        reg = world.entities
        off = reg.get(office_id)
        if off is None:
            return
        res.bus.append(make_event("vacancy", self.key, tick, size={}, office=office_id, reason=reason))
        leg = getattr(world.by_key.get("legislature"), "leg", None)
        if leg is None:
            return
        house = leg.house
        gov = set(getattr(house, "gov", []) or [])
        ministers = {mb.name for mb in house.members if mb.minister}
        cand = []
        for mb in house.members:
            if mb.name in ministers or (gov and mb.party not in gov):
                continue
            p = reg.by_legacy(mb.name)
            if p is not None and alive(p, tick.label):
                cand.append((mb, p))
        if not cand:
            return
        ap = c["appoint"]
        cab = [reg.by_legacy(m).community for m in ministers if reg.by_legacy(m) is not None]
        comm_all = [p.community for _, p in cand]
        scores = []
        for mb, p in cand:
            fe = p.traits.get("first_elected")
            sen = min(1.0, max(0.0, (tick.year - int(fe)) / 20.0)) if fe else 0.25
            share_h = comm_all.count(p.community) / len(comm_all)
            share_c = (cab.count(p.community) / len(cab)) if cab else 0.0
            bal = max(0.0, share_h - share_c)
            ab = float(p.traits.get("ability") if p.traits.get("ability") is not None else 0.5)
            s = (float(ap["b_fit"]) * 1.0 + float(ap["b_ab"]) * ab + float(ap["b_sen"]) * sen + float(ap["b_link"]) * 1.0
                 + float(ap["b_bal"]) * bal + float(ap["noise"]) * float(rng.gumbel()))
            scores.append((s, mb, p))
        scores.sort(key=lambda t: (-t[0], t[2].id))
        top = [{"id": p.id, "score": round(s, 3)} for s, _, p in scores[: int(ap["top_n"])]]
        win_s, win_mb, win = scores[0]
        res.draws.append({"kind": "appointment", "office": office_id, "reason": reason, "winner": win.id, "top": top})
        if off.subtype == "prime_minister":                       # U5: the choice of Prime Minister is a fork: a proposal, no change
            res.proposals.append({"engine": self.key, "kind": "fork", "id": f"act-pm-{tick.label}", "p": 1.0,
                                  "text": f"The Prime Minister's office is vacant ({reason}); the appointment rule's choice is {win.name}", "options": {t["id"]: t["score"] for t in top}})
            return
        reg.link(win.id, "holds", office_id, tick.label, by="actors", draw=top[0]["score"])
        reg.append_history(win.id, tick.label, "appointment", f"{win.name} is appointed to {off.name}", run, draw=top[0]["score"])
        res.events.append(self._ev(tick, f"{win.name} is chosen as minister for {off.name} after the previous holder's {reason}.", run, [win.id, office_id], "medium", "politics"))

    def _story_effects(self, world, tick: Tick, rng, res: Result, run: str, vac: list) -> None:
        """Review X4 (T-0110): a story with an outcome is a negotiation menu; its resolved outcome may carry {kind: resign, office|person|role}.
        The holder leaves, a `vacancy` is raised and the appointment rule fills it. Menus (probabilities) live in params/negotiations/YYYY.yaml,
        so the draw is the engine's own, on its own stream; nothing is read from state/registries/stories.yaml for the numbers."""
        reg = world.entities
        resolved = (world.state.get("negotiations") or {}).get("resolved") or []
        self.s["resigned"] = []
        for item in resolved:
            for e in item.get("effects") or []:
                if e.get("kind") != "resign":
                    continue
                target = None
                if e.get("person"):
                    target = reg.by_legacy(e["person"]) or reg.get(e["person"])
                    links = [ln for ln in (target.links if target else []) if ln["type"] == "holds" and not ln.get("end")]
                elif e.get("office"):
                    off = reg.get(e["office"])
                    target = next((p for p in reg.by_kind("person") for ln in p.links if off and ln["type"] == "holds" and ln["to"] == off.id and not ln.get("end")), None)
                    links = [ln for ln in (target.links if target else []) if ln["to"] == e["office"] and not ln.get("end")]
                else:                                              # role: minister, drawn from the sitting cabinet (the S2 dock-contract minister of 1955)
                    pool = sorted({(p.id, ln["to"]) for p in reg.by_kind("person") for ln in p.links
                                   if ln["type"] == "holds" and not ln.get("end") and ln["to"].startswith("office:minister-")})
                    if not pool:
                        continue
                    pid, oid = pool[int(rng.integers(len(pool)))]
                    target = reg.get(pid)
                    links = [ln for ln in target.links if ln["to"] == oid and not ln.get("end")]
                    res.draws.append({"kind": "story_target", "menu": item["key"], "person": pid, "office": oid})
                if target is None or not links:
                    continue
                for ln in links:
                    ln["end"] = tick.label
                    vac.append((ln["to"], "resignation"))
                self.s["resigned"].append(target.name)
                reg.append_history(target.id, tick.label, "resignation", f"{target.name} resigns ({item['key']}: {item['outcome']})", run)
                res.events.append(self._ev(tick, f"{target.name} resigns.", run, [target.id], "high", "politics"))

    def resigned(self) -> list[str]:
        """Names of ministers who resigned this month through a story outcome (the legislature takes them out of the cabinet)."""
        return list(self.s.get("resigned") or [])

    def cabinet_roles(self, world, tick: Tick) -> dict[str, str]:
        """{portfolio title: member name} for ministers the appointment rule chose and the House has not yet seated (the legislature reads this)."""
        if not self.s.get("activated"):
            return {}
        out = {}
        for off in world.entities.by_kind("office"):
            if off.subtype != "minister":
                continue
            for p in world.entities.by_kind("person"):
                for ln in p.links:
                    if ln["type"] == "holds" and ln["to"] == off.id and not ln.get("end") and ln.get("by") == "actors":
                        out[off.name] = p.name
        return out

    # ------------------------------------------------------------------ handlers (casting, 5.1)
    def handle(self, world, tick: Tick, event: dict, rng) -> Result:
        res = Result()
        if not self.s.get("activated") or tick.label < cfg()["active_from"]:
            return res
        kind = event.get("kind")
        c = cfg()
        if kind == "strike":
            self._cast_strike(world, tick, rng, res, event, c)
        elif kind in ("protest", "hartal", "riot") and event.get("org"):
            self._cast_campaign(world, tick, rng, res, event, c)
        elif kind == "act_passed" and event.get("creates"):
            self._cast_agency(world, tick, rng, res, event, c)
        return res

    def _alive_firms(self, world, label: str, sector: str | None = None) -> list[E.Entity]:
        return [f for f in world.entities.by_kind("firm") if alive(f, label) and (sector is None or f.sector == sector)]

    def _cast_strike(self, world, tick: Tick, rng, res: Result, ev: dict, c: dict) -> None:
        if ev.get("source") == "hazards":
            return
        reg = world.entities
        label = str(ev.get("sector") or "strike")
        fa = world.by_key.get("firms_agent")
        sec = fa.sector_of(label) if fa is not None else "modern_mfg"
        uid = f"org:union-{E.slugify(label)}"
        union = reg.get(uid)
        if union is None:
            trade = c["strike_union_trade"].get(sec, "Factory")
            name = self.book(world).union(rng, trade)
            union = reg.add(E.Entity(id=uid, kind="org", name=name, subtype="union", aka=[label], source="engine", marker="◆",
                                     canon="draft", tier="B", start=tick.label, sector=sec))
            union.state.update({"members": None, "cohesion": 0.6, "militancy": 0.5})
        firms = self._alive_firms(world, tick.label, sec)
        emp = None
        if firms:
            w = np.array([max(1.0, float(f.state.get("workers") or 1.0)) for f in firms])
            emp = firms[int(rng.choice(len(firms), p=w / w.sum()))]
            res.draws.append({"kind": "cast", "what": "strike employer", "union": uid, "firm": emp.id})
            reg.append_history(emp.id, tick.label, "strike", f"strike by {union.name} ({label})", world.run_id)
        reg.append_history(uid, tick.label, "strike", f"strike at {emp.name if emp else 'unnamed units'} ({label})", world.run_id)
        res.events.append(self._ev(tick, f"The {union.name} strike is at {emp.name if emp else 'several units'}.", world.run_id,
                                   [uid] + ([emp.id] if emp else []), "minor", "economy"))

    def _cast_campaign(self, world, tick: Tick, rng, res: Result, ev: dict, c: dict) -> None:
        reg = world.entities
        org = reg.get(str(ev["org"])) or reg.by_legacy(str(ev["org"]))
        if org is None:
            return
        off_id = "office:head-" + org.id.split(":", 1)[1]
        off = reg.get(off_id) or reg.add(E.Entity(id=off_id, kind="office", name=f"Leader of {org.name}", subtype="org_head", parent=org.id, tier="B"))
        leader = next((p for p in reg.by_kind("person") for ln in p.links if ln["type"] == "holds" and ln["to"] == off_id and not ln.get("end") and alive(p, tick.label)), None)
        if leader is None:
            comm = org.community or ev.get("community") or "savarna"
            if comm not in ("savarna", "avarna", "bonded", "christian", "muslim"):
                comm = "savarna"
            sex = "m"
            nm = self.book(world).person(rng, comm, sex)
            leader = reg.add(E.Entity(id=reg.unique_id("person", E.slugify(nm)), kind="person", name=nm, aka=[nm], source="engine", marker="◆",
                                      canon="draft", tier="B", start=str(tick.year - int(rng.integers(40, 65))), community=comm,
                                      traits={"sex": sex, "field": "community leadership"}))
            self._draw_traits(rng, leader, c)
            reg.link(leader.id, "holds", off_id, tick.label, by="actors")
            reg.link(leader.id, "member_of", org.id)
            res.draws.append({"kind": "cast", "what": "org leader", "org": org.id, "person": leader.id})
        reg.append_history(leader.id, tick.label, "campaign", f"fronts a {ev['kind']} for {org.name}", world.run_id)
        reg.append_history(org.id, tick.label, "campaign", f"{ev['kind']} led by {leader.name}", world.run_id)
        res.events.append(self._ev(tick, f"{leader.name} fronts the {org.name}'s {ev['kind']}.", world.run_id, [leader.id, org.id], "minor", "politics"))

    def _cast_agency(self, world, tick: Tick, rng, res: Result, ev: dict, c: dict) -> None:
        spec = ev["creates"]
        reg = world.entities
        aid = f"agency:{E.slugify(spec.get('name', ev.get('title', 'new body')))}"
        if aid in reg:
            return
        a = reg.add(E.Entity(id=aid, kind="agency", name=spec.get("name", "New body"), subtype=spec.get("subtype", "board"),
                             aka=[spec.get("name", "New body")], source="engine", marker="◆", canon="draft", tier="B", start=tick.label,
                             traits={"mandate": list(spec.get("mandate", [])), "budget_head": spec.get("budget_head")}))
        a.state.update({"staff": None, "budget": None, "capability": 0.4, "autonomy": 0.5, "backlog": 0.0})
        reg.append_history(aid, tick.label, "founded", f"created by {ev.get('title', 'an Act')}", world.run_id)
        res.events.append(self._ev(tick, f"{a.name} is created.", world.run_id, [aid], "medium", "government"))

    # ------------------------------------------------------------------ firms: entries, exits, sizes (5.3)
    def _firms(self, world, tick: Tick, rng, res: Result, c: dict, run: str) -> None:
        reg = world.entities
        units = self._units(world)
        prev = self.s.get("units_prev") or units
        fc = c["founding"]
        cands = [f for f in candidates("firm").get("firms", []) if f["status"] == "candidate" and f"firm:{f['id']}" not in reg]
        for sec in SECTORS:
            d = int(round(units.get(sec, 0.0))) - int(round(prev.get(sec, 0.0)))
            for _ in range(max(0, min(d, 5))):                             # entries
                cast = None
                for f in cands:
                    if f["sector"] != sec or f.get("founded") is None:
                        continue
                    gap = f["founded"] - tick.year
                    if abs(gap) > int(fc["margin_years"]):
                        continue
                    p = min(1.0, float(fc["p_base"]) + float(fc["p_slope"]) * (int(fc["margin_years"]) - gap) / max(1, int(fc["margin_years"])))
                    u = float(rng.random())
                    res.draws.append({"kind": "founding", "candidate": f["id"], "p": round(p, 4), "draw": round(u, 4)})
                    if u < p:
                        cast = f
                        break
                if cast is not None:
                    cands = [f for f in cands if f["id"] != cast["id"]]
                    e = reg.add(E.Entity(id=f"firm:{cast['id']}", kind="firm", name=cast["name"], subtype="state enterprise" if cast.get("owner") == "state" else "private company",
                                         aka=[cast["name"]], source="transplant", marker="◇", canon="proposed", tier="B", start=tick.label,
                                         sector=sec, seat=cast.get("place"), state={"workers": float(cast.get("workers") or 100.0)}, traits={"owner": cast.get("owner")}))
                else:
                    nm = self.book(world).firm(rng, sec)
                    e = reg.add(E.Entity(id=reg.unique_id("firm", E.slugify(nm)), kind="firm", name=nm, subtype="private company", aka=[nm],
                                         source="engine", marker="◆", canon="draft", tier="C", start=tick.label, sector=sec,
                                         state={"workers": float(min(zipf_sizes(rng, 1, c["zipf"])[0], 400.0))}, traits={"owner": "private"}))
                self._draw_traits(rng, e, c)
                e.traits["head_ability"] = e.traits.pop("ability")
                reg.append_history(e.id, tick.label, "founded", f"{e.name} is founded ({e.source})", run)
                res.events.append(self._ev(tick, f"{e.name} is founded ({sec.replace('_', ' ')}).", run, [e.id], "minor", "economy"))
            for _ in range(max(0, min(-d, 5))):                            # exits
                firms = self._alive_firms(world, tick.label, sec)
                n_units = max(1.0, units.get(sec, 1.0))
                if not firms or float(rng.random()) > len(firms) / n_units:      # the unit that fails is an unnamed one
                    res.draws.append({"kind": "cast", "what": "exit unnamed", "sector": sec})
                    continue
                w = np.array([max(1.0, float(f.state.get("workers") or 1.0)) ** -float(c["firm_exit_weight_power"]) for f in firms])
                f = firms[int(rng.choice(len(firms), p=w / w.sum()))]
                res.draws.append({"kind": "cast", "what": "exit", "firm": f.id})
                if f.tier == "A" and c.get("tier_a_exit_is_fork"):
                    f.state["at_risk"] = True
                    res.proposals.append({"engine": self.key, "kind": "fork", "id": f"act-fail-{f.id}-{tick.label}", "p": 1.0,
                                          "text": f"{f.name} (tier A) is drawn to fail; the failure waits for the user"})
                    continue
                f.end, f.end_reason = tick.label, "failure"
                reg.append_history(f.id, tick.label, "failure", f"{f.name} fails", run)
                res.events.append(self._ev(tick, f"{f.name} closes.", run, [f.id], "minor", "economy"))
        if tick.month == 1:
            for f in cands:                                                # candidates whose real year has passed by more than the margin
                if f.get("founded") is not None and tick.year - f["founded"] > int(fc["margin_years"]) and f["id"] not in self.s["notfounded"]:
                    self.s["notfounded"].append(f["id"])
                    res.proposals.append({"engine": self.key, "kind": "note", "id": f"act-notfounded-{f['id']}", "p": 1.0,
                                          "text": f"{f['name']} (real {f['founded']}) is not founded in this world"})
        self.s["units_prev"] = units

    def _sizes(self, world, tick: Tick, rng, res: Result, c: dict) -> dict:
        """Totals, named and residual by sector; the sum rule holds every month. In January named firms grow by Gibrat's rule."""
        units, u0 = self._units(world), self.s["units0"]
        g = c["gibrat"]
        cap = float(c["named_share_cap"])
        out = {}
        for sec in SECTORS:
            total = float(self.s["total0"][sec]) * (units.get(sec, 0.0) / u0[sec] if u0.get(sec) else 1.0)
            firms = self._alive_firms(world, tick.label, sec)
            if tick.month == 1 and firms:
                gs = total / max(1e-9, float(self.s["total_prev"].get(sec, total))) - 1.0
                for f in firms:
                    w = max(5.0, float(f.state.get("workers") or 5.0))
                    sd = min(3 * float(g["sigma0"]), max(float(g["sigma0"]) / 3, float(g["sigma0"]) * (float(g["size_ref"]) / w) ** float(g["slope"])))
                    f.state["workers"] = max(5.0, w * (1.0 + gs + float(rng.normal(0.0, sd))))
            named = sum(float(f.state.get("workers") or 0.0) for f in firms)
            if named > cap * total and named > 0:                        # principle 1: named + residual = total, residual >= 0
                k = cap * total / named
                for f in firms:
                    f.state["workers"] = float(f.state.get("workers") or 0.0) * k
                named = cap * total
            out[sec] = {"total": round(total, 1), "named": round(named, 1), "residual": round(total - named, 1), "firms": len(firms)}
            self.s["total_prev"][sec] = total
        return out

    # ------------------------------------------------------------------ step 5: by-elections and story actors inside the World
    @staticmethod
    def _months(label: str) -> int:
        return int(label[:4]) * 12 + int(label[5:7])

    def term_end(self, world, pw) -> str:
        y = int(pw.last_election) + int(pw.term_years)
        el = ((getattr(world, "steer", None) or {}).get("elections") or {}).get(str(y)) or {}
        return str(el.get("month") or f"{y}-02")

    def _byelections(self, world, tick: Tick, res: Result, c: dict, run: str) -> None:
        """D14 5.1/step 5: a member's death (from the roster mirror) opens a seat; the by-election is held `lag` months later by
        PoliticalWorld.byelection with the seed the outside runs used (YYYYMMNN); none if the Assembly's term ends within six months
        (Constitution Art. 50). The winner joins the roster; the House follows through A-LG-H1."""
        pw = getattr(world.by_key.get("politics"), "pw", None)
        todo = self.s.get("byel") or []
        if pw is None or not todo:
            return
        be = c["byelection"]
        keep, k = [], 0
        for v in todo:
            held = self._month_add(v["vacated"], int(be["lag_months"]))
            if self._months(self.term_end(world, pw)) - self._months(v["vacated"]) <= int(be["art50_months"]):
                res.events.append(self._ev(tick, f"{v['seat']} stays vacant: the Assembly's term ends within six months (Art. 50).", run, [], "minor", "elections"))
                res.draws.append({"kind": "byelection", "seat": v["seat"], "held": None, "rule": "Art. 50"})
                continue
            if held > tick.label:
                keep.append(v)
                continue
            k += 1
            out = hold_byelection(pw, v["seat"], tick.year, tick.month, k)
            reg = world.entities
            win = reg.by_legacy(out["winner_pid"]) if out.get("winner_pid") else None
            if win is None and out.get("winner_pid"):
                row = pw.reg[pw.reg.pid == out["winner_pid"]]
                if len(row):
                    r = row.iloc[0]
                    win = reg.add(E.Entity(id=reg.unique_id("person", E.slugify(r["name"])), kind="person", name=r["name"], aka=[r["name"], r["pid"]], source="engine",
                                           marker="◆", canon="draft", tier="B", start=str(r["born"]) or None, seat=v["seat"], community=r["community"],
                                           traits={"sex": r["sex"], "field": "politics", "first_elected": str(tick.year), "last_seat_year": tick.year}))
                    self._draw_traits(np.random.default_rng(zlib.crc32(win.id.encode())), win, c)
            res.draws.append({"kind": "byelection", "seat": v["seat"], "held": tick.label, **{a: out[a] for a in ("winner", "party", "share", "margin", "p_win", "turnout")}})
            ids = [win.id] if win is not None else []
            if win is not None:
                reg.append_history(win.id, tick.label, "by-election", f"wins the {v['seat']} by-election", run)
            res.events.append(self._ev(tick, f"By-election in {v['seat']}: {out['winner']} ({out['party']}) wins with {out['share']:.1%}, turnout {out['turnout']:.1%}.", run, ids, "medium", "elections"))
            res.bus.append(make_event("by_election", self.key, tick, size={"margin_votes": int(round(out["margin"] * 1000))}, seat=v["seat"]))
        self.s["byel"] = keep

    @staticmethod
    def _month_add(label: str, n: int) -> str:
        m = int(label[:4]) * 12 + int(label[5:7]) - 1 + n
        return f"{m // 12}-{m % 12 + 1:02d}"

    def _stories(self, world, tick: Tick, res: Result, run: str) -> None:
        """Story layer guard (review X4, first part): an approved story due this month names actors; each must resolve to an entity alive on
        the date. A dead or unknown actor is a proposal. The story draws themselves stay in state/registries/stories.yaml (not moved)."""
        p = paths.STATE / "registries" / "stories.yaml"
        if not p.is_file():
            return
        for st in (yamlcache.load(p) or {}).get("stories", []):
            when = st.get("when")
            whens = [when] if isinstance(when, str) else list(when or [])
            if int(st.get("year", 0)) != tick.year or tick.label not in whens or str(st.get("status", "")).split(":")[0] not in ("approved",):
                continue
            for a in st.get("actors", []):
                e = world.entities.by_legacy(a)
                if e is not None and not alive(e, tick.label):
                    res.proposals.append({"engine": self.key, "kind": "note", "id": f"act-story-{st['id']}-{e.id}", "p": 1.0,
                                          "text": f"Story {st['id']} names {a}, who died ({e.end})"})

    # ------------------------------------------------------------------ opened projects and founded boards
    def _institutions(self, world, tick: Tick, rng, res: Result, c: dict, run: str) -> None:
        reg = world.entities
        seen = set(self.s.get("projects_seen", []))
        for name, status in sorted(self._projects(world).items()):
            if status == "open" and name not in seen:
                seen.add(name)
                title = name.replace("_", " ").title()
                kind_sub = "hospital" if any(k in name for k in ("medical", "hospital", "rhc", "phc")) else ("college" if any(k in name for k in ("college", "polytechnic")) else "institute")
                iid = f"institution:{E.slugify(name)}"
                if iid not in reg:
                    e = reg.add(E.Entity(id=iid, kind="institution", name=title, subtype=kind_sub, aka=[name], source="engine", marker="◆",
                                         canon="draft", tier="B", start=tick.label, traits={"funding": "state"}))
                    e.state.update({"capacity": None, "staff": None, "quality": 0.5, "output": None})
                    reg.append_history(iid, tick.label, "opened", f"{title} opens (development project {name})", run)
                    res.events.append(self._ev(tick, f"{title} opens.", run, [iid], "minor", "society"))
        self.s["projects_seen"] = sorted(seen)
        fseen = set(self.s.get("founded_seen", []))
        for key in sorted(self._founded(world)):
            if key not in fseen:
                fseen.add(key)
                aid = f"agency:{E.slugify(key)}"
                if aid not in reg:
                    a = reg.add(E.Entity(id=aid, kind="agency", name=key.replace("_", " ").title(), subtype="board", aka=[key], source="engine",
                                         marker="◆", canon="draft", tier="B", start=tick.label, traits={"mandate": ["development"], "budget_head": None}))
                    a.state.update({"staff": None, "budget": None, "capability": 0.4, "autonomy": 0.5, "backlog": 0.0})
                    reg.append_history(aid, tick.label, "founded", f"{a.name} is founded (builds)", run)
                    res.events.append(self._ev(tick, f"The {a.name} is founded.", run, [aid], "minor", "government"))
        self.s["founded_seen"] = sorted(fseen)

    # ------------------------------------------------------------------ feedback channels (5.5): all off by default (U3)
    def feedback(self, world, tick: Tick, c: dict) -> dict:
        fb = c["feedback"]
        reg = world.entities
        on = tick.label >= fb["from"]
        mod: dict = {"label": tick.label, "on": {k: bool(v["enabled"]) for k, v in fb.items() if k.startswith("A-")}}
        def clip(x, ch):
            b = float(fb[ch]["bound"])
            return max(-b, min(b, x))
        def mean(vals, default):
            vals = [v for v in vals if v is not None]
            return sum(vals) / len(vals) if vals else default
        # A-NE1: mean capability (0.5 neutral) of tier-A and B agencies -> lead-time multiplier
        cap = mean([a.state.get("capability") for a in reg.by_kind("agency")], 0.5)
        mod["lead_time_mult"] = 1.0 - clip((cap - 0.5) * 0.4, "A-NE1") if on and fb["A-NE1"]["enabled"] else 1.0
        # A-NE2: mean head ability of alive firms -> expected-return points
        ab = mean([f.traits.get("head_ability") for f in reg.by_kind("firm") if alive(f, tick.label)], 0.5)
        mod["firm_return_add"] = clip((ab - 0.5) * 0.02, "A-NE2") if on and fb["A-NE2"]["enabled"] else 0.0
        # A-NE3: org leaders' charisma -> campaign hazard multiplier
        ch = mean([p.traits.get("charisma") for p in reg.by_kind("person") if any(l["type"] == "holds" and l["to"].startswith("office:head-") and not l.get("end") for l in p.links)], 0.5)
        mod["campaign_hazard_mult"] = 1.0 + clip((ch - 0.5) * 0.5, "A-NE3") if on and fb["A-NE3"]["enabled"] else 1.0
        # A-NE4: the party head already enters through A-J1e: nothing new
        mod["party_head_extra"] = 0.0
        # A-NE5: RBK governor stance (hawk +, dove -); no governor is cast yet, so neutral
        gv = next((p for p in reg.by_kind("person") if any(l["to"] == "office:rbk-governor" and not l.get("end") for l in p.links)), None)
        stance = float(gv.traits.get("stance") or 0.0) if gv is not None else 0.0
        mod["rbk_cover_step"] = clip(stance * float(fb["A-NE5"]["bound"]), "A-NE5") if on and fb["A-NE5"]["enabled"] else 0.0
        # A-NE6: agency budget request bias
        bias: dict = {}
        if on and fb["A-NE6"]["enabled"]:
            for a in reg.by_kind("agency"):
                cap_a = a.state.get("capability")
                for dom in a.traits.get("mandate") or []:
                    bias.setdefault(dom, []).append(float(fb["A-NE6"]["bound"]) * (1.0 - float(cap_a if cap_a is not None else 0.5)))
            bias = {d: round(sum(v) / len(v), 5) for d, v in sorted(bias.items())}
        mod["gov_bias"] = bias
        # A-NE7: institution quality -> output multiplier
        q = mean([i.state.get("quality") for i in reg.by_kind("institution")], 0.5)
        mod["output_mult"] = 1.0 + clip((q - 0.5) * 0.2, "A-NE7") if on and fb["A-NE7"]["enabled"] else 1.0
        return mod

class _RoleReader:
    """pw.role_reader (T-0110): the holder of office:party-head-<party> from the registry, as the politics world wants it. Was a closure in
    Actors._heads; a class so the World can be pickled for pause and resume."""

    def __init__(self, actors, world, label: str):
        self.actors, self.world, self.label = actors, world, label

    def __call__(self, pkey: str):
        import re as _re
        world = self.world
        p = self.actors._party_head_holder(world, f"office:party-head-{E.slugify(pkey)}")
        if p is None or not alive(p, world.tick.label if world.tick else self.label):
            return None
        pid = next((k for k in p.aka if _re.fullmatch(r"P\d+", k)), None)
        if pid is None:
            return None
        return {"name": p.name, "pid": pid, "born": int(str(p.start)[:4]) if p.start else None,
                "charisma": None, "role": "named by the registry"}
