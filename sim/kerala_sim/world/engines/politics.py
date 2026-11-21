from __future__ import annotations

import json
import re
from pathlib import Path
import yaml

from ... import paths
from ..contract import BaseEngine, Result, Tick, labels
from ..errors import ModeError, ShadowLeak
from ...politics import covert, leaders, report, regional, highrange, wings, community, campaign
from ...politics.params import CLASSES, COMMUNITIES
from ..events import make_event
from ...politics.world import PoliticalWorld
from .. import news
from .agriculture import prev_label
from .politics_lb import LocalBodiesMixin
from kerala_sim import yamlcache


SYSTEM_OF_OPTION = {
    "first past the post kept; a change left to statute": "fptp",
    "German-style MMP written into the constitution": "mmp",
    "list proportional representation": "pr",
}


class ResolvedSystem(tuple):
    """Tuple of (system, system_source) that also compares equal to system str."""

    def __new__(cls, system: str, system_source: str):
        return super().__new__(cls, (system, system_source))

    @property
    def system(self) -> str:
        return self[0]

    @property
    def system_source(self) -> str:
        return self[1]

    def __eq__(self, other):
        if isinstance(other, str):
            return self[0] == other
        return super().__eq__(other)


def resolve_system(con: dict | None, cutoff: str | None = None) -> ResolvedSystem:
    con = con or {}
    opt = con.get("electoral_system")
    source = con.get("electoral_source")
    label = con.get("electoral_label")
    cutoff_val = cutoff if cutoff is not None else "9999"
    if opt and (source == "approved" or (label or "9999") <= cutoff_val):
        system = SYSTEM_OF_OPTION.get(opt, "fptp")
        system_source = f"constitution: {opt} ({source}, {label})"
    else:
        system = "fptp"
        system_source = f"constitution: not decided by {cutoff_val}, fptp"
    return ResolvedSystem(system, system_source)


def _load_adapters(path: Path | None = None) -> dict:
    p = path or Politics.ADAPTERS_PATH or (paths.SIM / "params" / "world_adapters.yaml")
    p = Path(p)
    if p.is_file():
        return yamlcache.load(p) or {}
    return {}


def _load_trigger() -> dict:
    p = paths.SIM / "params" / "mmp_trigger.yaml"
    if p.is_file():
        return yamlcache.load(p) or {}
    return {}


MONTHS = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


class Politics(LocalBodiesMixin, BaseEngine):
    """Monthly politics engine adapter wrapping kerala_sim.politics.world.PoliticalWorld."""

    NEWS_PATH = None
    ADAPTERS_PATH = None
    key = "politics"
    cadence = frozenset({"M"})
    calendar_keys = ("politics", "opinion", "government", "elections")
    reads = (
        "econ.politics_inputs",
        "agriculture.food",
        "money.month",
        "~hazards.outcomes",
        "~health.month",
        "effects.news",
        "~legislature.constitution",
        "~effects.facts",
        "~labour.month",
        "~commodities.month",
        "~econ_m.sector_month",
        "~agriculture.ration",
        "~government.plan",
        "~population.vitals",
        "demography.N",                 # A-PO-R1: this month's (demography runs in `physical`, after its January re-base)
        "~finance.households",          # D42 O10: declared (the K3 link, politics.py:977)
    )
    handles = ("strike", "flood", "bank_failed", "load_shedding", "wage_settlement", "act_passed", "policy_adopted")      # T-0059: params/impacts/politics.yaml
    writes = ("politics.approval", "politics.intention", "politics.unrest", "politics.proposals_seen", "politics.covert_labour")

    def __init__(self) -> None:
        self.pw: PoliticalWorld | None = None
        self.cpi_hist: list[float] = []
        self._election_due_years: set[int] = set()
        self._election_done_years: set[int] = set()
        self.news_active: list[dict] = []
        self._news_cfg = None
        self._last_was_import = False
        self._mmp_proposed = False
        self.mmp_risk: dict[int, float] = {}
        self._camp_prev: dict | None = None               # T-0111: last month's expected shares, inside a campaign window only

    def load_canon(self, world, tick: Tick, canon) -> Result:
        rec = canon.month(tick.label).record
        self.cpi_hist.append(rec["money"]["cpi_kerala"])
        ind = rec["indicators"]
        world.put("politics.approval", ind["govt_approval_pct"], self.key)
        world.put(
            "politics.intention",
            {
                "kerala_state_congress": ind["intention_ksc"],
                "communist_party": ind["intention_cpk"],
            },
            self.key,
        )
        world.put("politics.unrest", ind["unrest"], self.key)
        self._last_was_import = True
        return Result()

    def _campaign_election(self, world, tick: Tick) -> str | None:
        """T-0111 (A-PO-K1): the election month whose campaign window holds this month (from 1956), else None. The month comes from the steer's `elections`."""
        for yy in (tick.year, tick.year + 1):
            month = self._election_cfg(yy, world)[0]
            if month and campaign.window(tick.label, month):
                return month
        return None

    def _tag_news_start(self, tick: Tick) -> None:
        """T-0111 (A-PO-K2): from 1956 every news item carries the month it started. An item first seen in the first 1956 month whose source does not
        carry that month came from the saved 1955 state and is marked 'carried' (never counted double)."""
        first = tick.label == f"{campaign.cfg()['from_year']}-01"
        for it in self.news_active:
            if "start" not in it:
                it["start"] = "carried" if first and not str(it.get("source", "")).endswith(tick.label) else tick.label

    @staticmethod
    def _formation(world, tick: Tick) -> dict:
        """The politics.formation.* levers at this month (policy/params/politics_formation.yaml); all off without a params engine."""
        try:
            on = float(world.param("politics.formation.new_ministry", tick.label) or 0.0) >= 1.0
            return {"new_ministry": on, "approval": float(world.param("politics.formation.honeymoon_approval", tick.label)),
                    "blend": float(world.param("politics.formation.honeymoon_blend", tick.label))}
        except Exception:
            return {"new_ministry": False}

    def _campaign_news(self, world, tick: Tick, camp_label: str | None, rng) -> list[dict]:
        """Tag starts (from 1956) and, in the campaign window, draw the month's campaign events into the news (A-PO-K3). Returns the drawn events."""
        if self.pw is None or (tick.year < campaign.cfg()["from_year"] and camp_label is None):
            return []
        self._tag_news_start(tick)
        if camp_label is None:
            return []
        try:                                    # A-PC-E1 (1960 halt 6): the community bodies' leanings, from the lever's date
            self.pw.endorse_leanings = float(world.param("politics.campaign.endorse_leanings", tick.label) or 0.0) >= 1.0
        except Exception:
            self.pw.endorse_leanings = False
        evs = campaign.draw_events(self.pw, tick.label, rng, self.pw.intention())
        for n, e in enumerate(evs):
            e["id"] = f"campaign-{tick.label}-{e['kind']}-{n + 1}"
            self.news_active.append({"source": f"campaign:{e['kind']}:{tick.label}", "event": e["event"], "left": int(e["months"]), "start": tick.label})
            campaign.kick(self.pw, e["event"], float(campaign.cfg()["campaign_news_mult"]))      # A-PO-K6: the event also lands at once as a transient shift of approval
        return evs

    def _active_news_tick(self, camp_label: str | None = None) -> list[dict]:
        """Events to pass this month: the event of every active item; then decrement `left` and drop items at 0. News that started inside the campaign
        window of the election in `camp_label` passes with ``mult`` = campaign_news_mult (T-0111, A-PO-K2)."""
        # A-PO-S1c (weak): on the direct path (A-PO-S1b) a hazard's approval is scaled back, since its size was tripled in
        # 1950 to move the slow target; stories, dated and steering news keep their size
        # News that began before news_direct_from stays on the slow target (no jump at the switch)
        PP = self.pw.P if self.pw is not None else {}
        sc = float(PP.get("news_direct_hazard_scale", 1.0))
        cut = int(PP.get("news_direct_from", 9999))
        mult = float(campaign.cfg()["campaign_news_mult"])
        events = []
        for item in self.news_active:
            ev, src = item["event"], str(item.get("source", ""))
            if "approval" in ev:
                m = re.search(r"(1[89]\d\d|20\d\d)-\d\d", src)
                if m and int(m.group(1)) < cut:
                    ev = dict(ev, legacy=True)
                elif src.startswith("hazard:"):
                    ev = dict(ev, direct_scale=sc)
            if camp_label and campaign.window(item.get("start", ""), camp_label):
                ev = {**ev, "mult": mult}
            events.append(ev)
        for item in self.news_active:
            item["left"] -= 1
        self.news_active = [item for item in self.news_active if item["left"] > 0]
        return events

    def handover(self, world, tick: Tick, canon) -> None:
        prev = prev_label(tick.label)
        if canon.last_label(prev) != prev:
            raise ModeError("politics handover only at the end of an approved span")

        pol_dir = canon.run_for(prev).politics_dir()
        self.pw = PoliticalWorld.load(pol_dir)
        world.put("politics.proposals_seen", len(self.pw.proposals), self.key)

        if not self.cpi_hist:
            for lbl in labels(canon.first_label(), prev):
                if canon.covers(lbl):
                    self.cpi_hist.append(canon.month(lbl).record["money"]["cpi_kerala"])

    def _election_cfg(self, year: int, world=None) -> tuple[str | None, str | None, bool, dict]:
        """(month, system, autonomous, cfg_entry) from world_adapters.yaml politics.elections[str(year)] (None, None, False, {} if absent).
        When the World carries a steering object (world.steer, D6 §1), its elections and autonomy are read instead."""
        steer = getattr(world, "steer", None)
        if steer is not None:
            autonomous = bool((steer.get("autonomy") or {}).get("autonomous", False))
            el = (steer.get("elections") or {}).get(str(year))
            if not el or not isinstance(el, dict):
                return None, None, autonomous, {}
            return el.get("month"), el.get("system"), autonomous, el
        cfg = _load_adapters().get("politics", {})
        autonomous = bool(cfg.get("autonomous", False))
        elections = cfg.get("elections", {}) or {}
        el = elections.get(str(year))
        if not el or not isinstance(el, dict):
            return None, None, autonomous, {}
        month = el.get("month")
        system = el.get("system")
        return month, system, autonomous, el

    def _impacts(self) -> dict:
        if getattr(self, "_imp", None) is None:
            import yaml
            self._imp = yamlcache.load((paths.SIM / "params" / "impacts" / "politics.yaml"))
        return self._imp

    def _enactment(self, tick: Tick, event: dict) -> Result:
        """F02 (T-0069b): an enacted catalogue entry with a `politics` key gives the politics world a `policy` shock, whose grievance and
        approval effects then act every year it is in force; a `repeal` key (a politics key) removes the policy (`policy_repeal`)."""
        res = Result()
        base = {"engine": "politics", "approved": True, "years": [tick.year]}
        if event.get("repeal"):
            self.pw.apply_shock({**base, "type": "policy_repeal", "policy": event["repeal"], "id": f"gov-repeal-{event['repeal']}-{tick.label}"}, tick.year, None, force=True)
            res.assumptions.append("A-GV-F02")
        key = event.get("politics")
        if key:
            scale = 1.0
            for ins in event.get("instrument") or []:      # T-0068b: a land ceiling relieves grievance only for the share of surplus not evaded
                if isinstance(ins, dict) and ins.get("param") == "land.evasion.share" and isinstance(ins.get("value"), (int, float)):
                    scale = max(0.0, 1.0 - float(ins["value"]))
            self.pw.apply_shock({**base, "type": "policy", "policy": key, "scale": scale, "id": f"gov-{event.get('policy')}-{tick.label}"}, tick.year, None, force=True)
            res.assumptions.append("A-GV-F02")
        return res

    def handle(self, world, tick: Tick, event: dict, rng) -> Result:
        """T-0059 item 2: a bus item becomes a news item (params/impacts/politics.yaml), from 1952-01. Hazards-made strike items (a general strike) are skipped: their news is the legacy path's."""
        if tick.year < 1952:
            return Result()
        if event.get("kind") in ("act_passed", "policy_adopted"):
            return self._enactment(tick, event)
        spec = self._impacts().get(event.get("kind"))
        if not spec or (event.get("kind") == "strike" and event.get("source") == "hazards"):
            return Result()
        self.news_active.append({"source": f"bus:{event['kind']}:{event.get('id', '')}", "event": news.event_of(spec), "left": int(spec["months"])})
        return Result(assumptions=[spec.get("assumption", "A-PO-I1")])

    # ------------------------------------------------------------------ T-0089 part A: the steering-shock bridge and the C inputs
    @staticmethod
    def _c() -> dict:
        from ...politics.params import c_params
        return c_params()

    def _resolve_size(self, value, where: str) -> float:
        """A steering-file size that is a number, or an A-PO-C* reference string ("A-PO-C4 (weak)") resolved from params/politics_1955.yaml."""
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str) and "A-PO-C4" in value:
            return float(self._c()["c4"]["salience_econ"])
        raise ValueError(f"{where}: cannot resolve the size {value!r}")

    def _seed_support(self, v: dict) -> float:
        ss = v.get("seed_support")
        if isinstance(ss, (int, float)):
            return float(ss)
        if isinstance(ss, (list, tuple)) and ss:
            return float(sum(ss) / len(ss))
        return float(self._c()["c3"]["seed_support"][v["key"]])          # A-PO-C3 (a string reference in the file)

    def _bridge(self, world, tick: Tick) -> list[dict]:
        """T-0089 item 1 (A-PO-B1): apply the steering file's `engine: politics` shocks whose month is this one (from 1955, or `bridge: true`).
        Every applied shock writes a draw record {kind: steer, id, label, outcome} for run-review."""
        from .. import steer as S
        steer = getattr(world, "steer", None)
        if not steer or self.pw is None:
            return []
        draws = []
        for sh in S.bridged(steer, "politics"):
            if sh["label"] != tick.label:
                continue
            v, t, sid = sh["value"], sh["value"]["type"], sh["id"]
            base = {"id": sid, "engine": "politics", "years": [tick.year]}
            if t == "reposition":
                self.pw.apply_shock({**base, "type": "reposition", "party": v["party"], "pos": dict(v["pos"])}, tick.year, None, force=True)
                out = f"{v['party']} repositioned on {', '.join(f'{k} to {x}' for k, x in v['pos'].items())}"
            elif t == "movement_spawn":
                target = dict(v.get("target") or {})
                if v.get("language"):
                    target["language"] = list(v["language"])
                pos = None
                if v.get("pos"):
                    from ...politics.params import AXES
                    pos = [float(v["pos"][a]) if a in v["pos"] else float("nan") for a in AXES]
                support = self._seed_support(v)
                spawn = {**base, "type": "movement_spawn", "key": v["key"], "name": v.get("name"), "issue": v["issue"],
                         "divisions": v.get("divisions"), "endorse": dict(v.get("endorse") or {}), "radicalism": v.get("radicalism"),
                         "seed_support": support, "pos": pos, "target_groups": target or None}
                self.pw.apply_shock({k: x for k, x in spawn.items() if x is not None}, tick.year, None, force=True)
                if v.get("language"):                                # a language movement lives only in its language's cells
                    mv = next((m for m in self.pw.movements if m.key == v["key"]), None)
                    if mv is not None:
                        mv.languages = [("malayalam", "other").index(x) for x in v["language"]]
                out = f"{v.get('name') or v['key']} spawned on {v['issue']} (seed support {support:.4f} of its target)"
                if v.get("party_later"):
                    out += f"; recorded, NOT applied: {v['party_later']}"
            elif t == "event":
                ev = {}
                for k in ("grievance", "approval", "salience"):
                    if k in v:
                        ev[k] = ({a: self._resolve_size(x, sid) for a, x in v[k].items()} if isinstance(v[k], dict) else float(v[k]))
                if v.get("target"):
                    ev["target"] = dict(v["target"])
                self.news_active.append({"source": f"steer:{sid}:{tick.label}", "event": ev, "left": int(v["months"])})
                out = f"opinion event for {int(v['months'])} months: {json.dumps({k: x for k, x in ev.items() if k != 'target'})}"
            elif t == "party_found":                               # T-0111 (A-PO-B2): a founding the user approved
                spec = {**base, "type": "party_found"}
                for k in ("from_movement", "party", "key", "name", "short", "pid_from"):
                    if k in v:
                        spec[k] = v[k]
                before = {q.key for q in self.pw.parties}
                self.pw.apply_shock(spec, tick.year, None, force=True)
                new = [q for q in self.pw.parties if q.key not in before]
                out = f"party founded: {new[0].name} ({new[0].short})" if new else "party_found: nothing founded (the party already exists)"
            elif t == "lists_dissolve":                            # T-0111 step 6 (A-PO-D1)
                spec = {**base, "type": "lists_dissolve", "party": v["party"], "into": v["into"]}
                for k in ("to_parties", "drift"):
                    if k in v:
                        spec[k] = v[k]
                self.pw.apply_shock(spec, tick.year, None, force=True)
                out = f"{v['party']} dissolves into {v['into']} and the established parties ({self.pw.lists_dissolved['to_parties']:.0%} of its party ID to them)"
            elif t == "front_form":                                # A-PO-W5: a pre-poll front the user approved (seat-sharing at by-elections and elections)
                self.pw.apply_shock({**base, "type": "front_form", "name": v["name"], "members": list(v["members"]), "leader": v.get("leader")}, tick.year, None, force=True)
                out = f"front formed: {v['name']} ({', '.join(v['members'])})"
            elif t == "party_rename":                              # T-0111 (A-PO-B4)
                old = self.pw.party(v["party"]).name
                self.pw.apply_shock({**base, "type": "party_rename", "party": v["party"], "name": v["name"], "short": v["short"]}, tick.year, None, force=True)
                out = f"{old} renamed {v['name']} ({v['short']})"
            elif t == "party_split":                               # T-0111 (A-PO-B2): a split the user approved
                spec = {**base, "type": "party_split", "party": v["party"]}
                for k in ("wing", "key", "name", "short", "pos", "fraction", "leader", "mlas"):
                    if k in v:
                        spec[k] = v[k]
                before = {q.key for q in self.pw.parties}
                self.pw.apply_shock(spec, tick.year, None, force=True)
                new = [q for q in self.pw.parties if q.key not in before]
                out = f"{v['party']} splits: {new[0].name} ({new[0].short}) breaks away" if new else "party_split: nothing split"
            else:                                                  # story with a party_split_hazard_mult (S3)
                if getattr(self.pw, "hazard_mult", None) is None:
                    self.pw.hazard_mult = {}
                for party, mult in v["party_split_hazard_mult"].items():
                    self.pw.hazard_mult[party] = [float(mult), int(v["months"])]
                out = f"split hazard of {', '.join(v['party_split_hazard_mult'])} multiplied by {', '.join(str(x) for x in v['party_split_hazard_mult'].values())} for {int(v['months'])} months"
            draws.append({"kind": "steer", "p": 1.0, "outcome": t, "text": f"{sid}: {out}", "id": sid, "label": tick.label, "item": sh.get("item"), "proposal": False})
        return draws

    FOUND_SPLIT_FROM = 1956

    def _apply_drawn_foundings(self, world, tick: Tick, new_props: list, res_draws: list) -> None:
        """T-0111 (A-PO-B3): a drawn `party_found` or `party_split` (from 1956) is, in an autonomous run, applied at once as an unapproved draw (so
        ensembles show its effect; the draw record says so); in a run that is not autonomous the run halts for the user, like the other major draws,
        and the proposal stays unapplied."""
        if tick.year < self.FOUND_SPLIT_FROM:
            return
        major = [p for p in new_props if p["kind"] in ("party_found", "party_split")]
        if not major:
            return
        autonomous = self._election_cfg(tick.year, world)[2]
        from .. import steer as _steer
        for p in major:
            dec = _steer.declined(world, p["kind"], tick.label, (p.get("shock") or {}).get("party"))
            if dec:                                                # B1: the user declined this draw at its halt: not applied, no halt
                p["declined_by_steer"] = dec["id"]
                for d in res_draws:
                    if d.get("id") == p["id"]:
                        d["text"] += f" (declined by the user: {dec['id']})"
                        d["declined"] = True
                continue
            if autonomous:
                self.pw.apply_shock({**p["shock"], "years": [tick.year]}, tick.year, None, force=True)
                p["applied_unapproved"] = True
                for d in res_draws:
                    if d.get("id") == p["id"]:
                        d["text"] += " (applied as an unapproved draw: autonomous run)"
                        d["applied_unapproved"] = True
            elif self._steer_covers(world, tick, p):
                p["superseded_by_steer"] = True                   # A-PO-W4: the user decided this draw; the steer's own shock applies it
            elif not world.halt:
                world.halt = {"label": tick.label, "engine": self.key, "reason": f"{p['kind']} drawn: {p['text']} (a proposal for the user)"}

    @staticmethod
    def _steer_covers(world, tick: Tick, p: dict) -> bool:
        """Whether the steering file carries a shock of the same kind for the same party in this month (the user's decision on this draw)."""
        steer = getattr(world, "steer", None) or {}
        party = (p.get("shock") or {}).get("party")
        for sh in steer.get("shocks") or []:
            v = sh.get("value") or {}
            if v.get("type") == p["kind"] and v.get("party") == party and v.get("label") == tick.label:
                return True
        return False

    def _hazard_countdown(self) -> None:
        hm = getattr(self.pw, "hazard_mult", None)
        if not hm:
            return
        for party in list(hm):
            hm[party][1] -= 1
            if hm[party][1] <= 0:
                del hm[party]
        if not hm:
            self.pw.hazard_mult = None

    def _school_leavers(self, world, tick: Tick) -> float:
        """A-PO-C1: the school-leaver index = the year-on-year rise of adult literacy (society engine) over leavers_ref_dlit, clipped 0..2; 1.0 until two years are known."""
        lit = getattr(world.by_key.get("society"), "literacy", None) or {}
        ys = sorted(int(k) for k in lit if int(k) <= tick.year)[-2:]
        if len(ys) < 2:
            return 1.0
        d = float(lit[ys[1]] if ys[1] in lit else lit[str(ys[1])]) - float(lit[ys[0]] if ys[0] in lit else lit[str(ys[0])])
        return float(min(2.0, max(0.0, d / float(self._c()["c1"]["leavers_ref_dlit"]))))

    def _c_inputs(self, world, tick: Tick, inp: dict, u_in) -> None:
        """T-0089 from 1955: A-PO-C1 (the educated-unemployment grievance input `edu_unemp`) and A-PO-C2 (the party-identification drift rate on the political world)."""
        c = self._c()
        if tick.year < c["bridge_from"] or self.pw is None:
            return
        if u_in is not None:
            inp["edu_unemp"] = float(c["c1"]["coef"]) * float(u_in) * self._school_leavers(world, tick)
        self.pw.pid_drift = float(c["c2"]["pid_drift"])

    def _unemployment_in(self, world, tick: Tick) -> float | None:
        """T-0059 item 1 (L03, A-PO-L03): labour's unemployment relative to its level at the handover, times the default 0.10; None before labour publishes (the default stays)."""
        if tick.year < 1952:
            return None
        try:
            u = float((world.get("~labour.month", self.key) or {}).get("unemployment_rate") or 0.0)
        except KeyError:
            return None
        if u <= 0.0:
            return None
        if getattr(self, "_u0", None) is None:
            self._u0 = u
        return float(self._impacts()["unemployment_default"]) * u / self._u0

    def _growth_per_head(self, world, growth_total: float) -> float:
        """A-EC-G1: econ's total real growth less natural population growth, from the population engine's annual birth and death
        rates (last month's). 2.5% a year when the rates are missing."""
        try:
            vit = world.get("~population.vitals", self.key) or {}
        except KeyError:
            vit = {}
        pg = (float(vit["cbr"]) - float(vit["cdr"])) / 1000.0 if vit.get("cbr") is not None and vit.get("cdr") is not None else 0.025
        return (1.0 + float(growth_total)) / (1.0 + pg) - 1.0

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        growth = world.get("econ.politics_inputs", self.key)["growth"]
        growth_neutral = None
        gpf = _load_adapters().get("politics", {}).get("growth_per_head_from")
        if gpf is not None and tick.year >= int(gpf):              # A-EC-G1: per head, neutral 0
            growth, growth_neutral = self._growth_per_head(world, growth), 0.0
        cpi = world.get("money.month", self.key)["cpi_kerala"]
        self.cpi_hist.append(cpi)
        infl_yoy = cpi / self.cpi_hist[-13] - 1 if len(self.cpi_hist) >= 13 else 0.0
        inflation = max(0.0, infl_yoy)

        food = world.get("agriculture.food", self.key)
        food_prem_weight = world.param("adapter.politics.food_premium_weight")
        food_in = float(food["shortfall"] + food_prem_weight * food["open_market_premium"])
        union = world.param("adapter.politics.union")
        lang_status = world.param("adapter.politics.lang_status")

        y = tick.year
        m = tick.month
        self.pw.year = y + (m - 1) / 12

        if self._news_cfg is None:
            self._news_cfg = news.load(self.NEWS_PATH)
        if not self._last_was_import:
            try:
                lagged = world.get("~hazards.outcomes", self.key) or {}
            except KeyError:
                lagged = {}
            if world.mode_of("health", tick.year) == "native":
                # from 1952 epidemics come from the health engine, not the hazards catalogue (T-0054): a new outbreak last month is
                # the same news as the catalogue's `epidemic` (politics_news.yaml)
                try:
                    if (world.get("~health.month", self.key) or {}).get("new_outbreaks"):
                        lagged = {**lagged, "epidemic": {}}
                except (KeyError, ShadowLeak):
                    pass
            self.news_active += news.from_hazards(lagged, self._news_cfg, prev_label(tick.label))
        self._last_was_import = False
        self.news_active += news.dated_for(tick.label, self._news_cfg)
        news_file = paths.SIM / "params" / f"news_{tick.year}.yaml"
        if news_file.is_file():
            if not hasattr(self, "_yearly_news"):
                self._yearly_news = {}
            if tick.year not in self._yearly_news:
                self._yearly_news[tick.year] = news.load(news_file)
            dated_items = news.dated_for(tick.label, self._yearly_news[tick.year])
            entries = [e for e in self._yearly_news[tick.year].get("dated", []) if e.get("label") == tick.label]
            for item, entry in zip(dated_items, entries):
                if "id" in entry:
                    item["id"] = entry["id"]
                    item["source"] = f"dated:{entry['id']}:{tick.label}"
                if "issue" in entry:
                    item["issue"] = entry["issue"]
            self.news_active += dated_items
        try:
            effects_news = world.get("effects.news", self.key) or []
        except KeyError:
            effects_news = []
        self.news_active += effects_news
        if tick.label >= "1956-01":                                # T-0111 (A-RG16..18, A-PO-W2): the dated corrections and the seeded wings, once each
            regional.dated_corrections(self.pw, tick.label)
            wings.seed_wings(self.pw, tick.label)
            community.seed(self.pw, tick.label)                    # T-0111 (A-PO-L1, A-PO-L3): the League's base community and its dated refit
        bridge_draws = self._bridge(world, tick)                # T-0089 item 1 (A-PO-B1): the steering file's politics shocks, from 1955
        camp_label = self._campaign_election(world, tick)
        camp_events = self._campaign_news(world, tick, camp_label, rng)         # T-0111 step 3 (A-PO-K1..K3): tag news starts, draw the window's events
        events = self._active_news_tick(camp_label)

        inp = {
            "growth": growth,
            "inflation": float(inflation),
            "union": union,
            "lang_status": lang_status,
            "food": food_in,
            "events": events,
            "policy_effects": list(self.pw.policies_in_force),
        }
        if growth_neutral is not None:
            inp["growth_neutral"] = growth_neutral
            self._growth_in = round(float(growth), 4)
        u_in = self._unemployment_in(world, tick)
        if u_in is not None:
            inp["unemployment"] = u_in
        self._c_inputs(world, tick, inp, u_in)                    # T-0089 items 3 and 4 (A-PO-C1, A-PO-C2), from 1955
        j1_events = self._j1_pre(world, tick, inp)
        self._reshare_pre(world, tick)                          # A-PO-W6: a breakaway's support made local (one month, from params)
        self._rolls_pre(world, tick)                            # A-PO-R1..R4: January rolls from demography (before the class shares)
        self._lb_pre(world, tick)                               # D19 (A-LBD-*): the local bodies' January figures, from `local_bodies.from` (default 1959-01)
        self._hh_pre(world, tick, inp)
        self._j2_pre(world, tick, inp)
        try:                                                    # T-0079 J3: the plan's fulfilment index enters approval (absent until the Planning Board is in force)
            inp["plan_term"] = float((world.get("~government.plan", self.key) or {}).get("term", 0.0))
        except KeyError:
            pass
        if tick.label >= "1953-01":
            inp["events"] = list(inp["events"]) + regional.events(tick)       # T-0081 r2: the bounded outside push (A-RG7)
            regional.step(self.pw, tick, rng, world=world)
        if tick.label >= highrange.cfg()["active_from"]:
            inp["events"] = list(inp["events"]) + highrange.gap_events(tick.label)    # T-0087 item 6 (D4, A-RG14, hidden): inputs only, nothing is named
        self.pw.step(1 / 12, inp, rng, auto=True, legitimacy=self.pw.legitimacy())
        campaign.decay(self.pw, 1 / 12)                           # A-PO-K6: the transient fades
        self._hazard_countdown()                                  # T-0089 (S3): a story's split-hazard multiplier runs its months
        if camp_label is not None:                                # T-0111 (A-PO-K4): late momentum = momentum_k x the change in each party's expected share over the month
            now = self.pw.intention()
            self.pw.momentum = campaign.momentum(self._camp_prev, now)
            self._camp_prev = now
        else:
            self.pw.momentum = None
            self._camp_prev = None
        j1_events += self._j1_post(tick, rng)
        for ev in j1_events:                                      # T-0111 (A-PO-W4): a leader loss bumps that party's wing-tension split hazard
            if tick.year >= 1956 and any(q.key == ev["party"] for q in self.pw.parties):
                self.pw.note_bump(ev["party"])
        j2_events = self._j2_post(world, tick, rng)
        hr = highrange.step(self.pw, tick, rng)                             # T-0087 items 4, 5, 7: the settlement, its exposure, the Liberation Day
        self.news_active += hr["news"]
        hr_events = [{"date": f"1 {MONTHS[tick.month]}", "y": tick.year, "m": tick.month, "day": 1, "section": "society", "marker": "S", "importance": "high",
                      "text": t, "run_id": getattr(world, "run_id", ""), "engine": self.key} for t in hr["events"]]

        self._lb_month(world, tick)                              # D19 (A-LBD-8..12): the local elections, on their own random stream, from `local_bodies.from`
        props_seen = world.get("politics.proposals_seen", self.key)
        new_props = self.pw.proposals[props_seen:]
        res_proposals = []
        res_draws = []
        for p in new_props:
            res_proposals.append({"engine": "politics", **p})
            res_draws.append({
                "kind": "politics",
                "p": p["p"],
                "outcome": p["kind"],
                "text": p["text"],
                "id": p["id"],
                "proposal": True,
            })
        world.put("politics.proposals_seen", len(self.pw.proposals), self.key)
        self._apply_drawn_foundings(world, tick, new_props, res_draws)             # T-0111 (A-PO-B3): drawn foundings and splits, from 1956

        indicators_extra = {}
        assumptions = ["A-PO-N1", "A-PO-N2", "A-PO-N3", "A-PO-E1"]
        if tick.label >= "1953-01":
            assumptions.append("A-RG1")
            for m in self.pw.movements:
                if m.key in ("tamil_taluk", "canara"):
                    indicators_extra[f"mov_{m.key}_sup"] = round(m.national(self.pw.E.W), 4)
                    indicators_extra[f"mov_{m.key}_rad"] = round(m.radicalism, 3)
                    indicators_extra[f"mov_{m.key}_demand"] = m.demand
        y = tick.year
        if self.pw.due(y) and y not in self._election_done_years:
            month, system, autonomous, cfg_entry = self._election_cfg(y, world)
            if month is None:
                if y not in self._election_due_years:
                    self._election_due_years.add(y)
                    res_proposals.append({"engine": "politics", "kind": "general_election_due", "p": 1.0,
                        "id": f"election-due-{y}",
                        "text": f"General election due in {y} (last {self.pw.last_election}, term {self.pw.term_years} years). "
                                f"Set politics.elections.\"{y}\".month and system in sim/params/world_adapters.yaml."})
                    if not autonomous:
                        world.halt = {"label": tick.label, "engine": self.key,
                                      "reason": f"general election due in {y}: month and system not set"}
            elif tick.label == month:
                system_source = None
                con = {}
                if system == "constitution":
                    assumptions.append("A-PO-E2")
                    try:
                        con = world.get("~legislature.constitution", self.key) or {}
                    except KeyError:
                        con = {}
                    resolved = resolve_system(con, cfg_entry.get("cutoff"))
                    system = resolved.system
                    system_source = resolved.system_source

                if system_source is not None and system in ("mmp", "pr") and cfg_entry.get("mmp_rule") is None:
                    opt = con.get("electoral_system")
                    res_proposals.append({
                        "engine": "politics",
                        "kind": "electoral_design_needed",
                        "id": f"electoral-design-{y}",
                        "p": 1.0,
                        "text": (
                            f"The Constituent Assembly adopted {opt} ({con.get('electoral_source')}, {con.get('electoral_label')}). "
                            f"Approve the design before the {y} election: house size, constituency/list split, threshold (approved 1949 item C2)."
                        ),
                    })
                    if not autonomous:
                        world.halt = {
                            "label": tick.label,
                            "engine": self.key,
                            "reason": "the electoral design is needed (C2)",
                        }
                else:
                    n_before = len(self.pw.proposals)
                    seats_before = next((dict(h_.get("seats", {})) for h_ in reversed(self.pw.history) if h_.get("kind") == "election"), {})
                    res_draws.extend(self._delimit_for_election(world, tick, y))       # A-PO-R5: the last census's map, in force at this election
                    self.pw.formation = self._formation(world, tick)           # A-PO-F1/F2 (1961 builds A2, A3)
                    res = self.pw.run_election(y, rng, system=system or self.pw.system, rule=cfg_entry.get("mmp_rule"))
                    self._election_done_years.add(y)
                    seats = {k: int(v["seats"]) for k, v in res["parties"].items()}
                    shares = {k: round(float(v["share"]), 4) for k, v in res["parties"].items()}
                    if self.pw.leaders:                                                 # T-0079 J1: ouster after a defeat
                        j1_events += leaders.on_election(self.pw, seats_before, seats, y, rng)
                    gov = res.get("government") or {}
                    res_dict = {
                        "seats": seats,
                        "shares": shares,
                        "turnout": float(res["turnout"]),
                        "house": int(res["house"]),
                        "system": res["system"],
                        "government": {k: gov.get(k) for k in ("parties", "type", "seats", "hung")},
                    }
                    if system_source is not None:
                        res_dict["system_source"] = system_source
                    res_proposals.append({
                        "engine": "politics",
                        "kind": "general_election",
                        "p": 1.0,
                        "id": f"election-{y}",
                        "text": (
                            f"General election {month} ({res['system']}): seats {seats}; government "
                            f"{'/'.join(gov.get('parties', []))} ({gov.get('type', '?')}, {gov.get('seats', '?')}/{res['house']})"
                        ),
                        "result": res_dict,
                        "report_md": report.results(res, self.pw),
                    })
                    for p in self.pw.proposals[n_before:]:                 # e.g. hung_assembly
                        res_proposals.append({"engine": "politics", **p})
                    world.put("politics.proposals_seen", len(self.pw.proposals), self.key)
                    indicators_extra = {"election_held": 1, **{f"seats_{k}": v for k, v in seats.items()}}
                    if not autonomous and not cfg_entry.get("accepted"):     # A-PO-E4: an election the user accepted (steer elections."YYYY".accepted) runs on
                        world.halt = {
                            "label": tick.label,
                            "engine": self.key,
                            "reason": f"general election held in {month}: results are proposals for the user",
                        }

        cfg = _load_trigger()
        if (
            cfg
            and y >= cfg["from_year"]
            and tick.month == cfg["month"]
            and y not in self.mmp_risk
            and (self.pw.system or "fptp") == "fptp"
        ):
            assumptions.append("A-51b")
            risk = self.pw.majority_risk(y, cfg["party"], seed=int(world.seed) * 1000 + y, mc=int(cfg["mc"]))
            self.mmp_risk[y] = risk
            try:
                facts = world.get("~effects.facts", self.key) or {}
            except KeyError:
                facts = {}
            pressure = facts.get(cfg["pressure_fact"]) in cfg.get("pressure_values", [])
            thr = cfg["threshold"] - (cfg["pressure_cut"] if pressure else 0.0)
            indicators_extra["ksc_majority_risk"] = round(risk, 3)
            indicators_extra["mmp_fear_threshold"] = round(thr, 3)
            if risk >= thr and not self._mmp_proposed:
                self._mmp_proposed = True
                res_proposals.append({
                    "engine": "politics",
                    "kind": "electoral_reform_mmp",
                    "id": f"mmp-reform-{y}",
                    "p": 1.0,
                    "risk": risk,
                    "threshold": thr,
                    "pressure": bool(pressure),
                    "text": (
                        f"The Congress, fearing defeat under first-past-the-post (chance of losing its majority "
                        f"{risk:.0%} against a threshold of {thr:.0%}{', lowered by outside pressure' if pressure else ''}), "
                        f"brings a bill for German-style MMP. The design (house size, split, threshold) is the user's "
                        f"(approved G4)."
                    ),
                })

        bus = []
        for ev in j2_events:
            bus.append(make_event("covert_exposed", self.key, tick, size={"annual_lakh": ev["annual_lakh"]}, sponsor=ev["sponsor"], funded=ev["funded"]))
            res_proposals.append({"engine": "politics", "kind": "covert_exposed", "id": f"covert-{ev['actor']}-{tick.label}", "p": 1.0,
                                  "text": f"{ev['sponsor']}: covert funding of {', '.join(ev['funded']) or 'its friends'} is exposed (about Rs {ev['annual_lakh']} lakh a year)",
                                  "event": ev})
        if self.pw.covert:
            indicators_extra["covert_us_lakh"] = round(self.pw.covert["us"]["budget"], 2)
            indicators_extra["covert_ussr_lakh"] = round(self.pw.covert["ussr"]["budget"], 2)
            indicators_extra["cpk_line"] = round(self.pw.covert["line"], 3)
            assumptions.append("A-J2a")
        for ev in j1_events:
            res_proposals.append({"engine": "politics", "kind": "leader_change", "id": f"leader-{ev['party']}-{tick.label}", "p": 1.0,
                                  "text": f"{ev['party']}: {ev['old']} is succeeded by {ev['new']} ({ev['why']}); charisma {ev['charisma'][0]} to {ev['charisma'][1]}",
                                  "event": ev})
        if self.pw.boom:
            indicators_extra["boom_gap"] = round(self.pw.boom.get("gap", 0.0), 4)
            indicators_extra["bust_distress"] = round((self.pw.boom.get("bust") or {}).get("distress", 0.0), 4)
        if self.pw.leaders:
            indicators_extra["charisma_cpk"] = round(float(self.pw.party("communist_party").charisma), 3)
            assumptions.extend(["A-J1a", "A-J1e"])
        approval_val = self.pw.approval()
        approval_pct = round(100 * approval_val, 1)
        intention = self.pw.intention()
        intention = self._lb_poll(tick, intention)               # D19 (A-LBD-16): the local vote as one input to the published intention (None outside a local-election year)
        unrest = round(self.pw.unrest(), 4)

        world.put("politics.approval", approval_pct, self.key)
        world.put("politics.intention", intention, self.key)
        world.put("politics.unrest", unrest, self.key)

        indicators = {
            "govt_approval_pct": approval_pct,
            "intention_ksc": round(intention.get("kerala_state_congress", 0.0), 3),
            "intention_cpk": round(intention.get("communist_party", 0.0), 3),
            "unrest": unrest,
            "news_active": len(events),
            **indicators_extra,
        }
        if getattr(self, "_growth_in", None) is not None and growth_neutral is not None:
            indicators["politics_growth_per_head"] = self._growth_in          # A-EC-G1: the growth approval reads (from 1954)
        rn = getattr(self, "_reshare_note", None) or {}
        if rn.get("label") == tick.label and rn.get("party"):           # A-PO-W6
            indicators[f"politics_reshare_{rn['party']}_before"] = rn["before"]
            indicators[f"politics_reshare_{rn['party']}_after"] = rn["after"]
        if (getattr(self, "_roll_note", None) or {}).get("label") == tick.label:     # A-PO-R1: the January roll revision
            indicators["politics_roll_adults_m"] = round(self._roll_note["after"] / 1e6, 4)
            indicators["politics_roll_before_m"] = round(self._roll_note["before"] / 1e6, 4)

        res_draws.extend(hr["draws"])
        res_draws.extend(bridge_draws)
        for e in camp_events:                                     # T-0111 (A-PO-K3): the window's drawn events, named for the year page
            res_draws.append({"kind": "campaign", "p": e["p"], "outcome": e["kind"], "text": e["text"], "id": e["id"], "label": tick.label, "proposal": False})
            res_proposals.append({"engine": "politics", "kind": "campaign_event", "id": e["id"], "p": e["p"], "text": e["text"], "party": e.get("party")})
        if camp_label is not None:
            indicators_extra["campaign_events"] = len(camp_events)
            indicators_extra["campaign_window_of"] = camp_label
        if tick.year >= self._c()["bridge_from"]:
            assumptions.extend(["A-PO-B1", "A-PO-C1", "A-PO-C2", "A-PO-C5"])
        self._lb_finish(indicators, res_draws, hr_events, assumptions, res_proposals)       # D19: indicators, draws and events of the local-body layer (empty before it starts)
        if hr["draws"]:
            assumptions.extend(["A-HX1", "A-RG15", "A-LD5"])
        return Result(
            events=hr_events,
            draws=res_draws,
            indicators=indicators,
            proposals=res_proposals,
            assumptions=assumptions,
            bus=bus,
        )

    # ------------------------------------------------------------------ T-0079 J1: the boom grievance and the party leaders
    def _j1_pre(self, world, tick: Tick, inp: dict) -> list:
        """From 1952-01: load the leaders and the boom-gap histories (first month only), then set this month's ``boom_gap`` input."""
        pw = self.pw
        if not leaders.active(tick.label):
            return []
        try:
            ration = float(world.param("food.ration.issue_price"))
        except Exception:
            ration = None
        try:                                    # C7 (A-J1o): from the switch, the price people pay (last month's ration line), not the lever
            if float(world.param("adapter.politics.ration_effective", tick.label) or 0):
                eff = (world.get("~agriculture.ration", self.key) or {}).get("issue_price")
                if eff is not None:
                    ration = float(eff)
        except Exception:
            pass
        try:
            com = world.get("~commodities.month", self.key) or {}
        except KeyError:
            com = {}
        rate = float(world.by_key["commodities"].cfg.get("rate", 0.5)) if hasattr(world.by_key.get("commodities"), "cfg") else 0.5
        retained = float(com.get("duty_total_lakh", 0.0)) * (1 - rate) / rate if com.get("active") else 0.0
        wage = None
        try:
            sm = (world.get("~econ_m.sector_month", self.key) or {}).get("sectors") or {}
            wage = sum(float(sm[s]["wage_lakh"]) for s in ("plantations",) if s in sm) or None
        except KeyError:
            pass
        first = pw.boom is None
        if first:
            hist = getattr(world.by_key.get("commodities"), "history", {}) or {}
            past = [float(hist[k].get("duty_total_lakh", 0.0)) * (1 - rate) / rate for k in sorted(hist) if k < tick.label and hist[k].get("active")]
            pw.boom = leaders.boom_start(past, ration)
        if pw.leaders is None:
            leaders.init(pw)
        gap = leaders.boom_push(pw.boom, retained, wage, ration)
        if first:
            leaders.preload(pw, gap)
        inp["boom_gap"] = gap
        try:                                                    # A-J1l: the export sectors' wage bill (plantations, coir, cashew) for the bust distress
            sm2 = (world.get("~econ_m.sector_month", self.key) or {}).get("sectors") or {}
            ew = sum(float(sm2[s]["wage_lakh"]) for s in ("plantations", "coconut_coir", "cashew") if s in sm2) or None
        except KeyError:
            ew = None
        inp["bust_distress"] = leaders.bust_push(pw.boom, ew)
        return []

    # ------------------------------------------------------------------ A-PO-R1..R4: the electoral rolls from demography
    def _reshare_pre(self, world, tick: Tick) -> None:
        """A-PO-W6 (user 2026-11-15): in the month a `politics.reshares` entry names, move a breakaway's identification back to its parent except in
        its own seats and districts (politics/wings.reshare). Applied once, by month label, so a run that starts later never repeats it."""
        if self.pw is None:
            return
        from ...politics import wings
        for spec in _load_adapters().get("politics", {}).get("reshares") or []:
            if str(spec.get("month")) == tick.label:
                self._reshare_note = {"label": tick.label, **wings.reshare(self.pw, spec)}

    def _rolls_pre(self, world, tick: Tick) -> None:
        """Every January from `rolls_from`: reweight the seats' voters by community to demography.N (politics/rolls.py). The class shares the household
        engine applied are reset to what W now holds, so `_hh_apply_classes` re-targets them this month."""
        cfg = _load_adapters().get("politics", {})
        frm = cfg.get("rolls_from")
        if frm is None or tick.month != 1 or tick.label < str(frm) or self.pw is None:
            return
        self._rolls_apply(world, tick, cfg)

    def _cut_weights(self, year: int):
        """The taluk shares the sitting map was cut on: None (the map's own 2011 weights) or the real Census shares of `_roll_cut` (A-PO-R5)."""
        cut = getattr(self, "_roll_cut", None)
        if cut is None:
            return None
        from . import demography as dm
        return dm.real_taluk_shares(dm.Geo(), dm.load_cfg(), int(cut), 3)

    def _delimit_for_election(self, world, tick: Tick, y: int) -> list:
        """A-PO-R5 (user 2026-11-15): the Delimitation Commission's map of the last census takes effect at the next general election. In the election month,
        before the vote: move the cell arrays to the new seats (PoliticalWorld.redelimit, members of vanished seats lose them, logged), reserve the seats by
        division, and rebuild the rolls on the new map from demography.N. Literacy is carried from the old electorate by division x community."""
        cfg = _load_adapters().get("politics", {})
        d = (cfg.get("delimitations") or {}).get(str(y))
        if not d or self.pw is None or str(y) in getattr(self, "_delimited", set()):
            return []
        import numpy as np
        import pandas as pd
        from ...politics import geography, rolls
        seats = pd.read_csv(paths.SIM / "data" / "politics" / "geography" / d["seats_csv"], dtype={"taluks": str}, keep_default_na=False)
        for c in seats.columns:
            if c not in ("name", "division", "taluks", "taluk_main", "other_language", "reserved"):
                seats[c] = pd.to_numeric(seats[c])
        E = self.pw.E
        lit = {}
        for di, dn in enumerate(("travancore", "cochin", "malabar", "canara")):
            m = E.div == di
            w = E.W[m].sum(axis=(0, 2, 3))
            lv = (E.lit[m] * E.W[m]).sum(axis=(0, 2, 3)) / np.maximum(w, 1e-300)
            lit[dn] = {c: float(lv[i]) for i, c in enumerate(COMMUNITIES)}
        old_n = len(E.seats)
        self.pw.redelimit(seats, lit=lit)
        if d.get("reserved"):
            self.pw.reserve_by_division(d["reserved"])
        self._roll_cut = d.get("cut_on")
        w_cut = self._cut_weights(y)
        m = geography.at(y)
        F, tids, resid = rolls.pieces(self.pw.E.seats, m, w_cut)
        if resid > 1e-6:
            raise ValueError(f"A-PO-R5: the new map's pieces do not rebuild its delimitation (residual {resid:.2e})")
        self._roll_F, self._roll_tids = F, tids
        self._roll_dev = rolls.local_factor(self.pw.E.seats, m, F, self.pw.P, w_cut)
        self._rolls_apply(world, tick, cfg)
        self._delimited = getattr(self, "_delimited", set()) | {str(y)}
        self._lb_refresh(world, tick)                              # D19: the local-body signals on the new seats (the map changed under them)
        gone = self.pw.history[-1].get("vanished", []) if self.pw.history and self.pw.history[-1].get("kind") == "delimitation" else []
        return [{"kind": "steer", "p": 1.0, "outcome": "delimitation_in_force", "id": f"delimitation-{y}", "label": tick.label, "proposal": False,
                 "text": f"The Delimitation Commission's map ({d.get('source', d['seats_csv'])}) is in force for the {y} general election: "
                         f"{len(seats)} seats (was {old_n}); {len(gone)} seats vanish ({', '.join(gone)}); "
                         f"{int((self.pw.E.seats.reserved == 'SC').sum())} reserved for the Scheduled Castes"}]

    def _rolls_apply(self, world, tick: Tick, cfg: dict) -> None:
        if world.mode_of("demography", tick.year) != "native":
            return
        try:
            N = world.get("demography.N", self.key)
        except KeyError:
            return
        import numpy as np
        from ...politics import geography, rolls
        from .. import crosswalk
        E = self.pw.E
        if getattr(self, "_roll_F", None) is not None and self._roll_F.shape[0] != len(E.seats):      # a redelimitation: new pieces and local factors
            self._roll_F, self._roll_dev = None, None
        if getattr(self, "_roll_dev", None) is not None and self._roll_dev.shape[0] != len(E.seats):
            self._roll_dev = None
        if getattr(self, "_roll_F", None) is None:
            F, tids, resid = rolls.pieces(E.seats, geography.at(tick.year), self._cut_weights(tick.year))
            if resid > 1e-6:
                raise ValueError(f"A-PO-R1: seat pieces do not rebuild the delimitation (residual {resid:.2e})")
            self._roll_F, self._roll_tids = F, tids
        slots = {int(k): v for k, v in crosswalk.taluk_slots(1949).items()}
        A = rolls.seat_adults(self._roll_F, rolls.taluk_adults(N, slots, self._roll_tids, int(cfg.get("roll_min_age", 21))))
        before = float(E.W.sum())
        W, self._roll_dev, sh = rolls.reweight(E.W, A, getattr(self, "_roll_dev", None))
        E.W = W
        E.comm_share = sh
        ks = W.sum(axis=(1, 3))
        E.class_share = ks / np.maximum(ks.sum(axis=1, keepdims=True), 1e-300)
        if getattr(self, "_hh_applied", None) is not None:
            cur = np.zeros_like(self._hh_applied)
            for d in range(cur.shape[0]):
                Wd = W[E.div == d].sum(axis=(0, 3))
                cur[d] = Wd / np.maximum(Wd.sum(axis=1, keepdims=True), 1e-300)
            self._hh_applied = cur
        self._roll_note = {"label": tick.label, "before": round(before), "after": round(float(W.sum()))}

    # ------------------------------------------------------------------ T-0084 (D13): the household cells
    def _hh_pre(self, world, tick: Tick, inp: dict) -> None:
        """From the household engine's native month: D-HH-4 its class shares replace the electorate's (applied to W as a ratio against what was applied
        before), D-HH-5 its `deprivation` replaces `bust_distress` (`boom_gap` stays). Reads the engine's published values of the month (`Households.pub`, set before this phase); nothing is read while the engine is in shadow."""
        from .households import config as hh_config
        if world.mode_of("households", tick.year) != "native" or self.pw is None:
            return
        cfg = hh_config()["politics"]
        pub = getattr(world.by_key.get("households"), "pub", None) or {}       # households runs in `social`, before this engine: this month's values
        if tick.label >= cfg["class_shares_from"] and pub.get("class_share") is not None:
            self._hh_apply_classes(pub["class_share"])
        if tick.label >= cfg["handover_from"]:
            dep = pub.get("deprivation")
            if dep is None:
                dep = [[[0.0] * len(CLASSES) for _ in range(len(COMMUNITIES))] for _ in range(4)]
            inp["deprivation"] = dep
            inp["bust_distress"] = 0.0
        from . import land as _ld                             # K1 (A-LD-31): land hurt by division x community x class, while land.links.politics is live
        _lm = _ld.read(world, tick.label, "politics")
        if _lm and _lm.get("grievance") is not None:
            lk = (_ld.par(world, tick.label).get("links") or {}).get("politics") or {}
            inp["land_hurt"] = {"grievance": _lm["grievance"], "k_land": float(lk.get("k_land", 0.3)), "k_landlord": float(lk.get("k_landlord", 0.2))}
        from .. import fin_links as _fl                       # K3 F8 (A-FL-8): bank failures by division and debt by class, while finance_links.F8 is live
        _fb = _fl.read(world, "finance.banks", tick.label, "F8")
        if _fb is not None:
            _fp = _fl.par(world, tick.label)["F8"]
            _fh = getattr(world, "lag", {}).get("finance.households") or {}
            _divs = ("travancore", "cochin", "malabar", "canara")
            fail = [0.0] * 4
            dep = float((_fb.get("sums") or {}).get("deposits") or 0.0) or 1.0
            for f in _fb.get("failures_12m") or []:
                if f.get("division") in _divs:
                    fail[_divs.index(f["division"])] += float(f.get("deposits") or 0.0) / dep
            dta = list((_fh.get("by_class") or {}).get("debt_to_assets") or [])
            inp["fin_hurt"] = {"fail": fail, "debt_to_assets": dta, "k_fail": float(_fp["k_fail"]), "k_debt": float(_fp["k_debt"]),
                               "debt_ref": float(_fp["debt_ref"])}

    def _hh_apply_classes(self, target) -> None:
        import numpy as np
        W, div = self.pw.E.W, self.pw.E.div
        tgt = np.asarray(target, float)                                 # (4, C, K)
        if getattr(self, "_hh_applied", None) is None:
            base = np.zeros_like(tgt)
            for d in range(4):
                Wd = W[div == d].sum(axis=(0, 3))
                base[d] = Wd / np.maximum(Wd.sum(axis=1, keepdims=True), 1e-300)
            self._hh_applied = base
        f = np.where(self._hh_applied > 0, tgt / np.maximum(self._hh_applied, 1e-300), 1.0)
        if np.allclose(f, 1.0, atol=1e-12):
            return
        for s in range(W.shape[0]):
            tot = W[s].sum(axis=(1, 2))                                  # (C,)
            W[s] *= f[div[s]][:, :, None]
            new = W[s].sum(axis=(1, 2))
            W[s] *= (tot / np.maximum(new, 1e-300))[:, None, None]
        self._hh_applied = tgt.copy()

    def _j2_pre(self, world, tick: Tick, inp: dict) -> None:
        """J2: set up the hidden actors at the activation month; the press tone goes to approval."""
        pw = self.pw
        if not covert.active(tick.label):
            return
        if pw.covert is None:
            covert.init(pw)
        inp["press_tone"] = pw.covert["press_tone"]

    def _j2_post(self, world, tick: Tick, rng) -> list:
        pw = self.pw
        if not pw.covert:
            return []
        chance = None
        cpk_support = float(pw.intention().get("communist_party", 0.2))
        if tick.month == 1 or pw.covert["chance"] is None:
            risk = pw.majority_risk(tick.year, "communist_party", seed=int(world.seed) * 1000 + tick.year + 7, mc=int(covert.cfg()["mc"]))
            chance = 1.0 - risk
        laws = {}
        for k, path in (("disclosure", "covert.law.disclosure"), ("foreign_contributions", "covert.law.foreign_contributions")):
            try:
                laws[k] = float(world.param(path))
            except Exception:
                laws[k] = 0.0
        gov = world.by_key.get("government")
        laws["counter_intelligence"] = 1.0 if gov is not None and "defence.police_counter_intelligence_branch" in getattr(gov, "in_force", ()) else 0.0
        try:                                    # A-J2k (1960 review R3): own identifiers are spared an exposure's scandal term
            pw.covert["core_pid"] = float(world.param("politics.covert.scandal_core_pid", tick.label) or 0.0)
        except Exception:
            pw.covert["core_pid"] = 0.0
        ev = covert.step_month(pw, tick.label, tick.year, tick.month, rng, chance, cpk_support, laws)
        world.put("politics.covert_labour", dict(pw.covert["labour"]), self.key)
        return ev

    def _j1_post(self, tick: Tick, rng) -> list:
        pw = self.pw
        if not pw.leaders:
            return []
        leaders.rival_growth(pw, 1 / 12)
        return leaders.step_month(pw, tick.year, rng)

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        if self.pw is not None:
            self.pw.save(folder)
        (folder / "cpi_hist.json").write_text(json.dumps(self.cpi_hist), encoding="utf-8")
        (folder / "election_due_years.json").write_text(
            json.dumps(list(self._election_due_years)), encoding="utf-8"
        )
        (folder / "election_done_years.json").write_text(
            json.dumps(list(self._election_done_years)), encoding="utf-8"
        )
        (folder / "news_active.json").write_text(
            json.dumps(self.news_active, indent=2), encoding="utf-8"
        )
        if getattr(self, "_u0", None) is not None:          # no file in the approved 1949-51 saves (the steer parity test lists the files)
            (folder / "u0.json").write_text(json.dumps({"u0": self._u0}), encoding="utf-8")
        if getattr(self, "_hh_applied", None) is not None:      # T-0084: no file before the household engine is native
            (folder / "hh_classes.json").write_text(json.dumps(self._hh_applied.tolist()), encoding="utf-8")
        if getattr(self, "_roll_dev", None) is not None:        # A-PO-R3: only once the rolls follow demography, so earlier saves are unchanged
            (folder / "rolls_dev.json").write_text(json.dumps(self._roll_dev.tolist()), encoding="utf-8")
        if getattr(self, "_roll_cut", None) is not None or getattr(self, "_delimited", None):   # A-PO-R5: only once a census map is in force
            (folder / "rolls_cut.json").write_text(json.dumps({"cut_on": getattr(self, "_roll_cut", None),
                                                               "delimited": sorted(getattr(self, "_delimited", set()))}), encoding="utf-8")
        if self._camp_prev is not None:                         # T-0111: only inside a campaign window, so earlier saves are unchanged
            (folder / "campaign_prev.json").write_text(json.dumps(self._camp_prev), encoding="utf-8")
        self._lb_save(folder)                                    # D19: only once the local-body layer has run, so earlier saves are unchanged
        (folder / "mmp_trigger.json").write_text(
            json.dumps({"proposed": self._mmp_proposed, "risk": {str(k): v for k, v in self.mmp_risk.items()}}),
            encoding="utf-8",
        )

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        if (folder / "state.json").is_file():
            self.pw = PoliticalWorld.load(folder)
        p_u0 = folder / "u0.json"
        if p_u0.is_file():
            self._u0 = json.loads(p_u0.read_text(encoding="utf-8"))["u0"]
        p_cpi = folder / "cpi_hist.json"
        if p_cpi.is_file():
            self.cpi_hist = json.loads(p_cpi.read_text(encoding="utf-8"))
        p_el = folder / "election_due_years.json"
        if p_el.is_file():
            self._election_due_years = set(json.loads(p_el.read_text(encoding="utf-8")))
        p_done = folder / "election_done_years.json"
        if p_done.is_file():
            self._election_done_years = set(json.loads(p_done.read_text(encoding="utf-8")))
        p_news = folder / "news_active.json"
        if p_news.is_file():
            self.news_active = json.loads(p_news.read_text(encoding="utf-8"))
        p_hh = folder / "hh_classes.json"
        if p_hh.is_file():
            import numpy as np
            self._hh_applied = np.array(json.loads(p_hh.read_text(encoding="utf-8")))
        p_rc = folder / "rolls_cut.json"
        if p_rc.is_file():
            rc = json.loads(p_rc.read_text(encoding="utf-8"))
            self._roll_cut, self._delimited = rc.get("cut_on"), set(rc.get("delimited", []))
        p_rd = folder / "rolls_dev.json"
        if p_rd.is_file():
            import numpy as np
            self._roll_dev = np.array(json.loads(p_rd.read_text(encoding="utf-8")))
        p_cp = folder / "campaign_prev.json"
        self._camp_prev = json.loads(p_cp.read_text(encoding="utf-8")) if p_cp.is_file() else None
        p_mmp = folder / "mmp_trigger.json"
        if p_mmp.is_file():
            data = json.loads(p_mmp.read_text(encoding="utf-8"))
            self._mmp_proposed = bool(data.get("proposed", False))
            self.mmp_risk = {int(k): float(v) for k, v in data.get("risk", {}).items()}
        self._lb_load(folder)
