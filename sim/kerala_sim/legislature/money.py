"""Money business (A-LG-M*): the July budget and supplementary demands. The fiscal numbers are inputs
(``Legislature.set_fiscal``), never computed here.

Budget session order (Indian and Kerala practice, RESEARCH.md section 3): presentation by the Finance Minister ->
general discussion (no votes) -> demands for grants, each open to cut motions (token: Rs 100 to air a grievance;
economy: a stated sum; policy: reduce to Re 1), the Speaker's **guillotine** on the last allotted day putting every
outstanding demand at once -> the Appropriation Bill -> the Finance Bill (taxation). The State Council has no power
over money bills beyond recommendations (A-LG-K2). A vote on account covers spending if the budget cannot pass by
1 Chingam (A-LG-M8).
"""
from __future__ import annotations

import numpy as np

from . import bills as B
from . import votes as V


def appropriation_title(leg, year: int, vote_on_account: bool = False) -> str:
    """Kerala numbering: 'Kerala Appropriation Bill, 1948', then '(No. 2)', '(No. 3)' ... in a calendar year."""
    if vote_on_account:
        return f"Kerala Appropriation (Vote on Account) Bill, {year}"
    n = sum(1 for b in leg.bills.values() if b.kind == "appropriation" and "Vote on Account" not in b.title
            and b.title.endswith(str(year)))
    return f"Kerala Appropriation Bill, {year}" if n == 0 else f"Kerala Appropriation (No. {n + 1}) Bill, {year}"


def _money_bill(leg, kind: str, title: str, year: int, sponsor: str, tags=("finance",)) -> B.Bill:
    key = B._slug(title)
    if key in leg.bills:
        return leg.bills[key]
    b = B.Bill(key=key, title=title, kind=kind, tags=list(tags), shift={"econ": 0.0}, priority=1, urgency=1.0,
               controversy=0.3, clauses=4 if kind == "appropriation" else 25, sponsor=sponsor, portfolio="Finance",
               link=B.act_title(title, year), routine=False)
    leg.bills[key] = b
    leg.order.append(key)
    return b


def _fmt_rs(x, unit="lakh") -> str:
    return f"Rs {x:,.0f} {unit}"


def budget_day(leg, res: str, i: int, iso: str, rng) -> float:
    s, P = leg.session, leg.P
    bd = s["budget"]
    y = int(iso[:4])
    fm = leg._minister_for("Finance")
    H = P["hours_per_sitting"]
    if res == "budget":
        inp = bd["inputs"]
        txt = f"Finance Minister {leg._pl(fm)} presents the budget for {bd['label']}"
        if inp.get("revenue") is not None:
            u = inp.get("unit", "lakh")
            rev, exp = float(inp["revenue"]), float(inp.get("expenditure", np.nan))
            txt += f": revenue {_fmt_rs(rev, u)}"
            if not np.isnan(exp):
                bal = rev - exp
                txt += f", expenditure {_fmt_rs(exp, u)}, a {'surplus' if bal >= 0 else 'deficit'} of {_fmt_rs(abs(bal), u)}"
            for k, v in (inp.get("heads") or {}).items():
                txt += f"; {k} {_fmt_rs(float(v), u)}"
            if inp.get("source"):
                txt += f" (figures: {inp['source']})"
        else:
            txt += " (amounts from the fiscal engine)"
        leg._ev(iso, "law", txt + f". {bd['demands']} demands for grants are laid.", "high",
                [f"Kerala budget, {bd['label']}", fm])
        bd["approp_key"] = _money_bill(leg, "appropriation", appropriation_title(leg, y), y, fm).key
        bd["finance_key"] = _money_bill(leg, "finance", f"Kerala Finance Bill, {y}", y, fm).key
        last_money = max(int(k) for k, v in s["reserved"].items() if v == "finance")
        from .engine import chingam_1
        if last_money < len(s["dates"]) and s["dates"][last_money] > chingam_1(y) and P["vote_on_account_if_late"]:
            voa = _money_bill(leg, "appropriation", appropriation_title(leg, y, True), y, fm)
            leg._passed_assembly(voa, i, iso, None, rng)
            leg._ev(iso, "law", f"A vote on account is passed to cover spending from 1 Chingam until the budget is "
                    f"voted.", "medium", [voa.link])
        return H
    if res == "general":
        nxt = s["reserved"].get(str(i + 1))
        if nxt != "general":
            walk = []
            for k in leg.house.opposition():
                if rng.random() < P["walkout"]["refused_notice"] * leg._line_mult(k) * 0.8:
                    walk.append(k)
                    leg._walkout(iso, k, f"at the end of the general discussion of the budget, calling it "
                                 f"{'a budget for landlords and planters' if leg.house.parties[k]['pos'] and leg.house.parties[k]['pos'][0] > 0.5 else 'extravagant'}",
                                 "medium")
            leg._ev(iso, "law", f"General discussion of the budget ends after {P['budget_general_days']} days; "
                    f"{leg._pl(fm)} replies to the debate.", "low", [fm])
        return H
    if res == "demands":
        if bd["first_demand_day"] < 0:
            bd["first_demand_day"] = i
        cm = P["cut_motions"]
        opp_members = sum(leg.house.parties[k]["seats"] for k in leg.house.opposition())
        todo = min(P["demands_per_day"], bd["demands"] - bd["discussed"])
        for _ in range(todo):
            bd["discussed"] += 1
            mean = cm["per_member"] * opp_members * leg._max_opp_mult() / 2
            n = int(rng.poisson(rng.gamma(cm["dispersion"], max(mean, 1e-6) / cm["dispersion"])))
            kinds = rng.multinomial(n, [cm["token"], cm["economy"], cm["policy"]]) if n else [0, 0, 0]
            bd["cuts"]["moved"] += n
            bd["cuts"]["token"] += int(kinds[0])
            bd["cuts"]["economy"] += int(kinds[1])
            bd["cuts"]["policy"] += int(kinds[2])
            w = int(rng.binomial(n, cm["withdrawn"]))
            bd["cuts"]["withdrawn"] += w
            pressed = n - w
            nd = int(rng.binomial(pressed, cm["pressed_division"])) if pressed else 0
            for _ in range(min(nd, 2)):
                cut = B.Bill(key="cut", title="cut motion", kind="money", tags=["finance"], shift={"econ": 0.02},
                             controversy=0.4)
                div = V.division(leg.house, cut, leg.sq, P, rng, "cut motion", major=False, government_motion=False,
                                 line_override={k: ("no" if v["gov"] else "aye") for k, v in leg.house.parties.items()
                                                if v.get("pos") is not None})
                leg._count_div(div)
                bd.setdefault("cut_divs", []).append(V.describe(div, leg.house))
            bd["cuts"]["divisions"] += nd
            bd["cuts"]["negatived"] += pressed
            leg._month_stats["cut_motions"] += n
        nxt = s["reserved"].get(str(i + 1))
        if nxt != "demands":
            g = bd["demands"] - bd["discussed"]
            bd["guillotined"] = g
            c = bd["cuts"]
            ex = (bd.get("cut_divs") or [])[:2]
            leg._ev(iso, "law", f"Demands for grants for {bd['label']}: {bd['discussed']} of {bd['demands']} debated over "
                    f"{P['demand_days']} days; {c['moved']} cut motions moved ({c['token']} token, {c['economy']} "
                    f"economy, {c['policy']} disapproval-of-policy), {c['withdrawn']} withdrawn and the rest negatived"
                    + (f" ({c['divisions']} by division, e.g. {'; '.join(ex)})" if c["divisions"] else "") +
                    (f". At 5 p.m. the Speaker applies the guillotine and the remaining {g} demands are voted without "
                     f"discussion" if g > 0 else "") + ".", "medium", [f"Kerala budget, {bd['label']}"])
        return H
    if res == "appropriation":
        b = leg.bills[bd["approp_key"]]
        b.introduced_iso = iso
        if getattr(leg, "_money_fix", 0.0):            # A7 (A-LG-M9): a mark reaches the money bill; a lost division is a defeat
            b.stage = "third"
            if leg._floor_mark(b, i, iso):
                return H
            _pass_or_defeat(leg, b, i, iso, rng)
            return H
        div = leg._maybe_divide(b, iso, rng, "motion that the bill be passed", major=True)
        leg._passed_assembly(b, i, iso, div, rng)
        return H
    if res == "finance":
        b = leg.bills[bd["finance_key"]]
        if b.stage == "agenda":
            b.introduced_iso = iso
            b.stage = "considered"
            leg._draw_amendments(b, iso, rng)
            return H
        if b.stage == "considered":
            nxt = s["reserved"].get(str(i + 1))
            if nxt == "finance":
                return H
            if getattr(leg, "_money_fix", 0.0):        # A7 (A-LG-M9): marks at the clauses and third stages; a lost division is a defeat
                if leg._floor_mark(b, i, iso):
                    return H
                leg._clause_votes(b, iso, rng)
                b.stage = "third"
            else:
                leg._clause_votes(b, iso, rng)
                div = leg._maybe_divide(b, iso, rng, "motion that the bill be passed", major=True)
                leg._passed_assembly(b, i, iso, div, rng)
                return H
        if b.stage == "third" and getattr(leg, "_money_fix", 0.0):
            if leg._floor_mark(b, i, iso):
                return H
            _pass_or_defeat(leg, b, i, iso, rng)
        return H
    return 0.0


def _pass_or_defeat(leg, b, i, iso, rng):
    """A7 (A-LG-M9, from parliament.money_bill_fix): a money bill's third reading. A lost division is retaken once with the whips out
    (a supply vote is a confidence matter; members are recalled), and if lost again the bill is defeated (the government_defeat
    proposal follows) rather than recorded as passed beside a lost division, the 1959 fault ("passed ... lost 75-76")."""
    div = leg._maybe_divide(b, iso, rng, "motion that the bill be passed", major=True)
    if div is not None and not div["carried"]:
        div = V.division(leg.house, b, leg.sq, leg.P, rng, "motion that the bill be passed (members recalled)", major=True)
        leg._floor_casting(div)
        b.divisions.append({"iso": iso, **{k: v for k, v in div.items() if k != "by_party"}, "by_party": div["by_party"]})
        leg._count_div(div)
        if not div["carried"]:
            leg._defeated(b, iso, div)
            return
    leg._passed_assembly(b, i, iso, div, rng)


def supplementary_day(leg, res: str, iso: str, rng) -> float:
    P = leg.P
    y = int(iso[:4])
    fm = leg._minister_for("Finance")
    from .engine import me_year
    me = me_year(y) if int(iso[5:7]) >= 8 else me_year(y - 1)
    if res == "supplementary":
        n = max(1, int(rng.poisson(P["supplementary_demands"])))
        leg._ev(iso, "law", f"{leg._pl(fm)} presents supplementary demands for grants for ME {me} ({n} demands); they are "
                f"voted the same day after a short discussion.", "low", [fm])
        return P["hours_per_sitting"] - P["question_hour"]
    b = _money_bill(leg, "appropriation", appropriation_title(leg, y), y, fm)
    b.introduced_iso = iso
    if getattr(leg, "_money_fix", 0.0):                # A7 (A-LG-M9): a lost division on supply is retaken, then a defeat
        _pass_or_defeat(leg, b, leg.session["i"], iso, rng)
        return 1.0
    div = leg._maybe_divide(b, iso, rng, "motion that the bill be passed", major=False)
    leg._passed_assembly(b, leg.session["i"], iso, div, rng)
    return 1.0
