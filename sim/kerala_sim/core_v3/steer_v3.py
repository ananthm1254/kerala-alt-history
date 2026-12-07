"""Steering-file adapter for core v3 (V3-75): reads an approved year's steer (sim/steer/YYYY.yaml in the main checkout, read only) and applies what v3
supports, on a named path. Every item is reported as applied, mapped (approximately, with how), dropped (by the path) or not supported (why).

Path "recommended": every halt answered as Claude recommended. For 1961 the user took 7 (b) at halt 2 (the taxation engine's households link
live from July 1961, steer `tax-households-live-1961-07`); the recommended 7 (a) kept it in shadow, so that directive is dropped. v3 never halts:
each accepted halt runs on with the accepted answer. Path "approved": the steer as approved (nothing dropped).

The accepted July budget (halt 2, items 2 and 3 (a): Plan pace 0.8, the four tax steps and trimmed heads as drafted) is not in the steer file (the
legacy agent drafted it in the run); `BUDGETS` maps its parts onto v3 levers where v3 has one (from the budget month), and switches v3's own
July rate step off for that budget (the drafted taxes replace it)."""
from __future__ import annotations

from pathlib import Path

import yaml

STEER_DIR = Path(__file__).resolve().parents[2] / "steer"                       # V3-328: this checkout's sim/steer (was a fixed path to another checkout)
DROP = {"recommended": {"tax-households-live-1961-07": "halt 2, 7: the user took (b); the recommended (a) keeps the households tax link in shadow"}}
RATION_KEYS = ("food.ration.reprice_months", "food.ration.subsidy_mode", "food.ration.subsidy_rs")
# the accepted budgets (from the approved run's World: the 1960-12 and 1961-12 tax engine levers and Annual Plan caps)
BUDGETS = {
    1961: {"month": "1961-07", "why": "halt 2, 2 (a) pace 0.8 and 3 (a) as drafted (ME 1137 budget)",
           "set": {"tax.sales.rate": 0.05}, "plan_ratio": 1748.63 / 1544.51,
           "held": ["tax.plantation.rs_per_acre 1.0 -> 2.0 (no v3 lever; Rs 6.6 lakh a year at 1960 yields)",
                    "tax.agri_income.schedule 0.1 -> 1.0 (the November Act; commencement 1 April 1962, after the run)",
                    "the trimmed ordinary heads (v3 has no heads; its real heads grow by budget.real_growth)"]},
}


def load(year: int, steer_dir: Path = STEER_DIR) -> dict:
    return yaml.safe_load((Path(steer_dir) / f"{year}.yaml").read_text(encoding="utf-8"))


SPEND_HEADS = ("relief", "transfers", "defence", "programme", "works", "other")      # `transfers` and `relief` reach households; the rest are Government purchases


def validate_spend(it: dict) -> str | None:
    """V3-342 (A11): a steer `spend` item is {id, head, lakh (the total, Rs lakh), from (YYYY-MM), months (spread evenly)}. None if valid, else why not."""
    import re
    if not it.get("id"):
        return "no id"
    if it.get("head") not in SPEND_HEADS:
        return f"head {it.get('head')!r} not one of {SPEND_HEADS}"
    try:
        if not float(it.get("lakh")) > 0.0:
            return "lakh must be positive"
        if int(it.get("months")) < 1 or int(it.get("months")) != float(it.get("months")):
            return "months must be a whole number of at least 1"
    except (TypeError, ValueError):
        return "lakh and months must be numbers"
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", str(it.get("from", ""))):
        return "from must be YYYY-MM"
    return None


def _bill_matches(sim, ref: str) -> tuple[list, list]:
    """V3-396 (A16b): the kernel's open bills and the legislature core's not-yet-introduced specs that `ref` names: the bill key (or `v3-<id>`), the catalogue or pinned id,
    or, failing an exact one, a case-insensitive piece of the title. Returns (kernel bills, pending specs)."""
    leg = getattr(sim, "legislature", None)
    if leg is None:
        return [], []
    r = ref.strip().lower()
    bills = [b for b in leg.leg.bills.values() if b.status == "open"]
    specs = list(leg.pending)
    sid = lambda sp: str(sp.get("id") or sp.get("catalogue") or "").lower()
    exact_b = [b for b in bills if r in (b.key.lower(), f"v3-{r}", b.key.lower().removeprefix("v3-"), (b.title or "").lower())]
    exact_s = [sp for sp in specs if r in (sid(sp), str(sp.get("title") or "").lower())]
    if exact_b or exact_s:
        return exact_b, exact_s
    return [b for b in bills if r in (b.title or "").lower()], [sp for sp in specs if r in str(sp.get("title") or "").lower() or r in sid(sp)]


def withdraw_bill(sim, ref: str, frm: str, did: str = "") -> tuple[bool, str]:
    """V3-396 (A16b): withdraw a bill that is already before the House (any stage short of assent) or waiting to be introduced; it can never pass, and its effects are never
    registered. Used when the user's answer is against a bill the agent or a pin has already put forward (a steer `forbid` reaches only the agent's menu). Needs a unique match."""
    if not ref.strip():
        return False, "withdraw_bill needs a bill id, key or a piece of its title"
    bills, specs = _bill_matches(sim, ref)
    if len(bills) + len(specs) == 0:
        return False, f"no open or pending bill matches {ref!r}"
    if len(bills) + len(specs) > 1:
        names = [b.key for b in bills] + [str(sp.get("id") or sp.get("catalogue")) for sp in specs]
        return False, f"{ref!r} matches {len(names)} bills ({', '.join(names[:5])}): name one exactly"
    if specs:
        sim.legislature.pending.remove(specs[0])
        return True, f"the bill {ref!r} (not yet introduced) is withdrawn by the steer {did}"
    b = bills[0]
    b.status = "withdrawn"
    b.log(sim.state.label + "-28", "withdrawn", f"withdrawn on the Government's decision (steer {did})")
    return True, f"the bill {b.key!r} ({b.title}, stage {b.stage}) is withdrawn from {sim.state.label}: it cannot pass"


def cancel_scheduled(sim, ref: str, did: str = "") -> tuple[bool, str]:
    """V3-395 (A27): cancel the effects of an Act or executive measure that are scheduled but not yet carried out (the user dropped it): `ref` is the register id
    (the Act or `family.wage_floor_step...`) or a parameter name the scheduled effect sets."""
    leg = getattr(sim, "legislature", None)
    if leg is None:
        return False, "the legislature core is off"
    n = 0
    for rec in leg.register:
        for f in rec["effects"]:
            if f.get("state") == "scheduled" and (rec["id"] == ref or f.get("param") == ref):
                f["state"] = f"cancelled: steer {did}"
                n += 1
    return (True, f"{n} scheduled effect(s) of {ref!r} cancelled") if n else (False, f"nothing scheduled matches {ref!r}")


def apply(sim, steer: dict, path: str = "recommended", budget: bool = True) -> list[dict]:
    rows: list[dict] = []
    drop = DROP.get(path, {})
    L = sim.levers
    pol, leg, gov = getattr(sim, "politics", None), getattr(sim, "legislature", None), getattr(sim, "government", None)

    def row(i, kind, status, how):
        rows.append({"id": i, "kind": kind, "status": status, "how": how})

    # ---- directives
    ration = [d for d in steer.get("directives") or [] if d.get("set_param") in RATION_KEYS]
    for d in steer.get("directives") or []:
        did = d.get("id", "?")
        if did in drop:
            row(did, "directive", "dropped", drop[did]); continue
        if "set_param" in d:
            p = d["set_param"]
            if p not in L.t:                                                     # Milestone 9B: a Rust-engine lever (econ_rs.mode 2) is registered on first use
                from .econ_rs_bridge import ensure_lever
                ensure_lever(L, p)
            if p in L.t:
                L.set(p, d["value"], str(d["from"])); row(did, "directive", "applied", f"{p} = {d['value']} from {d['from']}")
            elif p in RATION_KEYS:
                continue                                                         # mapped together below
            else:
                row(did, "directive", "not supported", f"{p} is not a v3 lever")
        elif "forbid" in d:
            if gov is not None:
                gov.forbid = list(getattr(gov, "forbid", None) or []) + [(str(d["forbid"]), str(d.get("until") or ""))]
                row(did, "directive", "applied", f"the government agent's menu omits {d['forbid']}* until {d.get('until')} (legacy B2)")
            else:
                row(did, "directive", "not supported", "the government core is off")
        elif "withdraw_bill" in d:                                               # V3-396 (A16b)
            ok, how = withdraw_bill(sim, str(d["withdraw_bill"]), str(d.get("from") or sim.state.label), did)
            row(did, "directive", "applied" if ok else "not supported", how)
        elif "cancel_scheduled" in d:                                            # V3-395 (A27)
            ok, how = cancel_scheduled(sim, str(d["cancel_scheduled"]), did)
            row(did, "directive", "applied" if ok else "not supported", how)
        elif "adopt_flag" in d:                                                  # V3-395 (A27)
            from .government_core import adopt_flag
            try:
                row(did, "directive", "applied", adopt_flag(sim, str(d["adopt_flag"])))
            except KeyError as ex:
                row(did, "directive", "not supported", str(ex.args[0]))
        else:
            row(did, "directive", "not supported", f"directive kind {sorted(d)}")
    if ration:
        f0 = min(str(d["from"]) for d in ration)
        mode = {d["set_param"]: d["value"] for d in ration}
        if float(mode.get("food.ration.subsidy_mode", 0)) == 1 and float(mode.get("food.ration.subsidy_rs", 1)) == 0.0:
            L.set("ration.cost_recovery", 1, f0)
            for d in ration:
                row(d["id"], "directive", "mapped", f"ration.cost_recovery = 1 from {f0}: the issue price is repriced each month to the ration's own unit cost "
                    "of the month before (procurement at the open price plus imports at the landed price, per maund); the legacy reprices to its economic "
                    "cost line, with its own handling margin")
        else:
            for d in ration:
                row(d["id"], "directive", "not supported", "only cost recovery (mode 1 at Rs 0) has a v3 mapping")

    # ---- shocks
    for s in steer.get("shocks") or []:
        sid, v = s.get("id", "?"), s.get("value") or {}
        if sid in drop:
            row(sid, "shock", "dropped", drop[sid]); continue
        t = v.get("type")
        if t == "pinned_bill":
            if leg is None:
                row(sid, "shock", "not supported", "the legislature core is off"); continue
            effs = list(v.get("effects") or [])
            leg.introduce({"id": sid, "title": str(v.get("title", sid)).removesuffix(f" Bill, {v.get('introduce', '')[:4]}").removesuffix(" Bill"),
                           "introduce": v.get("introduce"), "pass_by": v.get("pass_by"), "commence": v.get("commence"), "portfolio": v.get("portfolio", ""),
                           "tags": v.get("tags") or ["general"], "controversy": v.get("controversy", 0.2), "clauses": v.get("clauses", 12), "effects": effs})
            held = [f["param"] for f in effs if f.get("type") == "set_param" and f["param"] not in L.t and not f["param"].startswith("land.")]
            row(sid, "shock", "applied", f"pinned bill introduced {v.get('introduce')}, to pass by {v.get('pass_by')}"
                + (f"; effects from {v.get('commence')}" if effs else "; paper (no effects)") + (f"; held effects: {held}" if held else ""))
        elif t == "event":
            if pol is None:
                row(sid, "shock", "not supported", "the politics core is off"); continue
            ev = {k: v[k] for k in ("grievance", "approval", "salience") if k in v}
            if v.get("target"):
                ev["target"] = dict(v["target"])
            pol.steer_events.append({"label": str(v["label"]), "months": int(v["months"]), "event": ev})
            row(sid, "shock", "applied", f"opinion event {ev} for {v['months']} months from {v['label']} (the legacy _bridge event)")
        else:
            row(sid, "shock", "not supported", f"shock type {t}")

    # ---- one-off Government spending (V3-342, A11): into hist["oneoff_spend"], paid by the legislature core's month (lever spend.steer.on)
    for it in steer.get("spend") or []:
        why = validate_spend(it)
        if why:
            row(it.get("id", "?"), "spend", "not supported", why); continue
        if leg is None:
            row(it["id"], "spend", "not supported", "the legislature core is off"); continue
        lst = sim.state.hist.setdefault("oneoff_spend", [])
        lst[:] = [x for x in lst if x["id"] != it["id"]] + [{"id": str(it["id"]), "head": it["head"], "lakh": float(it["lakh"]), "from": str(it["from"]), "months": int(it["months"])}]
        row(it["id"], "spend", "applied", f"Rs {float(it['lakh']):,.0f} lakh on {it['head']} over {int(it['months'])} months from {it['from']}"
            + ("" if "spend.steer.on" in L.t and float(L.at("spend.steer.on", str(it["from"]))) > 0.0 else "; HELD: lever spend.steer.on is 0 at that month"))

    # ---- cabinet, elections, parliament, autonomy
    cab = steer.get("cabinet") or []
    if cab:
        if leg is not None:
            leg.cabinet = [dict(c) for c in cab]
            for c in cab:
                row(c.get("id", "?"), "cabinet", "applied", f"{c['name']} to {c['portfolio']} from {c['from']} if the member sits for a governing party")
        else:
            for c in cab:
                row(c.get("id", "?"), "cabinet", "not supported", "the legislature core is off")
    el = steer.get("elections") or {}
    if el:
        if pol is not None:
            pol.set_elections(el)
            if leg is not None:
                leg.ministry_rules = True
            for y, e in el.items():
                row(f"elections.{y}", "election", "applied", f"{e.get('month')} under {e.get('system')} (cutoff {e.get('cutoff')}); accepted: {e.get('accepted', '')[:60]}")
        else:
            row("elections", "election", "not supported", "the politics core is off")
    par = steer.get("parliament") or {}
    for k, sess in (par.get("sessions") or {}).items():
        row(f"parliament.{k}", "session", "applied", "accepted: v3 never halts, the session sits on the kernel's calendar" if sess.get("accepted") else "not accepted: v3 runs on")
    if par.get("role"):
        row("parliament.role", "session", "not supported", f"the user's floor role {par['role']} has no v3 effect (the halt cards are the user's)")
    for st_ in (steer.get("autonomy") or {}).get("stop_at") or []:
        row(f"stop_at.{st_.get('name')}", "halt", "applied", "accepted: v3 runs on with the accepted answers")
    for k in ("plans", "budget", "credits", "proposals", "decisions"):
        if steer.get(k):
            row(k, k, "not supported", f"{len(steer[k])} entries: no v3 reader")

    # ---- the accepted budget (not in the steer file)
    b = BUDGETS.get(int(steer.get("year", 0))) if budget else None
    if b:
        mo = b["month"]
        for p, val in b["set"].items():
            L.set(p, val, mo)
        rg = float(L.at("budget.real_growth", mo))
        L.set("plan.scale", float(L.at("plan.scale", mo)) * b["plan_ratio"] / (1.0 + rg), mo)
        smax = float(L.at("budget.step_max", mo))
        nxt = f"{mo[:4]}-{int(mo[5:7]) + 1:02d}"
        L.set("budget.step_max", 0.0, mo)
        L.set("budget.step_max", smax, nxt)
        row(f"budget.{mo}", "budget", "mapped", f"{b['why']}: {b['set']} from {mo}; plan.scale x {b['plan_ratio']:.4f} / (1 + budget.real_growth {rg}) "
            f"(the Annual Plan cap 1,544.5 -> 1,748.6 lakh); v3's own July rate step off for this budget (budget.step_max 0 in {mo})")
        for hd in b["held"]:
            row(f"budget.{mo}", "budget", "not supported", hd)
    return rows
