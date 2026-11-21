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
from .. import entities
from ..contract import BaseEngine, Result, Tick
from ..events import make_event
from ..kits import agent as ag
from ..kits import plan as plan_kit

ACT_KINDS = ("act",)


def _months(label: str) -> int:
    return int(label[:4]) * 12 + int(label[5:]) - 1


def _add(label: str, n: int) -> str:
    m = _months(label) + n
    return f"{m // 12}-{m % 12 + 1:02d}"


RATION_HEAD = "Ration subsidy (new)"     # T-0078 item 4 / A-RT8: the ration's budget head in econ's ledger
RECAP_HEAD = "Development Fund industry recapitalisation (new)"
GRANT_HEAD = "Grants to village panchayats (land revenue share, new)"   # A1 (A-LBD-23b): the grant of Act 12 of 1959   # A-GV31: a one-off, as the ration head under A-RT8


def _add_months(label: str, n: int) -> str:
    """'YYYY-MM' plus n months."""
    t = int(label[:4]) * 12 + int(label[5:7]) - 1 + n
    return f"{t // 12:04d}-{t % 12 + 1:02d}"


class Government(BaseEngine):
    key = "government"
    cadence = frozenset({"M"})
    phase = "decide"
    reads = ("~econ.year", "~ledger.balances", "~politics.approval", "~politics.unrest", "~agriculture.food", "~econ.budget", "~abkari.month", "~community.pressure", "~foreign.relations", "~rbk.sheet", "~money.month", "~agriculture.ration", "~disasters.ledger", "~development.month",
             "~capacity_state.index", "~identity.pressure", "~labour.month", "~firms_agent.stock", "~development.power", "~society.literacy", "~development.education")
    writes = ("government.choices", "government.budget", "government.forks", "government.ledger_rows", "government.state", "government.recap", "government.plan", "government.local_grant")
    posts = ("loan", "repay", "interest:market_loans", "interest:ways_means", "interest:external_debt", "import")                 # L-1: treasury financing (loan, instrument gov_debt_dom)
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
        self._passed_now: list[str] = []
        self.ministry_sig: tuple | None = None
        self.last_election: int | None = None
        self.ministry_changes = 0
        self.platforms: dict[str, list[str]] = {}
        self.pending_exec: list[dict] = []
        self.financing: dict = {}
        self.mkt: dict = {"stock": 0.0, "interest_annual": 0.0}       # T-0078 item 3: the rupee market-loan stock and its yearly interest
        self.wm: dict = {"stock": 0.0}                                  # the RBK ways-and-means advance outstanding
        self.ext: dict = {"stock": 0.0, "interest_annual": 0.0}       # D21 F3 (A-PF-P6): external Plan credits outstanding (concessional)
        self.plan_credit_draw = 0.0                                      # the July budget's Plan credit for the coming year (A-PF-P6)
        self.equalisation_account_lakh: float = 0.0                     # T-0081 C2: food price-equalisation account stock
        self.plan: dict | None = None          # T-0079 J3: the five-year plan (None until the Planning Board is in force and a budget is passed)
        self.credits: dict = {}                 # A9 (A-PF-P6b): signed foreign credits and their draws (steer `credits`)
        self.recap_done: list[str] = []
        self.bank_failed_at: str | None = None
        self.tax_rows: list[dict] = []          # T-0068b: add_to_revenue rows from tax-param changes (persist; ids unique)
        self.salience: dict[str, float] = {}    # T-0076 item 2: the issue-salience stock (A-GV25)
        self.salience_inputs: dict = {}
        self.strike_hist: list[int] = []        # T-0076: 1 for each month labour reported a strike (the strikes_12m channel)
        self._param_names: list[str] | None = None
        self._ch: dict = {}
        self.lbgrant: dict = {"paid_lakh": 0.0, "supp": []}   # A1 (A-LBD-23b): the land-revenue grant paid to the village panchayats, and the supplementary years

    # ------------------------------------------------------------------ helpers
    def _cat(self) -> Catalogue:
        if self.cat is None:
            self.cat = Catalogue.load()
        return self.cat

    def _get(self, world, path, default=None):
        try:
            v = world.get(path, self.key)
        except KeyError:
            v = None
            if path.startswith("~"):      # a World loaded mid-run has no lag store: the held value of a later-phase owner is last month's
                try:
                    v = world.get(path[1:], self.key)
                except KeyError:
                    v = None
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
            out.append({"key": p.key, "pos": [round(float(x), 4) for x in p.pos], "seat_share": share})   # 4 dp: a saved politics world stores positions rounded
        if gov:
            lead = max(gov, key=lambda p: seats.get(p.key, 0))
            self.family = ag.family_of(lead.name, self.cfg)
            partners = {c["key"]: c["seat_share"] for c in out if c["key"] != lead.key}
        if not any(self.s0) and getattr(pw, "X", None) is not None:
            try:
                self.s0 = [round(float(x), 4) for x in np.nanmean(np.asarray(pw.X, float).reshape(-1, len(ag.AXES)), axis=0)]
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
            "reserve_cover_months": (self._get(world, "~rbk.sheet", {}) or {}).get("cover_months"),
            "disaster_damage": self._damage(world, tick), "movements": self._movements(world), "relations": self._get(world, "~foreign.relations", {}) or {},
            "allied_orgs": self._allied_orgs(world), "minister_trait": {}, "identity": self._get(world, "~identity.pressure", {}) or {},
        }

    def _damage(self, world, tick) -> float:
        """F-1: this year's and next year's flood repair entries (disasters.ledger, Rs lakh) over the norm, capped at 1."""
        led = self._get(world, "~disasters.ledger", []) or []
        lakh = sum(float(e.get("lakh", 0.0)) for e in led if int(e.get("year", 0)) in (tick.year, tick.year + 1))
        return min(1.0, lakh / float(self.cfg["crisis_extra"]["disaster_norm_lakh"]))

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

    # ------------------------------------------------------------------ T-0076: the problem channels for `when` and the salience stock
    def _param_when_names(self) -> list[str]:
        if self._param_names is None:
            from ..catalogue import when_names
            names = set()
            for e in self._cat().entries:
                w = (e.get("available") or {}).get("when")
                if w:
                    names.update(n for n in when_names(w) if n.startswith("param."))
            self._param_names = sorted(names)
        return self._param_names

    def _channels(self, world, tick) -> dict:
        """Named numeric channels that a catalogue `when` may read (T-0076 item 1; logged in ENGINES.md as A-GV29). A channel with no reader value is left out, so a
        condition on it is false. g_<issue> and m_<issue>: the politics world's mean grievance and its active movements' size x radicalism; unrest;
        food_stock_months; cpi_rise_12m; strikes_12m; unemployment; agri_real_wage (the agricultural wage index over the CPI); tenant_share (the tenants' share of
        the electorate, a level); literacy; edu_spend_lakh; power_shortfall; reserve_cover_months; deficit_share (the baseline budget's gap over revenue);
        firms_<sector> (firm count over its 1952 count); density_<unit> and militancy_<unit>, union_organised (labour units); org_<id> (a community organisation's
        pressure); salience_<issue>; disaster_damage; bank_failed_recently; param.<name> (a param's value at the label, absent if it is not set)."""
        out: dict = {"year": tick.year}           # 2026-11-03: lets a `when` follow a dated outside event (e.g. Mandal, 1990)
        pw = getattr(world.by_key.get("politics"), "pw", None)
        if pw is not None and getattr(pw, "E", None) is not None and getattr(pw, "griev", None):
            W = pw.E.W
            tot = max(float(W.sum()), 1e-9)
            for i in pw.griev:
                out[f"g_{i}"] = float((pw.griev[i] * W).sum() / tot)
                out[f"m_{i}"] = sum(float(m.national(W)) * float(m.radicalism) for m in pw.movements if m.active and m.issue == i)
            out["tenant_share"] = float(W.sum(axis=(0, 1, 3))[1] / tot)
        from . import land as _ld                             # K1 (D26 3.3): tenure channels for the catalogue's `when`, while land.links.channels is live
        _lm = _ld.read(world, tick.label, "channels")
        for k, v in ((_lm or {}).get("channels") or {}).items():
            if v is not None and k != "tenant_share":
                out[k] = float(v)
        cv = getattr(pw, "covert", None)
        if cv:                                                            # T-0079 J2 (A-J2j): public exposures of covert funding in the last 36 months
            out["covert_exposed_36m"] = float(sum(1 for e in cv["exposures"] if e["label"] >= _add(tick.label, -36)))
        u = self._get(world, "~politics.unrest")
        if u is not None:
            out["unrest"] = float(u)
        food = (self._get(world, "~agriculture.food", {}) or {}).get("stock_months")
        if food is not None:
            out["food_stock_months"] = float(food)
        prem = (self._get(world, "~agriculture.food", {}) or {}).get("open_market_premium")
        if prem is not None:                                              # T-0089 G4 (A-GV33): the rice open-market premium, for the PL 480 entry
            out["rice_open_market_premium"] = float(prem)
        lab = self._get(world, "~labour.month", {}) or {}
        if lab.get("active"):
            out["unemployment"] = float(lab["unemployment_rate"])
            if lab.get("cpi_rel"):
                out["agri_real_wage"] = float(lab["agri_wage_index"]) / float(lab["cpi_rel"])
            out["strikes_12m"] = float(sum(self.strike_hist[-12:]))
            lb = world.by_key.get("labour")
            if lb is not None and getattr(lb, "units", None):
                org = 0.0
                for n, uc in lb.cfg["units"].items():
                    out[f"density_{n}"] = float(uc["density"])
                    out[f"militancy_{n}"] = float(lb.units[n]["mil"])
                    org += float(uc["density"]) * float(uc["share"])
                out["union_organised"] = org / len(lb.cfg["units"])
                cpi_now = (self._get(world, "~money.month", {}) or {}).get("cpi_kerala")
                then = lb._cpi_at(_add(tick.label, -12))
                if cpi_now and then:
                    out["cpi_rise_12m"] = float(cpi_now) / float(then) - 1.0
        lit = self._get(world, "~society.literacy")
        if lit is not None:
            out["literacy"] = float(lit)
        out["edu_spend_lakh"] = float((self._get(world, "~development.education", {}) or {}).get("spend_lakh", 0.0))
        ps = (self._get(world, "~development.power", {}) or {}).get("shortfall")
        from . import infra as _if                          # D33: I1's shortfall while infra.links.power is live
        _ip = _if.read(world, tick.label, "power", "infra.power")
        if _ip:
            ps = _ip.get("shortfall")
        if ps is not None:
            out["power_shortfall"] = float(ps)
        rc = (self._get(world, "~rbk.sheet", {}) or {}).get("cover_months")
        if rc is not None:
            out["reserve_cover_months"] = float(rc)
        bud = self._get(world, "~econ.budget", {}) or {}
        if bud.get("revenue") and bud.get("expenditure") is not None:
            out["deficit_share"] = (float(bud["expenditure"]) - float(bud["revenue"])) / float(bud["revenue"])
        stock = self._get(world, "~firms_agent.stock", {}) or {}
        if stock:
            from .firms_agent import config as fcfg
            for s, v in fcfg()["sectors"].items():
                if s in stock:
                    out[f"firms_{s}"] = float(stock[s]) / float(v["firms"])
        for org, v in (self._get(world, "~community.pressure", {}) or {}).items():
            out["org_" + org.split(":")[-1].replace("-", "_")] = float(v)
        for iss, v in self.salience.items():
            out[f"salience_{iss}"] = float(v)
        out["disaster_damage"] = float(self._damage(world, tick))
        for name in self._param_when_names():
            try:
                v = world.param(name[len("param."):], tick.label)
            except Exception:
                continue
            if isinstance(v, (int, float)):
                out[name] = float(v)
        return out

    def _salience_update(self, world, tick, ch: dict) -> None:
        """A-GV25: move each issue's salience towards its target (kits.agent.salience_target): the politics grievance and movements, the organisations'
        demands (G05, via `_movements`), the named extras (A-GV28), cut by the policies adopted in the last `answer_months` that answer the issue."""
        s = self.cfg["salience"]
        orgs = self._movements(world)
        adopted = [(i, at) for i, at in self.adopted_at.items()]
        ent = self._cat().by_id
        ex = s.get("extras") or {}
        self.salience_inputs = {}
        for iss, pis in s["politics_issues"].items():
            g = max([ch.get(f"g_{p}", 0.0) for p in pis] or [0.0])
            m = sum(ch.get(f"m_{p}", 0.0) for p in pis)
            o = sum(float(orgs.get(p, 0.0)) for p in set([iss] + list(pis)))
            terms = []
            e = ex.get(iss) or {}
            if "food_stock_months" in e and "food_stock_months" in ch:
                terms.append(max(0.0, (float(e["food_stock_months"]) - ch["food_stock_months"]) / float(e["food_stock_months"])))
            if "cpi_rise_12m" in e and "cpi_rise_12m" in ch:
                terms.append(max(0.0, ch["cpi_rise_12m"]) / float(e["cpi_rise_12m"]))
            if "strikes_12m" in e and "strikes_12m" in ch:
                terms.append(ch["strikes_12m"] / float(e["strikes_12m"]))
            if "unemployment" in e and "unemployment" in ch:
                terms.append(ch["unemployment"] / float(e["unemployment"]))
            if "deficit_share" in e and "deficit_share" in ch:
                terms.append(max(0.0, ch["deficit_share"]) / float(e["deficit_share"]))
            inputs = {"grievance": g, "movement": m, "orgs": o, "extra": max(terms or [0.0])}
            ans = ag.answered_share(adopted, iss, tick.label, ent, self.cfg)
            tgt = ag.salience_target(iss, inputs, self.cfg, ans)
            self.salience[iss] = round(ag.salience_step(self.salience.get(iss), tgt, self.cfg), 6)
            self.salience_inputs[iss] = {**{k: round(v, 5) for k, v in inputs.items()}, "answered": round(ans, 3), "target": round(tgt, 4)}

    def _score(self, ids: list[str], ctx) -> list[tuple[str, float]]:
        w = ag.weights_for(self.family, self.cfg)
        ab = getattr(self, "_abias", None)                          # A-NE6 (T-0110, default off): agency budget requests bias the domain's entries
        if ab:
            out = [(i, ag.utility(self._cat().get(i), ctx, w, self.cfg, self.policies)[0] + float(ab.get((self._cat().get(i) or {}).get("domain"), 0.0))) for i in ids]
        else:
            out = [(i, ag.utility(self._cat().get(i), ctx, w, self.cfg, self.policies)[0]) for i in ids]
        sb = getattr(self, "_steer_bias", None)                     # B2: the steer's `bias` directives add `logit` to the entry's log-odds (score x temperature)
        if sb:
            t = float(self.cfg["choice"]["temperature"])
            out = [(i, s + t * sum(lg for key, lg in sb if _matches(i, key))) for i, s in out]
        return out

    def _available(self, tick, kinds=None, exclude_kinds=None, when_ctx=None, gate=True) -> list[str]:
        """Entries open now (preconditions over the channels) and, with `gate`, on the agenda: their issue's salience is over the threshold or they are a
        platform item of the governing party (self.bias keys), or event-driven (T-0076 items 1-3)."""
        ids = self._cat().available(tick.label, set(self.in_force), self._ch if when_ctx is None else when_ctx)
        out = []
        for i in ids:
            if gate and not ag.in_pool(self._cat().get(i), self.salience, set(self.bias), self.cfg):
                continue
            k = self._cat().get(i).get("kind")
            if kinds is not None and k not in kinds:
                continue
            if exclude_kinds is not None and k in exclude_kinds:
                continue
            if any(b["id"] == i for b in self.bills):
                continue
            if any(_matches(i, key) for key in getattr(self, "_steer_forbid", ())):     # B2: a `forbid` directive keeps the entry off the agent's menu until its `until`
                continue
            cd = self._cat().get(i).get("cooldown_months")          # a repeatable step (a tax rate, a wage floor) is offered again after its cooldown
            if cd and i in self.adopted_at and _months(tick.label) - _months(self.adopted_at[i]) < int(cd):
                continue
            if cd and any(q["id"] == i for q in self.pending_exec):
                continue
            rc = self._cat().get(i).get("reverse_cooldown_months")   # A-CT14: a step is not reversed (a raise then a cut) within this window
            if rc:
                stem, _, var = i.rpartition(".")
                opp = {"raise": "cut", "cut": "raise"}.get(var)
                o = f"{stem}.{opp}" if opp else None
                if o and o in self.adopted_at and _months(tick.label) - _months(self.adopted_at[o]) < int(rc):
                    continue
            e_ = self._cat().get(i)
            if e_.get("origin") in self.cfg.get("executive_exclude_origins", []) and e_.get("domain") == "spending" and not e_.get("relief"):
                continue                    # T-0068b: the budget pass owns the spending families; tax and wage-floor steps go through the executive pass
            if i in self._paper(tick):
                continue                    # D28: from acts.contract_from an entry that changes nothing in the World cannot be introduced or adopted
            out.append(i)
        return out

    def _paper(self, tick) -> set:
        """D28: ids of entries under the act effects contract that carry no substantive effect (empty before acts.contract_from). The
        catalogue check fails on any such entry, so in a clean catalogue this is empty; the gate keeps the rule if an entry slips in."""
        cf = getattr(self, "_contract_from", None)
        if cf is None:
            from ..params_tree import ParamTree
            t = ParamTree.load()
            cf = self._contract_from = str(t.value("acts.contract_from", "9999-12")) if t.has("acts.contract_from") else "9999-12"
        if tick.label < cf:
            return set()
        if getattr(self, "_paper_ids", None) is None:
            from .. import acts_contract as ac
            rd = ac.Readers.load()
            self._paper_ids = {e["id"] for e in self._cat().entries
                               if e.get("origin") != "family" and ac.must_carry(e, cf) and not ac.substantive(e, None, rd)}
        return self._paper_ids

    def _log_pick(self, tick, pick, entry, terms_ctx, label_kind) -> tuple[dict, dict | None]:
        fork = ag.fork_flag(pick, entry, self.cfg)
        rec = {"label": tick.label, "pass": label_kind, **pick, "importance": entry.get("importance"),
               "fork": bool(fork)}
        return rec, fork

    def _draw(self, tick, pick) -> dict:
        return {"engine": self.key, "label": tick.label, "what": f"choice {pick['id']}", "p": pick["prob"],
                "alternatives": pick["alternatives"], "value": pick["id"]}

    # ------------------------------------------------------------------ passes
    def _forced(self, world, tick, res, choices) -> None:
        """T-0078 item 2 (D2): a `force` directive of the steering file adopts its catalogue entry in its month, whatever its utility
        (an executive-pass entry, recorded with by "directive:<id>"; it counts as a choice in the records)."""
        for d in (getattr(world, "steer", None) or {}).get("directives") or []:
            eid = d.get("force")
            if not eid or d.get("month") != tick.label or eid in self.in_force:
                continue
            e = self._cat().by_id.get(eid)
            if e is None or e.get("kind") in ACT_KINDS:
                continue
            self._queue_exec(world, tick, eid, e, res)
            pick = {"id": eid, "score": None, "prob": 1.0, "slot": 0, "alternatives": []}
            rec, _ = self._log_pick(tick, pick, e, None, "executive")
            rec["by"] = f"directive:{d['id']}"
            choices.append(rec)
            res.draws.append({**self._draw(tick, pick), "what": f"forced {eid}", "directive": d["id"]})

    def _executive(self, world, tick, rng, res, choices, forks) -> None:
        self._forced(world, tick, res, choices)
        ctx = self._context(world, tick)
        recent = 0
        if self.bank_failed_at:
            ya, ma = int(self.bank_failed_at[:4]), int(self.bank_failed_at[5:])
            recent = int((tick.year - ya) * 12 + tick.month - ma <= 6)
        ids = self._available(tick, exclude_kinds=ACT_KINDS, when_ctx=dict(self._ch, disaster_damage=ctx.get("disaster_damage") or 0.0, bank_failed_recently=recent))
        if not ids:
            return
        ctx["revenue"] = self._revenue_gains(world, tick, ids)
        scored = self._score(ids, ctx)
        for pick in ag.choose(scored, int(self.cfg["capacity"]["executive_per_month"]), float(self.cfg["choice"]["temperature"]),
                              int(self.cfg["choice"]["top_n"]), rng):
            if pick["score"] <= 0:       # A-GV14: a measure with no net gain is not adopted
                continue
            e = self._cat().get(pick["id"])
            self._queue_exec(world, tick, pick["id"], e, res)
            rec, fork = self._log_pick(tick, pick, e, None, "executive")
            choices.append(rec)
            res.draws.append(self._draw(tick, pick))
            if fork:
                forks.append(fork)

    def _queue_exec(self, world, tick, entry_id, e, res) -> None:
        """G-10 (item 10): an executive measure takes effect after its lead months (cost.lead_months.implement, else the base lead) divided by the
        domain's capacity index, with the index as the effect ramp (params moves a value only that share of the way)."""
        idx = (self._get(world, "~capacity_state.index", {}) or {}).get(e.get("domain"), 1.0)
        lm = (e.get("cost") or {}).get("lead_months")
        base = int(lm.get("implement", self.cfg["executive"]["base_lead_months"])) if isinstance(lm, dict) else int(self.cfg["executive"]["base_lead_months"])
        from .capacity_state import scale_lead, ramp
        lead = scale_lead(base, idx)
        y, m = tick.year, tick.month + lead
        y, m = y + (m - 1) // 12, (m - 1) % 12 + 1
        if not e.get("repeatable") and not e.get("relief"):
            self.in_force.append(entry_id)          # decided: no longer offered while it waits
        self.pending_exec.append({"id": entry_id, "due": f"{y}-{m:02d}", "ramp": round(ramp(idx), 4)})

    def _release_exec(self, tick, res, world=None) -> None:
        keep = []
        for q in self.pending_exec:
            if q["due"] > tick.label:
                keep.append(q)
            else:
                self._adopt(tick, q["id"], res, ramp=q["ramp"], world=world)
        self.pending_exec = keep

    def _legislative(self, world, tick, rng, res, choices, forks) -> None:
        ids = self._available(tick, kinds=ACT_KINDS)
        if not ids:
            return
        ctx = self._context(world, tick)
        ctx["revenue"] = self._revenue_gains(world, tick, ids)
        scored = self._score(ids, ctx)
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
            ctrl = e.get("controversy")
            res.bus.append(make_event("bill_introduced", self.key, tick, size={"clauses": 1 + len(e.get("instrument") or [])},
                                      policy=pick["id"], title=e.get("title"), domain=e.get("domain"), shift=dict(e.get("shift") or {}),
                                      controversy=float(ctrl if ctrl is not None else self.cfg["default_controversy"]),
                                      urgency=round(0.3 + 0.7 * ag.urgency(e, ctx, self.cfg), 4), priority=min(3, 1 + pick["slot"]),
                                      earliest=f"{y}-{m:02d}", portfolio=""))
            rec, fork = self._log_pick(tick, pick, e, None, "legislative")
            choices.append(rec)
            res.draws.append(self._draw(tick, pick))
            if fork:
                forks.append(fork)

    # ------------------------------------------------------------------ G04 and platforms (D5 6.1)
    def _ministry_and_platforms(self, world, tick, res) -> None:
        """A change of the governing parties, or an election (the politics world's last_election), resets the coalition, the
        party families and the weights (they are recomputed from the House here), drops the previous promise biases, and has every
        party pick up to `platform_size` catalogue policies by its own U with no fiscal term for the opposition; the winner's items get
        the promise bias A-GV12."""
        pw = getattr(world.by_key.get("politics"), "pw", None)
        if pw is None:
            return
        sig = tuple(sorted(p.key for p in pw.parties if p.in_gov and p.active))
        elec = getattr(pw, "last_election", None)
        if sig == self.ministry_sig and elec == self.last_election:
            return
        changed = self.ministry_sig is not None and sig != self.ministry_sig
        first = self.ministry_sig is None
        self.ministry_sig, self.last_election = sig, elec
        self.ministry_changes += int(changed)
        coalition, partners = self._coalition(world)              # resets coalition, family and the weights read from it
        w_all = ag.weights_for(self.family, self.cfg)
        ids = self._available(tick, gate=False)                   # a manifesto is drawn from everything whose precondition holds, not only the salient (T-0076 item 3)
        ctx0 = self._context(world, tick)
        self.platforms = {}
        for p in pw.parties:
            if not p.active or p.pos is None:
                continue
            w = ag.weights_for(ag.family_of(p.name, self.cfg), self.cfg)
            if not p.in_gov:
                w = dict(w, w_cost=0.0, w_veto=0.0)               # no fiscal term for the opposition
            ctx = dict(ctx0, coalition=[{"pos": [round(float(x), 4) for x in p.pos], "seat_share": 1.0}], partners={})
            sc = sorted(((i, ag.utility(self._cat().get(i), ctx, w, self.cfg, self.policies)[0]) for i in ids), key=lambda x: (-x[1], x[0]))
            self.platforms[p.key] = [i for i, u in sc[: int(self.cfg["platform_size"])] if u > 0]
        self.bias = {}                                            # the previous winner's promises lapse
        lead = max((p for p in pw.parties if p.in_gov and p.active), key=lambda p: p.last_support, default=None)
        if lead is not None and (not first or elec is not None):      # T-0076 item 3: the government in office at the start was elected (the 1951 election in canon), so its manifesto binds from the first month
            for i in self.platforms.get(lead.key, []):
                self.bias[i] = float(self.cfg["promise_bias"])

    # ------------------------------------------------------------------ L-1 treasury financing
    def _finance(self, tick, res) -> None:
        """T-0078 item 3 (E1, Claude's reading, A-DF6): the monthly posts of the year's financing plan, then the service of the debt stocks.
        The deposit draw has no post (the treasury simply spends its cash); a market loan is bought by the banks, an advance by the RBK;
        interest and amortisation on the opening stocks are paid from the month after the loan."""
        from ..kits import deficit as dk
        dc = {**dk.DEFAULTS, **((self.cfg.get("financing") or {}).get("deficit") or {})}
        mk, wm = self.mkt, self.wm
        ex = self.ext
        if ex["stock"] > 1e-9:                                   # A-PF-P6: external Plan credits: interest and straight-line repayment to the rest of the world
            ec = self._credit_cfg()
            interest, amort = ex["interest_annual"] / 12.0, ex["stock"] / float(ec["term_years"]) / 12.0
            res.posts.append({"kind": "interest:external_debt", "frm": "gov", "to": "row", "amount_lakh": round(interest, 6)})
            res.posts.append({"kind": "repay", "frm": "gov", "to": "row", "amount_lakh": round(amort, 6), "instrument": "gov_debt_ext", "direction": "decrease",
                              "ref": "financing:plan_credit_repayment"})
            ex["interest_annual"] *= 1.0 - amort / ex["stock"]
            ex["stock"] -= amort
        if mk["stock"] > 1e-9:
            interest, amort = mk["interest_annual"] / 12.0, mk["stock"] / float(dc["market_term_years"]) / 12.0
            res.posts.append({"kind": "interest:market_loans", "frm": "gov", "to": "bank", "amount_lakh": round(interest, 6)})
            res.posts.append({"kind": "repay", "frm": "gov", "to": "bank", "amount_lakh": round(amort, 6), "instrument": "gov_debt_dom", "direction": "decrease",
                              "ref": "financing:market_amortisation"})
            mk["interest_annual"] *= 1.0 - amort / mk["stock"]
            mk["stock"] -= amort
            mk["service_paid"] = mk.get("service_paid", 0.0) + interest
        if wm["stock"] > 1e-9:
            res.posts.append({"kind": "interest:ways_means", "frm": "gov", "to": "rbk", "amount_lakh": round(wm["stock"] * float(dc["wm_rate"]) / 12.0, 6)})
        if wm.get("adhoc", 0.0) > 1e-9:                          # A-DF7: interest on the RBK's ad hoc treasury bills
            res.posts.append({"kind": "interest:ways_means", "frm": "gov", "to": "rbk", "amount_lakh": round(wm["adhoc"] * float(dc["adhoc_rate"]) / 12.0, 6)})
        f = self.financing
        new_rbk = 0.0
        if f and f.get("left", 0) > 0 and tick.label >= f["start"]:
            new_rbk = f.get("wm_m", 0.0) + f.get("adhoc_m", 0.0)
        if new_rbk > 0 or wm.get("excess", 0.0) > 1e-9:          # A-DF8: printed money leaks out through imports and drains the reserves
            leak, wm["excess"] = dk.monetary_leak(wm.get("excess", 0.0), new_rbk, dc)
            if leak > 1e-6:
                res.posts.append({"kind": "import", "frm": "hh", "to": "row", "amount_lakh": round(leak, 6), "ref": "financing:monetary_leak"})
                wm["leaked"] = wm.get("leaked", 0.0) + leak
        if not f or f.get("left", 0) <= 0 or tick.label < f["start"]:
            return
        if f.get("external_m", 0.0) > 0:                         # A-PF-P6: the Plan credit is drawn in twelve instalments
            amt = f["external_m"]
            res.posts.append({"kind": "loan", "frm": "row", "to": "gov", "amount_lakh": round(amt, 6), "instrument": "gov_debt_ext", "direction": "increase",
                              "ref": "financing:plan_credit"})
            self.ext["interest_annual"] += amt * float(f.get("ext_rate", self._credit_cfg()["rate"]))
            self.ext["stock"] += amt
        for inst, amt, frm in (("market", f.get("market_m", 0.0), "bank"), ("ways_and_means", f.get("wm_m", 0.0), "rbk"), ("monetised", f.get("adhoc_m", 0.0), "rbk")):
            if amt > 0:
                res.posts.append({"kind": "loan", "frm": frm, "to": "gov", "amount_lakh": round(amt, 6), "instrument": "gov_debt_dom", "direction": "increase",
                                  "ref": f"financing:{inst}"})
                if inst == "market":
                    mk["interest_annual"] += amt * float(f["rate"])
                    mk["stock"] += amt
                elif inst == "monetised":
                    wm["adhoc"] = wm.get("adhoc", 0.0) + amt
                else:
                    wm["stock"] += amt
        f["left"] -= 1

    def debt_service_lakh(self, year: int) -> float:
        """A-FL-5b: the debt service the government's own stocks will cost in `year`, Rs lakh: a dry run of `_finance` over the twelve months from
        the stocks now (market loans, ways and means, ad hoc bills) and the instalments the financing plan still has to draw. This is the figure
        econ's budget interest line takes from 1956. The July budget's new plan is not known in January and is left out."""
        import copy
        from ..kits import deficit as dk
        dc = {**dk.DEFAULTS, **((self.cfg.get("financing") or {}).get("deficit") or {})}
        mk, wm, f = copy.deepcopy(self.mkt), copy.deepcopy(self.wm), copy.deepcopy(self.financing)
        ex, ec = copy.deepcopy(self.ext), self._credit_cfg()
        total = 0.0
        for m in range(1, 13):
            label = f"{year}-{m:02d}"
            if ex["stock"] > 1e-9:                                # A-PF-P6
                amort = ex["stock"] / float(ec["term_years"]) / 12.0
                total += ex["interest_annual"] / 12.0
                ex["interest_annual"] *= 1.0 - amort / ex["stock"]
                ex["stock"] -= amort
            if f and f.get("left", 0) > 0 and label >= f["start"] and f.get("external_m", 0.0) > 0:
                ex["interest_annual"] += f["external_m"] * float(ec["rate"])
                ex["stock"] += f["external_m"]
            if mk["stock"] > 1e-9:
                interest, amort = mk["interest_annual"] / 12.0, mk["stock"] / float(dc["market_term_years"]) / 12.0
                total += interest
                mk["interest_annual"] *= 1.0 - amort / mk["stock"]
                mk["stock"] -= amort
            if wm["stock"] > 1e-9:
                total += wm["stock"] * float(dc["wm_rate"]) / 12.0
            if wm.get("adhoc", 0.0) > 1e-9:
                total += wm["adhoc"] * float(dc["adhoc_rate"]) / 12.0
            if f and f.get("left", 0) > 0 and label >= f["start"]:
                mk["interest_annual"] += f.get("market_m", 0.0) * float(f["rate"])
                mk["stock"] += f.get("market_m", 0.0)
                wm["adhoc"] = wm.get("adhoc", 0.0) + f.get("adhoc_m", 0.0)
                wm["stock"] += f.get("wm_m", 0.0)
                f["left"] -= 1
        return total

    LEVER_PREFIXES = ("fiscal.plan.", "localgov.grant.")

    def _refresh_levers(self, world, tick) -> None:
        """D21 levers: this month's values of the fiscal.plan.* dated params (policy/params/public_finance.yaml), which steering directives,
        catalogue instruments and events can change. Without a params engine (unit tests) the plan.yaml values stand."""
        eng = getattr(world, "by_key", {}).get("params") if hasattr(world, "by_key") else None
        tree = getattr(eng, "tree", None)
        if tree is None:
            return
        self._lev = {pth: tree.value(pth, tick.label) for pth in tree.params if pth.startswith(self.LEVER_PREFIXES)}

    def _lever(self, path: str, default):
        lev = getattr(self, "_lev", None) or {}
        return lev.get(path, default)

    def _signed_credit_draw(self, world, tick, res=None) -> float:
        """A-PF-P6b (A9): a foreign credit the user signed (steer `credits`: id, donor, signed, amount_lakh, draw_from, draw_years, rate,
        term_years) is recorded in the government's state the first budget it is seen, so later years need not repeat it, and draws
        amount / draw_years in each budget from draw_from for draw_years budgets, on top of the Plan's credit share. Returns this budget's sum."""
        if not hasattr(self, "credits") or self.credits is None:
            self.credits = {}
        for c in ((getattr(world, "steer", None) or {}).get("credits") or []):
            if c["id"] not in self.credits:
                self.credits[c["id"]] = {k: c[k] for k in ("donor", "signed", "amount_lakh", "draw_from", "draw_years", "rate", "term_years") if k in c}
                self.credits[c["id"]]["drawn_lakh"] = 0.0
        tot = 0.0
        for cid, c in self.credits.items():
            c["_draw"] = 0.0
            if str(c["draw_from"]) <= tick.label and c["drawn_lakh"] < float(c["amount_lakh"]) - 1e-6:
                amt = min(float(c["amount_lakh"]) / max(int(c["draw_years"]), 1), float(c["amount_lakh"]) - c["drawn_lakh"])
                c["_draw"], c["drawn_lakh"] = amt, c["drawn_lakh"] + amt
                tot += amt
                if res is not None:
                    res.assumptions.append(f"government: signed credit {cid} ({c.get('donor', '')}) draws Rs {amt:,.1f} lakh in the {tick.year} Annual Plan (A-PF-P6b)")
        return tot

    def _credit_cfg(self) -> dict:
        """A-PF-P6: plan.yaml annual_plan.credit (share of the phased Plan, rate, term), overridden by the levers fiscal.plan.credit_*."""
        c = ((plan_kit.cfg().get("annual_plan") or {}).get("credit") or {})
        return {"share": float(self._lever("fiscal.plan.credit_share", c.get("share", 0.0))), "rate": float(self._lever("fiscal.plan.credit_rate", c.get("rate", 0.03))),
                "term_years": float(self._lever("fiscal.plan.credit_term_years", c.get("term_years", 20.0)))}

    def _plan_financing(self, world, tick, deficit_lakh, revenue, spending, rng, res) -> dict:
        """The year's plan (from the month after the budget, twelve monthly instalments): deposits, market loans, ways and means, unfunded."""
        from ..kits import deficit as dk
        dc = {**dk.DEFAULTS, **((self.cfg.get("financing") or {}).get("deficit") or {})}
        sheet = self._get(world, "~rbk.sheet", {}) or {}
        bank_rate = float((self._get(world, "~money.month", {}) or {}).get("bank_rate", 0.03))
        rate = dk.loan_rate(bank_rate, dc)
        cap_share = float((self.cfg.get("financing") or {}).get("market_capacity_share", 0.25))
        from .. import fin_links as fl                        # K3 F9 (A-FL-9): the RBK's paper market sets the market's capacity and the yield
        f9 = getattr(self, "f9_paper", None) if fl.live(world, "F9", tick.label) else None
        mkt_cap = cap_share * float(revenue)
        if f9 and f9.get("capacity") is not None:
            mkt_cap = float(f9["capacity"])
            rate = float(f9.get("yield") or rate)
        amort = self.mkt["stock"] / float(dc["market_term_years"])            # next year's principal falls due: gross borrowing need
        fcfg = self.cfg.get("financing") or {}
        pcap = fcfg.get("bank_paper_cap")
        if pcap is not None and tick.label >= str(fcfg.get("bank_paper_cap_from", "9999-99")):                                   # A-DF5b: the banks' room for new paper, against their deposits at the last close
            bal = self._get(world, "~ledger.balances", {}) or {}
            bmain = (bal.get("bank") or {}).get("main") or {}
            if bmain:                                          # no ledger close yet (a stub world): no cap
                room = max(0.0, float(pcap) * float(bmain.get("deposits", 0.0)) - float(bmain.get("gov_debt_dom", 0.0)))
                mkt_cap = min(mkt_cap, amort + room)
        service = self.mkt["interest_annual"] + self.wm["stock"] * float(dc["wm_rate"]) + self.wm.get("adhoc", 0.0) * float(dc["adhoc_rate"])
        overdraft = max(0.0, -float(sheet.get("gov_deposits_lakh") or 0.0))   # C-1: the treasury's declared overdraft is part of the year's borrowing need
        ec = self._credit_cfg()
        service += self.ext["interest_annual"] + self.ext["stock"] / float(ec["term_years"])      # A-PF-P6: external Plan credits are serviced too
        ext_draw, self.plan_credit_draw = float(self.plan_credit_draw), 0.0
        ext_rate, self.plan_credit_rate = getattr(self, "plan_credit_rate", None), None
        need = max(0.0, float(deficit_lakh) - ext_draw) + amort + service + overdraft
        wf = dk.waterfall_deposits(need, float(sheet.get("gov_deposits_lakh") or 0.0), sheet.get("cover_months"), revenue, spending,
                                   mkt_cap, self.wm["stock"], dc,
                                   ring_fenced_lakh=float(getattr(self, "equalisation_account_lakh", 0.0)))   # T-0081 r2 (A-EQ4)
        m = tick.month + 1
        y = tick.year + (m - 1) // 12
        m = (m - 1) % 12 + 1
        self.financing = {"start": f"{y}-{m:02d}", "left": 12, "external_m": ext_draw / 12.0, "market_m": wf["market"] / 12.0, "wm_m": wf["ways_and_means"] / 12.0, "adhoc_m": wf.get("monetised", 0.0) / 12.0, "rate": rate,
                          "primary": "market" if wf["market"] >= wf["ways_and_means"] else "ways_and_means",
                          "mix": {**({"external": ext_draw} if ext_draw > 0 else {}), "market": wf["market"], "ways_and_means": wf["ways_and_means"], "monetised": wf.get("monetised", 0.0)}}
        if ext_rate is not None and ext_draw > 0:                # A-PF-P6b: a year with signed credits carries its blended rate
            self.financing["ext_rate"] = float(ext_rate)
        return {**self.financing, "split": wf, "need_lakh": round(need, 4), "service_lines": {"overdraft_lakh": round(overdraft, 4), "market_interest_lakh": round(self.mkt["interest_annual"], 4),
                "ways_means_interest_lakh": round(self.wm["stock"] * float(dc["wm_rate"]), 4), "market_amortisation_lakh": round(amort, 4)}}

    def _sync_bills(self, world, tick, choices) -> None:
        """G01: the Legislature owns the bill. A queued bill the Legislature has defeated, withdrawn or let lapse leaves the queue;
        a passed one arrives as an `act_passed` event (see handle)."""
        leg = getattr(world.by_key.get("legislature"), "leg", None)
        if leg is None:
            return
        keep = []
        for b in self.bills:
            lb = leg.bills.get("cat-" + b["id"])
            if lb is not None and lb.status in ("defeated", "withdrawn", "lapsed", "rejected"):
                choices.append({"label": tick.label, "pass": "vote", "id": b["id"], "passed": False, "prob": None, "status": lb.status})
            else:
                keep.append(b)
        self.bills = keep

    handles = ("act_passed", "bank_failed")

    def handle(self, world, tick: Tick, event: dict, rng) -> Result:
        """G01: the Legislature's `act_passed` for a bill this engine introduced puts the entry in force."""
        if event.get("kind") == "bank_failed":          # T-0068b: opens the bank-failure measures for six months (catalogue `when: bank_failed_recently > 0`)
            self.bank_failed_at = tick.label
            return Result()
        pid = event.get("policy")
        if event.get("source") != "legislature" or not any(b["id"] == pid for b in self.bills):
            return Result()
        self.bills = [b for b in self.bills if b["id"] != pid]
        if pid not in self.in_force:
            self.in_force.append(pid)
        self.adopted_at[pid] = tick.label
        self._passed_now.append(pid)
        self._post_tax_rows(world, tick, pid, event.get("instrument") or [])
        for a, v in (self._cat().by_id.get(pid, {}).get("shift") or {}).items():
            if a in ag.AXES:
                self.s0[ag.AXES.index(a)] += float(v)
        return Result()

    def _adopt(self, tick, entry_id, res, kind_event="policy_adopted", ramp=1.0, world=None) -> None:
        e = self._cat().get(entry_id)
        if not (e.get("relief") or e.get("repeatable")) and entry_id not in self.in_force:
            self.in_force.append(entry_id)
        if not e.get("relief"):
            self.adopted_at[entry_id] = tick.label
        instrument = [i for i in (e.get("instrument") or []) if isinstance(i, dict) and i.get("param")]
        decl = [n for n in (e.get("new_params") or []) if isinstance(n, dict)]
        cost = e.get("cost") or {}
        ev = make_event("policy_adopted", self.key, tick, size={"budget_lakh": float(cost.get("setup_lakh") or 0.0) + float(cost.get("annual_lakh") or 0.0)},
                        policy=entry_id, title=e.get("title"), instrument=instrument, new_params=decl, politics=e.get("politics"), ramp=ramp)
        res.bus.append(ev)
        shift = e.get("shift") or {}
        for a, v in shift.items():
            if a in ag.AXES:
                self.s0[ag.AXES.index(a)] += float(v)
        if world is not None:
            self._post_tax_rows(world, tick, entry_id, instrument, ramp)
            neg = e.get("negotiation")
            fo = world.by_key.get("foreign") if e.get("kind") == "treaty_initiative" and neg else None
            if fo is not None and hasattr(fo, "ask"):          # T-0075a item 7: a chosen treaty initiative opens a K7 menu through Foreign.ask
                y, m = tick.year, tick.month + int(neg.get("delay_months", 0))
                y, m = y + (m - 1) // 12, (m - 1) % 12 + 1
                fo.ask(f"gov-{entry_id}", neg["template"], f"{y}-{m:02d}", neg["counterparty"], neg.get("subject", e.get("title", entry_id)), neg.get("features"))

    # ------------------------------------------------------------------ tax readers (T-0068b item 1)
    def _head_revenue_lakh(self, world, head: str) -> float | None:
        """Revenue of one head in Rs lakh: the published budget's revenue times the head's share of revenue (params/government.yaml `tax_head_share`,
        A-TX4, weak). Read from the published budget, not the econ model, so that a World resumed from a save decides as the unbroken run does."""
        rev = (self._get(world, "~econ.budget", {}) or {}).get("revenue")
        share = (self.cfg.get("tax_head_share") or {}).get(head)
        if rev is None or share is None:
            return None
        return float(rev) * float(share)

    def _tax_effect(self, world, tick, instrument, ramp: float = 1.0, posting: bool = False) -> list[dict]:
        """For each instrument item that sets a param named in params/government.yaml `tax_readers`: the yearly revenue change in Rs lakh.
        mode ratio: revenue of the head x its share x (new / current - 1) x elasticity (A-TX1, elasticity 1); mode per_unit: (new - current) x
        lakh per unit (A-TX2). A param with no current value, or no readable head, gives nothing."""
        out = []
        readers = self.cfg.get("tax_readers") or {}
        skip = set()
        if posting:                                         # A1 (D43 4.3): while tax.links.budget is live the taxation engine prices the levers it owns
            from . import tax as tax_eng
            if tax_eng.link_live(world, "budget", tick.label):
                skip = tax_eng.owned()
        for ins in instrument or []:
            spec = readers.get(ins.get("param")) if isinstance(ins, dict) else None
            if not spec or ins.get("param") in skip:
                continue
            try:
                cur = world.param(ins["param"], tick.label)
            except Exception:
                continue
            if not isinstance(cur, (int, float)) or isinstance(cur, bool):
                continue
            if "value" in ins:
                new = float(ins["value"])
            elif ins.get("relative"):
                new = cur * (1.0 + float(ins["delta"]))
            else:
                new = cur + float(ins.get("delta", 0.0))
            new = cur + ramp * (new - cur)
            if spec["mode"] == "ratio":
                if cur <= 0:
                    continue
                head = self._head_revenue_lakh(world, spec["head"])
                if head is None:
                    head = float(spec.get("fallback_lakh", 0.0))
                lakh = head * float(spec.get("share", 1.0)) * (new / cur - 1.0) * float(spec.get("elasticity", 1.0))
            else:
                lakh = (new - cur) * float(spec["lakh_per_unit"])
            out.append({"param": ins["param"], "head": spec["head"], "lakh": round(lakh, 3)})
        return out

    def _revenue_gains(self, world, tick, ids) -> dict:
        """ctx['revenue']: the yearly revenue an available entry would raise (Rs lakh), so that U counts the fiscal gain of a tax step."""
        out = {}
        for i in ids:
            ins = self._cat().get(i).get("instrument")
            if ins:
                eff = self._tax_effect(world, tick, ins)
                if eff:
                    out[i] = sum(x["lakh"] for x in eff)
                out_r = self._ration_gain(world, ins)
                if out_r:
                    out[i] = out.get(i, 0.0) + out_r
        return out

    def _ration_gain(self, world, instrument) -> float:
        """A-RT7 (weak): a Rs-a-maund step of the ration issue price saves (or costs) a year of the rationed quantity times the step, Rs lakh; so the
        choice of a cut or a raise sees the fiscal side that the budget then carries as the ration line."""
        from ..kits import ration as rt
        rat = self._get(world, "~agriculture.ration", {}) or {}
        q = float(rat.get("quantity_t") or 0.0)
        gain = 0.0
        for x in instrument or []:
            if isinstance(x, dict) and x.get("param") == "food.ration.issue_price" and q > 0:
                step_gain = float(x.get("delta") or 0.0) * q * 12.0 * rt.MAUNDS_PER_TONNE / 1e5
                if step_gain < 0 and getattr(self, "equalisation_account_lakh", 0.0) > 0:
                    step_gain = min(0.0, step_gain + self.equalisation_account_lakh)
                gain += step_gain
        return gain

    def _abkari_row(self, world, tick, doc) -> None:
        """C2 (A-AB-10): while abkari.links.revenue is live, the July budget adds to the customs, excise and stamps head the change in the
        gap between the abkari engine's last-12-months revenue and A-TX3's take, as an add_to_revenue row for next year (rows carry
        forward with the head's buoyancy, so only the change since the last row is posted)."""
        from . import abkari
        am = abkari.read(world, tick.label, "revenue")
        if not am or am.get("gap_12m_lakh") is None:
            return
        applied = float(getattr(self, "abkari_applied", 0.0) or 0.0)
        delta = float(am["gap_12m_lakh"]) - applied
        if abs(delta) < 1e-6:
            return
        self.tax_rows.append({"id": f"GT-abkari-{tick.year}", "year": tick.year + 1, "kind": "add_to_revenue", "head": "customs, excise and stamps",
                              "lakh": round(delta, 3), "title": f"Abkari revenue against A-TX3 ({tick.year})", "source": "abkari"})
        self.abkari_applied = applied + delta
        doc["abkari"] = {"revenue_12m_lakh": am.get("revenue_12m_lakh"), "atx3_take_lakh": am.get("atx3_take_lakh"), "row_lakh": round(delta, 3)}

    def _post_tax_rows(self, world, tick, entry_id, instrument, ramp: float = 1.0) -> None:
        for x in self._tax_effect(world, tick, instrument, ramp, posting=True):
            self.tax_rows.append({"id": f"GT-{entry_id}-{x['param']}", "year": tick.year + 1, "kind": "add_to_revenue", "head": x["head"],
                                  "lakh": x["lakh"], "title": f"{entry_id}: {x['param']}", "source": f"policy:{entry_id}"})

    # ------------------------------------------------------------------ T-0079 J3: the planning board and the plan
    def _annual_plan(self, world, tick, revenue, doc, rows, res=None) -> dict | None:
        """D21 F3: the July budget's Annual Plan (plan.yaml `annual_plan`, A-PF-P1..P4). Appends ledger rows to `rows` (a set_capital line and the
        increase of Plan revenue spending on the social and works heads) and raises doc spending and deficit. Returns the record, or None (off)."""
        pc = plan_kit.cfg()
        apc = pc.get("annual_plan")
        plan = self.plan
        if not apc or tick.label < apc["from"] or plan is None or "outlay_lakh" not in plan or not int(self._lever("fiscal.plan.on", 1)):
            return None
        from ...econ.ledger import ANNUAL_PLAN_HEAD
        year = tick.year + 1
        if tick.label > plan["end"] and apc.get("successor"):
            plan = self._successor_plan(world, tick, apc["successor"], revenue, res)
        last = plan.get("annual") or (plan.get("previous") or {}).get("annual") or {}     # a new Plan carries the committed tail of the last
        if tick.label > plan["end"] and not last:          # nothing to repeat: the placeholder line stays
            return None
        if tick.label > plan["end"]:                       # a plan holiday: no new plan, the last Annual Plan repeats (A-PF-P1)
            T, rev_part, dev, phased, resources = float(last.get("T", 0.0)), float(last.get("rev_part", 0.0)), 0.0, None, None
            draw = 0.0                                                     # a holiday has no new credits
            holiday = True
        else:
            holiday = False
            size = float(plan["core_lakh"]) if (apc.get("use_core", True) and plan.get("core_lakh")) else float(plan["outlay_lakh"])
            if "spent_lakh" not in plan:                   # A-PF-P4: the plan months before `from` count as spent on schedule (approved years do not move)
                def months(a, b):
                    return (int(b[:4]) - int(a[:4])) * 12 + int(b[5:7]) - int(a[5:7])
                total = max(months(plan["start"], plan["end"]) + 1, 1)
                plan["spent_lakh"] = size * min(max(months(plan["start"], tick.label) + 1, 0) / total, 1.0)
            years_left = max(1, int(plan["end"][:4]) - tick.year)
            phased = max(size - float(plan["spent_lakh"]), 0.0) / years_left * float(self._lever("fiscal.plan.pace", 1.0))   # lever: push or pause
            credit = self._credit_cfg()["share"] * phased                 # A-PF-P6: foreign Plan credits pledged against the phased core
            signed = self._signed_credit_draw(world, tick, res)           # A-PF-P6b (A9): signed credits (steer `credits`) draw their own schedule
            credit += signed
            reserve = float(plan.get("reserve_lakh") or 0.0) if apc.get("use_core", True) and plan.get("core_lakh") else 0.0
            res_left = max(reserve - float(plan.get("reserve_spent_lakh", 0.0)), 0.0)
            res_phase = min(res_left / years_left, credit)                 # A-PF-P6: the reserve is released only as far as the credits come
            phased += res_phase
            dev = 0.0
            try:
                dev_m = world.get("~development.month", self.key) or {}
                dev = 12.0 * sum(float(v) for v in (dev_m.get("spent_lakh") or {}).values())
            except Exception:
                dev = 0.0
            own_need = max(phased - dev, 0.0)
            resources = max(revenue - float(doc["spending_lakh"]), 0.0) + float(self._lever("fiscal.plan.borrow_share", apc["borrow_share"])) * revenue + credit      # A-PF-P2, P6
            T = min(own_need, resources)
            draw = min(credit, T)                                          # only what the Plan spends is drawn
            self.plan_credit_draw = draw
            if signed > 0 and draw > 0:                                    # A-PF-P6b: the year's draw carries the signed credits' rate in their proportion
                pool = draw - min(signed, draw)
                r_s = sum(float(c["rate"]) * float(c["_draw"]) for c in self.credits.values() if c.get("_draw")) / max(signed, 1e-9)
                self.plan_credit_rate = (pool * float(self._credit_cfg()["rate"]) + min(signed, draw) * r_s) / draw
            rel = min(res_phase, max(T + dev - (phased - res_phase), 0.0))   # the reserve is spent last, out of what exceeds the core's phase
            plan["reserve_spent_lakh"] = float(plan.get("reserve_spent_lakh", 0.0)) + rel
            rev_part = T * float(self._lever("fiscal.plan.revenue_share", apc["revenue_share"]))                                                              # A-PF-P3
            plan["spent_lakh"] = float(plan["spent_lakh"]) + T + dev - rel
        cap = T - rev_part
        rev_inc = rev_part - float(last.get("rev_part", 0.0))
        rows.append({"id": f"AP-{tick.year}-cap", "year": year, "kind": "set_capital", "head": ANNUAL_PLAN_HEAD, "lakh": round(cap, 2),
                     "title": f"Annual Plan {tick.year}-{str(year)[2:]}: capital", "source": f"budget:{tick.year}"})
        if abs(rev_inc) > 0.005:                          # the increase of Plan revenue spending, split over the social and works heads by the Plan's shares and head size
            sh = plan.get("shares") or {}
            sec = {s: float(sh.get(s, 0.0)) for s in ("social", "works")}
            tot_s = sum(sec.values()) or 1.0
            n = 0
            for s, w in sec.items():
                hs = [h for h in pc["sector_heads"].get(s, []) if h in doc["heads"]]
                if not float(self._lever("fiscal.plan.food_head_in_works", 1)):          # A-PF-P3b (A6): the food department's handling head takes no Plan revenue money
                    hs = [h for h in hs if not h.startswith("food department")] or hs
                base = sum(max(float(doc["heads"][h]), 0.0) for h in hs)
                for h in hs:
                    part = rev_inc * w / tot_s * ((max(float(doc["heads"][h]), 0.0) / base) if base > 0 else 1.0 / len(hs))
                    n += 1
                    rows.append({"id": f"AP-{tick.year}-rev{n:02d}", "year": year, "kind": "add_to_head", "head": h, "lakh": round(part, 2),
                                 "title": f"Annual Plan {tick.year}-{str(year)[2:]}: Plan revenue spending", "source": f"budget:{tick.year}"})
        add = cap + rev_inc
        doc["spending_lakh"] = round(float(doc["spending_lakh"]) + add, 2)
        doc["deficit_lakh"] = round(float(doc["deficit_lakh"]) + add, 2)
        rec = {"T": round(T, 2), "credit": round(draw, 2), "rev_part": round(rev_part, 2), "cap": round(cap, 2), "dev": round(dev, 2), "holiday": holiday,
               "phased": None if phased is None else round(phased, 2), "resources": None if resources is None else round(resources, 2),
               "spent_lakh": round(float(plan.get("spent_lakh", 0.0)), 2),
               "shortfall": None if phased is None else round(max(phased - T - dev, 0.0), 2), "year": year}
        hod = apc.get("heads_of_development") or {}
        if hod:                                            # A-PF-P7: the capital line by head of development
            sh = plan.get("shares") or {}
            tot = sum(float(sh.get(k, 0.0)) for k in hod) or 1.0
            by = {}
            for sec, split in hod.items():                 # levers fiscal.plan.tilt.<head> reweight the heads within their sector
                ws = {h: float(w) * float(self._lever(f"fiscal.plan.tilt.{h}", 1.0)) for h, w in split.items()}
                wt = sum(ws.values()) or 1.0
                for h, w in ws.items():
                    by[h] = by.get(h, 0.0) + cap * float(sh.get(sec, 0.0)) / tot * w / wt
            rec["by_head"] = {h: round(v, 2) for h, v in by.items()}
        plan["annual"] = rec
        return rec

    def _successor_plan(self, world, tick, sc, revenue, res) -> dict:
        """A-PF-P5 (C): a run with no steered successor (non-canon) has the Planning Board draft the next Plan at the first budget after the
        old one ends: `years` long from the month after its end, outlay = `share_of_gdp` x GDP x years (real Kerala's Plans 1960-65: 5-7% of
        NSDP, D21 section 6), core = outlay, the old Plan's shares. A steered Plan (the user's) replaces it in its adopt month as before."""
        old = self.plan
        gdp_lakh, src = None, "econ.year"
        try:                                                # the last closed year's GDP at current prices (econ.year, December)
            ey = world.get("~econ.year", self.key) or {}
            gdp_lakh = float(ey["gdp_crore"]) * 100.0 if ey.get("gdp_crore") else None
            src = f"econ.year {ey.get('year')}"
        except Exception as exc:                            # noqa: BLE001
            gdp_lakh, src = None, f"fallback ({type(exc).__name__})"
        if not gdp_lakh:
            gdp_lakh = float(revenue) / 0.07                # A-GV15 fallback
        y0, m0 = int(old["end"][:4]), int(old["end"][5:7]) + 1
        if m0 > 12:
            y0, m0 = y0 + 1, 1
        n = int(sc.get("years", 5))
        y1, m1 = (y0 + n, m0 - 1) if m0 > 1 else (y0 + n - 1, 12)
        number = int(old.get("number", 1)) + 1
        ordinal = {2: "Second", 3: "Third", 4: "Fourth", 5: "Fifth", 6: "Sixth", 7: "Seventh"}.get(number, f"No. {number}")
        outlay = round(float(self._lever("fiscal.plan.successor_share_of_gdp", sc["share_of_gdp"])) * gdp_lakh * n, 2)
        shares = dict(old.get("shares") or {})
        self.plan = {"id": f"auto-{y0}", "title": f"{ordinal} Five-Year Plan", "number": number, "start": f"{y0}-{m0:02d}", "end": f"{y1}-{m1:02d}",
                     "drafted": tick.label, "review_year": y0 + n // 2, "reviewed": None, "shares": shares, "by": "board",
                     "fulfilment": old.get("fulfilment"), "departure": old.get("departure"), "history": [],
                     "outlay_lakh": outlay, "core_lakh": outlay, "reserve_lakh": 0.0, "gdp_lakh": round(gdp_lakh, 2), "gdp_source": src,
                     "outlay_by_sector_lakh": {s: round(outlay * v, 2) for s, v in shares.items()},
                     "previous": {k: old.get(k) for k in ("id", "start", "end", "outlay_lakh", "shares", "fulfilment", "departure", "annual")}}
        ev = (make_event("policy_adopted", self.key, tick, size={"budget_lakh": outlay}, policy=f"plan:{self.plan['id']}",
                                               title=f"{self.plan['title']} ({self.plan['start']}..{self.plan['end']})", instrument=[], new_params=[],
                                               politics=None, outlay_lakh=outlay, outlay_by_sector_lakh=dict(self.plan["outlay_by_sector_lakh"]),
                                               text=f"{self.plan['title']} drafted by the Planning Board: outlay Rs {outlay:,.0f} lakh (A-PF-P5)"))
        if res is not None:
            res.bus.append(ev)
            res.assumptions.append("A-PF-P5")
        return self.plan

    def _plan_pre(self, tick, heads) -> str | None:
        """With the Planning Board in force: draft the first plan at the first budget after it (or review it in the review year). Returns a note, or None (no pull)."""
        pc = plan_kit.cfg()
        if pc["board"] not in self.in_force:
            return None
        if self.plan is None:
            self.plan = {"id": "first", "start": pc["first_plan"]["start"], "end": pc["first_plan"]["end"], "drafted": tick.label, "reviewed": None,
                         "shares": plan_kit.draft(self.salience, pc, heads), "fulfilment": None, "departure": None, "history": []}
            return "drafted"
        if tick.year >= int(self.plan.get("review_year", pc["review_year"])) and self.plan["reviewed"] is None:
            self.plan["shares"] = plan_kit.review(self.plan, self.salience, pc, heads)
            self.plan["reviewed"] = tick.label
            return "reviewed"
        return "pull"

    def _steer_plan(self, world, tick, res) -> None:
        """T-0132 (A-J3j): a plan of the steering file's `plans` list, sized by the user in the Planning Board working session, replaces the running
        plan in its `adopt` month: period, sector shares, outlay and review year are the user's, not drafted. The old plan's fulfilment and departure
        carry until the next budget measures the new one (no approval step from the change of plan alone). The old plan is kept in `previous`."""
        for p in (getattr(world, "steer", None) or {}).get("plans") or []:
            if p.get("adopt") != tick.label or (self.plan or {}).get("id") == p["id"]:
                continue
            old = self.plan or {}
            shares = {s: float(v) for s, v in p["shares"].items()}
            outlay = float(p["outlay_lakh"])
            secs = list(shares)
            by_sec = {s: round(outlay * shares[s], 2) for s in secs[:-1]}
            by_sec[secs[-1]] = round(outlay - sum(by_sec.values()), 2)
            self.plan = {"id": p["id"], "title": p.get("title", p["id"]), "start": p["start"], "end": p["end"], "drafted": tick.label,
                         "review_year": int(p["review_year"]), "reviewed": None, "shares": shares, "by": "steer",
                         "fulfilment": old.get("fulfilment"), "departure": old.get("departure"), "history": [],
                         "outlay_lakh": round(outlay, 2), "outlay_by_sector_lakh": by_sec,
                         "core_lakh": p.get("core_lakh"), "reserve_lakh": p.get("reserve_lakh"),
                         "previous": {k: old.get(k) for k in ("id", "start", "end", "outlay_lakh", "shares", "fulfilment", "departure", "annual")} if old else None}
            sec_text = ", ".join(f"{s}: Rs {amt:,.0f} lakh" for s, amt in by_sec.items())
            text = p.get("text") or f"{self.plan['title']} adopted: outlay Rs {outlay:,.0f} lakh ({sec_text})"
            res.bus.append(make_event("policy_adopted", self.key, tick, size={"budget_lakh": round(outlay, 2)}, policy=f"plan:{p['id']}",
                                      title=f"{self.plan['title']} ({p['start']}..{p['end']})", instrument=[], new_params=[], politics=None,
                                      outlay_lakh=round(outlay, 2), outlay_by_sector_lakh=dict(by_sec), text=text))
            res.assumptions.append(f"government: plan {p['id']} adopted from the steer in {tick.label} (A-J3j)")

    def _plan_post(self, tick, final_heads, note, dev_spending_lakh: float = 0.0) -> dict:
        pc = plan_kit.cfg()
        dep = plan_kit.departure(final_heads, self.plan, pc)
        self.plan["departure"], self.plan["fulfilment"] = round(dep, 5), round(plan_kit.fulfilment(dep, pc), 5)
        if tick.label >= "1953-07" and self.plan.get("by") not in ("steer", "board"):     # A-J3j: a user-sized plan keeps the user's outlay; A-PF-P5: so does a Board-drafted successor
            if "outlay_lakh" not in self.plan or note in ("drafted", "reviewed") or tick.label == "1953-07":
                outlay, by_sec = plan_kit.compute_outlay(final_heads, dev_spending_lakh, self.plan["shares"], pc)
                self.plan["outlay_lakh"] = outlay
                self.plan["outlay_by_sector_lakh"] = by_sec
        self.plan["history"] = (self.plan["history"] + [{"label": tick.label, "note": note, "departure": round(dep, 5), "fulfilment": self.plan["fulfilment"],
                                                         "shares": dict(self.plan["shares"])}])[-12:]
        plan_doc = {"id": self.plan["id"], "note": note, "shares": dict(self.plan["shares"]), "departure": self.plan["departure"], "fulfilment": self.plan["fulfilment"],
                    "period": [self.plan["start"], self.plan["end"]]}
        if "outlay_lakh" in self.plan:
            plan_doc["outlay_lakh"] = self.plan["outlay_lakh"]
            plan_doc["outlay_by_sector_lakh"] = dict(self.plan["outlay_by_sector_lakh"])
        return plan_doc

    def _recap(self, world, tick, res) -> dict | None:
        """B2 (D12 4): when the Development Fund's industry account is under `below_lakh`, the budget puts `amount_lakh` into it (the
        development engine reads `government.recap` once)."""
        r = self.cfg["recap"]

        def lever(name, default):                       # A-GV21b (A5): the rule's numbers are dated levers; a forced sum is the budget's own choice
            try:
                v = world.param(f"fiscal.recap.{name}", tick.label)
                return float(default if v is None else v)
            except Exception:
                return float(default)
        below, amount, forced = lever("below_lakh", r["below_lakh"]), lever("amount_lakh", r["amount_lakh"]), lever("forced_lakh", 0.0)
        acc = ((self._get(world, "~development.month", {}) or {}).get("accounts") or {}).get("industry_jv")
        if forced > 0.0:
            self.recap_done.append(tick.label)
            res.assumptions.append(f"government: recapitalisation of Rs {forced:,.1f} lakh set by the budget lever fiscal.recap.forced_lakh in {tick.label}")
            return {"label": tick.label, "amount_lakh": forced, "account_lakh": round(float(acc or 0.0), 3), "forced": True}
        if acc is None or float(acc) >= below:
            return None
        self.recap_done.append(tick.label)
        return {"label": tick.label, "amount_lakh": amount, "account_lakh": round(float(acc), 3)}

    def _grant_annual_lakh(self, world, tick) -> tuple[float, float, float | None]:
        """A1 (A-LBD-23b): (share, land revenue, annual grant) at this month. The share is lever localgov.grant.land_revenue_share (Act 12 of
        1959: 10% from 1961-04); the base is the land-revenue head as the government scores it (`_head_revenue_lakh`, A-TX4)."""
        share = float(self._lever("localgov.grant.land_revenue_share", 0.0) or 0.0)
        if share <= 0.0:
            return 0.0, 0.0, None
        land = self._head_revenue_lakh(world, "land revenue")
        if land is None:
            return share, 0.0, None
        return share, float(land), round(share * float(land), 2)

    def _local_grant(self, world, tick) -> dict | None:
        """A1 (A-LBD-23b): the grant, a government-to-local transfer paid monthly (a twelfth of the year's grant) from the lever's date. The July
        budget books it as a head (GRANT_HEAD) for the coming year; when the lever starts between budgets, a supplementary grant for the months
        to June is added to the year in force (once a year). Nothing is written while the share is 0, so earlier years replay exactly."""
        share, land, annual = self._grant_annual_lakh(world, tick)
        if annual is None:
            return None
        fy = tick.year + 1 if tick.month >= 7 else tick.year
        budgeted = any(r.get("head") == GRANT_HEAD and int(r.get("year", 0)) == fy for r in self.ledger_rows)
        if not budgeted and fy not in self.lbgrant["supp"] and tick.month != int(self.cfg["passes"]["budget_month"]):
            months = (7 - tick.month) if tick.month < 7 else (19 - tick.month)
            self.ledger_rows = list(self.ledger_rows) + [{"id": f"GB-{fy}-lbgrant-supp", "year": fy, "kind": "set_head", "head": GRANT_HEAD,
                                                          "lakh": round(annual * months / 12.0, 2), "title": f"Supplementary grant: {months} months of the panchayat land-revenue grant",
                                                          "source": f"localgov:{tick.label}"}]
            self.lbgrant["supp"] = sorted(set(self.lbgrant["supp"]) | {fy})
        month = round(annual / 12.0, 4)
        self.lbgrant["paid_lakh"] = round(float(self.lbgrant["paid_lakh"]) + month, 4)
        return {"label": tick.label, "share": share, "land_revenue_lakh": round(land, 2), "annual_lakh": annual, "month_lakh": month,
                "paid_to_date_lakh": self.lbgrant["paid_lakh"], "to": "village panchayats", "act": "Village Panchayats (Amendment) Act 1959 (Act 12)"}

    def _monthly_transfers(self, tick) -> dict:
        """T-0125 (B1 and K, A-IN8, A-IN19): the budget's monthly payments into the Development Fund's industry account: the Kerala Industrial
        Development Corporation's capital and the Kerala Development Loan's proceeds, each a twelfth of its year's sum while it runs. They were
        first folded into the yearly recap, which is published only in the budget month, so eleven months in twelve were lost (fixed 2026-11-14)."""
        out = {}
        for key in ("kidc", "development_loan"):
            k = self.cfg.get(key) or {}
            if k and str(k["from"]) <= tick.label < _add_months(str(k["from"]), int(k["months"])):
                out[f"{key}_lakh"] = float(k["annual_lakh"]) / 12.0
        return out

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
        from ..catalogue import spending_heads
        allowed = set(spending_heads())            # only heads the policy ledger can change (not interest or capital lines)
        heads_all = heads
        heads = {h: v for h, v in heads_all.items() if h in allowed}
        need = {h: v for h, v in heads.items()}
        save_w = float(ag.weights_for(self.family, self.cfg)["w_cost"]) * float(b.get("save_pressure", 0.0))      # A-GV24: the value of saving the room
        plan_note = self._plan_pre(tick, heads)
        if plan_note is not None:
            prio = plan_kit.pull_priority(prio, heads, self.plan)
        delta = ag.allocate(room, {h: float(v) for h, v in heads.items()}, need, prio, float(b["step_lakh"]), float(b["diminishing"]), float(b["cut_cap"]),
                            float(b.get("spend_weight", 1.0)), save_w)
        for bp in (getattr(world, "steer", None) or {}).get("budget") or []:      # T-0145 (A-J3p): the user's pins on heads, honoured in the budget month after the pass
            if bp["from"] != tick.label:
                continue
            if bp["head"] not in heads:
                raise ValueError(f"budget pin {bp['id']}: '{bp['head']}' is not a head the budget can change ({sorted(heads)})")
            cur = float(heads[bp["head"]])
            tgt = float(bp["set"]) if "set" in bp else cur + float(bp["add"]) if "add" in bp else cur * (1.0 + float(bp["growth"]))
            delta[bp["head"]] = round(tgt - cur, 2)
            res.assumptions.append(f"government: budget pin {bp['id']} sets '{bp['head']}' to Rs {tgt:,.1f} lakh in {tick.label} (user, T-0145)")
        doc = {"year": tick.year, "label": tick.label, "family": self.family, "envelope_lakh": round(room, 2),
               "heads": {h: round(float(heads[h]) + delta[h], 2) for h in heads}, "delta": {h: d for h, d in delta.items() if d},
               "revenue_lakh": revenue, "by": f"budget:{tick.year}"}
        try:                                                     # A-GV34 (A7, 1959 review R2): the speech's revenue includes the year's tax measures
            with_measures = float(world.param("fiscal.budget.measures_in_revenue", tick.label) or 0)
        except Exception:
            with_measures = 0.0
        if with_measures:
            yr = tick.year + 1 if tick.month >= 7 else tick.year
            measures = sum(float(r.get("lakh", 0.0)) for r in self.tax_rows if r.get("kind") == "add_to_revenue" and int(r.get("year", 0)) == yr)
            doc["revenue_before_measures_lakh"], doc["tax_measures_lakh"] = revenue, round(measures, 2)
            revenue = revenue + measures
            doc["revenue_lakh"] = revenue
        recap = self._recap(world, tick, res)
        if recap:
            doc["recap"] = recap
        if plan_note is not None:
            dev_spent = 0.0
            try:
                dev_m = world.get("~development.month", self.key) or {}
                dev_spent = 12.0 * sum(float(v) for v in (dev_m.get("spent_lakh") or {}).values())
            except Exception:
                dev_spent = 0.0
            dev_spending_lakh = dev_spent + (float(recap["amount_lakh"]) if recap else 0.0)
            doc["plan"] = self._plan_post(tick, {h: float(heads[h]) + delta[h] for h in heads}, plan_note, dev_spending_lakh=dev_spending_lakh)
            if self.plan is not None and "outlay_lakh" in self.plan and (plan_note in ("drafted", "reviewed") or tick.label == "1953-07"):
                sec_text = ", ".join(f"{s}: Rs {amt} lakh" for s, amt in self.plan["outlay_by_sector_lakh"].items())
                ptitle = self.plan.get("title", "First Five-Year Plan")
                text = (
                    f"{ptitle} published: headline public outlay Rs {self.plan['outlay_lakh']} lakh ({sec_text})"
                    if plan_note != "reviewed"
                    else f"{ptitle} reviewed: headline public outlay Rs {self.plan['outlay_lakh']} lakh ({sec_text})"
                )
                res.bus.append(make_event(
                    "policy_adopted",
                    self.key,
                    tick,
                    size={"budget_lakh": self.plan["outlay_lakh"]},
                    policy=f"plan:{self.plan['id']}",
                    title=f"{ptitle} ({self.plan['start']}..{self.plan['end']})",
                    instrument=[],
                    new_params=[],
                    politics=None,
                    outlay_lakh=self.plan["outlay_lakh"],
                    outlay_by_sector_lakh=dict(self.plan["outlay_by_sector_lakh"]),
                    text=text,
                ))
        # T-0078 item 4 (E2): the ration subsidy, (economic cost - issue price) x the rationed quantity, annualised from the budget month. The canon
        # head "food department (handling loss)" is the handling loss, not a subsidy, so nothing is replaced and nothing is counted twice.
        rat = self._get(world, "~agriculture.ration", {}) or {}
        if "subsidy_12m_lakh" in rat:      # A-RT8b (1961 builds, C17; fiscal.ration.budget_basis 1): the last twelve months' cost path, not 12 x one month
            annual_subsidy = round(float(rat["subsidy_12m_lakh"]), 2)
            annual_margin = round(float(rat.get("margin_12m_lakh", 0.0)), 2)
        else:
            annual_subsidy = round(12.0 * float(rat.get("subsidy_lakh", 0.0)), 2)
            annual_margin = round(12.0 * float(rat.get("margin_lakh", 0.0)), 2)
        drawn = 0.0
        econ_line = None
        if tick.label >= "1953-01":
            # T-0081 r2 (A-EQ1): the margin is cash to the treasury (a negative ration line, so a cheap year lowers the deficit by the
            # margin) and is credited to the ring-fenced account; in a dear year the account pays first. The economy's ledger sees the
            # whole flow (subsidy - margin), whoever finances it; the deficit sees only what the account does not pay.
            from ..kits import ration as rt
            ration_line, drawn, self.equalisation_account_lakh = rt.equalisation_step(
                self.equalisation_account_lakh, annual_subsidy, annual_margin
            )
            econ_line = round(annual_subsidy - annual_margin, 2)
        else:
            ration_line = annual_subsidy
        if econ_line is None:
            econ_line = ration_line
        if rat:
            doc["ration"] = {"subsidy_lakh": ration_line, "gross_subsidy_lakh": annual_subsidy, "econ_line_lakh": econ_line,
                             "drawn_from_account_lakh": drawn, "margin_lakh": annual_margin,
                             "equalisation_account_lakh": round(self.equalisation_account_lakh, 2),
                             "issue_price": rat.get("issue_price"), "economic_cost_rs_maund": rat.get("economic_cost_rs_maund"),
                             "quantity_t_month": rat.get("quantity_t"), "ration_share": rat.get("ration_share")}
        doc["equalisation_account_lakh"] = round(self.equalisation_account_lakh, 2)
        g_share, _g_land, g_annual = self._grant_annual_lakh(world, tick)     # A1 (A-LBD-23b): the panchayat grant, a head for the coming year
        grant_line = float(g_annual or 0.0)
        if grant_line:
            doc["local_grant"] = {"share": g_share, "annual_lakh": grant_line}
        spending -= float(heads_all.get(GRANT_HEAD, 0.0))          # A1: last year's grant head is replaced by this year's line
        spending -= float(heads_all.get(RATION_HEAD, 0.0))          # A-RT8: last year's ration head is replaced by this year's line, not added to it
        spending -= float(heads_all.get(RECAP_HEAD, 0.0))          # A-GV31: last year's recapitalisation was a one-off; this year's (if any) is added below
        doc["spending_lakh"] = round(spending + sum(delta.values()), 2) + (recap["amount_lakh"] if recap else 0.0) + ration_line + grant_line
        doc["deficit_lakh"] = round(doc["spending_lakh"] - revenue, 2)
        if tick.year >= 1954:                                       # A-GV32 from 1954; the approved 1952-53 speeches stay as they were
            doc["speech_heads"] = {**{h: round(float(v), 2) for h, v in heads_all.items() if h not in heads and h not in (RATION_HEAD, RECAP_HEAD, GRANT_HEAD)},   # A-GV32: the heads the total is built from
                                   **doc["heads"], **({RATION_HEAD: round(ration_line, 2)} if ration_line else {}), **({RECAP_HEAD: recap["amount_lakh"]} if recap else {}),
                                   **({GRANT_HEAD: round(grant_line, 2)} if grant_line else {})}
        rows = [{"id": f"GB-{tick.year}-{n:02d}", "year": tick.year + 1 if tick.month >= 7 else tick.year, "kind": "add_to_head", "head": h,
                 "lakh": d, "title": f"Budget {tick.year}: {h}", "source": f"budget:{tick.year}"} for n, (h, d) in enumerate(sorted(doc["delta"].items()), 1)]
        if recap:
            rows.append({"id": f"GB-{tick.year}-recap", "year": rows[0]["year"] if rows else tick.year + 1, "kind": "set_head",
                         "head": RECAP_HEAD, "lakh": recap["amount_lakh"], "title": "B2: recapitalise the industry account",
                         "source": f"budget:{tick.year}"})
        if rat:                                                    # A-RT8: the subsidy is spent in the economy (econ's ledger), not only financed
            rows.append({"id": f"GB-{tick.year}-ration", "year": rows[0]["year"] if rows else (tick.year + 1 if tick.month >= 7 else tick.year), "kind": "set_head",
                         "head": RATION_HEAD, "lakh": econ_line, "title": "E2: the ration subsidy", "source": f"budget:{tick.year}"})
        if grant_line:                                             # A1 (A-LBD-23b)
            rows.append({"id": f"GB-{tick.year}-lbgrant", "year": tick.year + 1 if tick.month >= 7 else tick.year, "kind": "set_head",
                         "head": GRANT_HEAD, "lakh": round(grant_line, 2), "title": "Grant to the village panchayats (Act 12 of 1959)", "source": f"budget:{tick.year}"})
        self._abkari_row(world, tick, doc)                          # C2 (D32): nothing unless abkari.links.revenue is live
        ap_doc = self._annual_plan(world, tick, revenue, doc, rows, res)
        if ap_doc is not None:
            doc["annual_plan"] = ap_doc
            res.assumptions += ["A-PF-P1", "A-PF-P2", "A-PF-P3", "A-PF-P4"]
        self.ledger_rows = rows
        fin = self._plan_financing(world, tick, doc["deficit_lakh"] + (recap["amount_lakh"] if recap else 0.0), revenue, doc["spending_lakh"], rng, res)
        doc["financing"] = {"primary": fin["primary"], "mix": {k: round(v, 4) for k, v in fin["mix"].items()}, "start": fin["start"], "rate": round(fin["rate"], 5)}
        doc["waterfall"] = {**fin["split"], "need_lakh": fin["need_lakh"], "posted": True}
        doc["service_lines"] = fin["service_lines"]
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
        world.put("government.recap", {}, self.key)

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()      # off in the approved years: nothing to import

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        res = Result()
        self._refresh_levers(world, tick)
        if tick.label < self.cfg["active_from"]:
            return res
        if not self.in_force:
            self.in_force = sorted(self._cat().in_force(tick.label))
        from .. import fin_links as fl                        # K3 F9: keep the RBK's last paper market (published each December) while F9 is live
        rb = fl.read(world, "finance.rbk", tick.label, "F9")
        if rb and rb.get("paper_market"):
            self.f9_paper = {k: rb["paper_market"].get(k) for k in ("capacity", "yield", "ask", "devolvement")}
        self._abias = dict(entities.mod_raw(world, "gov_bias", {}) or {})
        dirs = (getattr(world, "steer", None) or {}).get("directives") or []       # B2 (Q5): the steer's forbid and bias directives, this month
        self._steer_forbid = tuple(str(d["forbid"]) for d in dirs if d.get("forbid") and (not d.get("until") or tick.label < str(d["until"])))
        self._steer_bias = tuple((str(d["bias"]), float(d["logit"])) for d in dirs if d.get("bias") and d.get("logit") is not None)
        choices: list[dict] = []
        forks: list[dict] = []
        lab = self._get(world, "~labour.month", {}) or {}
        if lab.get("active"):
            self.strike_hist.append(int(bool(lab.get("striking"))))
            self.strike_hist = self.strike_hist[-12:]
        self._ch = self._channels(world, tick)                     # T-0076: the problem channels, then the salience stock they feed
        self._salience_update(world, tick, self._ch)
        self._ch.update({f"salience_{i}": v for i, v in self.salience.items()})
        self._ministry_and_platforms(world, tick, res)
        self._release_exec(tick, res, world)
        self._finance(tick, res)
        self._steer_plan(world, tick, res)
        for pid in self._passed_now:
            choices.append({"label": tick.label, "pass": "vote", "id": pid, "passed": True, "prob": None})
        self._passed_now = []
        self._sync_bills(world, tick, choices)
        self._executive(world, tick, rng, res, choices, forks)
        if tick.month in self.cfg["passes"]["legislative_months"]:
            self._legislative(world, tick, rng, res, choices, forks)
        doc = None
        if tick.month == int(self.cfg["passes"]["budget_month"]):
            doc = self._budget(world, tick, rng, res)
        lg = self._local_grant(world, tick)                         # A1 (A-LBD-23b): after the budget, so a July start is booked by the budget
        if lg is not None:
            world.put("government.local_grant", lg, self.key)
            res.assumptions.append("A-LBD-23b")
        world.put("government.choices", choices, self.key)
        world.put("government.forks", forks, self.key)
        world.put("government.ledger_rows", list(self.ledger_rows) + list(self.tax_rows), self.key)
        recap = dict(doc.get("recap") or {}) if doc is not None else {}
        tr = self._monthly_transfers(tick)
        if tr:                                       # T-0125: KIDC capital and the Development Loan, every month (with the budget's own top-up in its month)
            recap = {**recap, **tr, "label": tick.label, "amount_lakh": float(recap.get("amount_lakh", 0.0)) + sum(tr.values())}
        if doc is not None:
            if recap:
                doc["recap"] = recap
            world.put("government.budget", doc, self.key)
        if doc is not None or tr:
            world.put("government.recap", recap, self.key)
        if self.plan is not None:
            plan_put = {"fulfilment": self.plan["fulfilment"], "departure": self.plan["departure"], "shares": dict(self.plan["shares"]),
                        "term": plan_kit.approval_term(self.plan)}
            if "outlay_lakh" in self.plan:
                plan_put["outlay_lakh"] = self.plan["outlay_lakh"]
                plan_put["outlay_by_sector_lakh"] = dict(self.plan["outlay_by_sector_lakh"])
            world.put("government.plan", plan_put, self.key)
        world.put("government.state", {"in_force": len(self.in_force), "bills": len(self.bills), "family": self.family,
                                       "ministry_changes": self.ministry_changes, "platforms": self.platforms, "pending_exec": len(self.pending_exec),
                                       "salience": dict(self.salience), "salience_inputs": self.salience_inputs, "promises": sorted(self.bias)}, self.key)
        for f in forks:
            res.proposals.append({"engine": self.key, "kind": "fork", "label": tick.label, **f})
            if f["stop"] and self.stop_on_fork and not getattr(world, "halt", None):
                world.halt = {"label": tick.label, "engine": self.key, "reason": f"fork: {f['id']} ({'; '.join(f['reasons'])})"}
        res.indicators = {"gov_adopted": sum(1 for c in choices if c["pass"] == "executive"),
                          "gov_bills_in": sum(1 for c in choices if c["pass"] == "legislative"),
                          "gov_acts_passed": sum(1 for c in choices if c["pass"] == "vote" and c["passed"]),
                          "gov_forks": len(forks), "gov_in_force": len(self.in_force)}
        if tick.label >= "1953-01":
            res.indicators["equalisation_account_lakh"] = round(self.equalisation_account_lakh, 2)
        res.assumptions = ["A-GV1", "A-GV2", "A-GV10", "A-GV11"] + (["A-EQ1"] if tick.label >= "1953-01" else [])
        return res

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "government.json").write_text(json.dumps({"in_force": self.in_force, "bills": self.bills, "s0": self.s0,
                                                            "bias": self.bias, "ledger_rows": self.ledger_rows, "tax_rows": self.tax_rows, "bank_failed_at": self.bank_failed_at, "family": self.family, "adopted_at": self.adopted_at, "pending_exec": self.pending_exec, "financing": self.financing, "mkt": self.mkt, "wm": self.wm, "ext": self.ext, "ministry_sig": list(self.ministry_sig) if self.ministry_sig is not None else None, "last_election": self.last_election, "ministry_changes": self.ministry_changes, "platforms": self.platforms, "salience": self.salience, "strike_hist": self.strike_hist, "equalisation_account_lakh": self.equalisation_account_lakh, **({"lbgrant": self.lbgrant} if self.lbgrant.get("paid_lakh") or self.lbgrant.get("supp") else {}), **({"f9_paper": self.f9_paper} if getattr(self, "f9_paper", None) else {}), **({"abkari_applied": self.abkari_applied} if getattr(self, "abkari_applied", None) else {}), **({"plan": self.plan} if self.plan is not None else {}), **({"credits": self.credits} if getattr(self, "credits", None) else {})}), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "government.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.in_force, self.bills, self.s0 = d["in_force"], d["bills"], d["s0"]
            self.bias, self.ledger_rows, self.family = d["bias"], d["ledger_rows"], d["family"]
            self.adopted_at = d.get("adopted_at", {})
            self.tax_rows = d.get("tax_rows", [])
            if d.get("f9_paper"):
                self.f9_paper = d["f9_paper"]
            self.abkari_applied = float(d.get("abkari_applied", 0.0) or 0.0)
            self.bank_failed_at = d.get("bank_failed_at")
            self.pending_exec, self.financing = d.get("pending_exec", []), d.get("financing", {})
            self.mkt, self.wm = d.get("mkt", {"stock": 0.0, "interest_annual": 0.0}), d.get("wm", {"stock": 0.0})
            self.ext = d.get("ext", {"stock": 0.0, "interest_annual": 0.0})
            self.ministry_sig = tuple(d["ministry_sig"]) if d.get("ministry_sig") is not None else None
            self.last_election, self.ministry_changes, self.platforms = d.get("last_election"), d.get("ministry_changes", 0), d.get("platforms", {})
            self.salience, self.strike_hist = d.get("salience", {}), d.get("strike_hist", [])
            self.equalisation_account_lakh = float(d.get("equalisation_account_lakh", 0.0))
            self.plan = d.get("plan")
            self.credits = d.get("credits") or {}
            self.lbgrant = d.get("lbgrant") or {"paid_lakh": 0.0, "supp": []}


def _matches(entry_id: str, key: str) -> bool:
    """B2: a directive's target matches a catalogue entry by its id, or by a prefix ending in '.' (a family or a domain, e.g. `land.`)."""
    return entry_id == key or (key.endswith(".") and entry_id.startswith(key))
