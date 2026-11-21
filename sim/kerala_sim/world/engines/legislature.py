from __future__ import annotations

from pathlib import Path

import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick
from ..errors import ModeError
from ...legislature.constitution import apply_decision as apply_constitution_decision
from ...legislature.engine import Legislature
from .agriculture import prev_label
from kerala_sim import yamlcache

CABINET_PATH = paths.SIM / "params" / "cabinet.yaml"
MN = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
      "November", "December"]


class LegislatureMonthly(BaseEngine):
    """Monthly legislature engine adapter wrapping kerala_sim.legislature.engine.Legislature."""

    key = "legislature"
    cadence = frozenset({"M"})
    calendar_keys = ("legislature", "legislation")
    reads = ("politics.approval", "politics.unrest", "econ.budget", "government.budget")
    writes = ("legislature.stats", "legislature.constitution", "legislature.order_paper")
    handles = ("bill_introduced",)          # T-0069b (G01): the government's bills enter the Legislature's agenda

    def __init__(self) -> None:
        self.leg: Legislature | None = None
        self.pinned_done: list[str] = []          # T-0089: the pinned bills whose effect is applied (saved only when non-empty)

    def load_canon(self, world, tick: Tick, canon) -> Result:
        world.put(
            "legislature.constitution",
            {
                "stage": None,
                "electoral_system": None,
                "electoral_source": None,
                "electoral_label": None,
            },
            self.key,
        )
        return Result()

    def handover(self, world, tick: Tick, canon) -> None:
        prev = prev_label(tick.label)
        if canon.last_label(prev) != prev:
            raise ModeError("legislature handover only at the end of an approved span")

        state_path = canon.run_for(prev).legislature_state()
        if state_path is None or not Path(state_path).is_file():
            raise FileNotFoundError(f"Legislature state not found for canon span ending {prev}")
        self.leg = Legislature.load(state_path)
        # native events cite this World run, not the canon run whose state was loaded; runner.record fills it in
        self.leg.run_id = getattr(world, "run_id", "") or "world-run"

    def _sync_house(self, world, tick: Tick, rng) -> list[dict]:
        """A-LG-H1 (Claude, 2026-10-22): the House follows the politics engine's members. After a general election or a
        by-election the politics engine's seat -> member map changes; the House is rebuilt from it (House.refresh keeps
        the cabinet and the Speaker where they still sit), and portfolios left vacant are filled from
        params/cabinet.yaml (approved appointments, dated). Before this the House kept its 1947 members for good.
        The politics engine runs first (this engine reads politics.approval)."""
        pol = world.by_key.get("politics")
        pw = getattr(pol, "pw", None)
        house = self.leg.house
        out = []
        iso = f"{tick.year}-{tick.month:02d}-01"
        def ev(text):
            out.append({"date": f"1 {MN[tick.month]}", "iso": iso, "section": "politics", "marker": f"(S: {self.leg.run_id})",
                        "text": text, "run_id": self.leg.run_id, "importance": "high", "links": []})
        if pw is not None and {s: (v["pid"], v.get("party")) for s, v in pw.members.items()} != {mb.seat: (mb.pid, mb.party) for mb in house.members}:   # A-PO-W4: a crossing counts
            before = {mb.name: mb.minister for mb in house.members if mb.minister}
            pm = house.pm
            old_gov = set(house.gov)
            house.refresh(pw, self.leg.P, rng)
            house.pm = house.pm or pm                 # the politics engine's result carries no leader name
            after = {mb.name for mb in house.members if mb.minister}
            gone = [f"{n} ({p})" for n, p in before.items() if n not in after]
            ev(f"The new House takes its seats: {house.size()} members"
               + (f"; ministers who lost their seats leave the cabinet: {', '.join(gone)}" if gone else "") + ".")
            if self._new_ministry_on(world, tick) and old_gov and set(house.gov) and not (old_gov & set(house.gov)):
                self._change_ministry(world, tick, pw, pm, before, ev)
        actors = world.by_key.get("actors")                  # T-0110 / X4: a minister who resigned through a story outcome leaves the cabinet at once
        for name in (actors.resigned() if actors is not None and hasattr(actors, "resigned") else []):
            mb = next((x for x in house.members if x.name == name and x.minister), None)
            if mb is not None:
                ev(f"{mb.name} resigns as minister for {mb.minister}.")
                mb.minister = ""
        cfg = yamlcache.load(CABINET_PATH) if CABINET_PATH.is_file() else {}
        nm = self._new_ministry_on(world, tick)
        steer_cab = [{"replace": True, **c} for c in ((getattr(world, "steer", None) or {}).get("cabinet") or [])] if nm else []   # A-PO-F1: the halt's names
        for a in list((cfg or {}).get("appointments", [])) + steer_cab:
            rep = bool(nm and a.get("replace") and a["from"] == tick.label)            # A-PO-F1: a named appointment over the rule, in its month
            if a["from"] > tick.label or (any(mb.minister == a["portfolio"] for mb in house.members) and not rep):
                continue
            mb = next((x for x in house.members if x.name == a["name"] and (not x.minister or rep)), None)
            if mb is not None and nm and house.gov and mb.party not in house.gov:      # A-PO-F1: an appointment never seats a member outside the government
                continue
            if mb is not None and rep:
                if mb.minister == a["portfolio"]:
                    continue
                for x in house.members:
                    if x.minister == a["portfolio"]:
                        x.minister = ""
                if a["portfolio"].startswith("Prime Minister"):
                    house.pm = mb.name
            if mb is not None:
                mb.minister = a["portfolio"]
                ev(f"{mb.name} ({house.parties.get(mb.party, {}).get('short', mb.party)}, {mb.seat}) is sworn in as "
                   f"minister for {a['portfolio']}.")
        actors = world.by_key.get("actors")                  # T-0110 step 2: ministers chosen by the appointment rule (read by role id); inert before 1956-01
        roles = actors.cabinet_roles(world, tick) if actors is not None and hasattr(actors, "cabinet_roles") else {}
        for portfolio, name in sorted(roles.items()):
            if any(mb.minister == portfolio for mb in house.members):
                continue
            mb = next((x for x in house.members if x.name == name and not x.minister), None)
            if mb is not None:
                mb.minister = portfolio
                ev(f"{mb.name} ({house.parties.get(mb.party, {}).get('short', mb.party)}, {mb.seat}) is sworn in as "
                   f"minister for {portfolio}.")
        out += self._vacancies(world, tick, rng, pw)
        return out

    @staticmethod
    def _new_ministry_on(world, tick: Tick) -> bool:
        """Lever politics.formation.new_ministry (A-PO-F1, from 1961-01); off without a params engine."""
        try:
            return float(world.param("politics.formation.new_ministry", tick.label) or 0.0) >= 1.0
        except Exception:
            return False

    def _change_ministry(self, world, tick: Tick, pw, old_pm: str, before: dict, ev) -> None:
        """A-PO-F1 (1961 builds A2): a change of government. The outgoing ministry resigns (every minister outside the governing parties
        leaves the cabinet); the new lead party's leader, or without a seat its senior member (most terms, then the registry order), is sworn in
        as Prime Minister in the old Prime Minister's portfolio; the appointment rule (actors) fills the vacant portfolios from the governing
        parties in the months that follow."""
        house = self.leg.house
        gov = list(house.gov)
        pm_port = next((p for p in before.values() if p.startswith("Prime Minister")), "Prime Minister")
        for mb in house.members:
            if mb.minister and mb.party not in gov:
                mb.minister = ""
        seats = {k: sum(1 for m in house.sitting() if m.party == k) for k in gov}
        lead = max(gov, key=lambda k: (seats.get(k, 0), k))
        leader = (house.parties.get(lead) or {}).get("leader") or ""
        lead_m = [m for m in house.sitting() if m.party == lead]
        pick = next((m for m in lead_m if m.name == leader), None)
        how = "its leader"
        if pick is None and lead_m:
            reg = pw.reg.set_index("pid") if pw is not None else None

            def terms(m):
                try:
                    return int(reg.loc[m.pid].get("terms") or 0) if reg is not None and m.pid in reg.index else 0
                except Exception:
                    return 0
            pick = sorted(lead_m, key=lambda m: (-terms(m), m.pid))[0]
            how = "its senior member (the leader has no seat)"
        short = house.parties.get(lead, {}).get("short", lead)
        if pick is not None:
            for mb in house.members:
                if mb.minister == pm_port:
                    mb.minister = ""
            pick.minister, house.pm = pm_port, pick.name
            ev(f"{old_pm or 'The Prime Minister'}'s ministry resigns after the election. {pick.name} ({short}, {pick.seat}), {how}, "
               f"is sworn in as Prime Minister; the other portfolios are filled from the {'/'.join(gov)} benches.")

    def _vacancies(self, world, tick: Tick, rng, pw) -> list[dict]:
        """T-0114, from ``vacancy_rule_from`` (legislature.yaml; 1957-01): A-LG-D3, a dead member's seat leaves its
        party's count and the house size until the by-election; A-LG-D4, a Speaker who is made a minister (or dies)
        leaves the chair and the House elects a government back-bencher, a simulated draw the user may replace.
        Inert before the switch, so the approved 1947-1956 runs replay unchanged."""
        house = self.leg.house
        if tick.label < str(self.leg.P.get("vacancy_rule_from", "9999-12")):
            return []
        out = []
        iso = f"{tick.year}-{tick.month:02d}-01"
        if pw is not None:                       # deaths reach the registry without changing the seat map: refresh the flag
            reg = pw.reg.set_index("pid")
            for mb in house.members:
                if mb.pid in reg.index:
                    mb.dead = str(reg.loc[mb.pid].get("status", "")).startswith("died")
        if not house.vacancy_rule or any(v["seats"] != house.seats().get(k, 0) for k, v in house.parties.items()):
            house.set_vacancy_rule(True)
        why = house.speaker_unfit()
        if why:
            old = house.speaker_name()
            pool = [m for m in house.sitting() if m.party in house.gov and not m.minister and not m.dead and not m.speaker]
            if pool:
                new = pool[int(rng.integers(len(pool)))]
                for m in house.members:
                    m.speaker = False
                new.speaker, house.speaker_pid = True, new.pid
                short = house.parties.get(new.party, {}).get("short", new.party)
                out.append({"date": f"1 {MN[tick.month]}", "iso": iso, "section": "politics", "marker": f"(S: {self.leg.run_id})",
                            "text": f"{old} leaves the Speaker's chair ({'appointed a minister' if why == 'minister' else 'died'}); "
                                    f"the House elects {new.name} ({short}, {new.seat}) Speaker.",
                            "run_id": self.leg.run_id, "importance": "high", "links": []})
                out.append({"date": f"1 {MN[tick.month]}", "iso": iso, "section": "draws", "marker": f"(S: {self.leg.run_id})",
                            "text": f"Speaker's successor (A-LG-D4): uniform draw among {len(pool)} government back-benchers, "
                                    f"p = {1 / len(pool):.3f}, drawn {new.name}; a simulated choice for the user to confirm or replace",
                            "run_id": self.leg.run_id, "importance": "low", "links": [], "probability": round(1 / len(pool), 4),
                            "outcome": True})
        return out

    def _senate_election(self, world, tick: Tick, rng) -> list[dict]:
        """T-0078 item 1: the first Senate election (1953-03) and the half-renewals every three years. Off before 1952-01
        (the config's `active_from`); needs the politics engine's world."""
        from ...legislature import senate as SEN
        C = SEN.load()
        label = tick.label
        if label < C["active_from"]:
            return []
        sen = getattr(self.leg, "senate", None)
        first = sen is None and label == C["first_election"]
        renew = sen is not None and any(m["term_end"] == label[:7] for m in sen["members"])
        if not (first or renew):
            return []
        pw = getattr(world.by_key.get("politics"), "pw", None)
        if pw is None:
            return []
        evs = SEN.hold_election(self.leg, pw, tick.year, tick.month, rng, first)
        for e in evs:
            e["period"] = e["iso"][:7]
        return evs

    def handle(self, world, tick: Tick, event: dict, rng) -> Result:
        """G01: a `bill_introduced` event from the government agent becomes a Bill on the agenda (bills.make fields). The
        catalogue id travels in `notes` as "catalogue:<id>" (no new Bill field, so approved states load unchanged)."""
        if self.leg is None or event.get("source") != "government" or not event.get("policy"):
            return Result()
        title = f"{event.get('title') or event['policy']} Bill, {tick.year}"
        d = {"key": "cat-" + str(event["policy"]), "title": title, "kind": "government", "tags": [event.get("domain") or "general"],
             "shift": dict(event.get("shift") or {}), "priority": int(event.get("priority", 2)), "urgency": float(event.get("urgency", 0.3)),
             "controversy": float(event.get("controversy", 0.2)), "clauses": int(event["size"]["clauses"]), "earliest": event.get("earliest", ""),
             "portfolio": event.get("portfolio", ""), "notes": "catalogue:" + str(event["policy"])}
        self.leg.add_agenda([d])
        return Result()

    # ------------------------------------------------------------------ T-0089 item 1: the pinned bill (B1)
    def _pinned_shocks(self, world) -> list[dict]:
        from .. import steer as S
        steer = getattr(world, "steer", None)
        return [sh for sh in S.bridged(steer, "legislature") if sh["value"]["type"] == "pinned_bill"] if steer else []

    def _pinned_pre(self, world, tick: Tick) -> list[dict]:
        """At the `introduce` month the named bill enters the agenda as a government bill with a fixed timing (canon_session = pass_by): notes "pinned:<id>",
        priority 1, low controversy, no committee (engine._pinned). It then goes through its ordinary stages and votes."""
        draws = []
        for sh in self._pinned_shocks(world):
            v = sh["value"]
            if sh["label"] != tick.label or f"pinned-{sh['id']}" in self.leg.bills:
                continue
            if v.get("existing"):                    # T-0130: pin a bill already before the House (the Foreign Investment Bill, in select committee since 1957)
                b = self.leg.bills.get(v["existing"])
                if b is None or b.status != "open" or str(getattr(b, "notes", "")).startswith("pinned:"):
                    continue
                b.notes = f"pinned:{sh['id']}"
                b.canon_session, b.select_committee, b.committee_next_session = v["pass_by"], False, False
                b.priority = 1
                if b.stage in ("committee", "agenda", "introduced", "deferred"):
                    b.stage, b.hours_left = "reported", self.leg._stage_hours(b, "consider")
                b.log(f"{tick.label}-01", "pinned", "taken up from the committee stage on the Government's decision")
                draws.append({"kind": "steer", "p": 1.0, "outcome": "pinned_bill_introduced", "id": sh["id"], "label": tick.label, "proposal": False,
                              "text": f"{sh['id']}: the {b.link} (before the House since {b.earliest}) is pinned to pass by {v['pass_by']}"})
                continue
            c = {**self._pin_cfg(), **{k: v[k] for k in self.PIN_KEYS if k in v}}     # A-LG-P2: a shock may set its own bill fields
            title = v["title"]
            if title.rsplit(" ", 1)[-1].isdigit():
                title = title.rsplit(" ", 1)[0]
            title = f"{title.replace(' Act', ' Bill')}, {tick.year}"
            d = {"key": f"pinned-{sh['id']}", "title": title, "kind": "government", "tags": list(c["tags"]), "shift": dict(c["shift"]), "priority": 1,
                 "urgency": float(c["urgency"]), "controversy": float(c["controversy"]), "clauses": int(c["clauses"]), "earliest": sh["label"],
                 "canon_session": v["pass_by"], "portfolio": c["portfolio"], "sponsor": self.leg._minister_for(c["portfolio"]),
                 "link": v["title"], "notes": f"pinned:{sh['id']}"}
            self.leg.add_agenda([d])
            draws.append({"kind": "steer", "p": 1.0, "outcome": "pinned_bill_introduced", "id": sh["id"], "label": tick.label, "proposal": False,
                          "text": f"{sh['id']}: the {title} is on the agenda from {sh['label']}, to pass by {v['pass_by']} (pinned)"})
        return draws

    PIN_KEYS = ("tags", "shift", "urgency", "controversy", "clauses", "portfolio")

    @staticmethod
    def _pin_cfg() -> dict:
        p = paths.SIM / "params" / "legislature_1955.yaml"
        return yamlcache.load(p)["pinned_bill"]

    def _pinned_post(self, world, tick: Tick):
        """When a pinned bill has become an Act, apply its effect once: the reserved SC seats by division on the politics world (the February 1956 election
        reads the electorate's seats). Returns (events, draws, indicators)."""
        events, draws, ind = [], [], {}
        for sh in self._pinned_shocks(world):
            key = sh["value"].get("existing") or f"pinned-{sh['id']}"
            b = self.leg.bills.get(key)
            if b is None or b.status != "act" or sh["id"] in self.pinned_done:
                continue
            pw = getattr(world.by_key.get("politics"), "pw", None)
            quotas = (sh["value"].get("effect") or {}).get("reserved_sc_seats") or {}
            if not quotas:                                         # A-LG-P2: a pinned bill with no seat effect (the Securities Act)
                self.pinned_done.append(sh["id"])
                draws.append({"kind": "steer", "p": 1.0, "outcome": "pinned_bill_enacted", "id": sh["id"], "label": tick.label, "proposal": False,
                              "text": f"{sh['id']}: {b.act_title} assented ({b.act_no})"})
                continue
            if pw is None:
                continue
            seats = pw.reserve_by_division(quotas)
            self.pinned_done.append(sh["id"])
            n = int((pw.E.seats.reserved == "SC").sum())
            ind["reserved_sc_seats"] = n
            iso = f"{tick.year}-{tick.month:02d}-01"
            txt = (f"The {b.act_title} reserves {n} Assembly seats for the Scheduled Castes at the next general election "
                   f"({', '.join(f'{d.capitalize()} {len(s)}' for d, s in seats.items())}).")
            events.append({"date": f"1 {MN[tick.month]}", "iso": iso, "period": iso[:7], "section": "politics", "marker": f"(S: {self.leg.run_id})", "text": txt,
                           "run_id": self.leg.run_id, "importance": "high", "links": [b.link]})
            draws.append({"kind": "steer", "p": 1.0, "outcome": "pinned_bill_enacted", "id": sh["id"], "label": tick.label, "proposal": False,
                          "text": f"{sh['id']}: {b.act_title} assented ({b.act_no}); reserved SC seats now {n}: {quotas}"})
        return events, draws, ind

    def _catalogue_acts(self, world, tick: Tick) -> list:
        """G01: an act whose bill carries a catalogue id is posted once as `act_passed` (the params and politics handlers apply it)."""
        from ..catalogue import Catalogue
        from ..events import make_event
        out = []
        cat = getattr(self, "_cat", None)
        for a in self.leg.acts:
            if a.get("posted") or "catalogue" in a and a.get("posted"):
                continue
            b = self.leg.bills.get(a["bill"])
            note = getattr(b, "notes", "") or ""
            if not note.startswith("catalogue:"):
                continue
            cid = note.split(":", 1)[1]
            cat = cat or Catalogue.load()
            self._cat = cat
            e = cat.by_id.get(cid, {})
            div = (b.divisions[-1] if b.divisions else {})
            vf, va = int(div.get("ayes", div.get("for", 0)) or 0), int(div.get("noes", div.get("against", 0)) or 0)
            a["catalogue"], a["posted"] = cid, True
            if tick.label >= self._contract_from(world):          # D28: the act records the effects it carried
                from ..acts_contract import effects_of
                a["effects"] = [{k: v for k, v in f.items() if k in ("type", "param", "link", "name", "id", "value", "delta")} for f in effects_of(e)]
            out.append(make_event("act_passed", "legislature", tick, size={"votes_for": vf, "votes_against": va}, policy=cid, title=e.get("title"),
                                  instrument=[i for i in (e.get("instrument") or []) if isinstance(i, dict) and i.get("param")],
                                  new_params=[n for n in (e.get("new_params") or []) if isinstance(n, dict)], politics=e.get("politics"),
                                  act_no=a.get("title")))
        return out

    @staticmethod
    def _contract_from(world) -> str:
        tree = getattr(world.by_key.get("params"), "tree", None)
        return str(tree.value("acts.contract_from", world.tick.label)) if tree is not None and tree.has("acts.contract_from") else "9999-12"

    def _pinned_acts(self, world, tick: Tick) -> list:
        """D28: a pinned bill (the user's act, T-0089) that carries `catalogue: <id>` or its own `effects` is posted once as `act_passed`
        when it becomes an Act, so the acts engine carries out its effects (and the params engine the catalogue entry's instrument)."""
        from ..events import make_event
        out = []
        if tick.label < self._contract_from(world):
            return out
        done = set(getattr(self, "pinned_posted", []))
        for sh in self._pinned_shocks(world):
            v = sh["value"]
            if not (v.get("catalogue") or v.get("effects")) or sh["id"] in done:
                continue
            b = self.leg.bills.get(v.get("existing") or f"pinned-{sh['id']}")
            if b is None or b.status != "act":
                continue
            div = (b.divisions[-1] if b.divisions else {})
            vf, va = int(div.get("ayes", div.get("for", 0)) or 0), int(div.get("noes", div.get("against", 0)) or 0)
            fields = {"policy": v.get("catalogue") or f"pinned:{sh['id']}", "title": b.act_title, "act_no": b.act_no, "politics": None}
            if v.get("catalogue"):
                from ..catalogue import Catalogue
                e = Catalogue.load().by_id.get(v["catalogue"], {})
                fields.update(instrument=[i for i in (e.get("instrument") or []) if isinstance(i, dict) and i.get("param")],
                              new_params=[n for n in (e.get("new_params") or []) if isinstance(n, dict)], politics=e.get("politics"))
            else:
                fields.update(effects=list(v["effects"]), commence=v.get("commence"), new_params=list(v.get("new_params") or []), instrument=[])
            out.append(make_event("act_passed", "legislature", tick, size={"votes_for": vf, "votes_against": va}, **fields))
            done.add(sh["id"])
            for a in self.leg.acts:
                if a.get("bill") == b.key:
                    a["effects"] = [{k: f.get(k) for k in ("type", "param", "link", "name", "id") if f.get(k) is not None}
                                    for f in (v.get("effects") or [])] or [{"catalogue": v.get("catalogue")}]
        self.pinned_posted = sorted(done)
        return out

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        y = tick.year
        m = tick.month

        house_events = self._sync_house(world, tick, rng)
        house_events += self._senate_election(world, tick, rng)
        self.leg.house.approval = world.get("politics.approval", self.key) / 100
        self.leg.house.unrest = world.get("politics.unrest", self.key)

        if m == 1:
            budget = world.get("econ.budget", self.key)
            if budget is not None and str(y) not in self.leg.fiscal:
                fiscal_data = {k: v for k, v in budget.items() if k != "year"}
                self.leg.set_fiscal(y, fiscal_data)
        try:                                     # the government agent's budget (from 1952-07) is the one the Finance Minister presents
            gb = world.get("government.budget", self.key) or {}
        except Exception:
            gb = {}
        if gb.get("label") == tick.label and gb.get("spending_lakh") is not None and str(y) in self.leg.fiscal:
            self.leg.fiscal[str(y)].update({"revenue": round(float(gb["revenue_lakh"])), "expenditure": round(float(gb["spending_lakh"])), "unit": "lakh",
                                            "source": "government budget"})
            if gb.get("speech_heads"):              # A-GV32: the speech names the heads the government's total is built from, not econ's January document
                sh = {k: round(float(v)) for k, v in gb["speech_heads"].items()}
                rest = round(float(gb["spending_lakh"])) - sum(sh.values())
                if abs(rest) >= 1:
                    sh["other heads (not itemised)"] = rest
                self.leg.fiscal[str(y)]["heads"] = sh

        steer_draws = self._pinned_pre(world, tick)
        self.leg._floor = self._floor(world, tick)
        try:                                        # A7 (A-LG-M9): money bills take marks and can be defeated (off before 1960)
            self.leg._money_fix = float(world.param("parliament.money_bill_fix", tick.label) or 0)
        except Exception:
            self.leg._money_fix = 0.0
        r = self.leg.step((y, m), rng, [])
        floor_props = self._floor_post(world, tick)
        pinned_events, pinned_draws, pinned_ind = self._pinned_post(world, tick)
        steer_draws += pinned_draws
        r["events"] = house_events + r["events"] + pinned_events
        r["indicators"] = {**r["indicators"], **pinned_ind}
        for e in r["events"]:
            e["period"] = e["iso"][:7]

        world.put("legislature.stats", self.leg.stats.get(str(y), {}), self.key)

        con = getattr(self.leg, "constitution", {}) or {}
        stage = con.get("stage")
        decisions = con.get("decisions") or {}
        electoral_system = None
        electoral_source = None
        electoral_label = None

        dec = decisions.get("question:electoral_system")
        if dec and isinstance(dec, dict) and "option" in dec:
            electoral_system = dec["option"]
            electoral_source = "approved"
            electoral_label = None
        else:
            for prop in getattr(self.leg, "proposals", []):
                if prop.get("kind") == "constitution_question":
                    sh_val = prop.get("shock", {}).get("value", {})
                    if isinstance(sh_val, dict) and sh_val.get("question") == "electoral_system":
                        electoral_system = sh_val.get("option")
                        electoral_source = "run"
                        electoral_label = prop.get("iso", "")[:7] if prop.get("iso") else None
                        break

        world.put(
            "legislature.constitution",
            {
                "stage": stage,
                "electoral_system": electoral_system,
                "electoral_source": electoral_source,
                "electoral_label": electoral_label,
            },
            self.key,
        )

        return Result(
            bus=self._catalogue_acts(world, tick) + self._pinned_acts(world, tick),
            draws=steer_draws,
            events=r["events"],
            proposals=[{"engine": "legislature", **p} for p in r["proposals"]] + floor_props,
            indicators=r["indicators"],
        )

    # ------------------------------------------------------------------ D29: the user in the House
    @staticmethod
    def _autonomous(world) -> bool:
        steer = getattr(world, "steer", None)
        if steer is not None:
            return bool((steer.get("autonomy") or {}).get("autonomous", False))
        from .politics import _load_adapters
        return bool(_load_adapters().get("politics", {}).get("autonomous", False))

    def _floor(self, world, tick: Tick):
        """The Floor for this month from the steering file's `parliament` block (None without one: the House runs as before)."""
        blk = (getattr(world, "steer", None) or {}).get("parliament")
        if not blk:
            return None
        from ...legislature.floor import Floor
        tree = getattr(world.by_key.get("params"), "tree", None)
        def lever(path, d):
            return float(tree.value(path, tick.label)) if tree is not None and tree.has(path) else d
        return Floor(blk, autonomous=self._autonomous(world),
                     concede=(lever("parliament.concede_controversy", 0.15), lever("parliament.concede_dilution", 0.10)))

    def _floor_post(self, world, tick: Tick) -> list:
        """The floor's halt becomes the World's (A-PA-1), with a `parliament_halt` proposal carrying the brief; the order paper is published
        while the user has a role in the open session."""
        fl = self.leg._floor
        if fl is None:
            return []
        from ...legislature.floor import order_paper
        s = self.leg.session
        if s is not None and fl.role(s["id"], tick.label):
            world.put("legislature.order_paper", {"sid": s["id"], "session": s["name"], "label": tick.label,
                                                  "bills": order_paper(self.leg, s["id"])}, self.key)
        h = self.leg._floor_halt
        if not h:
            return []
        if not getattr(world, "halt", None):
            world.halt = {"label": tick.label, "engine": self.key, "reason": h["reason"]}
        pid = f"parliament-{h['sid']}-{h['kind']}" + (f"-{h['bill']}-{h['stage']}" if h["kind"] == "mark" else "") + \
              (f"-{h['sitting']}" if h["kind"] == "sitting" else "")
        return [{"engine": self.key, "kind": "parliament_halt", "label": tick.label, "id": pid, "halt": h["kind"], "iso": h["iso"],
                 "sid": h["sid"], "p": 1.0, "text": h["reason"], "brief": h["brief"]}]

    def apply_decision(self, world, decision: dict) -> None:
        """An approved decision (T-0042, `approve`): decision = {"shock": the proposal's shock with approved True and
        the value as applied, "when": (year, month) of the proposal}. Calls kerala_sim.legislature.constitution's
        apply_decision on this engine's Legislature and changes nothing else (not world.state)."""
        if self.leg is None:
            raise ModeError("legislature has no state to apply a decision to")
        apply_constitution_decision(self.leg, decision["shock"], tuple(decision["when"]))

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        if self.leg is not None:
            self.leg.save(folder / "legislature_state.json")
        if self.pinned_done:
            import json
            (folder / "pinned_done.json").write_text(json.dumps(self.pinned_done), encoding="utf-8")
        if getattr(self, "pinned_posted", None):
            import json
            (folder / "pinned_posted.json").write_text(json.dumps(self.pinned_posted), encoding="utf-8")

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        p = folder / "legislature_state.json"
        if p.is_file():
            self.leg = Legislature.load(p)
        p_pin = folder / "pinned_done.json"
        if p_pin.is_file():
            import json
            self.pinned_done = json.loads(p_pin.read_text(encoding="utf-8"))
        p_post = folder / "pinned_posted.json"
        if p_post.is_file():
            import json
            self.pinned_posted = json.loads(p_post.read_text(encoding="utf-8"))
