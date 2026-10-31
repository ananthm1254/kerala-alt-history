"""The government agent (T-0069, D5 sections 4-5): chooses policies from the catalogue, writes the July budget, runs the
bill flow, flags forks. Off before 1952-01 (world_modes.yaml); approved canon is untouched.

Passes (phase `decide`): the executive pass every month (at most 2 adoptions), the legislative pass in the agenda months
(at most k bills), the budget pass in July. Every choice is a logged draw with its top five alternatives.

Bill flow (G01/G02): a chosen act becomes a `bill_introduced` bus item and sits in this engine's queue for its lead time;
it then passes or fails on the coalition's seat share (A-GV10). BLOCKED: the real Legislature object (legislature
engine) does not take outside Bills yet, so the passage model here is the stand-in; the interface is the two bus items.
On passage the engine emits `act_passed` with the instrument; `params` (handles act_passed and policy_adopted) sets the
values with `by: act:<id>` or `by: policy:<id>` the next month. Executive and money measures go straight to `policy_adopted`.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from ..catalogue import Catalogue
from ..contract import BaseEngine, Result, Tick
from ..events import make_event
from ..kits import agent as ag

ACT_KINDS = ("act",)


class Government(BaseEngine):
    key = "government"
    cadence = frozenset({"M"})
    phase = "decide"
    reads = ("~politics.approval", "~politics.unrest", "~agriculture.food", "~econ.budget", "~community.pressure", "~foreign.relations",
             "~capacity_state.index", "~identity.pressure")
    writes = ("government.choices", "government.budget", "government.forks", "government.ledger_rows", "government.state")
    stop_on_fork = True       # a critical fork halts the run (D5 9); tests and smoke runs may turn it off

    def __init__(self) -> None:
        self.cfg = ag.load_config()
        self.policies = ag.load_politics_policies()
        self.cat: Catalogue | None = None
        self.in_force: list[str] = []
        self.bills: list[dict] = []
        self.s0: list[float] = [0.0] * len(ag.AXES)
        self.bias: dict = {}
        self.ledger_rows: list[dict] = []
        self.family = self.cfg["default_family"]
        self.adopted_at: dict[str, str] = {}

    # ------------------------------------------------------------------ helpers
    def _cat(self) -> Catalogue:
        if self.cat is None:
            self.cat = Catalogue.load()
        return self.cat

    def _get(self, world, path, default=None):
        try:
            v = world.get(path, self.key)
        except KeyError:
            return default
        return default if v is None else v

    def _coalition(self, world) -> tuple[list[dict], dict]:
        """Governing parties with positions and seat shares; and the partners' shares for the veto term."""
        pol = world.by_key.get("politics")
        pw = getattr(pol, "pw", None)
        leg = world.by_key.get("legislature")
        house = getattr(getattr(leg, "leg", None), "house", None)
        if pw is None:
            return [], {}
        seats: dict[str, int] = {}
        for mb in getattr(house, "members", []) or []:
            seats[mb.party] = seats.get(mb.party, 0) + 1
        total = max(1, sum(seats.values()))
        gov = [p for p in pw.parties if p.in_gov and p.active and p.pos is not None]
        out, partners = [], {}
        for p in gov:
            share = seats.get(p.key, 0) / total if seats else 1.0 / max(1, len(gov))
            out.append({"key": p.key, "pos": [float(x) for x in p.pos], "seat_share": share})
        if gov:
            lead = max(gov, key=lambda p: seats.get(p.key, 0))
            self.family = ag.family_of(lead.name, self.cfg)
            partners = {c["key"]: c["seat_share"] for c in out if c["key"] != lead.key}
        if not any(self.s0) and getattr(pw, "X", None) is not None:
            try:
                self.s0 = [float(x) for x in np.nanmean(np.asarray(pw.X, float).reshape(-1, len(ag.AXES)), axis=0)]
            except Exception:
                pass
        return out, partners

    def _context(self, world, tick) -> dict:
        food = self._get(world, "~agriculture.food", {}) or {}
        bud = self._get(world, "~econ.budget", {}) or {}
        coalition, partners = self._coalition(world)
        room = None
        if bud.get("revenue") is not None and bud.get("expenditure") is not None:
            room = float(bud["revenue"]) - float(bud["expenditure"])
        return {
            "s0": dict(zip(ag.AXES, self.s0)), "coalition": coalition, "partners": partners,
            "fiscal_room_lakh": room, "food_stock_months": food.get("stock_months"),
            "unrest": self._get(world, "~politics.unrest"), "bias": self.bias,
            "reserve_cover_months": None, "movements": self._movements(world), "relations": self._get(world, "~foreign.relations", {}) or {},
            "allied_orgs": self._allied_orgs(world), "minister_trait": {}, "identity": self._get(world, "~identity.pressure", {}) or {},
        }

    def _org_cfg(self) -> dict:
        if not hasattr(self, "_orgs"):
            from .community import config as ccfg
            self._orgs = ccfg()["orgs"]
        return self._orgs

    def _movements(self, world) -> dict:
        """G05: the organisations' mobilisation, as issue -> strength, for the press term."""
        pr = self._get(world, "~community.pressure", {}) or {}
        out: dict = {}
        for org, v in pr.items():
            o = self._org_cfg().get(org)
            if o:
                out[o["issue"]] = out.get(o["issue"], 0.0) + float(v) * float(o["membership"])
        return out

    def _allied_orgs(self, world) -> list:
        return [org for org, o in self._org_cfg().items() if o["ally"].lower() == self.family]

    def _score(self, ids: list[str], ctx) -> list[tuple[str, float]]:
        w = ag.weights_for(self.family, self.cfg)
        return [(i, ag.utility(self._cat().get(i), ctx, w, self.cfg, self.policies)[0]) for i in ids]

    def _available(self, tick, kinds=None, exclude_kinds=None) -> list[str]:
        ids = self._cat().available(tick.label, set(self.in_force))
        out = []
        for i in ids:
            k = self._cat().get(i).get("kind")
            if kinds is not None and k not in kinds:
                continue
            if exclude_kinds is not None and k in exclude_kinds:
                continue
            if any(b["id"] == i for b in self.bills):
                continue
            if self._cat().get(i).get("origin") in self.cfg.get("executive_exclude_origins", []):
                continue
            out.append(i)
        return out

    def _log_pick(self, tick, pick, entry, terms_ctx, label_kind) -> tuple[dict, dict | None]:
        fork = ag.fork_flag(pick, entry, self.cfg)
        rec = {"label": tick.label, "pass": label_kind, **pick, "importance": entry.get("importance"),
               "fork": bool(fork)}
        return rec, fork

    def _draw(self, tick, pick) -> dict:
        return {"engine": self.key, "label": tick.label, "what": f"choice {pick['id']}", "p": pick["prob"],
                "alternatives": pick["alternatives"], "value": pick["id"]}

    # ------------------------------------------------------------------ passes
    def _executive(self, world, tick, rng, res, choices, forks) -> None:
        ids = self._available(tick, exclude_kinds=ACT_KINDS)
        if not ids:
            return
        scored = self._score(ids, self._context(world, tick))
        for pick in ag.choose(scored, int(self.cfg["capacity"]["executive_per_month"]), float(self.cfg["choice"]["temperature"]),
                              int(self.cfg["choice"]["top_n"]), rng):
            if pick["score"] <= 0:       # A-GV14: a measure with no net gain is not adopted
                continue
            self._adopt(tick, pick["id"], res, kind_event="policy_adopted")
            e = self._cat().get(pick["id"])
            rec, fork = self._log_pick(tick, pick, e, None, "executive")
            choices.append(rec)
            res.draws.append(self._draw(tick, pick))
            if fork:
                forks.append(fork)

    def _legislative(self, world, tick, rng, res, choices, forks) -> None:
        ids = self._available(tick, kinds=ACT_KINDS)
        if not ids:
            return
        scored = self._score(ids, self._context(world, tick))
        for pick in ag.choose(scored, int(self.cfg["capacity"]["bills_per_session"]), float(self.cfg["choice"]["temperature"]),
                              int(self.cfg["choice"]["top_n"]), rng):
            if pick["score"] <= 0:
                continue
            e = self._cat().get(pick["id"])
            lead = int(((e.get("cost") or {}).get("lead_months") or {}).get("draft", self.cfg["bills"]["lead_months_default"])
                       if isinstance((e.get("cost") or {}).get("lead_months"), dict) else self.cfg["bills"]["lead_months_default"])
            idx = (self._get(world, "~capacity_state.index", {}) or {}).get(e.get("domain"))
            if idx:
                from .capacity_state import scale_lead           # G-10: low state capacity lengthens the draft and implementation lead
                lead = scale_lead(lead, idx)
            y, m = tick.year, tick.month + lead
            y, m = y + (m - 1) // 12, (m - 1) % 12 + 1
            self.bills.append({"id": pick["id"], "introduced": tick.label, "earliest": f"{y}-{m:02d}"})
            res.bus.append(make_event("bill_introduced", self.key, tick, size={"clauses": 1 + len(e.get("instrument") or [])},
                                      policy=pick["id"], title=e.get("title")))
            rec, fork = self._log_pick(tick, pick, e, None, "legislative")
            choices.append(rec)
            res.draws.append(self._draw(tick, pick))
            if fork:
                forks.append(fork)

    def _seat_share(self, world) -> float:
        coalition, _ = self._coalition(world)
        s = sum(c["seat_share"] for c in coalition)
        return s if s > 0 else float(self.cfg["bills"]["coalition_seats_prior"])

    def _bill_votes(self, world, tick, rng, res, choices) -> None:
        keep = []
        for b in self.bills:
            if b["earliest"] > tick.label:
                keep.append(b)
                continue
            e = self._cat().get(b["id"])
            share = self._seat_share(world)
            ctrl = float(e["controversy"]) if e.get("controversy") is not None else float(self.cfg["default_controversy"])
            p = float(np.clip(share * (1.0 - 0.5 * ctrl) + 0.35, self.cfg["bills"]["support_floor"], 0.98))
            passed = bool(rng.random() < p)
            house = 160
            vf = int(round(house * p)) if passed else int(round(house * p * 0.6))
            res.draws.append({"engine": self.key, "label": tick.label, "what": f"passage {b['id']}", "p": round(p, 4), "value": passed})
            if passed:
                self._adopt(tick, b["id"], res, kind_event="act_passed", votes=(vf, house - vf))
            choices.append({"label": tick.label, "pass": "vote", "id": b["id"], "passed": passed, "prob": round(p, 4)})
        self.bills = keep

    def _adopt(self, tick, entry_id, res, kind_event, votes=None) -> None:
        e = self._cat().get(entry_id)
        self.in_force.append(entry_id)
        self.adopted_at[entry_id] = tick.label
        instrument = [i for i in (e.get("instrument") or []) if isinstance(i, dict) and i.get("param")]
        decl = [n for n in (e.get("new_params") or []) if isinstance(n, dict)]
        cost = e.get("cost") or {}
        if kind_event == "act_passed":
            vf, va = votes
            ev = make_event("act_passed", self.key, tick, size={"votes_for": vf, "votes_against": va}, policy=entry_id,
                            title=e.get("title"), instrument=instrument, new_params=decl, politics=e.get("politics"))
        else:
            ev = make_event("policy_adopted", self.key, tick, size={"budget_lakh": float(cost.get("setup_lakh") or 0.0) + float(cost.get("annual_lakh") or 0.0)},
                            policy=entry_id, title=e.get("title"), instrument=instrument, new_params=decl, politics=e.get("politics"))
        res.bus.append(ev)
        shift = e.get("shift") or {}
        for a, v in shift.items():
            if a in ag.AXES:
                self.s0[ag.AXES.index(a)] += float(v)

    def _budget(self, world, tick, rng, res) -> dict | None:
        """D5 section 5, steps 1-3 and 5 (step 4, tax measures, scores the family entries when room is negative).
        The document is published as government.budget and as ledger rows; econ reads it only when budget.wire_econ."""
        bud = self._get(world, "~econ.budget", {}) or {}
        heads = bud.get("heads")
        if not heads:
            return None
        b = self.cfg["budget"]
        revenue, spending = float(bud.get("revenue", 0.0)), float(bud.get("expenditure", sum(heads.values())))
        gdp = revenue / 0.07            # A-GV15 (weak): revenue is about 7% of output in 1948 (timeline/1948/_year.md); no GDP channel is read yet
        room = ag.envelope(revenue, spending, gdp, float(b["deficit_gdp"]))
        need = {h: v for h, v in heads.items()}
        prio = (b.get("family_priority") or {}).get(self.family, {})
        delta = ag.allocate(room, {h: float(v) for h, v in heads.items()}, need, prio, float(b["step_lakh"]), float(b["diminishing"]), float(b["cut_cap"]))
        doc = {"year": tick.year, "label": tick.label, "family": self.family, "envelope_lakh": round(room, 2),
               "heads": {h: round(float(heads[h]) + delta[h], 2) for h in heads}, "delta": {h: d for h, d in delta.items() if d},
               "revenue_lakh": revenue, "by": f"budget:{tick.year}"}
        doc["spending_lakh"] = round(sum(doc["heads"].values()), 2)
        doc["deficit_lakh"] = round(doc["spending_lakh"] - revenue, 2)
        rows = [{"id": f"GB-{tick.year}-{n:02d}", "year": tick.year + 1 if tick.month >= 7 else tick.year, "kind": "add_to_head", "head": h,
                 "lakh": d, "title": f"Budget {tick.year}: {h}", "source": f"budget:{tick.year}"} for n, (h, d) in enumerate(sorted(doc["delta"].items()), 1)]
        self.ledger_rows = rows
        res.bus.append(make_event("policy_adopted", self.key, tick, size={"budget_lakh": round(sum(max(0.0, d) for d in delta.values()), 2)},
                                  policy=f"budget:{tick.year}", title=f"Budget {tick.year}", instrument=[], new_params=[], politics=None))
        return doc

    # ------------------------------------------------------------------ the engine
    def init(self, world, tick: Tick) -> None:
        world.put("government.budget", {}, self.key)
        world.put("government.choices", [], self.key)
        world.put("government.forks", [], self.key)
        world.put("government.ledger_rows", [], self.key)
        world.put("government.state", {"in_force": 0, "bills": 0, "family": self.family}, self.key)

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()      # off in the approved years: nothing to import

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        res = Result()
        if tick.label < self.cfg["active_from"]:
            return res
        if not self.in_force:
            self.in_force = sorted(self._cat().in_force(tick.label))
        choices: list[dict] = []
        forks: list[dict] = []
        self._bill_votes(world, tick, rng, res, choices)
        self._executive(world, tick, rng, res, choices, forks)
        if tick.month in self.cfg["passes"]["legislative_months"]:
            self._legislative(world, tick, rng, res, choices, forks)
        doc = None
        if tick.month == int(self.cfg["passes"]["budget_month"]):
            doc = self._budget(world, tick, rng, res)
        world.put("government.choices", choices, self.key)
        world.put("government.forks", forks, self.key)
        world.put("government.ledger_rows", list(self.ledger_rows), self.key)
        if doc is not None:
            world.put("government.budget", doc, self.key)
        world.put("government.state", {"in_force": len(self.in_force), "bills": len(self.bills), "family": self.family}, self.key)
        for f in forks:
            res.proposals.append({"engine": self.key, "kind": "fork", "label": tick.label, **f})
            if f["stop"] and self.stop_on_fork and not getattr(world, "halt", None):
                world.halt = {"label": tick.label, "engine": self.key, "reason": f"fork: {f['id']} ({'; '.join(f['reasons'])})"}
        res.indicators = {"gov_adopted": sum(1 for c in choices if c["pass"] == "executive"),
                          "gov_bills_in": sum(1 for c in choices if c["pass"] == "legislative"),
                          "gov_acts_passed": sum(1 for c in choices if c["pass"] == "vote" and c["passed"]),
                          "gov_forks": len(forks), "gov_in_force": len(self.in_force)}
        res.assumptions = ["A-GV1", "A-GV2", "A-GV10", "A-GV11"]
        return res

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "government.json").write_text(json.dumps({"in_force": self.in_force, "bills": self.bills, "s0": self.s0,
                                                            "bias": self.bias, "ledger_rows": self.ledger_rows, "family": self.family, "adopted_at": self.adopted_at}), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "government.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.in_force, self.bills, self.s0 = d["in_force"], d["bills"], d["s0"]
            self.bias, self.ledger_rows, self.family = d["bias"], d["ledger_rows"], d["family"]
            self.adopted_at = d.get("adopted_at", {})
