"""legislature_core (domain 2): wraps the legislature kernel (kerala_sim.legislature.engine.Legislature) and the D28 acts effects contract.

* The House, the 72 bills still before it and the 400 Acts are the World's own state at 1961-12, cached from the approved World
  (core_v3_out/leg_1961-12.pkl); no legacy file is edited. Sessions sit on the kernel's own calendar (it sits by month, sitting by sitting).
* Bills enter by `introduce(spec)` (a government agent's bill, a steering file's `bills`, or `{"catalogue": id}` taking the catalogue entry's
  effects) and go through the kernel's stages and votes. A bill that is withdrawn or defeated changes nothing.
* A bill that becomes an Act is put on the register (as the legacy `acts` engine does, using `acts_contract.effects_of` / `effect_label`), and
  each month, at the start of the month, the effects that are due are carried out:
    set_param    a dated change of a v3 lever (core_v3.yaml) from the due month (value, or delta, optionally relative); a parameter that is not
                 a v3 lever is logged `held` (no v3 owner)
    institution / programme   an annual cost (setup in the first year; programmes build up linearly) added to the Annual Plan spending of fiscal_core
    switch / build            V3-246 (leg.effects.build.on 1): a switch sets the v3 lever the link maps to (`leg.switch.map`, or the effect's own `lever`) to its value
                 (default 1) from the due month; a build is carried when `leg.build.map` names it (its lever settings are made from the due month), else it is logged
                 open (and, with `leg.build.guard` 1, the entry's other effects are skipped while it is open, as the legacy autonomous run did). With the switch 0 they
                 are `held`: no v3 owner (listed in COVERAGE.md)
* Steering: `steer(dict)` accepts `set_param` directives ({id, set_param, value, from}) which set the lever from that month, and `bills`.
Held for later: the government agent that proposes bills, the House following the politics members after an election (_sync_house), the
Senate election, ordinances and the pinned-bill seat effects. Canon mode is deterministic: the kernel's randomness is keyed per (seed, year, month)."""
from __future__ import annotations

import pickle
from pathlib import Path

import numpy as np

from ..world import acts_contract as ac
from .cuts import DEFAULT, cache

CACHE = Path(__file__).resolve().parents[2] / "core_v3_out" / "leg_1961-12.pkl"
HELD_NOTE = "held: no v3 owner"


def load_leg(cut: str = DEFAULT):
    path = cache("leg", cut, CACHE)                                        # V3-73: keyed by the cut
    if not path.is_file():
        from .cuts import world as world_at
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(pickle.dumps(world_at(cut).by_key["legislature"].leg, protocol=4))
    return pickle.loads(path.read_bytes())


class LegislatureCore:
    name = "legislature_core"

    def calibrate(self, sim) -> None:
        self.leg = load_leg(sim.cut)
        self.register: list[dict] = []
        self.inline: dict[str, dict] = {}            # bill key -> {"effects", "commence", "id"}
        self.pending: list[dict] = []                # bills waiting for their introduction month
        self.bodies: list[dict] = []                 # institutions and programmes in force
        self.log: list[str] = []
        self.steer_set: list[dict] = []
        self.cabinet: list[dict] = []                # V3-74: the steer's named appointments
        self.cabinet_skipped: list[dict] = []
        self.ministry_rules = False                  # V3-74: the legacy ministry rules after an election (set by the steer adapter)
        sim.state.hist["acts_spend"] = 0.0
        sim.state.hist["acts_transfers"] = 0.0

    # ------------------------------------------------------------------ the user's and the government's inputs
    def steer(self, sim, steer: dict) -> None:
        """A steering file's keys the halt method needs: `set_param` directives (dated levers) and `bills`."""
        for d in steer.get("directives") or steer.get("set_param_directives") or []:
            if "set_param" in d:
                self.steer_set.append(d)
        for d in steer.get("set_param") or []:
            self.steer_set.append(d)
        for d in self.steer_set:
            sim.levers.set(d["set_param"], d["value"], d["from"])
        for b in steer.get("bills") or []:
            self.introduce(b)

    def introduce(self, spec: dict) -> None:
        """spec: id, title, introduce (YYYY-MM, default now), effects [...], commence, controversy, urgency, clauses, shift, tags, kind,
        priority, or catalogue: <id> (the entry's title and effects). `pass_by` pins the bill to pass by that session (the steering pinned_bill)."""
        self.pending.append(dict(spec))

    def _enter(self, sim, spec: dict) -> None:
        effects, commence, title = spec.get("effects"), spec.get("commence"), spec.get("title")
        if spec.get("catalogue"):
            from ..world.catalogue import Catalogue
            e = Catalogue.load().by_id[spec["catalogue"]]
            effects, commence, title = ac.effects_of(e), e.get("commence"), title or e.get("title")
        bid = str(spec.get("id") or spec.get("catalogue"))
        label = sim.state.label
        pinned = bool(spec.get("pass_by"))
        d = {"key": f"v3-{bid}", "title": f"{title or bid} Bill, {label[:4]}", "kind": spec.get("kind", "government"), "tags": list(spec.get("tags") or ["general"]),
             "shift": dict(spec.get("shift") or {}), "priority": 1 if pinned else int(spec.get("priority", 2)), "urgency": float(spec.get("urgency", 0.5)),
             "controversy": float(spec.get("controversy", 0.2)), "clauses": int(spec.get("clauses", 12)), "earliest": spec.get("earliest") or label, "portfolio": spec.get("portfolio", ""),
             "notes": ("pinned:" if pinned else "v3:") + bid}
        if pinned:
            d["canon_session"] = spec["pass_by"]
        self.inline[d["key"]] = {"id": bid, "effects": list(effects or []), "commence": commence, "title": d["title"], **({"catalogue": True} if spec.get("catalogue") else {})}
        self.leg.add_agenda([d])

    def enact_catalogue(self, sim, entry_id: str) -> None:
        """An executive measure of the government agent: the catalogue entry effects are put on the register at once (by policy:<id>)."""
        from ..world.catalogue import Catalogue
        e = Catalogue.load().by_id[entry_id]
        label = sim.state.label
        effs = [{**f, **self._rel_base(sim, f, label), "due": ac.effect_label(label, e.get("commence"), f.get("at")), "state": "scheduled"} for f in ac.effects_of(e)]
        self.register.append({"id": entry_id, "title": e.get("title"), "handled": label, "effects": effs, "cost": dict(e.get("cost") or {}), "by": f"policy:{entry_id}"})

    @staticmethod
    def _rel_base(sim, f: dict, label: str) -> dict:
        """V3-397 (A12): a catalogue transplant tax Act states the real law's rate (the General Sales Tax Act's 3%, from a 2% base). With lever `leg.tax.relative` the effect is
        carried relative to the law in force: the model rate at the due month times value / base (`leg.tax.base_map` names the base the figure assumed). Only effects that come from
        the catalogue get the base; a steer's pinned bill states its own number in the model's units."""
        if "leg.tax.relative" not in sim.levers.t or float(sim.levers.at("leg.tax.relative", label)) <= 0.0 or f.get("type") != "set_param" or "value" not in f:
            return {}
        base = (sim.levers.at("leg.tax.base_map", label) or {}).get(f.get("param"))
        return {"rel_base": float(base)} if base else {}

    # ------------------------------------------------------------------ the month
    def apply_due(self, sim) -> None:
        """Start of the month (the legacy acts engine's slot, before the month's engines): carry out the effects now due."""
        label = sim.state.label
        due_specs = [s for s in self.pending if str(s.get("introduce") or label) <= label]
        for s in due_specs:
            self.pending.remove(s)
            self._enter(sim, s)
        on = float(sim.levers.at("leg.effects.build.on", label)) > 0.0
        guard = on and float(sim.levers.at("leg.build.guard", label)) > 0.0
        for rec in self.register:
            for f in rec["effects"]:
                if f["state"] != "scheduled" or f["due"] > label:
                    continue
                if guard and f.get("type") != "build" and not f.get("independent"):
                    ob = [g["id"] for g in rec["effects"] if g.get("type") == "build" and not self._carried(sim, g.get("id"), label)]
                    if ob:
                        f["state"] = "skipped: build open"
                        self.log.append(f"{label} {rec['id']}: {f.get('type')} not carried out, build(s) {', '.join(ob)} open")
                        continue
                f["state"] = self._apply(sim, rec, f, label)
        spend = 0.0
        for b in self.bodies:
            yrs = (int(label[:4]) - b["first_year"]) + (int(label[5:7]) - 1) / 12.0
            if yrs < 0:
                continue
            share = min(1.0, (yrs + 1.0 / 12.0) / b["build_up_years"]) if b["type"] == "programme" else 1.0
            spend += b["annual_lakh"] * share / 12.0 + (b["setup_lakh"] / 12.0 if yrs < 1.0 else 0.0)
        sim.state.hist["acts_spend"] = spend + self._oneoff(sim, label, False) + float(sim.state.hist.get("land_hutment_lakh", 0.0)) + float(sim.state.hist.get("edu_heads_lakh", 0.0)) + float(sim.state.hist.get("repat_lakh", 0.0))      # A7: repatriates' grants (last month's); V3-434 (A20): the education core's heads; V3-430 (A22): the Treasury's half of the hutment purchases (last month's)
        sim.state.hist["acts_edu_conv"] = float(sim.state.hist.get("edu_unaided_conv_lakh", 0.0))      # 1965 builds A10 (V3-476): the unaided conversion inside those heads, read by econ_rs_bridge.spending
        sim.state.hist["acts_transfers"] = self._oneoff(sim, label, True)

    @staticmethod
    def _oneoff(sim, label: str, households: bool) -> float:
        """V3-342 (A11): this month's share of the steer's one-off spending items (hist["oneoff_spend"]; lever `spend.steer.on`, off before 1963-01).
        `households` picks the heads paid to households (relief, transfers); the others are purchases and join `acts_spend`."""
        if "spend.steer.on" not in sim.levers.t or float(sim.levers.at("spend.steer.on", label)) <= 0.0:
            return 0.0
        idx = lambda s: int(s[:4]) * 12 + int(s[5:7])
        tot = 0.0
        for it in sim.state.hist.get("oneoff_spend") or []:
            if (it["head"] in ("relief", "transfers")) == households and 0 <= idx(label) - idx(it["from"]) < int(it["months"]):
                tot += float(it["lakh"]) / int(it["months"])
        return tot

    def _apply(self, sim, rec: dict, f: dict, label: str) -> str:
        t = f.get("type")
        if t == "set_param":
            name = f["param"]
            if name not in sim.levers.t:                                              # Milestone 9B: a Rust-engine lever (econ_rs.mode 2) is registered on first use
                from .econ_rs_bridge import ensure_lever
                ensure_lever(sim.levers, name)
            if name not in sim.levers.t:
                if name.startswith("land.") and sim.land is not None:                  # the land core reads its own parameter file overlaid by Acts
                    cur = sim.ext_params.get(name)
                    if "value" not in f:
                        return "failed: delta on a land parameter"
                    sim.ext_params.setdefault(name, []).append((label, f["value"]))
                    return "applied"
                return HELD_NOTE
            cur = sim.levers.at(name, label)
            if "value" in f:
                v = f["value"]
                if f.get("rel_base") and isinstance(cur, (int, float)) and not isinstance(cur, bool):
                    v = cur * float(v) / float(f["rel_base"])                          # V3-397 (A12): relative to the law in force
            elif isinstance(cur, (int, float)) and not isinstance(cur, bool):
                v = cur * (1.0 + float(f["delta"])) if f.get("relative") else cur + float(f["delta"])
            else:
                return "failed: delta on a value that is not a number"
            sim.levers.set(name, v, label)
            return "applied"
        if t in ("institution", "programme"):
            s, a, prior = ac.cost_of({"cost": rec.get("cost"), "prior_fields": []}, f)
            first = int(label[:4]) if label[5:7] == "01" else int(label[:4]) + 1
            self.bodies.append({"type": t, "name": f.get("name"), "act": rec["id"], "setup_lakh": float(s), "annual_lakh": float(a), "first_year": first,
                                "build_up_years": float(f.get("build_up_years", 1) or 1)})
            return "applied"
        if t in ("switch", "build") and float(sim.levers.at("leg.effects.build.on", label)) > 0.0:
            return self._apply_switch_build(sim, rec, f, label)
        return HELD_NOTE                        # switch, build: no v3 owner (leg.effects.build.on 0)

    def _carried(self, sim, bid, label: str) -> bool:
        """V3-246: a build is carried when leg.build.map names it and every lever it sets exists (a land build also needs the land core on)."""
        mp = sim.levers.at("leg.build.map", label) or {}
        if bid not in mp:
            return False
        if str(bid).startswith("B-land") and sim.land is None:
            return False
        return all(lv in sim.levers.t for lv, _ in mp[bid])

    def _apply_switch_build(self, sim, rec: dict, f: dict, label: str) -> str:
        """V3-246: the v3 owner of the switch and build effects of an Act. A switch sets one v3 lever (the effect's `lever`, else `leg.switch.map[link]`) to its
        `value` (1) from the due month; a build runs the lever settings `leg.build.map[id]` names. Neither is ever silent: an unmapped switch is `held`, an
        uncarried build is `open` and goes to the log for the halt card."""
        if f.get("type") == "switch":
            lever = f.get("lever") or (sim.levers.at("leg.switch.map", label) or {}).get(f.get("link"))
            if not lever or lever not in sim.levers.t:
                self.log.append(f"{label} {rec['id']}: switch {f.get('link')} has no v3 lever (held)")
                return HELD_NOTE
            sim.levers.set(lever, f.get("value", 1), label)
            return "applied"
        bid = f.get("id")
        if not self._carried(sim, bid, label):
            self.log.append(f"{label} {rec['id']}: build {bid} open (no v3 mechanism)")
            return "held: build open"
        for lever, val in sim.levers.at("leg.build.map", label)[bid]:
            sim.levers.set(lever, val, label)
        return "applied"

    def _sync_house(self, sim) -> None:
        """One source of seats: after an election or a by-election the House is rebuilt from politics_core members (the legacy _sync_house, A-LG-H1)."""
        pw = getattr(getattr(sim, "politics", None), "pw", None)
        if pw is None:
            return
        house = self.leg.house
        if {sd: (v["pid"], v.get("party")) for sd, v in pw.members.items()} != {mb.seat: (mb.pid, mb.party) for mb in house.members}:
            before = {mb.name: mb.minister for mb in house.members if mb.minister}
            old_gov = set(house.gov)
            pm = house.pm
            house.refresh(pw, self.leg.P, sim.rng("house"))
            house.pm = house.pm or pm
            self.house_syncs = getattr(self, "house_syncs", 0) + 1
            if getattr(self, "ministry_rules", False):                           # V3-74: the legacy ministry rules after an election (steered runs only)
                after = {mb.name for mb in house.members if mb.minister}
                gone = [f"{n} ({p})" for n, p in before.items() if n not in after]
                self.log.append(f"{sim.state.label}: the new House takes its seats: {house.size()} members"
                                + (f"; ministers who lost their seats leave the cabinet: {', '.join(gone)}" if gone else ""))
                from .elections_v3 import formation_at
                if formation_at(sim.state.label)["new_ministry"] and old_gov and set(house.gov) and not (old_gov & set(house.gov)):
                    self._change_ministry(sim, pw, pm, before)
                    if pw.gov.get("type") == "front":                            # 1965 builds F6
                        self._share_portfolios(sim, before)
        if getattr(self, "cabinet", None):                                       # V3-74: the steer's named appointments (legacy A-PO-F1 replace rule)
            self._appoint(sim)

    def _change_ministry(self, sim, pw, old_pm: str, before: dict) -> None:
        """The legacy A-PO-F1 change of government (world/engines/legislature.py _change_ministry): ministers outside the governing parties
        leave; the lead party's leader (or its senior member) is Prime Minister in the old Prime Minister's portfolio."""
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
        if pick is None and lead_m:
            reg = pw.reg.set_index("pid") if pw is not None else None

            def terms(m):
                try:
                    return int(reg.loc[m.pid].get("terms") or 0) if reg is not None and m.pid in reg.index else 0
                except Exception:
                    return 0
            pick = sorted(lead_m, key=lambda m: (-terms(m), m.pid))[0]
        if pick is not None:
            for mb in house.members:
                if mb.minister == pm_port:
                    mb.minister = ""
            pick.minister, house.pm = pm_port, pick.name
            self.log.append(f"{sim.state.label}: {old_pm or 'the Prime Minister'}'s ministry resigns; {pick.name} ({lead}, {pick.seat}) is Prime Minister")

    def _share_portfolios(self, sim, before: dict) -> None:
        """1965 builds F6 (V3-466): a front's ministry shares the outgoing cabinet's portfolios among its partners by seats (largest remainder, at least one each);
        the lead party's leader is already Prime Minister. Each partner's ministers are its members in House order."""
        from ..politics import systems
        house = self.leg.house
        ports = sorted({p for p in before.values() if p and not p.startswith("Prime Minister")})
        pool = {k: [m for m in house.sitting() if m.party == k and not m.minister and not m.speaker] for k in house.gov}
        pool = {k: v for k, v in pool.items() if v}
        if not pool or not ports:
            return
        seats = {k: sum(1 for m in house.sitting() if m.party == k) for k in pool}
        quota = systems.largest_remainder({k: float(v) for k, v in seats.items()}, len(ports))
        for k in sorted(pool, key=lambda k: seats[k]):
            if quota.get(k, 0) == 0:
                big = max(quota, key=quota.get)
                if quota[big] > 1:
                    quota[big], quota[k] = quota[big] - 1, 1
        order = [k for k in sorted(pool, key=lambda k: -seats[k]) for _ in range(quota.get(k, 0))]
        for port, k in zip(ports, order):
            if not pool[k]:
                continue
            mb = pool[k].pop(0)
            mb.minister = port
            self.log.append(f"{sim.state.label}: {mb.name} ({mb.party}, {mb.seat}) takes office as minister for {port} in the front ministry")

    def _appoint(self, sim) -> None:
        """The steer's `cabinet` entries ({name, portfolio, from}), with the legacy replace rule in their month: the member must sit and belong to
        a governing party; a portfolio already held is left alone after the entry's month. Names that did not win a seat are skipped (logged once)."""
        house, label = self.leg.house, sim.state.label
        for a in self.cabinet:
            rep = a["from"] == label
            if a["from"] > label or (any(mb.minister == a["portfolio"] for mb in house.members) and not rep):
                continue
            mb = next((x for x in house.members if x.name == a["name"] and (not x.minister or rep)), None)
            if mb is None:
                if rep:
                    self.cabinet_skipped.append({"name": a["name"], "portfolio": a["portfolio"], "why": "not a sitting member of the v3 House"})
                continue
            if house.gov and mb.party not in house.gov:
                if rep:
                    self.cabinet_skipped.append({"name": a["name"], "portfolio": a["portfolio"], "why": f"sits for {mb.party}, not a governing party"})
                continue
            if mb.minister == a["portfolio"]:
                continue
            for x in house.members:
                if x.minister == a["portfolio"]:
                    x.minister = ""
            mb.minister = a["portfolio"]
            self.log.append(f"{label}: {mb.name} ({mb.party}, {mb.seat}) is sworn in as minister for {a['portfolio']}")

    def _senate_renewal(self, sim) -> None:
        """V3-322 (1962 build P2, A4/C7): in a month in which senators' terms end (the half renewals every three years: 1962-03 for the 1956 half), the
        retiring half is elected by single transferable vote (legislature.senate.hold_election, as the World's engine did) with `bar_held`: a senator who keeps
        his seat is never named to a second one (the 1959 renewal seated four people twice)."""
        sen = getattr(self.leg, "senate", None)
        label = sim.state.label
        pw = getattr(getattr(sim, "politics", None), "pw", None)
        if sen is None or pw is None or not any(m["term_end"] == label[:7] for m in sen["members"]):
            return
        from ..legislature import senate as SEN
        over = None
        split = (sim.L("leg.senate.census_split") if "leg.senate.census_split" in sim.levers.t else None) or {}
        if split:                                                                    # V3-430 (A22): the 1961-census split named by the lever (Travancore 16, Cochin 4, Malabar 12, Canara 3)
            from . import senate_apportion as SA
            iso = label[:7]
            kept = {d: sum(1 for x in sen["members"] if x["division"] == d and x["term_end"] > iso) for d in SA.DIVS}
            retiring = sum(1 for x in sen["members"] if x["division"] in SA.DIVS and x["term_end"] <= iso)
            target = {d: int(split[d]) for d in SA.DIVS}
            over = SA.transition(target, kept, retiring)
            sim.state.hist.setdefault("senate_apportion", []).append({"label": label, "pops": None, "target": target, "kept": kept, "elected": over, "source": "census_split"})
            self.log.append(f"{label}: the Senate's elected seats follow the 1961-census split: {', '.join(f'{d.capitalize()} {target[d]}' for d in SA.DIVS)}")
        elif "leg.senate.reapportion" in sim.levers.t and float(sim.L("leg.senate.reapportion")) > 0.0:         # V3-344 (A16): the census split, at this renewal
            from . import senate_apportion as SA
            iso = label[:7]
            kept = {d: sum(1 for x in sen["members"] if x["division"] == d and x["term_end"] > iso) for d in SA.DIVS}
            retiring = sum(1 for x in sen["members"] if x["division"] in SA.DIVS and x["term_end"] <= iso)
            pops = SA.division_pops(sim)
            target = SA.largest_remainder(pops, int(sum(kept.values()) + retiring))
            over = SA.transition(target, kept, retiring)
            sim.state.hist.setdefault("senate_apportion", []).append({"label": label, "pops": pops, "target": target, "kept": kept, "elected": over})
            self.log.append(f"{label}: the Senate's elected seats are reapportioned on the census: {', '.join(f'{d.capitalize()} {target[d]}' for d in SA.DIVS)}")
        evs = SEN.hold_election(self.leg, pw, int(label[:4]), int(label[5:7]), sim.rng("senate"), False, bar_held=True, seats_override=over)
        for e in evs:
            self.log.append(f"{label}: {e['text']}")
        pids = [m.get("pid") for m in self.leg.senate["members"]]
        sim.state.hist.setdefault("senate_renewals", []).append({"label": label, "members": len(pids), "duplicates": len(pids) - len(set(pids))})

    def step(self, sim) -> None:
        """End of the month: the kernel sits (sessions on its own calendar); a bill that has become an Act is registered with its effects."""
        s, h, m = sim.state, sim.state.hist, sim.m
        y, mo = int(s.label[:4]), int(s.label[5:7])
        self._sync_house(sim)
        if float(sim.L("leg.vacancy.on")) > 0:                                   # V3-321: dead flags, vacant portfolios, a dead Speaker (from 1962-01)
            from . import vacancy_v3
            vacancy_v3.house_vacancies(sim, self)
        if float(sim.L("leg.senate.renew.on")) > 0:                              # V3-322: the Senate's half renewal, no person in two seats (from 1962-01)
            self._senate_renewal(sim)
        if m.get("approval") is not None:
            self.leg.house.approval = float(m["approval"])
            self.leg.house.unrest = float(m.get("unrest", self.leg.house.unrest))
        fy = h.get("fy") or []
        if mo == 1 and len(fy) >= 12 and str(y) not in self.leg.fiscal:
            self.leg.set_fiscal(y, {"label": str(y), "unit": "lakh", "revenue": round(sum(x[0] for x in fy[-12:])), "expenditure": round(sum(x[1] for x in fy[-12:]))})
        if float(sim.L("leg.const.two_thirds")) > 0:                             # V3-323: amendments of the Constitution need two thirds of the Assembly (from 1962-01)
            self.leg.v3_rules = {"two_thirds": True, "two_thirds_share": float(sim.L("leg.const.two_thirds_share")),
                                 "consensus_max": float(sim.L("leg.consensus.max_controversy"))}
        else:
            self.leg.__dict__.pop("v3_rules", None)
        self.leg.v3_act_titles = "leg.act_titles.on" in sim.levers.t and float(sim.L("leg.act_titles.on")) > 0.0        # V3-410 (A28)
        self.leg.v3_flag_pmb = "gov.flag_only" in sim.levers.t and float(sim.L("gov.flag_only")) > 0.0     # V3-395 (A27)
        from . import strain_core                                                  # V3-432 (A33): grievances, revolt and no-confidence risk, the strain halt (strain.on, from 1964-01)
        strain_core.apply(sim, self.leg)
        self.leg.step((y, mo), sim.rng("legislature"), [])
        for pf in self.leg.__dict__.pop("pmb_flags", []):                         # the Government's adoption of a private member's bill is a flag, not an act
            h.setdefault("gov_flags", []).append({"id": pf["key"], "title": pf["title"], "month": s.label, "kind": "pmb", "status": "open", "salience": None,
                "reason": f"the Government's line on the private member's bill ({pf['sponsor']}, {pf.get('party')}) is aye and the adoption draw came up; it stays introduced until adopted",
                "effects": [], "spec": {}})
        for a in self.leg.acts:
            if a.get("v3_posted"):
                continue
            b = self.leg.bills.get(a["bill"])
            inl = self.inline.get(a["bill"]) if b is not None else None
            if inl is None:
                continue
            a["v3_posted"] = True
            effs = []
            for f in inl["effects"]:
                due = ac.effect_label(s.label, inl["commence"], f.get("at"))
                effs.append({**f, **(self._rel_base(sim, f, s.label) if inl.get("catalogue") else {}), "due": due, "state": "scheduled"})
            self.register.append({"id": inl["id"], "title": inl["title"], "handled": s.label, "effects": effs, "cost": {}, "by": f"act:{inl['id']}"})
        h["leg_status"] = {k: self.leg.bills[k].status for k in self.inline if k in self.leg.bills}
