"""Constitution-making: replacing the Kerala Constitution Act 1932 (a statute) with a written constitution.

Benchmarks and lessons: RESEARCH.md section 4 and ``data/manual/legislature_constituent_bodies.csv`` (India 1946-49,
Burma 1947, Pakistan 1947-56, Ceylon's Soulbury order, Travancore's Representative Body 1948, Sri Lanka 1970-72,
Ireland 1937). **Every outcome that would set canon is a proposal with its probabilities; nothing is applied until an
approved ``constitution`` shock says so.**

Stages::

    call (who moves it, when, whether it passes)            -> proposal  (canon: a call begins in 1947-48, D7)
    form and size (assembly as CA | elected CA | mixed | commission + act), composition by party and community
                                                            -> proposal
    committees, sittings, draft, amendments, contested questions (each a proposal with outcome probabilities)
    adoption vote (threshold A-LG-X10), plebiscite?, commencement -> proposal

Approved decisions arrive as shocks ``{engine: legislature, type: constitution, decision: call|form|question|adopt,
value: ..., approved: true}`` and the process then advances month by month in ``step_process``.

Contested questions (A-LG-X9): each option is a position on the six axes (econ, social, identity, crown, india,
bloc; only the axes the question touches count). Each party bloc prefers the nearest option (positions drawn with
noise); the body decides by pairwise majority among the options (a Condorcet winner, else plurality), parties voting
as whipped blocs. Repeated draws give the outcome probabilities.
"""
from __future__ import annotations

import math

import numpy as np

from . import bills as B
from . import votes as V
from .params import AXES

# ---------------------------------------------------------------------------------------------- contested questions
# option -> {axis: position}; ``axes`` = the axes that count. Positions are judgements on the politics engine's axes
# (A-LG-X9), anchored on the parties' 1946 positions (KSC crown 0.21, CPK -0.7, Loyalists 0.9).
QUESTIONS = {
    "monarchy": {
        "title": "The Crown's powers, or a republic",
        "axes": ["crown"],
        "options": {"executive monarchy kept (the 1932 powers)": {"crown": 0.85},
                    "constitutional monarchy with codified reserve powers": {"crown": 0.35},
                    "ceremonial monarchy (no reserve powers, Swedish model)": {"crown": -0.05},
                    "a republic": {"crown": -0.6}}},
    "language": {
        "title": "Language and the minority taluks",
        "axes": ["identity", "social"],
        "options": {"entrench the 1947 settlement (Malayalam national; local languages in minority taluks)":
                    {"identity": 0.3, "social": 0.2},
                    "Malayalam only in the constitution; minority languages left to statute": {"identity": 0.7, "social": 0.0},
                    "regional autonomy for the minority taluks": {"identity": -0.5, "social": 0.3}}},
    "reservation": {
        "title": "Reservation",
        "axes": ["social", "econ"],
        "options": {"end reserved seats; equality clause only": {"social": -0.2, "econ": -0.1},
                    "keep reserved seats for former slave castes; the rest left to Parliament": {"social": 0.3, "econ": 0.1},
                    "reserved seats, posts and school places for depressed classes": {"social": 0.7, "econ": 0.4}}},
    "property": {
        "title": "Property and land reform",
        "axes": ["econ"],
        "options": {"absolute right to property with full compensation": {"econ": -0.5},
                    "right to property, compensation fixed by law, land reform laws protected": {"econ": 0.2},
                    "no right to property; land to the tiller": {"econ": 0.8}}},
    "religion_education": {
        "title": "Religion and education",
        "axes": ["social", "identity"],
        "options": {"minority and community schools protected, state aid guaranteed": {"social": -0.2, "identity": -0.4},
                    "secular state; aided schools regulated, minority rights protected": {"social": 0.3, "identity": 0.2},
                    "state control of all aided schools": {"social": 0.7, "identity": 0.5}}},
    "electoral_system": {
        "title": "The electoral system (canon: German-style MMP later; the date is simulated)",
        "axes": ["social", "identity"],
        "options": {"first past the post kept; a change left to statute": {"social": 0.1, "identity": 0.5},
                    "German-style MMP written into the constitution": {"social": 0.4, "identity": 0.0},
                    "list proportional representation": {"social": 0.4, "identity": -0.6}}},
    "emergency": {
        "title": "Emergency powers",
        "axes": ["crown", "econ"],
        "options": {"broad emergency and preventive-detention powers": {"crown": 0.6, "econ": -0.3},
                    "emergency on ministerial advice, Assembly approval within 30 days": {"crown": 0.2, "econ": 0.0},
                    "no emergency powers beyond the ordinary law": {"crown": -0.5, "econ": 0.5}}},
    "upper_house": {
        "title": "The State Council",
        "axes": ["crown", "social"],
        "options": {"keep the State Council with a delaying power": {"crown": 0.4, "social": 0.0},
                    "an elected senate": {"crown": -0.1, "social": 0.3},
                    "abolish the State Council": {"crown": -0.5, "social": 0.5}}},
}
HARD = 0.25            # a question is "hard" when the leading option's probability is below 1 - HARD


def _ax(a: str) -> int:
    return AXES.index(a)


# ================================================================================================ the process
class ConstitutionProcess:
    """Proposals and the approved process for a written constitution. Holds its state in ``leg.constitution``."""

    def __init__(self, leg):
        self.leg = leg
        if leg.constitution is None:
            leg.constitution = {"stage": "none", "decisions": {}, "log": [], "proposal_ids": []}
        self.st = leg.constitution

    # ------------------------------------------------------------------------------------------------ the call
    def call_options(self, rng, n: int | None = None) -> dict:
        leg, P = self.leg, self.leg.P
        n = n or P["ca_mc"]
        h = leg.house
        fit = P["ca_call_fit"]
        house_n = max(len(h.members), 1)
        gov = h.gov[0] if h.gov else None
        opp = sorted(h.opposition(), key=lambda k: -h.parties[k]["seats"])
        crown = lambda k: float(((h.parties.get(k) or {}).get("pos") or [0] * 6)[3]) if k else 0.0
        w = P["ca_call_movers"]
        score = {
            "government_resolution": w["government_resolution"] * math.exp(-fit["crown_k"] * crown(gov)) *
            (1 + fit["seats_k"] * h.gov_seats() / house_n),
            "royal_proclamation": w["royal_proclamation"] * (1.0 + 0.5 * (h.approval < 0.45)),
            "opposition_resolution": w["opposition_resolution"] * sum(
                math.exp(-fit["crown_k"] * crown(k)) * h.parties[k]["seats"] / house_n for k in opp) * 3,
            "backbench_resolution": w["backbench_resolution"] * math.exp(-fit["crown_k"] * crown(gov)) * 0.5,
        }
        tot = sum(score.values())
        out = {}
        for mover, sc in score.items():
            party = gov if mover in ("government_resolution", "backbench_resolution") else (opp[0] if opp else gov)
            if mover == "royal_proclamation":
                p_pass, div = 1.0, None
            else:
                p_pass, div = self._call_vote(mover, rng, n)
            out[mover] = {"p": sc / tot, "p_pass": p_pass, "party": party if mover != "royal_proclamation" else "crown",
                          "mover": self._mover_name(mover, party, rng), "timing": dict(P["ca_call_timing"][mover]),
                          "example_division": div}
        return out

    def _call_motion(self) -> B.Bill:
        return B.Bill(key="ca_call", title="Resolution for a Constituent Assembly", kind="resolution",
                      tags=["crown", "general"], shift={"crown": -0.15, "social": 0.05, "identity": 0.05},
                      priority=1, urgency=0.4, controversy=0.5, link="Constituent Assembly of Kerala")

    def _call_vote(self, mover, rng, n) -> tuple:
        leg, P = self.leg, self.leg.P
        motion = self._call_motion()
        gm = mover == "government_resolution"
        wins, last = 0, None
        base = {k: list(v["pos"]) for k, v in leg.house.parties.items() if v.get("pos") is not None}
        for j in range(n):
            for k, pos in base.items():
                leg.house.parties[k]["pos"] = list(np.clip(np.asarray(pos) + rng.normal(0, P["ca_position_noise"], 6), -1, 1))
            div = V.division(leg.house, motion, leg.sq, P, rng, "resolution for a Constituent Assembly",
                             major=True, government_motion=gm)
            wins += div["carried"]
            last = div
        for k, pos in base.items():
            leg.house.parties[k]["pos"] = pos
        return wins / n, (V.describe(last, leg.house) if last else None)

    def _mover_name(self, mover, party, rng) -> str:
        leg = self.leg
        if mover == "government_resolution":
            return leg.house.pm
        if mover == "royal_proclamation":
            return "Chithira Thirunal"
        if mover == "opposition_resolution":
            return leg._leader_of(party, rng)
        return leg._member_of(party, rng, backbench=True)

    # ------------------------------------------------------------------------------------------------ the form
    def form_options(self, rng, pw=None, year: int = 1948) -> dict:
        leg, P = self.leg, self.leg.P
        h = leg.house
        house_n = max(len(h.members), 1)
        shares = dict(pw.intention()) if pw is not None else {k: v["seats"] / house_n for k, v in h.parties.items()}
        U = P["ca_form_utility"]
        forms = P["ca_forms"]

        def party_u(k, f):
            pa = h.parties[k]
            pos = pa.get("pos") or [0] * 6
            seat = pa["seats"] / house_n
            under = max(0.0, shares.get(k, 0) - seat)
            u = U[f]
            return (u.get("const", 0) + u.get("seat_share", 0) * seat + u.get("underrep", 0) * under +
                    u.get("crown", 0) * pos[3] + u.get("identity", 0) * pos[2])
        govs = [k for k in h.gov if k in h.parties]
        opps = [k for k in h.opposition()]
        wts = P["ca_form_weights"]
        val = {}
        for f in forms:
            g = np.mean([party_u(k, f) for k in govs]) if govs else 0
            o = (sum(party_u(k, f) * h.parties[k]["seats"] for k in opps) / max(sum(h.parties[k]["seats"] for k in opps), 1)) if opps else 0
            c = P["ca_crown_preference"][f]
            val[f] = wts["government"] * g + wts["opposition"] * o + wts["crown"] * c
        T = P["ca_form_temperature"]
        mx = max(val.values())
        ex = {f: math.exp((v - mx) / T) for f, v in val.items()}
        tot = sum(ex.values())
        out = {}
        for f in forms:
            comp, comm, size, extra = self._composition(f, rng, pw, year)
            dur = self._duration(f, comp, rng)
            arts = int(rng.integers(*P["ca_draft_articles"]))
            am = P["ca_amendments"]
            tabled = int(am["tabled_per_member_per_100_articles"] * size * arts / 100 * (1 + 0.15 * dur["hard"]))
            out[f] = {"p": ex[f] / tot, "utility": round(val[f], 3), "size": size, "composition": comp,
                      "community": comm, "duration_months": dur, "draft_articles": arts,
                      "amendments_tabled": tabled, "amendments_moved": int(tabled * am["moved_share"]),
                      "amendments_adopted": int(tabled * am["moved_share"] * am["adopted_share"]),
                      "plebiscite_p": P["ca_adoption"]["plebiscite"][f], **extra}
        return out

    def _composition(self, form, rng, pw, year):
        leg, P = self.leg, self.leg.P
        h = leg.house
        comm = {}
        for m in h.members:
            comm[m.community] = comm.get(m.community, 0) + 1
        extra = {}
        if form == "assembly_as_ca":
            return dict(h.seats()), comm, len(h.members), {"note": "the sitting Assembly resolves itself into a "
                                                                    "Constituent Assembly (Sri Lanka 1970; Travancore 1948)"}
        if form == "mixed_ca":
            comp = dict(h.seats())
            for k, v in h.council_seats().items():
                comp[k] = comp.get(k, 0) + v
            comp["nominees"] = P["ca_nominees"]
            return comp, comm, sum(comp.values()), {"note": f"Assembly + State Council + {P['ca_nominees']} Crown and "
                                                            f"community nominees (India's indirect and nominated mix)"}
        if form == "commission_act":
            return dict(h.seats()), comm, len(h.members), {"note": "a constitutional commission of 7-9 drafts; the "
                                                                    "Assembly passes the text as an act (Ceylon 1945-46)",
                                                            "commission": 9}
        # elected CA: the politics engine's election machinery on a copy of the world (nothing is applied)
        if pw is None:
            return dict(h.seats()), comm, len(h.members), {"note": "no politics world given: Assembly composition used"}
        system = P["ca_elected_system"]
        seats, comms = [], []
        for j in range(6):
            r = pw.copy().run_election(year, np.random.default_rng(int(rng.integers(2**31))), system=system, mc=20,
                                       apply=False, form_government=False)
            seats.append({k: v["seats"] for k, v in r["parties"].items()})
            tab = r["seats_table"]
            cc = tab["winner_community"].value_counts().to_dict() if "winner_community" in tab else {}
            comms.append(cc)
        keys = sorted({k for s in seats for k in s})
        comp = {k: int(round(np.median([s.get(k, 0) for s in seats]))) for k in keys}
        rng_ = {k: [int(min(s.get(k, 0) for s in seats)), int(max(s.get(k, 0) for s in seats))] for k in keys}
        ckeys = sorted({k for c in comms for k in c})
        comm = {k: int(round(np.median([c.get(k, 0) for c in comms]))) for k in ckeys}
        return {k: v for k, v in comp.items() if v}, comm, sum(comp.values()), \
            {"note": f"separately elected on universal suffrage ({system}, 160 seats; Burma 1947, Travancore 1948); "
                     f"6 election draws", "seat_range": rng_}

    def _duration(self, form, comp, rng):
        P = self.leg.P
        d = P["ca_duration"]
        total = max(sum(comp.values()), 1)
        top = max(comp.values()) / total
        q = self.question_outcomes(comp, rng, n=120)
        hard = sum(1 for v in q.values() if max(v["p"].values()) < 1 - HARD)
        mult = (d["dual_role"] if form in ("assembly_as_ca", "mixed_ca") else d["single_purpose"])
        if form == "commission_act":
            mult = 0.6
        mult *= 1 + d["per_hard_question"] * hard
        mult *= math.exp(d["dominance"] * max(0.0, top - 0.5))
        draws = np.exp(np.log(d["median_months"] * mult) + d["sigma"] * rng.standard_normal(2000))
        stall = 1 - math.exp(-P["ca_stall_hazard"] * (1 + hard) * np.median(draws) / 12)
        rate = P["ca_sittings_per_month"]["dual_role" if form in ("assembly_as_ca", "mixed_ca") else "single_purpose"]
        med = float(np.median(draws))
        return {"median": round(med, 1), "p10": round(float(np.percentile(draws, 10)), 1),
                "p90": round(float(np.percentile(draws, 90)), 1), "hard": hard, "p_stall": round(stall, 3),
                "sittings_median": int(round(med * rate))}

    # ------------------------------------------------------------------------------------------------ the questions
    def question_outcomes(self, comp: dict, rng, n: int | None = None, only: list | None = None) -> dict:
        """Outcome probabilities of each contested question for a body of composition ``comp`` (party -> seats)."""
        leg, P = self.leg, self.leg.P
        n = n or P["ca_mc"]
        h = leg.house
        blocs = {}
        for k, s in comp.items():
            pos = (h.parties.get(k) or {}).get("pos")
            if pos is None:
                if k in ("nominees", "crown_nominee"):
                    loy = (h.parties.get("loyalist") or {}).get("pos") or [-0.3, -0.2, 0.1, 0.8, 0.0, 0.3]
                    pos = list(0.5 * np.asarray(loy) + 0.5 * np.asarray(h.electorate_mean))
                else:
                    pos = h.electorate_mean
            blocs[k] = (np.asarray(pos, float), s)
        out = {}
        for qk, q in QUESTIONS.items():
            if only and qk not in only:
                continue
            ax = [_ax(a) for a in q["axes"]]
            opts = list(q["options"])
            ov = np.array([[q["options"][o].get(AXES[i], 0.0) for i in ax] for o in opts])
            wins = {o: 0 for o in opts}
            for _ in range(n):
                prefs = {}
                for k, (pos, s) in blocs.items():
                    x = pos[ax] + rng.normal(0, P["ca_position_noise"], len(ax))
                    prefs[k] = (np.sqrt(((ov - x) ** 2).sum(1)), s)
                wins[opts[_condorcet(prefs, len(opts))]] += 1
            pr = {o: wins[o] / n for o in opts}
            out[qk] = {"title": q["title"], "p": pr, "leading": max(pr, key=pr.get)}
        return out

    # ------------------------------------------------------------------------------------------------ proposals
    def propose_call(self, when: tuple, rng, pw=None) -> dict:
        """The opening of the constitutional question: proposals for the call, the form (with size, composition,
        duration, amendments) and a preview of the contested questions under the leading form."""
        leg = self.leg
        y, m = when
        iso = f"{y:04d}-{m:02d}-01"
        calls = self.call_options(rng)
        # canon (D7) says the call begins: recommend the mover most likely given that the call succeeds
        z = sum(v["p"] * v["p_pass"] for v in calls.values()) or 1.0
        for v in calls.values():
            v["p_given_success"] = v["p"] * v["p_pass"] / z
        best = max(calls, key=lambda k: calls[k]["p_given_success"])
        timing = calls[best]["timing"]
        when_best = max(timing, key=timing.get)
        forms = self.form_options(rng, pw, y + 1)
        fbest = max(forms, key=lambda k: forms[k]["p"])
        qs = self.question_outcomes(forms[fbest]["composition"], rng)
        self.st.update({"stage": "call_proposed", "call_options": calls, "form_options": forms,
                        "question_preview": qs, "recommended": {"mover": best, "session": when_best, "form": fbest}})
        txt_call = "; ".join(f"{k.replace('_', ' ')} {v['p']:.0%} (moved by {v['mover']}; passes {v['p_pass']:.0%}; "
                             f"{v['p_given_success']:.0%} given that the call succeeds)"
                             for k, v in sorted(calls.items(), key=lambda kv: -kv[1]["p_given_success"]))
        p1 = leg._propose("constitution_call", iso, calls[best]["p_given_success"],
                          f"The call for a Constituent Assembly (canon: the call begins in 1947-48, D7). Who moves it: "
                          f"{txt_call}. Recommended: {best.replace('_', ' ')} by {calls[best]['mover']} in the "
                          f"{when_best} session (timing shares {timing})",
                          {"type": "constitution", "decision": "call",
                           "value": {"mover": best, "by": calls[best]["mover"], "session": when_best}})
        txt_form = "; ".join(f"{k.replace('_', ' ')} {v['p']:.0%} ({v['size']} members; {v['duration_months']['median']} "
                             f"months median, {v['duration_months']['p10']}-{v['duration_months']['p90']}; about "
                             f"{v['amendments_moved']} amendments moved; stall risk {v['duration_months']['p_stall']:.0%})"
                             for k, v in sorted(forms.items(), key=lambda kv: -kv[1]["p"]))
        p2 = leg._propose("constitution_form", iso, forms[fbest]["p"],
                          f"The form of the constituent body: {txt_form}. Recommended: {fbest.replace('_', ' ')}",
                          {"type": "constitution", "decision": "form", "value": fbest})
        txt_q = "; ".join(f"{v['title']}: " + ", ".join(f"{o} {p:.0%}" for o, p in sorted(v["p"].items(),
                                                                                          key=lambda kv: -kv[1]) if p > 0.005)
                          for v in qs.values())
        p3 = leg._propose("constitution_questions_preview", iso, 1.0,
                          f"Preview of the contested questions under {fbest.replace('_', ' ')} (outcome probabilities; each "
                          f"is proposed again when the body reaches it): {txt_q}",
                          {"type": "constitution", "decision": "preview"})
        self.st["proposal_ids"] += [p1["id"], p2["id"], p3["id"]]
        leg._ev(iso, "politics", f"The constitutional question opens: a written constitution to replace the "
                f"[[Kerala Constitution Act]] of 1932 (pending approval of who calls the [[Constituent Assembly of "
                f"Kerala]], its form and timetable).", "high", ["Constituent Assembly of Kerala", "Kerala Constitution Act"])
        return {"call": calls, "form": forms, "questions": qs, "recommended": self.st["recommended"]}

    def call_bill(self, session: str | None = None, mover: str | None = None) -> B.Bill:
        """The call as a resolution for the recommended (or given) session, for the session engine to debate. Marked
        pending approval."""
        rec = self.st.get("recommended", {})
        session = session or rec.get("session", "1948-spring")
        y, kind = session.split("-")
        month = self.leg.P["session_months"][kind][0]
        mv = mover or rec.get("mover", "government_resolution")
        b = self._call_motion()
        info = (self.st.get("call_options") or {}).get(mv, {})
        b.sponsor = info.get("mover", "")
        if mv in ("opposition_resolution", "backbench_resolution"):
            b.kind = "private_resolution"          # debated on a private members' day
        elif mv == "royal_proclamation":
            b.title = "Resolution welcoming the Maharaja's proclamation on a Constituent Assembly"
            b.key = "ca_call_welcome"
            b.sponsor = self.leg.house.pm
        b.earliest = f"{int(y):04d}-{month:02d}"
        b.notes = "pending approval (constitution call)"
        return b


# ================================================================================================ monthly driver
def _condorcet(prefs: dict, k: int) -> int:
    """Index of the Condorcet winner among k options given bloc distances; plurality if none."""
    w = np.zeros((k, k))
    first = np.zeros(k)
    for d, s in prefs.values():
        first[int(np.argmin(d))] += s
        for a in range(k):
            for b in range(k):
                if a != b and d[a] < d[b]:
                    w[a, b] += s
    for a in range(k):
        if all(w[a, b] > w[b, a] for b in range(k) if b != a):
            return a
    return int(np.argmax(first))


def apply_decision(leg, sh: dict, when: tuple):
    """An approved constitution decision (shock). ``decision``: call | form | question | adopt."""
    proc = ConstitutionProcess(leg)
    st = proc.st
    d, v = sh.get("decision"), sh.get("value")
    st["decisions"][d if d != "question" else f"question:{v.get('question')}"] = v
    y, m = when
    if d == "form":
        forms = st.get("form_options") or {}
        f = forms.get(v) or {}
        months = (f.get("duration_months") or {}).get("median", 18)
        start = (y, m + (4 if v == "elected_ca" else 1))
        if start[1] > 12:
            start = (start[0] + 1, start[1] - 12)
        st.update({"stage": "body_formed", "form": v, "size": f.get("size"), "composition": f.get("composition"),
                   "first_sitting": f"{start[0]:04d}-{start[1]:02d}", "planned_months": months, "months_done": 0,
                   "articles": f.get("draft_articles", 220), "articles_done": 0, "amendments_moved": 0,
                   "amendments_adopted": 0, "sittings": 0, "questions_due": list(QUESTIONS), "questions_done": []})
    elif d == "adopt":
        st["stage"] = "adopted"
        st["commencement"] = v.get("commencement") if isinstance(v, dict) else None


def step_process(leg, when: tuple, rng):
    st = leg.constitution
    if not st or st.get("stage") not in ("body_formed", "sitting"):
        return
    y, m = when
    ym = f"{y:04d}-{m:02d}"
    P = leg.P
    proc = ConstitutionProcess(leg)
    if st["stage"] == "body_formed" and ym >= st["first_sitting"]:
        st["stage"] = "sitting"
        comm = ", ".join(f"{k.replace('_', ' ')} ({n})" for k, n in P["ca_committees"].items())
        leg._ev(f"{ym}-05", "politics", f"The [[Constituent Assembly of Kerala]] ({st['size']} members, "
                f"{st['form'].replace('_', ' ')}) holds its first sitting and appoints its committees: {comm}.",
                "high", ["Constituent Assembly of Kerala"])
        return
    if st["stage"] != "sitting":
        return
    dual = st["form"] in ("assembly_as_ca", "mixed_ca")
    rate = P["ca_sittings_per_month"]["dual_role" if dual else "single_purpose"]
    n = int(rng.poisson(rate))
    st["months_done"] += 1
    st["sittings"] += n
    frac = min(1.0, st["months_done"] / max(st["planned_months"], 1))
    target = int(st["articles"] * max(0.0, (frac - 0.35) / 0.65))      # debate on the draft starts after ~35% (India)
    new = max(0, target - st["articles_done"])
    st["articles_done"] += new
    f = (st.get("form_options") or {}).get(st["form"], {})
    moved = int(f.get("amendments_moved", 0) * new / max(st["articles"], 1))
    st["amendments_moved"] += moved
    st["amendments_adopted"] += int(rng.binomial(moved, P["ca_amendments"]["adopted_share"])) if moved else 0
    if n:
        leg._ev(f"{ym}-15", "politics", f"The Constituent Assembly sits {n} days this month"
                + (f"; {new} articles adopted ({st['articles_done']} of {st['articles']}), {moved} amendments moved"
                   if new else "; committees at work on the draft") + ".", "low", ["Constituent Assembly of Kerala"])
    # contested questions come up as the debate on the draft proceeds (after ~40% of the time), all by the end
    nq = len(st["questions_due"])
    target = int(math.ceil(nq * min(1.0, (frac - 0.4) / 0.55))) if frac > 0.4 else 0
    for q in [q for q in st["questions_due"] if q not in st["questions_done"]][:max(0, target - len(st["questions_done"]))]:
        res = proc.question_outcomes(st["composition"], rng, only=[q])[q]
        st["questions_done"].append(q)
        leg._propose("constitution_question", f"{ym}-20", res["p"][res["leading"]],
                     f"Constituent Assembly decides: {res['title']}: " +
                     ", ".join(f"{o} {p:.0%}" for o, p in sorted(res["p"].items(), key=lambda kv: -kv[1])),
                     {"type": "constitution", "decision": "question", "value": {"question": q, "option": res["leading"]}})
    due = [q for q in st["questions_due"] if q not in st["questions_done"]]
    if frac >= 1.0 and not due:
        comp = st["composition"]
        thr = P["ca_adoption"]["threshold"]
        motion = B.Bill(key="ca_adopt", title="motion to adopt the Constitution", kind="resolution", tags=["crown"],
                        shift={"crown": -0.1, "social": 0.05}, controversy=0.6)
        div = V.division(leg.house, motion, leg.sq, P, rng, "adoption of the Constitution", major=True)
        share = div["ayes"] / max(div["ayes"] + div["noes"], 1)
        lo, hi = P["ca_commencement_months"]
        lag = int(rng.integers(lo, hi + 1))
        leg._propose("constitution_adopt", f"{ym}-25", float(share >= thr),
                     f"Adoption of the Constitution of Kerala: projected {V.describe(div, leg.house)} "
                     f"(threshold {thr:.0%}); plebiscite p = {P['ca_adoption']['plebiscite'][st['form']]:.0%}; "
                     f"commencement about {lag} months later", {"type": "constitution", "decision": "adopt",
                                                               "value": {"lag_months": lag}})
        st["stage"] = "adoption_proposed"
