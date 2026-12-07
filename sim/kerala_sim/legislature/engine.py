"""The parliamentary-sessions engine (roadmap ``legislation``): ``Legislature`` and the monthly ``step`` contract.

A month with a session (Feb-Mar, Jul-Aug budget, Nov-Dec; canon) runs sitting by sitting:

1. **Calendar** (A-LG-C*): when a session window opens, the session is planned: its sittings (gamma-Poisson around the
   kind's mean, raised by agenda load), dated on weekdays from early in the first month, with holidays skipped.
   The first session of each year (and the first after independence) opens with the Maharaja's address and a
   motion of thanks. Prorogation follows the last sitting. Special sittings are a hazard in other months.
2. **Each sitting**: question hour (notices, starred and oral answers, topics from the grievance stocks and the
   bills before the House), adjournment-motion notices (mostly refused, often followed by a walkout), calling
   attention, disorder (hazard), then the day's reserved business (address, budget, no-confidence) or government
   bills in priority order, and every N-th sitting a private members' afternoon (bills and a resolution).
3. **Bills** move through stages as floor time allows (``bills.py``); divisions use ``votes.py``. Select committees,
   amendments (who moved them, how many adopted), withdrawal, defeat, guillotine, the State Council's delay and the
   Maharaja's assent are all drawn and logged.
4. **Money business** (A-LG-M*) in the July session: presentation, general discussion, demands for grants with cut
   motions and the guillotine, the Appropriation and Finance Bills; supplementary demands in the other sessions.
   Fiscal numbers are inputs (``set_fiscal``); the engine never computes the budget.
5. **Ordinances** between sessions (A-LG-O*), their replacement bills and lapses.

Anything that would set major canon (a government defeated on a bill or a confidence vote, the Maharaja returning a
bill, a canon-timed bill missing its session) is a **proposal**; the run continues on the recommended branch and
says so. The constitution-making module is ``constitution.py``.
"""
from __future__ import annotations

import calendar as _cal
import datetime as dt
import json
import math
from pathlib import Path

from functools import lru_cache

import numpy as np
import yaml

from ..paths import ROOT
from . import bills as B
from . import senate as SEN
from . import votes as V
from .house import House
from .params import AXES, MONTHS, interp, load

STAGE_OF_F = {"agenda": "introduce", "introduced": "consider", "reported": "consider", "considered": "clauses", "third": "third"}
LINKS = {"assembly": "Popular Assembly of Kerala", "council": "State Council of Kerala", "senate": "Senate of Kerala",
         "crown": "Chithira Thirunal", "act1932": "Kerala Constitution Act"}
SECTION_LAW, SECTION_POL, SECTION_DRAW = "law", "politics", "draws"


@lru_cache(maxsize=1)
def wiki_titles() -> dict:
    """name or alias -> page title, from the wiki's front matter (read once)."""
    out = {}
    root = ROOT / "wiki"
    for f in root.rglob("*.md") if root.exists() else []:
        try:
            head = f.read_text(encoding="utf-8").split("---", 2)
            if len(head) < 3:
                continue
            meta = yaml.safe_load(head[1]) or {}
        except Exception:
            continue
        t = meta.get("title")
        if not t:
            continue
        out.setdefault(str(t), str(t))
        for a in meta.get("aliases") or []:
            out.setdefault(str(a), str(t))
    return out


def fmt(iso: str) -> str:
    d = dt.date.fromisoformat(iso)
    return f"{d.day} {MONTHS[d.month - 1]}"


def me_year(year: int) -> int:
    """The Malayalam-era year that starts on 1 Chingam (mid-August) of ``year`` (canon fiscal year, D7)."""
    return year - 824


def chingam_1(year: int) -> str:
    """1 Chingam: about 17 August (assumption; canon notes the exact start is unconfirmed). Kept fixed because the
    approved runs depend on it through the vote-on-account rule (A-ME4); exact dates: kerala_sim.me_calendar."""
    return f"{year}-08-17"


class Legislature:
    """State and behaviour of the legislature. Build with ``from_politics``; drive with ``step`` (monthly) or
    ``run_session`` (one whole session)."""

    _floor = None                 # D29: the user's floor (legislature/floor.py), set by the World adapter each month; never saved
    _floor_halt = None            # D29: a halt the floor asks for this month

    def __init__(self, house: House, run_id: str = "leg-demo", P_over: dict | None = None,
                 start_iso: str = "1947-08-16", first_budget_year: int = 1948):
        self.P_over = dict(P_over or {})
        self.P = load(self.P_over)
        self.run_id = run_id
        self.house = house
        self.sq = list(house.electorate_mean)
        self.bills: dict = {}
        self.order: list = []
        self.session: dict | None = None
        self.sessions: list = []
        self.ordinances: list = []
        self.acts: list = []
        self.counters = {"act": {}, "ord": {}}
        self.fiscal: dict = {}
        self.constitution: dict | None = None
        self.stats: dict = {}
        self.proposals: list = []
        self.used_titles: dict = {}
        self.closed_windows: list = []
        self.start_iso = start_iso
        self.first_budget_year = first_budget_year
        self.sittings_log: list = []
        self.address_done: list = []
        self._events: list = []
        self._month_stats: dict = {}
        self._props_mark = 0

    # ================================================================================================ construction
    @classmethod
    def from_politics(cls, pw, run_id: str = "leg-demo", cabinet: list | None = None, lines: dict | None = None,
                      speaker: str | None = None, P_over: dict | None = None, rng=None, **kw) -> "Legislature":
        P = load(P_over)
        house = House.from_politics(pw, P, cabinet=cabinet, lines=lines, speaker=speaker, rng=rng)
        return cls(house, run_id=run_id, P_over=P_over, **kw)

    def add_agenda(self, items: list):
        for it in items:
            b = B.make(it)
            if b.key in self.bills:
                continue
            if b.stage == "agenda":
                b.hours_left = self.P["stage_hours"]["introduce"]
            self.bills[b.key] = b
            self.order.append(b.key)

    def set_fiscal(self, year: int, inputs: dict):
        """Budget inputs for the July session of ``year`` (from the fiscal engine): label, revenue, expenditure,
        heads (dict), unit."""
        self.fiscal[str(year)] = dict(inputs)

    def set_line(self, party: str, line: str):
        if party in self.house.parties:
            self.house.parties[party]["line"] = line

    # ================================================================================================ monthly step
    def step(self, when: tuple, rng, shocks: list | None = None) -> dict:
        y, m = when
        mark = getattr(self, "_props_mark", 0)
        self._floor_halt = None                      # D29: a halt the floor asks for this month
        self._month_stats = {k: 0 for k in ("sittings", "bills_introduced", "bills_passed_assembly", "acts",
                                            "acts_major", "ordinances", "ordinances_lapsed", "divisions", "walkouts",
                                            "adjournment_notices", "adjournment_admitted", "questions_notices",
                                            "questions_oral", "calling_attention", "no_confidence", "disorder",
                                            "suspensions", "amendments_moved", "amendments_adopted", "cut_motions",
                                            "pmb_introduced", "resolutions")}
        for sh in shocks or []:
            self.apply_shock(sh, y, m)
        kind = self._window(m)
        if self.session is None and kind and f"{y}-{kind}" not in self.closed_windows:
            self._open_session(y, m, kind, rng)
        elif self.session is None and not kind:
            self._special_sitting_hazard(y, m, rng)
        if self.session is not None:
            for i, iso in enumerate(self.session["dates"]):
                if i >= self.session["i"] and iso[:7] == f"{y:04d}-{m:02d}":
                    if self._floor_stop(i, iso):
                        break                        # D29: the House sits no further this month (the run halts)
                    self._sitting(i, rng)
                    if self._floor_halt:
                        break
                    self.session["i"] = i + 1
            if not self._floor_halt and self.session["i"] >= len(self.session["dates"]):
                self._prorogue(rng)
        if self.session is None and not self._window(m):
            self._ordinance_month(y, m, rng)
        self._assent_month(y, m, rng)
        self._lapse_ordinances(y, m)
        if self.constitution is not None:
            from .constitution import step_process
            step_process(self, (y, m), rng)
        ind = {f"leg_{k}": v for k, v in self._month_stats.items()}
        ys = self.stats.setdefault(str(y), {})
        for k, v in self._month_stats.items():
            ys[k] = ys.get(k, 0) + v
        ev = sorted(self._events, key=lambda e: e.get("iso", ""))
        self._events = []
        self._props_mark = len(self.proposals)
        return {"indicators": ind, "events": ev, "proposals": self.proposals[mark:], "state": self.to_dict()}

    def run_session(self, year: int, month: int, agenda: list | None = None, rng=None,
                    shocks: list | None = None) -> dict:
        """Run the session whose window contains (year, month) from that month to prorogation."""
        rng = rng if rng is not None else np.random.default_rng(year)
        if agenda:
            self.add_agenda(agenda)
        out = {"indicators": {}, "events": [], "proposals": []}
        kind = self._window(month)
        months = [mm for mm in self.P["session_months"][kind] if mm >= month] if kind else [month]
        for mm in months:
            r = self.step((year, mm), rng, shocks if mm == months[0] else None)
            out["events"] += r["events"]
            out["proposals"] += r["proposals"]
            for k, v in r["indicators"].items():
                out["indicators"][k] = out["indicators"].get(k, 0) + v
        out["state"] = self.to_dict()
        return out

    # ================================================================================================ shocks
    def apply_shock(self, sh: dict, y: int, m: int):
        """Approved legislature shocks (``engine: legislature``): bill, agenda, line, council_mode, params,
        speaker, cabinet, dissolve, constitution."""
        if sh.get("engine", "legislature") != "legislature" or not sh.get("approved", False):
            return
        t = sh.get("type")
        if t == "bill":
            self.add_agenda([sh["bill"]])
        elif t == "agenda":
            self.add_agenda(sh["bills"])
        elif t == "line":
            self.set_line(sh["party"], sh["line"])
        elif t == "council_mode":
            self.P_over.setdefault("state_council", {})["mode"] = sh["mode"]
            self.P = load(self.P_over)
            self.house.build_council(self.P, None)
        elif t == "params":
            self.P_over.update(sh["values"])
            self.P = load(self.P_over)
        elif t == "speaker":
            self.house.set_speaker(sh["name"])
        elif t == "cabinet":
            self.house.set_cabinet(sh["cabinet"])
        elif t == "dissolve":
            self._dissolve(f"{y:04d}-{m:02d}-01")
        elif t == "constitution":
            from .constitution import apply_decision
            apply_decision(self, sh, (y, m))

    # ================================================================================================ calendar
    def _window(self, m: int) -> str | None:
        for kind, months in self.P["session_months"].items():
            if m in months:
                return kind
        return None

    def _open_session(self, y: int, m: int, kind: str, rng, special: bool = False, n_force: int | None = None):
        P = self.P
        months = [mm for mm in P["session_months"].get(kind, [m]) if mm >= m] if not special else [m]
        start = dt.date(y, m, int(rng.integers(2, 11)))
        start = max(start, dt.date.fromisoformat(self.start_iso))
        last = dt.date(y, months[-1], _cal.monthrange(y, months[-1])[1])
        days = []
        d = start
        while d <= last:
            if d.weekday() < 5 and rng.random() > P["holiday_skip"]:
                days.append(d.isoformat())
            d += dt.timedelta(days=1)
        major_pending = sum(1 for b in self.bills.values() if b.status == "open" and not b.routine and b.priority <= 2
                            and (not b.earliest or b.earliest <= f"{y:04d}-{months[-1]:02d}"))
        mean = P["sittings_mean"]["special" if special else kind]
        mean *= 1 + P["sittings_load"] * max(0.0, major_pending / 4 - 1)
        if not special and kind == "budget" and not self._budget_due(y):
            mean *= 0.6                                   # no budget this year: a shorter session (assumption)
        if start.month == months[-1] and len(months) > 1:
            mean *= 0.5
        k = P["sittings_shape"]
        n = n_force or max(2, int(rng.poisson(rng.gamma(k, mean / k))))
        budget_min = 1 + P["budget_general_days"] + P["demand_days"] + 1 + P["finance_bill_days"]
        if not special and kind == "budget" and self._budget_due(y):
            n = max(n, budget_min + 2)
        dates = days[:n]
        sid = f"{y}-{'special-' + str(m) if special else kind}"
        name = {"spring": "February–March session", "budget": "budget session", "winter": "November–December session",
                }.get(kind, "special sitting")
        if kind == "budget" and not self._budget_due(y):
            name = "August session" if m == 8 else "July–August session"
        if special:
            name = f"special sitting{'s' if len(dates) > 1 else ''}"
        address = (not special) and (str(y) not in self.address_done)
        if address:
            self.address_done.append(str(y))
        s = {"id": sid, "kind": "special" if special else kind, "name": f"{name}, {y}", "dates": dates, "i": 0,
             "year": y, "address": address, "reserved": {}, "budget": None, "nc_sitting": -1, "privilege_sitting": -1,
             "stats": {"walkouts": 0, "disorder": 0, "divisions": 0, "adj_notices": 0, "adj_admitted": 0,
                       "questions": 0, "oral": 0, "topics": {}, "disorder_p": []},
             "council_queue": [], "special": special}
        self.session = s
        self._reserve(s, y, rng)
        self._routine_bills(s, y, m, rng)
        nc_p = self._nc_probability()
        drawn = rng.random() < nc_p
        if drawn and len(dates) >= 4:
            s["nc_sitting"] = int(rng.integers(2, max(3, int(0.6 * len(dates)))))
        self._draw(dates[0] if dates else f"{y}-{m:02d}-01", f"No-confidence notice in the {s['name']}", nc_p, drawn,
                   "A-LG-N5: hazard from the majority's margin, approval and unrest")
        if rng.random() < P["privilege_per_session"] and len(dates) > 2:
            s["privilege_sitting"] = int(rng.integers(1, len(dates)))
        for b in self.bills.values():
            if b.stage == "committee" and b.committee_next_session:
                b.committee_next_session = False
                b.committee_report_sitting = int(rng.integers(0, max(1, min(3, len(dates)))))
        for o in self.ordinances:
            if o["status"] == "in_force" and not o.get("lapse_iso") and dates:
                o["lapse_iso"] = (dt.date.fromisoformat(dates[0]) +
                                  dt.timedelta(weeks=P["ordinance_lapse_weeks"])).isoformat()
        if dates:
            pr = "the Prime Minister" if not self.house.pm else self._pl(self.house.pm)
            txt = (f"The [[{LINKS['assembly']}|Assembly]] meets for the {s['name']} ({len(dates)} sittings planned, "
                   f"{fmt(dates[0])} – {fmt(dates[-1])})")
            if address:
                txt += f"; the session opens with an address by [[{LINKS['crown']}|the Maharaja]]"
            self._ev(dates[0], SECTION_POL, txt + f". Government of {pr}: {self.house.gov_seats()} of "
                     f"{self.house.size()} seats.", "medium", [LINKS["assembly"]])
        self._floor_open(s, y, m)

    def _reserve(self, s: dict, y: int, rng):
        """Reserve sittings for the address, the budget and supplementary demands."""
        P, n, r = self.P, len(s["dates"]), s["reserved"]
        i = 0
        if s["address"] and n > 2:
            r[0] = "address"
            for j in range(1, min(n - 1, 1 + P["address_days"])):
                r[j] = "thanks"
            i = 1 + P["address_days"]
        if s["kind"] == "budget" and self._budget_due(y):
            seq = (["budget"] + ["general"] * P["budget_general_days"] + ["demands"] * P["demand_days"] +
                   ["appropriation"] + ["finance"] * P["finance_bill_days"])
            for j, t in enumerate(seq):
                if i + j < n:
                    r[i + j] = t
            fis = self.fiscal.get(str(y), {})
            s["budget"] = {"label": fis.get("label", f"ME {me_year(y)}"), "inputs": fis, "demands": P["demands"],
                           "discussed": 0, "guillotined": 0, "cuts": {"moved": 0, "withdrawn": 0, "negatived": 0,
                                                                      "divisions": 0, "token": 0, "economy": 0,
                                                                      "policy": 0}, "first_demand_day": -1}
        elif s["kind"] in ("spring", "winter") and rng.random() < P["supplementary_p"] and n >= 6:
            j = int(rng.integers(max(i, n // 3), max(i + 1, n - 2)))
            r[j] = "supplementary"
            r[j + 1] = "supp_appropriation"
        # string keys survive JSON
        s["reserved"] = {str(k): v for k, v in r.items()}

    def _used_titles(self, y: int) -> set:
        """The routine titles used in year y. From 1954 (A-LG-B4b) the year starts with the routine bills carried over from
        earlier years and still open, since they take the year of assent: a 1953 '(Amendment)' bill passed in 1954 counts."""
        if str(y) not in self.used_titles and y >= 1954:
            carried = {b.title.rsplit(" Bill,", 1)[0] for b in self.bills.values()
                       if b.routine and b.status == "open" and not b.title.endswith(str(y))}
            self.used_titles[str(y)] = sorted(carried)
        used = set(self.used_titles.setdefault(str(y), []))
        if f"{y:04d}-01" >= str((getattr(self, "P", None) or {}).get("ordinance_life_from", "9999-12")):     # A-LG-O5: every bill of the year, any status (a pinned Act too)
            used |= {b.title.rsplit(" Bill,", 1)[0] for b in self.bills.values() if b.title.endswith(str(y))}
        return used

    def _routine_bills(self, s: dict, y: int, m: int, rng):
        """The stream of routine amendment bills a session brings (A-LG-B1): simulated details, sponsored by the
        minister whose portfolio fits (Finance for tax bills, else Home or Revenue)."""
        n = int(rng.poisson(self.P["routine_bills"].get(s["kind"], 0)))
        used = self._used_titles(y)
        for _ in range(n):
            b = B.routine_bill(y, rng, used)
            b.sponsor = self._minister_for("Finance" if "finance" in b.tags else ("Revenue" if "land" in b.tags
                                                                                 else "Home"))
            b.earliest = f"{y:04d}-{m:02d}"
            b.notes = "routine"
            self.add_agenda([b])
        self.used_titles[str(y)] = sorted(used)

    def _budget_due(self, y: int) -> bool:
        return y >= self.first_budget_year

    def _special_sitting_hazard(self, y: int, m: int, rng):
        P = self.P
        nxt = self._next_session_start(y, m)
        waiting = sum(1 for b in self.bills.values() if b.status == "open" and b.is_gov() and b.urgency >= 0.8
                      and not b.routine and not b.ordinance and b.stage in ("agenda", "introduced")
                      and (not b.earliest or b.earliest <= f"{y:04d}-{m:02d}") and nxt > 1)
        waiting += sum(1 for o in self.ordinances if o["status"] == "in_force" and o.get("lapse_iso")
                       and o["lapse_iso"] < f"{y:04d}-{m:02d}-31")
        p = 1 - math.exp(-(P["special_sitting_h0"] + P["special_sitting_urgent"] * waiting))
        drawn = bool(rng.random() < p)
        self._draw(f"{y:04d}-{m:02d}-01", "Special sitting of the Assembly", p, drawn,
                   f"A-LG-C4: {waiting} urgent item(s) waiting")
        if drawn:
            self._open_session(y, m, "special", rng, special=True,
                               n_force=max(1, int(rng.poisson(self.P["sittings_mean"]["special"]))))

    def _prorogue(self, rng):
        s = self.session
        if s["dates"]:
            last = s["dates"][-1]
            for k in list(s["council_queue"]):
                self._council(self.bills[k], last, rng, end_of_session=True)
            st = s["stats"]
            txt = (f"The {s['name']} ends; the Assembly is prorogued after {len(s['dates'])} sittings "
                   f"({st['questions']} question notices, {st['oral']} oral answers; {st['adj_notices']} adjournment "
                   f"notices, {st['adj_admitted']} admitted; {st['divisions']} divisions; {st['walkouts']} walkouts)")
            tp = st["topics"]
            tot = sum(tp.values()) or 1
            top = sorted(tp.items(), key=lambda kv: -kv[1])[:3]
            if top and top[0][1]:
                txt += "; questions led by " + ", ".join(f"{k} ({v / tot:.0%})" for k, v in top)
            pend = [b for b in self.bills.values() if b.status == "open" and b.stage not in ("agenda", "assent")
                    and b.kind != "private"]
            if pend:
                txt += f". Pending into the next session: {', '.join(self._lk(b) for b in pend[:8])}" + \
                       (f" and {len(pend) - 8} more" if len(pend) > 8 else "")
            self._ev(last, SECTION_POL, txt + ".", "low", [LINKS["assembly"]])
            if st["disorder_p"]:
                ps = st["disorder_p"]
                self._draw(last, f"Disorderly scenes, {s['name']} ({len(ps)} sittings)", float(np.mean(ps)),
                           st["disorder"], "A-LG-N7: per-sitting hazard (mean shown); fired count as outcome")
        self.sessions.append({k: v for k, v in s.items() if k not in ("council_queue",)})
        self.closed_windows.append(f"{s['year']}-{s['kind']}" if not s["special"] else s["id"])
        self.session = None

    # ================================================================================================ a sitting
    def _sitting(self, i: int, rng):
        s, P = self.session, self.P
        iso = s["dates"][i]
        y = int(iso[:4])
        self._month_stats["sittings"] += 1
        hours = P["hours_per_sitting"]
        res = s["reserved"].get(str(i), "")
        log = {"iso": iso, "session": s["id"], "n": i + 1, "business": res or "government", "items": []}
        if res not in ("address", "budget"):
            hours -= self._questions(iso, y, rng, s)
            hours -= self._adjournment_notices(iso, rng, s, log)
            hours -= self._calling_attention(iso, rng, log)
        self._disorder(iso, rng, s, log, res)
        if i == s.get("privilege_sitting"):
            self._privilege(iso, rng)
        # committees report
        for b in self.bills.values():
            if b.stage == "committee" and b.committee_report_sitting == i and not b.committee_next_session:
                self._committee_report(b, iso, rng)
        # council business due today
        for k in list(s["council_queue"]):
            if self.bills[k].council_due <= i:
                self._council(self.bills[k], iso, rng)
        if i == s["nc_sitting"]:
            hours -= self._no_confidence(iso, rng)
        if res != "address":
            self._pinned_business(i, iso, rng)
        if res == "address":
            self._address(iso, rng)
            hours = 0
        elif res == "thanks":
            last = s["reserved"].get(str(i + 1)) != "thanks"
            self._thanks(iso, rng, last)
            hours *= 0.2
        elif res in ("budget", "general", "demands", "appropriation", "finance"):
            from .money import budget_day
            hours -= budget_day(self, res, i, iso, rng)
        elif res in ("supplementary", "supp_appropriation"):
            from .money import supplementary_day
            hours -= supplementary_day(self, res, iso, rng)
        if i % P["pm_day_every"] == P["pm_day_every"] - 1 and res in ("", "supplementary", "supp_appropriation"):
            hours -= self._private_members(iso, y, rng)
        if hours > 0.05:
            self._government_business(i, iso, hours, rng)
        self.sittings_log.append(log)

    # ------------------------------------------------------------------------------------------------ questions
    def _questions(self, iso, y, rng, s) -> float:
        P = self.P
        n = int(rng.poisson(interp(P["question_notices"], y)))
        star = int(rng.binomial(n, P["question_starred_share"]))
        oral = min(star, int(rng.poisson(P["question_oral_per_sitting"])))
        self._month_stats["questions_notices"] += n
        self._month_stats["questions_oral"] += oral
        s["stats"]["questions"] += n
        s["stats"]["oral"] += oral
        topics = self._topic_weights()
        draw = rng.multinomial(n, list(topics.values())) if n else np.zeros(len(topics), int)
        for k, c in zip(topics, draw):
            s["stats"]["topics"][k] = s["stats"]["topics"].get(k, 0) + int(c)
        return P["question_hour"]

    def _topic_weights(self) -> dict:
        g = {k: max(v, 0.005) for k, v in self.house.grievance.items()}
        for b in self.bills.values():
            if b.status == "open" and b.stage not in ("agenda",) and not b.routine:
                for t in b.tags:
                    if t in g:
                        g[t] += 0.02
        tot = sum(g.values())
        return {k: v / tot for k, v in g.items()}

    def _line_mult(self, party: str) -> float:
        return self.P["line_multiplier"].get(self.house.parties.get(party, {}).get("line", "parliamentary"), 1.0)

    def _max_opp_mult(self) -> float:
        return max([self._line_mult(k) for k in self.house.opposition()] or [1.0])

    def _adjournment_notices(self, iso, rng, s, log) -> float:
        P = self.P
        a = P["adjournment_notices"]
        g = sorted(self.house.grievance.items(), key=lambda kv: -kv[1])
        lam = a["base"] * (1 + a["unrest"] * self.house.unrest + a["grievance"] * (g[0][1] if g else 0)) * self._max_opp_mult()
        n = int(rng.poisson(lam))
        used = 0.0
        if not n:
            return 0.0
        self._month_stats["adjournment_notices"] += n
        s["stats"]["adj_notices"] += n
        topics = self._topic_weights()
        keys = list(topics)
        for _ in range(n):
            party = self._opp_party(rng)
            mover = self._member_of(party, rng)
            topic = keys[int(rng.choice(len(keys), p=list(topics.values())))]
            subj = ADJ_SUBJECTS.get(topic, "a matter of urgent public importance")
            if rng.random() < self._floor_admit(P["adjournment_admit"]):
                self._month_stats["adjournment_admitted"] += 1
                s["stats"]["adj_admitted"] += 1
                motion = B.Bill(key="adj", title="adjournment motion", kind="private", tags=[topic],
                                shift={"econ": 0.05}, controversy=0.6)
                div = V.division(self.house, motion, self.sq, P, rng, "adjournment motion", major=True,
                                 government_motion=False,
                                 line_override={k: ("no" if v["gov"] else "aye") for k, v in self.house.parties.items()
                                                if v.get("pos") is not None})
                self._floor_casting(div)
                self._count_div(div)
                self._ev(iso, SECTION_POL, f"The Speaker admits an adjournment motion by {self._pl(mover)} "
                         f"({self.house.short(party)}) on {subj}; after a debate of two and a half hours it is "
                         f"{V.describe(div, self.house)}.", "medium", [mover])
                used += 2.5
            else:
                walk = rng.random() < min(0.9, P["walkout"]["refused_notice"] * self._line_mult(party))
                ruling = SPEAKER_RULINGS[int(rng.integers(len(SPEAKER_RULINGS)))]
                if walk:
                    self._walkout(iso, party, f"after the Speaker refused consent to its adjournment motion on {subj} "
                                  f"({ruling})", "medium" if self._line_mult(party) > 1 else "low")
                log["items"].append({"adjournment_refused": topic, "party": party, "walkout": bool(walk)})
        return used

    def _calling_attention(self, iso, rng, log) -> float:
        n = int(rng.poisson(self.P["calling_attention"]))
        self._month_stats["calling_attention"] += n
        if n:
            log["items"].append({"calling_attention": n})
        return 0.2 * n

    def _disorder(self, iso, rng, s, log, res):
        P = self.P
        c = max([b.controversy for b in self.bills.values() if b.status == "open" and b.stage in
                 ("introduced", "reported", "considered") and not b.routine] or [0.1])
        if res in ("budget", "demands", "finance"):
            c = max(c, 0.4)
        p = 1 - math.exp(-P["disorder"]["h0"] * (1 + P["disorder"]["controversy"] * c) * self._max_opp_mult())
        s["stats"]["disorder_p"].append(round(p, 4))
        if rng.random() < p:
            s["stats"]["disorder"] += 1
            self._month_stats["disorder"] += 1
            party = self._opp_party(rng)
            mover = self._member_of(party, rng)
            txt = (f"Disorderly scenes in the Assembly: {self.house.pname(party)} members crowd the well of the House"
                   f" over {self._hot_topic()}; the Speaker adjourns the House for half an hour")
            if rng.random() < P["suspension_given_disorder"]:
                if self._floor_speaker().get("suspend", True) is False:          # D29: the user's Speaker warns rather than suspends
                    txt += f" and later warns {self._pl(mover)} but does not suspend the member"
                else:
                    self._month_stats["suspensions"] += 1
                    txt += f" and later suspends {self._pl(mover)} for the rest of the day"
            self._ev(iso, SECTION_POL, txt + ".", "medium", [mover])

    def _hot_topic(self) -> str:
        g = max(self.house.grievance.items(), key=lambda kv: kv[1])[0] if self.house.grievance else "prices"
        return ADJ_SUBJECTS.get(g, "the government's policy")

    def _privilege(self, iso, rng):
        party = self._opp_party(rng)
        mover = self._member_of(party, rng)
        what = PRIVILEGE[int(rng.integers(len(PRIVILEGE)))]
        self._ev(iso, SECTION_POL, f"{self._pl(mover)} ({self.house.short(party)}) raises a question of privilege over "
                 f"{what}; the Speaker refers it to the Committee of Privileges.", "low", [mover])

    def _walkout(self, iso, party, why, importance="low"):
        self._month_stats["walkouts"] += 1
        if self.session:
            self.session["stats"]["walkouts"] += 1
        self._ev(iso, SECTION_POL, f"The [[{self.house.pname(party)}]] members walk out {why}.", importance,
                 [self.house.pname(party)])

    # ------------------------------------------------------------------------------------------------ address
    def _address(self, iso, rng):
        gov_bills = [b for b in self.bills.values() if b.status == "open" and b.is_gov() and not b.routine
                     and b.kind not in ("appropriation", "finance")]
        promised = ", ".join(self._lk(b) for b in sorted(gov_bills, key=lambda b: b.priority)[:6])
        self._ev(iso, SECTION_POL, f"[[{LINKS['crown']}|Maharaja Chithira Thirunal]] addresses the Assembly. The "
                 f"address, written by the government, promises {promised or 'the government programme'}.", "high",
                 [LINKS["crown"], LINKS["assembly"]])

    def _thanks(self, iso, rng, last: bool):
        if not last:
            return
        lo, hi = self.P["thanks_amendments"]
        n = int(rng.integers(lo, hi + 1))
        motion = B.Bill(key="thanks", title="motion of thanks", kind="resolution", tags=["general"], shift={})
        div = V.division(self.house, motion, self.sq, self.P, rng, "opposition amendment to the motion of thanks",
                         major=True, government_motion=False,
                         line_override={k: ("no" if v["gov"] else "aye") for k, v in self.house.parties.items()
                                        if v.get("pos") is not None})
        self._count_div(div)
        self._ev(iso, SECTION_POL, f"The motion of thanks on the Maharaja's address is adopted after "
                 f"{self.P['address_days']} days' debate; {n} opposition amendments are moved and negatived, the "
                 f"principal one by division, {V.describe(div, self.house)}.", "low", [LINKS["assembly"]])

    # ------------------------------------------------------------------------------------------------ government bills
    def _bill_queue(self, i: int, iso: str) -> list:
        ym = iso[:7]
        sid = self.session["id"]
        out = []
        for k in self.order:
            b = self.bills[k]
            if b.status != "open" or not b.is_gov() or b.kind in ("appropriation", "finance"):
                continue
            if b.earliest and b.earliest > ym:
                continue
            if b.stage in ("committee", "passed", "council", "assent", "deferred"):
                continue
            canon_here = bool(b.canon_session) and self._canon_in_session(b, sid)
            if self._pinned(b) and b.stage != "agenda" and b.canon_session and not self._pin_reached(b, iso):
                continue                      # T-0089 (A-LG-P1): introduced at its month, but considered and passed only from the pinned month on
            if self._floor_deferred(b, iso):
                continue                      # D29: deferred by the user's office-holder for this session
            out.append((0 if canon_here else 1, self._floor_rank(b, i, iso), b.priority, -b.urgency, self.order.index(k), b))
        out.sort(key=lambda t: t[:5])
        return [t[-1] for t in out]

    def _canon_in_session(self, b, sid: str) -> bool:
        y, mm = b.canon_session.split("-")
        kind = self._window(int(mm))
        return sid == f"{int(y)}-{kind}"

    def _government_business(self, i: int, iso: str, hours: float, rng):
        self._maybe_guillotine(i, iso, rng)
        for b in self._bill_queue(i, iso):
            if hours <= 0.05 or self._floor_halt:
                break
            while hours > 0.05 and b.status == "open" and b.stage in ("agenda", "introduced", "reported", "considered",
                                                                     "third"):
                use = min(hours, b.hours_left)
                b.hours_left -= use
                hours -= use
                if b.hours_left <= 1e-6:
                    self._complete_stage(b, i, iso, rng)
                    if self._floor_held(b, iso):
                        break
                else:
                    break

    def _pin_reached(self, b, iso: str) -> bool:
        """A-LG-P3 (T-0131): a pinned bill is released from its pinned month, or from the start of the session of that month when the session's
        drawn sittings all fall before it (1958: the spring session sat 4-25 February, so a pin to March was never reached and the Foreign Investment
        Act waited for July; a winter session sitting only in November never reached a December pin)."""
        if iso[:7] >= b.canon_session:
            return True
        s = self.session
        return bool(s) and not s.get("special") and bool(s["dates"]) and self._canon_in_session(b, s["id"]) and s["dates"][-1][:7] < b.canon_session

    def _pinned_business(self, i: int, iso: str, rng):
        """T-0089 (A-LG-P1): from its pinned month a pinned bill is taken first at every sitting, with its own floor time (the House sits late on it), so
        the budget days that fill the early sittings of the July session do not push it past its month. Ordinary stages and votes."""
        hours = float(self.P.get("pinned_hours", 2.0))
        for k in self.order:
            b = self.bills[k]
            if self._floor_halt:
                break
            if not self._pinned(b) or b.status != "open" or not b.canon_session or not self._pin_reached(b, iso):
                continue
            while hours > 0.05 and b.status == "open" and b.stage in ("agenda", "introduced", "reported", "considered", "third"):
                use = min(hours, b.hours_left)
                b.hours_left -= use
                hours -= use
                if b.hours_left <= 1e-6:
                    self._complete_stage(b, i, iso, rng)
                    if self._floor_held(b, iso):
                        break
                else:
                    break

    def _stage_hours(self, b, stage: str) -> float:
        H = self.P["stage_hours"]
        c = b.controversy
        if b.kind == "resolution":
            return H["resolution"] * (1 + c)
        if stage == "consider":
            return H["consider"] * (1 + 2 * c) * math.sqrt(max(b.clauses, 1) / 20)
        if stage == "clauses":
            return H["clause_per_clause"] * b.clauses + H["clause_per_amendment"] * b.amendments["moved"]
        if stage == "third":
            return H["third_reading"] * (1 + c)
        return H["introduce"]

    def _complete_stage(self, b, i: int, iso: str, rng):
        P = self.P
        if self._floor_mark(b, i, iso):
            return                            # D29: halted at a marked stage, or withdrawn or deferred there by the user
        if b.stage == "agenda":
            self._introduce(b, i, iso, rng)
        elif b.stage in ("introduced", "reported"):
            if b.kind == "resolution":
                self._resolution_vote(b, iso, rng)
                return
            if b.is_gov() and not b.canon_session and V.expected_support(self.house, b, self.sq, P) < P["withdraw_if_support_below"]:
                b.status = "withdrawn"
                b.log(iso, "withdrawn", "withdrawn: the government lacked the votes")
                self._ev(iso, SECTION_LAW, f"The government withdraws the {self._lk(b)} rather than face defeat.",
                         "high", [b.link])
                return
            walk = self._stage_walkouts(b, iso, rng, "the motion to take the bill into consideration")
            div = self._maybe_divide(b, iso, rng, "motion to take into consideration", major=b.priority == 1,
                                     walkouts=walk)
            if div is not None and not div["carried"]:
                self._defeated(b, iso, div)
                return
            self._draw_amendments(b, iso, rng)
            b.stage = "considered"
            b.hours_left = self._stage_hours(b, "clauses")
            b.log(iso, "considered", "taken into consideration" + (f" ({V.describe(div, self.house)})" if div else ""))
        elif b.stage == "considered":
            self._clause_votes(b, iso, rng)
            b.stage = "third"
            b.hours_left = self._stage_hours(b, "third")
        elif b.stage == "third":
            walk = self._stage_walkouts(b, iso, rng, "the third reading")
            if self._const(b):                                   # V3-323 (Core v3 from 1962): an amendment of the Constitution is always divided, two thirds of the Assembly
                div = self._constitutional_division(b, iso, rng, walk)
            else:
                div = self._maybe_divide(b, iso, rng, "motion that the bill be passed", major=True, walkouts=walk)
            if div is not None and not div["carried"]:
                self._defeated(b, iso, div)
                return
            self._passed_assembly(b, i, iso, div, rng)

    def _introduce(self, b, i, iso, rng):
        P = self.P
        b.introduced_iso = b.introduced_iso or iso
        self._month_stats["bills_introduced"] += 1
        div = None
        if b.controversy > 0.5:
            div = self._maybe_divide(b, iso, rng, "motion for leave to introduce", major=False)
            if div is not None and not div["carried"]:
                self._defeated(b, iso, div)
                return
        x = P["select_committee"]
        z = x["a"] + x["controversy"] * b.controversy + x["long"] * (b.clauses > 30) + x["urgency"] * b.urgency
        sc = (b.kind == "government" or b.kind == "constitutional") and not self._pinned(b) and rng.random() < 1 / (1 + math.exp(-z))
        sc = self._floor_sc(b, sc, iso)
        sp = f" by {self._pl(b.sponsor)}" if b.sponsor else ""
        if b.kind == "resolution":
            b.stage, b.hours_left = "introduced", self._stage_hours(b, "resolution")
            b.log(iso, "introduced", "motion moved")
            self._ev(iso, SECTION_LAW, f"The {self._lk(b)} is moved{sp}{self._pending(b)}.",
                     "medium" if not b.routine else "low", [b.link])
            return
        if sc:
            b.select_committee = True
            b.stage = "committee"
            lo, hi = P["committee_sittings"]
            if b.urgency >= P["committee_same_session_urgency"] or self._canon_in_session_safe(b):
                n_left = len(self.session["dates"]) - i - 1
                b.committee_report_sitting = i + max(1, min(int(rng.integers(lo, hi + 1)) // 2, max(1, n_left // 2)))
                b.committee_next_session = False
                when = "to report within the session"
            else:
                b.committee_next_session = True
                when = "to report at the next session"
            comp = self._committee_composition(15)
            b.log(iso, "committee", f"introduced and referred to a select committee ({comp})")
            self._ev(iso, SECTION_LAW, f"The {self._lk(b)} is introduced{sp} and referred to a select committee of 15 "
                     f"({comp}), {when}" + (f"; leave {V.describe(div, self.house)}" if div else "") + ".",
                     "low" if b.routine else "medium", [b.link])
        else:
            b.stage = "introduced"
            b.hours_left = self._stage_hours(b, "consider")
            b.log(iso, "introduced", "introduced (first reading)")
            if not b.routine:
                self._ev(iso, SECTION_LAW, f"The {self._lk(b)} is introduced{sp}" +
                         (f" ({b.notes})" if b.notes and b.kind != "private" else "") +
                         (f"; leave {V.describe(div, self.house)}" if div else "") + ".", "medium", [b.link])

    @staticmethod
    def _pinned(b) -> bool:
        """T-0089 (A-LG-P1): a bill the steering file pins (notes "pinned:<shock id>"): a government bill with a fixed timing that goes through its
        ordinary stages and votes, but no select committee, no withdrawal, and no defeat or delay (the pin)."""
        return str(getattr(b, "notes", "")).startswith("pinned:")

    def _canon_end(self, b) -> str:
        y, mm = b.canon_session.split("-")
        kind = self._window(int(mm))
        last = self.P["session_months"][kind][-1] if kind else int(mm)
        return f"{int(y):04d}-{last:02d}"

    def _canon_in_session_safe(self, b) -> bool:
        return bool(b.canon_session) and self.session is not None and self._canon_in_session(b, self.session["id"])

    def _committee_composition(self, n: int) -> str:
        seats = {k: v for k, v in self.house.seats().items() if k != "independents"}
        from .house import _sainte_lague
        al = _sainte_lague(seats, n)
        return ", ".join(f"{self.house.short(k)} {v}" for k, v in sorted(al.items(), key=lambda kv: -kv[1]))

    def _committee_report(self, b, iso, rng):
        P = self.P
        mean = b.clauses * 0.6 * (0.3 + b.controversy)
        n = int(rng.poisson(mean))
        adopted = int(rng.binomial(n, P["amendment_adopt"]["committee"]))
        b.amendments["moved"] += 0
        b.amendments["committee_report"] = n
        b.dilution = min(0.3, b.dilution + P["dilution_per_amendment"] * adopted * 0.5)
        dissent = []
        for k in self.house.opposition():
            if V.party_line(self.house, k, b, self.sq, P) == "no" or b.controversy > 0.6:
                dissent.append(self.house.short(k))
        b.stage = "reported"
        b.hours_left = self._stage_hours(b, "consider")
        b.log(iso, "reported", f"select committee reported with {n} changes")
        self._ev(iso, SECTION_LAW, f"The select committee on the {self._lk(b)} reports, recommending {n} changes"
                 + (f"; minutes of dissent by the {', '.join(dissent)} members" if dissent else "") + ".",
                 "low" if b.routine else "medium", [b.link])

    def _stage_walkouts(self, b, iso, rng, what) -> list:
        out = []
        if b.routine or b.controversy < 0.35:
            return out
        for k in self.house.opposition():
            ln = V.party_line(self.house, k, b, self.sq, self.P)
            beyond = self._wants_more(k, b)
            if ln == "no" or beyond:
                p = self.P["walkout"]["contested_stage"] * b.controversy * self._line_mult(k)
                if rng.random() < min(0.8, p):
                    why = f"during {what} on the {self._lk(b)}, calling it " + self._objection(k, b, beyond)
                    self._walkout(iso, k, why, "medium")
                    out.append(k)
        return out

    def _objection(self, party: str, b, beyond: bool) -> str:
        """What a walking-out party calls the bill: from the axis on which it most disagrees with the bill."""
        if beyond:
            return "too little, too late"
        pos = np.asarray((self.house.parties.get(party) or {}).get("pos") or self.sq)
        s = b.vec()
        w = B.weights(b, self.P)
        # disagreement on each axis: the bill moves policy away from the party
        dis = w * np.maximum(0.0, -s * np.sign(pos - np.asarray(self.sq)))
        a = AXES[int(np.argmax(dis))] if dis.max() > 0 else "econ"
        sgn = s[AXES.index(a)]
        return {("econ", True): "an attack on property", ("econ", False): "a measure for landlords and planters",
                ("identity", True): "an attack on the minorities", ("identity", False): "a surrender of Kerala's unity",
                ("crown", True): "a step back to autocracy", ("crown", False): "an attack on the Crown",
                ("india", True): "a surrender to Delhi", ("india", False): "a needless quarrel with India",
                ("bloc", True): "a tilt to the Western bloc", ("bloc", False): "a tilt to Moscow",
                ("social", True): "an attack on religion and custom", ("social", False): "a reactionary measure",
                }[(a, bool(sgn > 0))]

    def _wants_more(self, party: str, b) -> bool:
        """The party's ideal lies beyond the bill in the bill's own direction (e.g. the CPK on tenancy)."""
        pos = (self.house.parties.get(party) or {}).get("pos")
        if pos is None:
            return False
        s = b.vec()
        if np.abs(s).sum() < 1e-6:
            return False
        q = np.asarray(self.sq)
        u = s / np.linalg.norm(s)
        return float(np.dot(np.asarray(pos) - q, u)) > float(np.linalg.norm(s)) * 1.5

    def _maybe_divide(self, b, iso, rng, question, major=False, walkouts=()) -> dict | None:
        P = self.P
        ln = V.lines(self.house, b, self.sq, P)
        opp_no = sum(self.house.parties[k]["seats"] for k, v in ln.items() if v == "no" and k in self.house.parties)
        if opp_no < 5 and not major:
            return None
        pc = P["division_claimed"]["major" if major else "ordinary"] * (1.5 if b.controversy > 0.5 else 1.0)
        if opp_no < 5 or rng.random() > min(1.0, pc):
            return None
        div = V.division(self.house, b, self.sq, P, rng, question, major=major, walkouts=walkouts)
        if self._pinned(b) and not div["carried"]:       # T-0089 (A-LG-P1): the whips are out; the vote is retaken up to five times
            for _ in range(5):
                div = V.division(self.house, b, self.sq, P, rng, question, major=True, walkouts=walkouts)
                if div["carried"]:
                    break
            if not div["carried"]:
                div["carried"] = True
                self._draw(iso, f"Pinned bill {b.title}: the division lost on all retakes; carried by the steering pin", 1.0, "pinned")
        self._floor_casting(div)
        b.divisions.append({"iso": iso, **{k: v for k, v in div.items() if k != "by_party"}, "by_party": div["by_party"]})
        self._count_div(div)
        return div

    def _const(self, b) -> bool:
        """V3-323: a bill the v3 rules treat as an amendment of the Constitution (`v3_rules` is set only by Core v3's legislature_core; the World never has it)."""
        r = getattr(self, "v3_rules", None)
        return bool(r and r.get("two_thirds") and (b.kind == "constitutional" or "constitution" in (b.tags or [])))

    def _consensus(self, b) -> bool:
        r = getattr(self, "v3_rules", None) or {}
        return bool(r.get("two_thirds") and b.controversy <= float(r.get("consensus_max", 0.0)))

    def _constitutional_division(self, b, iso, rng, walkouts=()) -> dict:
        """V3-323 (C21; Constitution Art. 200): a Constitution (Amendment) Bill needs the ayes of two thirds of the Assembly's membership (107 of 160),
        not a majority of those who vote; a consensus bill (controversy at most `leg.consensus.max_controversy`) draws the ayes of parties that would
        only abstain. A pinned bill (the steering file's) is retaken up to five times and then carried by the pin, as in `_maybe_divide`."""
        r = self.v3_rules
        need = int(math.ceil(float(r["two_thirds_share"]) * len(self.house.members) - 1e-9))
        cons = self._consensus(b)
        q = "motion that the bill be passed (two thirds of the Assembly)"
        div = V.division(self.house, b, self.sq, self.P, rng, q, major=True, walkouts=walkouts, consensus=cons)
        div["need"] = need
        div["carried"] = bool(div["ayes"] >= need and div["ayes"] > div["noes"])
        if self._pinned(b) and not div["carried"]:
            for _ in range(5):
                div = V.division(self.house, b, self.sq, self.P, rng, q, major=True, walkouts=walkouts, consensus=cons)
                div["need"] = need
                div["carried"] = bool(div["ayes"] >= need and div["ayes"] > div["noes"])
                if div["carried"]:
                    break
            if not div["carried"]:
                div["carried"] = True
                self._draw(iso, f"Pinned bill {b.title}: the two-thirds division lost on all retakes ({div['ayes']} ayes of {need} needed); carried by the steering pin", 1.0, "pinned")
        b.divisions.append({"iso": iso, **{k: v for k, v in div.items() if k != "by_party"}, "by_party": div["by_party"]})
        self._count_div(div)
        return div

    def _count_div(self, div):
        self._month_stats["divisions"] += 1
        if self.session:
            self.session["stats"]["divisions"] += 1

    def _draw_amendments(self, b, iso, rng):
        P = self.P
        a = P["amendments"]
        opp = sum(self.house.parties[k]["seats"] for k in self.house.opposition()) / max(self.house.size(), 1)
        mean = b.clauses * (a["base"] + a["controversy"] * b.controversy) * (0.3 + opp * a["opposition"])
        if b.routine:
            mean *= 0.3
        n = int(rng.poisson(rng.gamma(a["dispersion"], mean / a["dispersion"]))) if mean > 0 else 0
        sp = P["amendment_split"]
        n_gov = int(rng.binomial(n, sp["government"]))
        rest = n - n_gov
        # members' amendments split by party: seats x distance from the bill (wanting more counts too)
        wts = {}
        for k, v in self.house.parties.items():
            if v["seats"] == 0:
                continue
            ln = V.party_line(self.house, k, b, self.sq, P)
            w = v["seats"] * (0.15 if v["gov"] else (1.0 + 2.0 * (ln == "no") + 2.0 * self._wants_more(k, b)))
            wts[k] = w
        tot = sum(wts.values()) or 1.0
        by = dict(zip(wts, rng.multinomial(rest, [w / tot for w in wts.values()]))) if rest else {}
        ad = P["amendment_adopt"]
        adopted_gov = int(rng.binomial(n_gov, ad["government"]))
        adopted_mem = 0
        for k, c in by.items():
            p = ad["member_gov_side"] if self.house.parties[k]["gov"] else ad["member_opposition"]
            adopted_mem += int(rng.binomial(int(c), p))
        ext = sum(int(c) for k, c in by.items() if self._wants_more(k, b))
        b.amendments["moved"] += n
        b.amendments["adopted"] += adopted_gov + adopted_mem
        b.amendments["extension"] += ext
        b.amendments["government"] = b.amendments.get("government", 0) + n_gov
        for k, c in by.items():
            b.amendments["by"][k] = b.amendments["by"].get(k, 0) + int(c)
        b.dilution = min(0.3, b.dilution + P["dilution_per_amendment"] * adopted_mem)
        self._month_stats["amendments_moved"] += n
        self._month_stats["amendments_adopted"] += adopted_gov + adopted_mem

    def _clause_votes(self, b, iso, rng):
        P = self.P
        opp_moved = sum(c for k, c in b.amendments["by"].items() if not self.house.parties[k]["gov"])
        n_div = int(rng.binomial(opp_moved, P["division_claimed"]["amendment"])) if opp_moved else 0
        divs = []
        for _ in range(min(n_div, 6)):
            k = max(b.amendments["by"], key=lambda q: b.amendments["by"][q] * (not self.house.parties[q]["gov"]))
            beyond = self._wants_more(k, b)
            am = B.Bill(key=b.key + "_am", title="amendment", kind="private", tags=b.tags,
                        shift={a: v * (0.5 if beyond else -0.5) for a, v in zip(AXES, b.vec())}, controversy=b.controversy)
            div = V.division(self.house, am, (np.asarray(self.sq) + b.vec()).tolist(), P, rng,
                             f"amendment by the {self.house.short(k)}", major=False, government_motion=False,
                             line_override={q: "no" for q, v in self.house.parties.items() if v["gov"]})
            self._count_div(div)
            divs.append(div)
        if b.routine and not divs:
            b.log(iso, "clauses", f"clause-by-clause: {b.amendments['moved']} amendments moved")
            return
        by = ", ".join(f"{self.house.short(k)} {c}" for k, c in sorted(b.amendments["by"].items(), key=lambda kv: -kv[1]) if c)
        txt = (f"Clause-by-clause consideration of the {self._lk(b)}: {b.amendments['moved']} amendments moved "
               f"(ministers {b.amendments.get('government', 0)}" + (f"; members: {by}" if by else "") +
               f"), {b.amendments['adopted']} adopted")
        if b.amendments["extension"]:
            txt += f"; {b.amendments['extension']} sought to go further than the bill"
        if divs:
            txt += "; divisions on amendments: " + "; ".join(V.describe(d, self.house) for d in divs[:3])
        if b.guillotined:
            txt += "; the rest put without debate under the guillotine"
        b.log(iso, "clauses", txt)
        if not b.routine:
            self._ev(iso, SECTION_LAW, txt + ".", "low", [b.link])

    def _passed_assembly(self, b, i, iso, div, rng):
        P = self.P
        b.stage = "passed"
        b.passed_iso = iso
        self._month_stats["bills_passed_assembly"] += 1
        b.log(iso, "passed", "passed by the Assembly" + (f" ({V.describe(div, self.house)})" if div else " (voice vote)"))
        if not b.routine:
            self._ev(iso, SECTION_LAW, f"The Assembly passes the {self._lk(b)}"
                     + (f", {V.describe(div, self.house)}" if div else " on a voice vote") + ".",
                     "high" if b.priority == 1 else "medium", [b.link])
        if self.house.council_mode == "abolished":
            self._to_assent(b, iso, rng)
            return
        lo, hi = P["council_lag_sittings"]
        b.stage = "council"
        b.council_due = i + int(rng.integers(lo, hi + 1))
        self.session["council_queue"].append(b.key)

    def _council(self, b, iso, rng, end_of_session: bool = False):
        P = self.P
        if b.key in (self.session or {}).get("council_queue", []):
            self.session["council_queue"].remove(b.key)
        if end_of_session:
            iso = (dt.date.fromisoformat(iso) + dt.timedelta(days=int(rng.integers(1, 4)))).isoformat()
        senate_cfg = SEN.load()
        sen_mode = self.house.council_mode == "senate"
        if not sen_mode and iso[:7] >= senate_cfg["active_from"] and self.house.council_mode != "abolished":
            # T-0078 item 1 (A-SN7): from 1952-01 the old State Council, with no recorded votes in canon, passes every bill
            b.log(iso, "council", "State Council: passed (sitting until the Senate is elected)")
            self._to_assent(b, iso, rng)
            return
        if b.is_money() and not sen_mode:
            b.log(iso, "council", "State Council: returned without recommendations")
            self._to_assent(b, iso, rng)
            return
        conv = sen_mode and bool(senate_cfg.get("conventions"))
        if conv and b.kind != "constitutional" and (b.is_money() or b.routine):
            # A-SN8 (user 2026-11-03): by convention the Senate passes money bills and routine bills without a division
            b.log(iso, "council", "Senate: passed without a division")
            self._to_assent(b, iso, rng)
            return
        house_name = "Senate" if sen_mode else "State Council"
        hlink = f"{LINKS['senate']}|Senate" if sen_mode else f"{LINKS['council']}|State Council"
        div = V.council_division(self.house, b, self.sq, P, rng, f"{house_name}: motion that the bill be passed",
                                 oppose_beyond=float(senate_cfg["oppose_beyond"]) if conv else None, consensus=self._const(b) and self._consensus(b))
        cs = f"{div['ayes']}–{div['noes']}"
        if not div["carried"] and self._pinned(b):         # T-0089 (A-LG-P1): a pinned bill is not delayed by the Senate (the steering pin)
            div["carried"] = True
            self._draw(iso, f"Pinned bill {b.title}: rejected {cs} in the {'Senate' if sen_mode else 'State Council'}; passed by the steering pin", 1.0, "pinned")
        if not div["carried"] and sen_mode and (b.kind == "constitutional" or self._const(b)) and not self._pinned(b):
            self._defeated(b, iso, div)          # amendments need both houses, with no override (C3)
            return
        if not div["carried"]:
            months = (senate_cfg["delay_months"]["money" if b.is_money() else "ordinary"] if sen_mode else P["state_council"]["delay_months"])
            until = (dt.date.fromisoformat(iso) + dt.timedelta(days=30 * months)).isoformat()
            b.council_delay_until = until
            b.stage = "council"
            b.status = "open"
            b.log(iso, "council", f"rejected by the {house_name} ({cs}); delayed to {until}")
            self._ev(iso, SECTION_LAW, f"The [[{hlink}]] rejects the {self._lk(b)} ({cs}); "
                     f"under its delaying power the bill can be presented for assent after {fmt(until)} {until[:4]}.",
                     "high", [b.link, hlink])
            self._delayed_rejoin(b)
            return
        if b.controversy > 0.3 and rng.random() < P["council_amend"] * b.controversy * 2:
            acc = rng.random() < P["council_amend_accept"]
            b.log(iso, "council", f"passed by the {house_name} with amendments ({cs}); Assembly "
                  + ("agrees" if acc else "disagrees; the bill goes for assent as the Assembly passed it"))
            if not b.routine:
                self._ev(iso, SECTION_LAW, f"The [[{hlink}]] passes the {self._lk(b)} "
                         f"({cs}) with amendments, which the Assembly "
                         + ("accepts." if acc else f"rejects; the {house_name} does not insist."), "medium", [b.link])
        else:
            b.log(iso, "council", f"passed by the {house_name} ({cs})")
            if not b.routine and b.priority == 1:
                self._ev(iso, SECTION_LAW, f"The [[{hlink}]] passes the {self._lk(b)} ({cs}).",
                         "low", [b.link])
        self._to_assent(b, iso, rng)

    def _delayed_rejoin(self, b):
        b.stage = "council"
        b.council_due = 10 ** 6            # waits for the delay; ``_assent_month`` sends it on after the date

    def _to_assent(self, b, iso, rng):
        lo, hi = self.P["assent_lag_days"]
        lag = int(rng.integers(lo, hi + 1))
        if b.is_money() or self._pinned(b):               # a pinned bill (T-0089) goes to the Maharaja at the speed of a money bill
            lag = min(lag, 5)
        b.stage = "assent"
        b.assent_due = (dt.date.fromisoformat(iso) + dt.timedelta(days=lag)).isoformat()

    def _assent_month(self, y, m, rng):
        end = f"{y:04d}-{m:02d}-31"
        for b in self.bills.values():
            if b.status == "open" and b.stage == "council" and b.council_delay_until and b.council_delay_until <= end:
                b.log(b.council_delay_until, "council", "delay expired; presented for assent")
                self._to_assent(b, b.council_delay_until, rng)
                b.council_delay_until = ""
        due = sorted((b for b in self.bills.values() if b.status == "open" and b.stage == "assent" and b.assent_due
                      and b.assent_due <= end), key=lambda b: (b.assent_due, b.key))
        for b in due:                                  # Acts are numbered in order of assent
            self._assent(b, b.assent_due, rng)

    def _assent(self, b, iso, rng):
        P = self.P
        crown = float(b.shift.get("crown", 0.0))
        if crown < -0.1 and rng.random() < P["assent_return_crown"]:
            b.stage = "passed"
            b.assent_due = ""
            self._propose("assent_returned", iso, P["assent_return_crown"],
                          f"The Maharaja returns the {b.title} to the Assembly for reconsideration (reserve power)",
                          {"type": "assent", "bill": b.key, "action": "return"})
            return
        y = int(iso[:4])
        n = self.counters["act"].get(str(y), 0) + 1
        self.counters["act"][str(y)] = n
        b.status, b.stage = "act", "act"
        b.act_title = (B.numbered_act_title(b.title, y, [a["title"] for a in self.acts if a["year"] == y])      # V3-410 (A28): numbered in the order of assent
                       if getattr(self, "v3_act_titles", False) else B.act_title(b.title, y))
        b.act_no = f"Act {n} of {y}"
        b.log(iso, "act", f"assented to ({b.act_no})")
        self.acts.append({"no": n, "year": y, "title": b.act_title, "iso": iso, "bill": b.key, "routine": b.routine,
                          "kind": b.kind})
        self._month_stats["acts"] += 1
        if not b.routine and b.kind not in ("appropriation",):
            self._month_stats["acts_major"] += 1
        default = b.title.replace(" Bill,", " Act")
        link = b.act_title if (not b.link or b.link == default) else b.link     # a custom page title is kept
        b.link = link
        note = ""
        if b.title.rsplit(",", 1)[-1].strip() != str(y):
            note = f" (introduced as the {b.title}; the Act takes the year of assent)"
        if b.canon_session and b.passed_iso and b.passed_iso[:7] > self._canon_end(b):
            note += " — later than the session canon gives"
        self._ev(iso, SECTION_LAW, f"[[{LINKS['crown']}|The Maharaja]] assents to the {self._pl(link)} ({b.act_no}){note}.",
                 "low" if b.routine else ("high" if b.priority == 1 else "medium"), [link])
        for o in self.ordinances:
            if o.get("bill") == b.key and o["status"] == "in_force":
                o["status"] = "replaced"
                if iso[:7] >= str(self.P.get("ordinance_life_from", "9999-12")):      # A-LG-O5: the replacement is recorded
                    o["replaced_by"], o["replaced_iso"] = b.act_no, iso
                    self._ev(iso, SECTION_LAW, f"The {o['title']} ({o['no']}) is replaced by the {self._pl(link)} ({b.act_no}).", "low", [o["title"], link])

    def _defeated(self, b, iso, div):
        b.status = "defeated"
        b.log(iso, "defeated", V.describe(div, self.house))
        if b.is_gov():
            self._propose("government_defeat", iso, 1.0,
                          f"The government is defeated on the {b.title} ({V.describe(div, self.house)}). Does the "
                          f"ministry resign, seek a confidence vote, or carry on?",
                          {"type": "government_defeat", "bill": b.key})
        self._ev(iso, SECTION_LAW, f"The {self._lk(b)} is defeated: {div['question']} {V.describe(div, self.house)}.",
                 "high", [b.link])

    def _maybe_guillotine(self, i, iso, rng):
        P = self.P
        s = self.session
        n_left = len(s["dates"]) - i
        free = sum(1 for j in range(i, len(s["dates"])) if not s["reserved"].get(str(j)))
        hours_free = free * (P["hours_per_sitting"] - P["question_hour"] - 0.6)
        for b in self._bill_queue(i, iso):
            if b.guillotined or b.kind == "resolution" or b.stage not in ("introduced", "reported", "considered", "third"):
                continue
            canon_here = self._canon_in_session_safe(b)
            if not (canon_here or (b.priority == 1 and b.urgency >= 0.6)):
                continue
            need = b.hours_left + sum(self._stage_hours(b, st) for st in
                                      {"introduced": ["clauses", "third"], "reported": ["clauses", "third"],
                                       "considered": ["third"], "third": []}[b.stage])
            ahead = sum(x.hours_left for x in self._bill_queue(i, iso) if x is not b and x.priority <= b.priority
                        and (self._canon_in_session_safe(x) or x.priority == 1))
            if need + ahead <= hours_free or n_left > 6:
                continue
            obstruct = any(self._line_mult(k) > 1 for k in self.house.opposition())
            g = P["guillotine"]
            share = self.house.gov_seats() / max(self.house.size(), 1)
            p = 1.0 if canon_here else (g["base"] + g["obstruction"] * obstruct) * (share >= g["min_share"])
            drawn = rng.random() < p
            self._draw(iso, f"Guillotine (allocation of time) on the {b.title}", p, drawn,
                       "A-LG-B9" + ("; canon fixes this session, so the government must finish it" if canon_here else ""))
            if drawn and not canon_here and self._floor_speaker().get("guillotine") == "refuse":     # D29: the user's Speaker
                drawn = False
                self._ev(iso, SECTION_LAW, f"The Speaker, {self._pl(self.house.speaker_name() or 'the Speaker')}, refuses to accept the "
                         f"government's allocation-of-time motion on the {self._lk(b)}: the rights of the minority to debate it are "
                         f"upheld.", "medium", [b.link])
            if drawn:
                b.guillotined = True
                b.hours_left = min(b.hours_left, 1.0)
                motion = B.Bill(key="alloc", title="allocation of time motion", kind="government", tags=b.tags,
                                shift=b.shift, controversy=b.controversy)
                div = V.division(self.house, motion, self.sq, P, rng, "allocation of time motion", major=True)
                self._floor_casting(div)
                self._count_div(div)
                self._ev(iso, SECTION_LAW, f"The government moves an allocation-of-time motion (the guillotine) on the "
                         f"{self._lk(b)}: {V.describe(div, self.house)}. Its remaining stages must finish within the "
                         f"session.", "medium", [b.link])

        self._floor_guillotines(i, iso, rng)

    def _resolution_vote(self, b, iso, rng):
        div = self._maybe_divide(b, iso, rng, "the resolution", major=b.priority == 1)
        carried = div["carried"] if div else True
        b.status = "adopted" if carried else "rejected"
        b.stage = "act" if carried else b.stage
        b.passed_iso = iso
        b.log(iso, b.status, "resolution " + b.status + (f" ({V.describe(div, self.house)})" if div else " (voice vote)"))
        self._month_stats["resolutions"] += 1
        self._ev(iso, SECTION_LAW, f"The Assembly {'adopts' if carried else 'rejects'} the {self._lk(b)}"
                 + (f", {V.describe(div, self.house)}" if div else " without a division") + self._pending(b) + ".",
                 "high" if b.priority == 1 else "medium", [b.link])
        if not carried and b.is_gov():
            self._propose("government_defeat", iso, 1.0, f"The government's {b.title} is rejected.",
                          {"type": "government_defeat", "bill": b.key})

    # ------------------------------------------------------------------------------------------------ private members
    def _private_members(self, iso, y, rng) -> float:
        P = self.P
        used = set(self.used_titles.setdefault(str(y), []))
        n = int(rng.poisson(P["pmb_per_day"]))
        topics = self._topic_weights()
        keys = list(topics)
        intro = []
        for _ in range(n):
            party = self._opp_party(rng, include_gov_backbench=True)
            mover = self._member_of(party, rng, backbench=True)
            topic = keys[int(rng.choice(len(keys), p=list(topics.values())))]
            pos = (self.house.parties.get(party) or {}).get("pos")
            b = B.pmb(y, topic, rng, mover, party, pos, np.asarray(self.sq), used)
            b.introduced_iso = iso
            b.stage = "introduced"
            self.bills[b.key + f"_{iso}"] = b
            self.order.append(b.key + f"_{iso}")
            b.key = b.key + f"_{iso}"
            intro.append(f"{b.title} ({self._pl(mover)}, {self.house.short(party)})")
            self._month_stats["pmb_introduced"] += 1
        self.used_titles[str(y)] = sorted(used)
        txt = "Private members' business"
        if intro:
            txt += ": introduced, " + "; ".join(intro)
        # one private member's bill reaches a debate; usually withdrawn on an assurance or negatived
        cand = [b for b in self.bills.values() if b.kind == "private" and b.status == "open" and b.stage == "introduced"]
        if cand and rng.random() < 0.4:
            b = cand[int(rng.integers(len(cand)))]
            r = rng.random()
            if r < P["pmb_pass"] * 20 and V.party_line(self.house, self.house.gov[0], b, self.sq, P, False) == "aye":
                if getattr(self, "v3_flag_pmb", False):      # V3-395 (A27): the engine flags, the user decides: the bill stays introduced until adopted
                    if b.key not in self.__dict__.setdefault("pmb_flagged", []):
                        self.pmb_flagged.append(b.key)
                        self.__dict__.setdefault("pmb_flags", []).append({"key": b.key, "title": b.title, "sponsor": b.sponsor, "party": getattr(b, "party", None), "iso": iso})
                    txt += f"; the government would take up the {b.title}, which waits for the user's decision"
                else:
                    b.kind = "government"           # the government adopts it; it proceeds as a government bill
                    b.notes = "private member's bill adopted by the government"
                    txt += f"; the government accepts the {b.title}, which proceeds with its support"
            elif r < 0.6:
                b.status = "withdrawn"
                txt += f"; the {b.title} is debated and withdrawn on the minister's assurance"
            else:
                div = V.division(self.house, b, self.sq, P, rng, "motion to take into consideration", major=False,
                                 government_motion=False)
                self._count_div(div)
                b.status = "defeated" if not div["carried"] else "open"
                txt += f"; the motion to consider the {b.title} is {V.describe(div, self.house)}"
        # a private member's resolution: a listed one (e.g. the constitution call) first, else one on a grievance
        listed = [b for k, b in ((k, self.bills[k]) for k in self.order) if b.kind == "private_resolution"
                  and b.status == "open" and (not b.earliest or b.earliest <= iso[:7])]
        self._month_stats["resolutions"] += 1
        if listed:
            b = listed[0]
            div = V.division(self.house, b, self.sq, P, rng, "the resolution", major=True, government_motion=False)
            self._count_div(div)
            b.status = "adopted" if div["carried"] else "rejected"
            b.passed_iso = iso
            b.log(iso, b.status, V.describe(div, self.house))
            self._ev(iso, SECTION_POL, txt + f"; {self._pl(b.sponsor)} moves the {self._lk(b)}, which is "
                     f"{'adopted' if div['carried'] else 'rejected'}, {V.describe(div, self.house)}" +
                     self._pending(b) + ".", "high", [b.link, b.sponsor])
        else:
            party = self._opp_party(rng)
            mover = self._member_of(party, rng)
            topic = keys[int(rng.choice(len(keys), p=list(topics.values())))]
            res_txt = RESOLUTIONS.get(topic, "a resolution on government policy")
            adopted = rng.random() < P["resolution_pass_pm"]
            txt += (f"; {self._pl(mover)} ({self.house.short(party)}) moves a resolution urging {res_txt}, which is "
                    + ("adopted with the government's amendment" if adopted else "negatived"))
            self._ev(iso, SECTION_POL, txt + ".", "low", [mover])
        return (P["hours_per_sitting"] - P["question_hour"]) / 2

    # ------------------------------------------------------------------------------------------------ no-confidence
    def _nc_probability(self) -> float:
        a = self.P["no_confidence"]
        h = a["h0"] * math.exp(-a["margin_k"] * self.house.margin())
        h *= 1 + a["approval_k"] * max(0.0, 0.5 - self.house.approval)
        h *= 1 + a["unrest_k"] * self.house.unrest
        h *= 1 + a.get("risk_k", 0.0) * a.get("risk", 0.0)
        return float(1 - math.exp(-h))

    def _no_confidence(self, iso, rng) -> float:
        P = self.P
        self._month_stats["no_confidence"] += 1
        opp = sorted(self.house.opposition(), key=lambda k: -self.house.parties[k]["seats"])
        if not opp:
            return 0.0
        lead = opp[0]
        mover = self._leader_of(lead, rng)
        gpos = np.mean([np.asarray(self.house.parties[k]["pos"]) for k in self.house.gov
                        if self.house.parties[k].get("pos") is not None], axis=0)
        joins = []
        for k in opp:
            d = float(np.linalg.norm(np.asarray(self.house.parties[k]["pos"]) - gpos))
            if k == lead or rng.random() < min(1.0, d / 1.2):
                joins.append(k)
        rising = sum(self.house.parties[k]["seats"] for k in joins)
        need = int(math.ceil(P["leave_min_share"] * self.house.size()))
        pm = self.house.pm or "the Prime Minister"
        if rising < need:
            self._ev(iso, SECTION_POL, f"{self._pl(mover)} ({self.house.short(lead)}) seeks leave to move a motion of no "
                     f"confidence in the ministry of {self._pl(pm)}; only {rising} members rise in support (at least {need} "
                     f"needed), and leave is refused.", "high", [mover, pm])
            return 0.3
        target = np.mean([np.asarray(self.house.parties[k]["pos"]) for k in joins], axis=0)
        motion = B.Bill(key="nc", title="motion of no confidence", kind="private", tags=["general"],
                        shift={a: float(v) for a, v in zip(AXES, 0.5 * (target - gpos))}, controversy=0.9)
        ln = {k: ("no" if v["gov"] else ("aye" if k in joins else "abstain")) for k, v in self.house.parties.items()
              if v.get("pos") is not None}
        div = V.division(self.house, motion, gpos.tolist(), P, rng, "motion of no confidence", major=True,
                         line_override=ln, government_motion=False)
        self._count_div(div)
        self._ev(iso, SECTION_POL, f"The Assembly debates a motion of no confidence in the ministry of {self._pl(pm)}, moved by "
                 f"{self._pl(mover)} ({self.house.short(lead)}; supported by {', '.join(self.house.short(k) for k in joins)})."
                 f" After two days it is {V.describe(div, self.house)}.", "high", [mover, pm])
        if div["carried"]:
            self._propose("government_fall", iso, self._nc_probability(),
                          f"The ministry of {pm} loses a confidence vote ({V.describe(div, self.house)})",
                          {"type": "government", "fall": True})
        return P["hours_per_sitting"]

    # ================================================================================================ ordinances
    def _ordinance_month(self, y, m, rng):
        P = self.P
        n = int(rng.poisson(P["ordinance_background"]))
        used = self._used_titles(y)
        life = f"{y:04d}-{m:02d}" >= str(P.get("ordinance_life_from", "9999-12"))
        for _ in range(n):
            b = B.routine_bill(y, rng, used, sponsor=self._minister_for("Finance"))
            if life and b.key in self.bills:            # A-LG-O5: never an ordinance for a matter an Act or a bill already settles
                continue
            b.urgency = 0.7
            self._promulgate(b, y, m, rng, routine=True)
        self.used_titles[str(y)] = sorted(used)
        nxt = self._next_session_start(y, m)
        for b in list(self.bills.values()):
            if (b.status == "open" and b.is_gov() and not b.is_money() and b.kind != "resolution" and not b.ordinance
                    and b.urgency >= P["ordinance_urgency_min"] and b.stage in ("agenda", "introduced", "committee",
                                                                                  "reported")
                    and (not b.earliest or b.earliest <= f"{y:04d}-{m:02d}") and nxt > 1):
                p = P["ordinance_urgent"] * b.urgency
                drawn = rng.random() < p
                self._draw(f"{y:04d}-{m:02d}-01", f"Ordinance in place of the {b.title}", p, drawn,
                           f"A-LG-O2: urgency {b.urgency:.2f}; next session in {nxt} months")
                if drawn:
                    self._promulgate(b, y, m, rng, routine=False)

    def _next_session_start(self, y, m) -> int:
        for k in range(1, 13):
            mm = (m - 1 + k) % 12 + 1
            if self._window(mm):
                return k
        return 12

    def _promulgate(self, b, y, m, rng, routine: bool):
        day = int(rng.integers(1, _cal.monthrange(y, m)[1] + 1))
        if y >= 1954:                # A-LG-O4: numbers follow dates; an Ordinance is not dated before an earlier-numbered one of the same month
            same = [int(o["iso"][8:10]) for o in self.ordinances if o["iso"][:7] == f"{y:04d}-{m:02d}"]
            day = max([day] + same)
        iso = f"{y:04d}-{m:02d}-{day:02d}"
        n = self.counters["ord"].get(str(y), 0) + 1
        self.counters["ord"][str(y)] = n
        title = b.title.rsplit(",", 1)[0].replace(" Bill", " Ordinance") + f", {y}"
        o = {"title": title, "no": f"Ordinance {n} of {y}", "iso": iso, "bill": b.key, "status": "in_force",
             "lapse_iso": "", "routine": routine}
        self.ordinances.append(o)
        b.ordinance = title
        b.urgency = max(b.urgency, 0.8)
        b.priority = 1                     # it must be enacted within six weeks of reassembly (A-LG-O3)
        b.earliest = ""
        self._month_stats["ordinances"] += 1
        if b.key not in self.bills:
            b.title = b.title.rsplit(",", 1)[0] + f", {y}"
            b.notes = f"replaces the {title}"
            self.add_agenda([b])
        self._ev(iso, SECTION_LAW, f"[[{LINKS['crown']}|The Maharaja]] promulgates the {title} ({o['no']}) on the "
                 f"government's advice while the Assembly is not sitting; a replacement bill is listed for the next "
                 f"session.", "low" if routine else "medium", [title])

    def _lapse_ordinances(self, y, m):
        end = f"{y:04d}-{m:02d}-31"
        for o in self.ordinances:
            if o["status"] == "in_force" and o.get("lapse_iso") and o["lapse_iso"] <= end:
                b = self.bills.get(o["bill"])
                life = o["lapse_iso"][:7] >= str(self.P.get("ordinance_life_from", "9999-12"))
                if b is not None and (b.status == "act" or b.stage == "assent") and (not life or str(b.passed_iso or "9999") >= o["iso"]):   # passed both houses in time
                    o["status"] = "replaced"
                    continue
                o["status"] = "lapsed"
                self._month_stats["ordinances_lapsed"] += 1
                why = ("its replacement bill having been defeated" if b is not None and b.status == "defeated"   # 1956 review
                       else "its replacement bill not yet passed")
                self._ev(o["lapse_iso"], SECTION_LAW, f"The {o['title']} lapses six weeks after the Assembly "
                         f"reassembled, {why}.", "medium", [o["title"]])

    # ================================================================================================ dissolution
    def _dissolve(self, iso):
        for b in self.bills.values():
            if b.status == "open" and b.stage not in ("assent",):
                b.status = "lapsed"
                b.log(iso, "lapsed", "lapsed on dissolution")
        self._ev(iso, SECTION_POL, "The Assembly is dissolved; pending bills lapse.", "high", [LINKS["assembly"]])
        self.session = None

    # ================================================================================================ helpers
    def _opp_party(self, rng, include_gov_backbench: bool = False) -> str:
        opp = self.house.opposition()
        w = {k: self.house.parties[k]["seats"] * self._line_mult(k) for k in opp}
        if include_gov_backbench:
            for k in self.house.gov:
                w[k] = self.house.parties[k]["seats"] * 0.15
        if not w:
            return self.house.gov[0]
        ks = list(w)
        tot = sum(w.values())
        return ks[int(rng.choice(len(ks), p=[w[k] / tot for k in ks]))]

    def _member_of(self, party: str, rng, backbench: bool = False) -> str:
        ms = [m for m in self.house.members
              if m.party == party and not m.speaker and not m.dead and not (backbench and m.minister)]
        if not ms:
            return "a member"
        wts = np.array([3.0 if m.real else 1.0 for m in ms])
        return ms[int(rng.choice(len(ms), p=wts / wts.sum()))].name

    def _leader_of(self, party: str, rng) -> str:
        ld = (self.house.parties.get(party) or {}).get("leader")
        names = {m.name for m in self.house.members if m.party == party and not m.dead}
        if ld and ld in names:
            return ld
        real = [m.name for m in self.house.members if m.party == party and m.real and not m.dead]
        return real[0] if real else self._member_of(party, rng)

    def _minister_for(self, portfolio: str) -> str:
        for m in self.house.members:
            if m.minister and portfolio.lower() in m.minister.lower():
                return m.name
        return self.house.pm

    @staticmethod
    def _pl(name: str) -> str:
        """A wikilink for a person, through the wiki's titles and aliases ('[[Pattom Thanu Pillai|Pattom A. Thanu
        Pillai]]'); plain [[name]] when no page exists yet."""
        if not name or name in ("a member", "the Prime Minister"):
            return name or ""
        t = wiki_titles().get(name)
        return f"[[{name}]]" if not t or t == name else f"[[{t}|{name}]]"

    def _lk(self, b) -> str:
        return f"[[{b.link}|{b.title}]]" if b.link and b.link != b.title else f"{self._pl(b.title)}"

    @staticmethod
    def _pending(b) -> str:
        return " (pending approval)" if "pending approval" in (b.notes or "") else ""

    @staticmethod
    def _cap(s: str) -> str:
        return s[0].upper() + s[1:] if s else s

    def _ev(self, iso, section, text, importance="medium", links=None, **kw):
        e = {"date": fmt(iso), "iso": iso, "section": section, "marker": f"(S: {self.run_id})", "text": text,
             "run_id": self.run_id, "importance": importance, "links": [l for l in (links or []) if l]}
        e.update(kw)
        self._events.append(e)
        return e

    def _draw(self, iso, what, p, outcome, basis=""):
        res = ("drawn" if outcome is True else "not drawn" if outcome is False else
               f"fired {outcome} time{'s' if outcome != 1 else ''}" if isinstance(outcome, int) else str(outcome))
        return self._ev(iso, SECTION_DRAW, f"{what}: p = {p:.3f}, {res}"
                        + (f" ({basis})" if basis else ""), "low", [], probability=round(float(p), 4),
                        outcome=outcome if isinstance(outcome, (bool, int)) else str(outcome))

    def _propose(self, kind, iso, p, text, shock):
        sid = f"leg-{kind}-{iso}-{len(self.proposals) + 1}"
        pr = {"id": sid, "kind": kind, "iso": iso, "date": fmt(iso), "p": round(float(p), 3), "text": text,
              "run_id": self.run_id, "shock": {"id": sid, "engine": "legislature", "approved": False, "reason": text,
                                                 **shock},
              "note": "the run continues on the recommended branch, pending approval"}
        self.proposals.append(pr)
        self._ev(iso, SECTION_DRAW, f"PROPOSAL ({kind}): {text} (p = {p:.2f}; pending approval)", "high", [],
                 probability=round(float(p), 4), outcome="proposal")
        return pr

    # ================================================================================================ persistence
    # ================================================================================================ the floor (D29)
    def _fl(self, iso: str | None = None):
        """(floor, session id, label, role) when the user has a role in the open session, else None."""
        fl = getattr(self, "_floor", None)
        s = self.session
        if fl is None or s is None:
            return None
        label = (iso or (s["dates"][0] if s["dates"] else f"{s['year']}-01"))[:7]
        role = fl.role(s["id"], label)
        return (fl, s["id"], label, role) if role else None

    def _floor_who(self, fl, role) -> str:
        return f"{fl.office(role)} ({self._pl(fl.office_holder(self, role))})"

    def _floor_log(self, entry: dict) -> None:
        if not hasattr(self, "floor_log"):
            self.floor_log = []
        self.floor_log.append(entry)

    def _floor_logged(self, **kw) -> bool:
        return any(all(e.get(k) == v for k, v in kw.items()) for e in getattr(self, "floor_log", []))

    def _floor_open(self, s: dict, y: int, m: int) -> None:
        """At the opening: the Leader's added sittings, the withdrawals, then the session halt with the order paper (D29 sections 3 and 5)."""
        fl = getattr(self, "_floor", None)
        if fl is None:
            return
        label = f"{y:04d}-{m:02d}"
        sid = s["id"]
        role = fl.role(sid, label)
        if role is None:
            return
        from . import floor as F
        who = self._floor_who(fl, role)
        iso0 = s["dates"][0] if s["dates"] else f"{label}-01"
        n = fl.sittings_add(sid, label)
        added = 0
        if n and s["dates"]:
            last_m = (self.P["session_months"].get(s["kind"]) or [m])[-1] if not s["special"] else m
            d = dt.date.fromisoformat(s["dates"][-1]) + dt.timedelta(days=1)
            end = dt.date(y, last_m, _cal.monthrange(y, last_m)[1])
            while added < n and d <= end:                   # A-PA-2: weekdays after the last planned sitting, in the window
                if d.weekday() < 5:
                    s["dates"].append(d.isoformat())
                    added += 1
                d += dt.timedelta(days=1)
            if added:
                self._ev(iso0, SECTION_POL, f"On the motion of {who}, the House agrees to sit {added} more day{'s' if added > 1 else ''} in the "
                         f"{s['name']} (to {fmt(s['dates'][-1])}).", "medium", [LINKS["assembly"]])
        for key in fl.withdrawn(sid, label):
            b = self.bills.get(key)
            if b is None or b.status != "open" or not fl.can(b, role, self) or self._pinned(b) or b.canon_session:
                continue                                    # A-PA-5: canon-timed and pinned bills stay
            b.status = "withdrawn"
            b.log(iso0, "withdrawn", f"withdrawn by {who}")
            self._floor_log({"sid": sid, "bill": key, "stage": STAGE_OF_F.get(b.stage, b.stage), "decision": "withdraw", "iso": iso0})
            self._ev(iso0, SECTION_LAW, f"The {self._lk(b)} is withdrawn by {who}.", "medium", [b.link])
        if fl.opening_halt(sid, label):
            self._floor_halt = {"kind": "session", "iso": iso0, "sid": sid, "label": label,
                                "reason": f"parliament: the {s['name']} opens with the user as {fl.office(role)} ({fl.office_holder(self, role)}); "
                                          f"the order paper waits for the user's directions (parliament.sessions.{sid}, then accepted: true)",
                                "brief": {"session": s["name"], "sid": sid, "role": role, "office_holder": fl.office_holder(self, role),
                                          "sittings": len(s["dates"]), "first": s["dates"][0] if s["dates"] else None,
                                          "last": s["dates"][-1] if s["dates"] else None, "added_sittings": added,
                                          "reserved": dict(s["reserved"]), "no_confidence_sitting": s["nc_sitting"] + 1 if s["nc_sitting"] >= 0 else None,
                                          "order_paper": F.order_paper(self, sid)}}

    def _floor_stop(self, i: int, iso: str) -> bool:
        if self._floor_halt:
            return True
        f = self._fl(iso)
        if f is None:
            return False
        fl, sid, label, role = f
        if fl.sitting_halt(sid, label, i + 1):
            from . import floor as F
            self._floor_halt = {"kind": "sitting", "iso": iso, "sid": sid, "label": label, "sitting": i + 1,
                                "reason": f"parliament: sitting {i + 1} of the {self.session['name']} ({fmt(iso)}) waits for the user's directions "
                                          f"(parliament.sessions.{sid}.sittings.{i + 1})",
                                "brief": {"session": self.session["name"], "sid": sid, "sitting": i + 1, "iso": iso,
                                          "reserved": self.session["reserved"].get(str(i), "government business"),
                                          "order_paper": F.order_paper(self, sid)}}
            return True
        return False

    def _floor_held(self, b, iso: str) -> bool:
        return bool(self._floor_halt) or self._floor_deferred(b, iso)

    def _floor_rank(self, b, i: int, iso: str) -> int:
        f = self._fl(iso)
        if f is None:
            return 0
        fl, sid, label, role = f
        order = [k for k in fl.order(sid, label, sitting=i + 1) if k in self.bills and fl.can(self.bills[k], role, self)]
        return order.index(b.key) if b.key in order else len(order)

    def _floor_deferred(self, b, iso: str) -> bool:
        f = self._fl(iso)
        if f is None:
            return False
        fl, sid, label, role = f
        if self._pinned(b) or b.canon_session:
            return False                                    # A-PA-5
        if b.key in fl.deferred(sid, label) and fl.can(b, role, self):
            return True
        return self._floor_logged(sid=sid, bill=b.key, decision="defer")

    def _floor_mark(self, b, i: int, iso: str) -> bool:
        """A marked stage: halt before its division until the steering file holds the decision; then proceed, concede (and proceed),
        withdraw or defer. True when the stage is not to be completed now."""
        if self._floor_halt:
            return True
        f = self._fl(iso)
        if f is None:
            return False
        fl, sid, label, role = f
        from . import floor as F
        stage = F.STAGE_OF.get(b.stage)
        if stage is None:
            return False
        marked, dec = fl.mark(sid, label, b.key, stage)
        if not marked:
            return False
        if dec is None:
            if fl.autonomous:
                return False
            self._floor_halt = {"kind": "mark", "iso": iso, "sid": sid, "label": label, "bill": b.key, "stage": stage,
                                "reason": f"parliament: the {b.title} reaches its marked stage ({stage}) on {fmt(iso)}; the House waits for the "
                                          f"user's decision (parliament.sessions.{sid}.decisions['{b.key}:{stage}']: proceed, concede, withdraw or defer)",
                                "brief": F.mark_brief(self, b)}
            return True
        done = [e for e in getattr(self, "floor_log", []) if e.get("sid") == sid and e.get("bill") == b.key and e.get("stage") == stage]
        if done:                                             # already taken (the stage is re-entered): act on what was logged
            return done[-1]["decision"] in ("withdraw", "defer")
        who = self._floor_who(fl, role)
        allowed = fl.can(b, role, self) and not self._pinned(b) and not (b.canon_session and dec in ("withdraw", "defer"))
        if dec != "proceed" and not allowed:
            self._draw(iso, f"{fl.office(role)} cannot {dec} the {b.title} (not theirs to direct, or fixed by canon); it proceeds", 1.0, False,
                       "D29 P2-U3, A-PA-5")
            dec = "proceed"
        self._floor_log({"sid": sid, "bill": b.key, "stage": stage, "decision": dec, "iso": iso})
        if dec == "withdraw":
            b.status = "withdrawn"
            b.log(iso, "withdrawn", f"withdrawn at the {stage} stage by {who}")
            self._ev(iso, SECTION_LAW, f"{self._cap(who)} withdraws the {self._lk(b)} before the {stage} stage.", "high", [b.link])
            return True
        if dec == "defer":
            b.log(iso, "deferred", f"set aside for the rest of the session by {who}")
            self._ev(iso, SECTION_LAW, f"The {self._lk(b)} is set aside for the rest of the {self.session['name']} on the decision of {who}.",
                     "medium", [b.link])
            return True
        if dec == "concede":                                 # A-PA-3
            c0 = b.controversy
            b.controversy = max(0.0, b.controversy - fl.concede_controversy)
            b.dilution = min(0.3, b.dilution + fl.concede_dilution)
            b.log(iso, "concession", f"opposition amendments accepted by {who} (controversy {c0:.2f} -> {b.controversy:.2f})")
            self._ev(iso, SECTION_LAW, f"{self._cap(who)} accepts opposition amendments to the {self._lk(b)} before the {stage} stage, "
                     f"to win support.", "medium", [b.link])
        return False

    def _floor_sc(self, b, sc: bool, iso: str) -> bool:
        f = self._fl(iso)
        if f is None:
            return sc
        fl, sid, label, role = f
        forced = fl.select_committee(sid, label, b.key)
        if forced is None or not fl.can(b, role, self) or self._pinned(b) or forced == sc:
            return sc
        self._draw(iso, f"Select committee on the {b.title}: {self._floor_who(fl, role)} decides", 1.0, bool(forced),
                   "D29 floor directive; the drawn referral was " + ("yes" if sc else "no"))
        return bool(forced)

    def _floor_speaker(self) -> dict:
        f = self._fl()
        return f[0].speaker(f[1], f[2]) if f else {}

    def _floor_admit(self, p: float) -> float:
        a = self._floor_speaker().get("adjournment_admit")
        return float(a) if a is not None else p

    def _floor_casting(self, div: dict) -> None:
        """A-PA-4: the user's Speaker may give a tie to the motion (a departure from Denison's rule, recorded)."""
        if div.get("casting_vote") and not div["carried"] and self._floor_speaker().get("casting") == "for":
            div["carried"], div["casting_for"] = True, True

    def _floor_guillotines(self, i: int, iso: str, rng) -> None:
        """The Leader's allocation-of-time motions (once a session per bill); the division is taken and may be lost."""
        f = self._fl(iso)
        if f is None:
            return
        fl, sid, label, role = f
        for key in fl.guillotine(sid, label):
            b = self.bills.get(key)
            if (b is None or b.status != "open" or b.guillotined or b.kind == "resolution" or not fl.can(b, role, self)
                    or b.stage not in ("introduced", "reported", "considered", "third") or self._floor_logged(sid=sid, bill=key, decision="guillotine")):
                continue
            who = self._floor_who(fl, role)
            motion = B.Bill(key="alloc", title="allocation of time motion", kind="government", tags=b.tags, shift=b.shift, controversy=b.controversy)
            div = V.division(self.house, motion, self.sq, self.P, rng, "allocation of time motion", major=True)
            self._floor_casting(div)
            self._count_div(div)
            self._floor_log({"sid": sid, "bill": key, "decision": "guillotine", "iso": iso, "carried": bool(div["carried"])})
            if div["carried"]:
                b.guillotined = True
                b.hours_left = min(b.hours_left, 1.0)
            self._ev(iso, SECTION_LAW, f"{self._cap(who)} moves an allocation-of-time motion (the guillotine) on the {self._lk(b)}: "
                     f"{V.describe(div, self.house)}." + (" Its remaining stages must finish within the session." if div["carried"] else ""),
                     "medium", [b.link])

    def to_dict(self) -> dict:
        d = {k: v for k, v in self.__dict__.items() if not k.startswith("_") and k not in ("P", "house", "bills")}
        d["house"] = self.house.to_dict()
        d["bills"] = {k: b.to_dict() for k, b in self.bills.items()}
        return json.loads(json.dumps(d, default=_plain))

    @classmethod
    def from_dict(cls, d: dict) -> "Legislature":
        leg = cls.__new__(cls)
        for k, v in d.items():
            setattr(leg, k, v)
        leg.house = House.from_dict(d["house"])
        leg.bills = {k: B.Bill.from_dict(b) for k, b in d["bills"].items()}
        leg.P = load(leg.P_over)
        leg._events, leg._month_stats = [], {}
        leg._props_mark = len(leg.proposals)
        return leg

    def save(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(json.dumps(self.to_dict(), indent=1, ensure_ascii=False), encoding="utf-8")

    @classmethod
    def load(cls, path) -> "Legislature":
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))


def _plain(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, np.bool_):
        return bool(o)
    raise TypeError(type(o))


# ---------------------------------------------------------------------------------------------- module-level contract
def step(state: dict, when: tuple, rng, shocks: list) -> dict:
    """The MONTHLY.md section 6 contract. ``state`` holds ``{"legislature": Legislature.to_dict()}`` (build the
    first one with ``Legislature.from_politics``); optional ``politics_signals`` (approval, unrest, grievance) refresh
    the house's signals each month."""
    leg = Legislature.from_dict(state["legislature"])
    sig = state.get("politics_signals")
    if sig:
        leg.house.approval = float(sig.get("approval", leg.house.approval))
        leg.house.unrest = float(sig.get("unrest", leg.house.unrest))
        leg.house.grievance = dict(sig.get("grievance", leg.house.grievance))
    out = leg.step(tuple(when), rng, shocks)
    return {"indicators": out["indicators"], "events": out["events"], "proposals": out["proposals"],
            "state": {**state, "legislature": out["state"]}}


# ---------------------------------------------------------------------------------------------- text tables
ADJ_SUBJECTS = {
    "land": "evictions of tenants in Malabar and the land campaign",
    "wages": "wages in the coir and cashew factories",
    "prices": "the price of rice and the ration",
    "jobs": "unemployment among the educated",
    "caste": "caste disabilities and attacks on former slave castes",
    "language": "the Tamil and Kannada taluks",
    "religion": "communal tension after partition",
    "corruption": "corruption in the civil supplies department",
    "crown": "the Palace's expenditure",
    "india": "relations with India and the border",
}
SPEAKER_RULINGS = ["the matter was not of recent occurrence", "it could be raised in the debate on the bill",
                   "the matter was sub judice", "it did not concern the government's responsibility",
                   "a calling-attention notice was the proper course", "the minister had already made a statement"]
PRIVILEGE = ["a newspaper report of the select committee's proceedings", "a minister's statement outside the House",
             "the arrest of a member without intimation to the Speaker", "a police report on a member's speech"]
RESOLUTIONS = {
    "land": "the abolition of jenmi rights in Malabar", "wages": "a minimum wage for agricultural labourers",
    "prices": "fair-price shops in every village", "jobs": "a public works programme for the unemployed",
    "caste": "reserved places for former slave castes in the services", "language": "Malayalam in the courts",
    "religion": "a ban on processions in tense areas", "corruption": "an inquiry into civil supplies",
    "crown": "a fixed civil list for the Palace", "india": "a joint commission on the border",
}
