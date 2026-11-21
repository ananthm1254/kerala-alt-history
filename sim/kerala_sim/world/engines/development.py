"""Development engine v1 (timeline/1951/_year.md part 1, approved 2026-10-22: B1, B4, C1, D1, D2). Runs the
Development Fund kit each month from the commodities transfer; puts the running costs into the budget (a yearly ledger
entry), the health projects' death-rate cut into population, and the education projects' running costs into the
society engine's school spending. A-51c, A-51d, A-51g."""
from __future__ import annotations

import json
import math
from pathlib import Path

from ..contract import BaseEngine, Result, Tick
from ..kits import development as devkit
from ..kits.capacity import power_shortfall
from ..ledger import load_leg_spec

MN = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
LEDGER_HEAD = "Development Fund projects: running costs (new)"
DEBT_HEAD = "external debt service: Development Fund projects (new)"


def ledger_entry(year: int, running_lakh: float) -> dict:
    """{"id": f"DEV-{year}-running", "year": year, "kind": "set_head", "head": LEDGER_HEAD,
        "lakh": round(running_lakh, 1), "rename_to": None,
        "title": "Running costs of the Development Fund's open schools, colleges and health centres (B4)",
        "source": "timeline/1951/_year.md part 1, B4 (a); world/engines/development.py"}"""
    return {
        "id": f"DEV-{year}-running",
        "year": year,
        "kind": "set_head",
        "head": LEDGER_HEAD,
        "lakh": round(running_lakh, 1),
        "rename_to": None,
        "title": "Running costs of the Development Fund's open schools, colleges and health centres (B4)",
        "source": "timeline/1951/_year.md part 1, B4 (a); world/engines/development.py",
    }


def debt_entry(year: int, total_lakh: float) -> dict:
    """{"id": f"DEV-{year}-debt", "year": year, "kind": "set_head", "head": DEBT_HEAD, "lakh": round(total_lakh, 1),
        "rename_to": None, "title": "Interest and repayments on the Development Fund projects' external loans",
        "source": "timeline/1951/_year.md part 2 (external finance); world/engines/development.py"}"""
    return {
        "id": f"DEV-{year}-debt",
        "year": year,
        "kind": "set_head",
        "head": DEBT_HEAD,
        "lakh": round(total_lakh, 1),
        "rename_to": None,
        "title": "Interest and repayments on the Development Fund projects' external loans",
        "source": "timeline/1951/_year.md part 2 (external finance); world/engines/development.py",
    }


def event_text(ev: dict) -> str:
    """By ev["kind"], with n = ev["name"]:
      "start": f"{n}: work begins."
      "finance": f"{n}: the loan is not available, and the Development Fund pays its share."
      "waiting for the loan": f"{n}: waiting for its loan."
      "stalled": f"{n}: work stalls; the account is short of money."
      "resumed": f"{n}: money is found and work resumes." (C5, from 1960)
      "complete": f"{n}: construction is finished."
      "open": f"{n}: opens."
      "waiting for budget room": f"{n}: finished, but waiting for room in the budget for its running costs."
    Any other kind: ValueError."""
    kind = ev.get("kind")
    n = ev.get("name")
    if kind == "start":
        return f"{n}: work begins."
    elif kind == "finance":
        return f"{n}: the loan is not available, and the Development Fund pays its share."
    elif kind == "waiting for the loan":
        return f"{n}: waiting for its loan."
    elif kind == "stalled":
        return f"{n}: work stalls; the account is short of money."
    elif kind == "resumed":
        return f"{n}: money is found and work resumes."
    elif kind == "complete":
        return f"{n}: construction is finished."
    elif kind == "open":
        return f"{n}: opens."
    elif kind == "waiting for budget room":
        return f"{n}: finished, but waiting for room in the budget for its running costs."
    elif kind == "finance secured":
        src = devkit.SOURCE_NAMES[ev["source"]]
        return f"{n}: {src} agrees to provide {round(100 * ev['share'])}% of the cost."
    elif kind == "finance refused":
        src = devkit.SOURCE_NAMES[ev["source"]]
        v = ev.get("outcome")
        if v is None or v in REFUSALS:
            return f"{n}: {src} declines, and the Development Fund pays that share."
        return f"{n}: {src} makes no commitment ({v}), and the Development Fund pays that share."
    elif kind == "waiting for finance":
        src = devkit.SOURCE_NAMES[ev["source"]]
        return f"{n}: waiting for {src}."
    elif kind == "repaid":
        src = devkit.SOURCE_NAMES[ev["source"]]
        return f"{n}: {src} repays the Development Fund Rs {ev['amount']:.0f} lakh, its share of the cost."
    elif kind == "strike":
        return f"{n}: a strike stops work for the month."
    else:
        raise ValueError(f"Unknown event kind: {kind}")


REFUSALS = ("refused", "declined", "not raised", "not arranged", "not granted")   # A-DV-F1: answers that are a refusal; any other is "no commitment"


FUND_BANK = ("bank", "development_fund")   # the Fund's accounts are the bank's liability (ledger_opening.yaml, 1952-01)
PRIVATE_ACCOUNT = "private_credit"


def _leg(kind: str, frm: str, to: str, amount: float, instrument: str, direction: str, frm_sub: str, to_sub: str) -> dict:
    return {
        "kind": kind,
        "frm": frm,
        "to": to,
        "amount_lakh": float(amount),
        "instrument": instrument,
        "direction": direction,
        "sub": {"frm_sub": frm_sub, "to_sub": to_sub},
    }


def account_posts(out: dict, proj_map: dict, bank_legs: bool = False) -> list[dict]:
    """The ledger legs of the Fund's three accounts (T-0048 item 5). Each account is a sub-account of gov's deposits
    (sub = account name); the bank holds the Fund's deposits as its liability. Every amount is read from the month output:
    credits, reimbursements (the "repaid" events), project spending, overdraft interest, and the private credit line.
    Current flows (interest) go with their financial legs. T-0101: with `bank_legs` (native, from the re-basing month) the
    spending, private lending, private receipts and the recapitalisation also move the banks' side."""
    posts: list[dict] = []
    bank, fund_sub = FUND_BANK
    for acc in devkit.ACCOUNTS:
        credit = float(out.get("credited", {}).get(acc, 0.0))
        if credit > 0:
            posts.append(_leg("dev_deposit:credit", bank, "gov", credit, "deposits", "increase", fund_sub, acc))
    reimb = {a: 0.0 for a in devkit.ACCOUNTS}
    for ev in out.get("events", []):
        if ev.get("kind") == "repaid":
            acc = proj_map.get(ev.get("id"), {}).get("account")
            if acc in reimb:
                reimb[acc] += float(ev["amount"])
    for acc in devkit.ACCOUNTS:
        if reimb[acc] > 0:
            posts.append(_leg("dev_deposit:reimbursed", bank, "gov", reimb[acc], "deposits", "increase", fund_sub, acc))
            # A-DV-L1: the external loan or grant lands in the treasury at the RBK (its pay rule); the treasury pays the Fund's
            # account at the banks, which hold the matching reserves at the RBK (the ledger's own payer and settlement legs)
            posts.append(_leg("dev_deposit:reimbursed_treasury", "gov", "rbk", reimb[acc], "deposits", "decrease", "treasury", "gov_treasury"))
            posts.append(_leg("dev_deposit:reimbursed_reserves", bank, "rbk", reimb[acc], "reserves", "increase", "at_rbk", "bank_balances"))
    recap = float(out.get("recap_lakh", 0.0))
    if recap > 0:
        posts.append(_leg("dev_deposit:recap", "gov", "gov", recap, "deposits", "transfer", "treasury", "industry_jv"))   # internal transfer; the head is non_consumption
        if bank_legs:
            posts.append(_leg("dev_deposit:recap_issuer", "rbk", bank, recap, "deposits", "transfer", "gov_treasury", fund_sub))
            posts.append(_leg("dev_deposit:recap_reserves", bank, "rbk", recap, "reserves", "increase", "at_rbk", "bank_balances"))
    for acc in devkit.ACCOUNTS:
        spent = float(out.get("spent_lakh", {}).get(acc, 0.0))
        if spent > 0:
            posts.append(_leg("dev_deposit:spend", "gov", "firm", spent, "deposits", "transfer", acc, "main"))
            if bank_legs:
                posts.append(_leg("dev_deposit:spend_bank", bank, bank, spent, "deposits", "transfer", fund_sub, "main"))
    for acc in devkit.ACCOUNTS:
        interest = float(out.get("overdraft_interest_lakh", {}).get(acc, 0.0))
        if interest > 0:
            posts.append({"kind": "interest:overdraft", "frm": "gov", "to": bank, "amount_lakh": interest})
            posts.append(_leg("dev_deposit:overdraft", bank, "gov", interest, "deposits", "decrease", fund_sub, acc))

    priv = out.get("private", {})
    lent = float(priv.get("lent", 0.0))
    repaid = float(priv.get("repaid", 0.0))
    interest = float(priv.get("interest", 0.0))
    defaults = float(priv.get("defaults", 0.0))
    if lent > 0:
        posts.append(_leg("loan:private_credit", "gov", "firm", lent, "loans", "increase", PRIVATE_ACCOUNT, "main"))
        posts.append(_leg("dev_deposit:private_lend", "gov", "firm", lent, "deposits", "transfer", PRIVATE_ACCOUNT, "main"))
        if bank_legs:
            posts.append(_leg("dev_deposit:private_lend_bank", bank, bank, lent, "deposits", "transfer", fund_sub, "main"))
    if repaid > 0:
        posts.append(_leg("repay:private_credit", "gov", "firm", repaid, "loans", "decrease", PRIVATE_ACCOUNT, "main"))
    if interest > 0:
        posts.append({"kind": "interest:private_credit", "frm": "firm", "to": "gov", "amount_lakh": interest})
    receipts = repaid + interest
    if receipts > 0:
        posts.append(_leg("dev_deposit:private_receipts", "firm", "gov", receipts, "deposits", "transfer", "main", PRIVATE_ACCOUNT))
        if bank_legs:
            posts.append(_leg("dev_deposit:private_receipts_bank", bank, bank, receipts, "deposits", "transfer", "main", fund_sub))
    if defaults > 0:
        # a write-off: the line's loan stock falls with no cash; the net worth moves gov to firm (capital, D2 section 3)
        posts.append(_leg("default:private_credit", "gov", "firm", defaults, "loans", "decrease", PRIVATE_ACCOUNT, "main"))
        posts.append({"kind": "default:private_credit", "frm": "gov", "to": "firm", "amount_lakh": defaults, "capital": True})
    return posts


class Development(BaseEngine):
    key = "development"
    cadence = frozenset({"M"})
    reads = ("commodities.month", "~effects.facts", "~econ.budget", "~hazards.strike_mult", "~government.recap", "~commodities.export_promotion")
    writes = ("development.month", "development.health", "development.education", "development.ledger", "development.power", "development.export_paid", "development.irrigation", "development.flows")
    posts = (
        "fund", "gov_purchase:development", "loan", "interest:external_debt", "repay", "aid_grant", "deposit",
        "dev_deposit", "interest:overdraft", "interest:private_credit", "default:private_credit",
    )

    def __init__(self) -> None:
        self.cfg: dict | None = None
        self.state: dict | None = None
        self.history: dict[str, dict] = {}
        self.ledger: list[dict] = []
        self.revenue: dict[int, float] = {}
        self.interest_due: dict[int, float] = {}     # year -> interest computed in the December before, paid in that year
        self._legacy_interest: dict[int, float] = {}   # the same, rebuilt on load for a World saved before T-0048 item 8 (not saved)

    def init(self, world, tick: Tick) -> None:
        self.cfg = devkit.load(devkit.PATH, devkit.PROJECTS_PATH)
        self.state = devkit.new_state(self.cfg)

    def _put_quiet(self, world) -> None:
        world.put("development.month", {"active": False}, self.key)
        world.put("development.health", {"cdr_cut_per_1000": 0.0}, self.key)
        world.put("development.education", {"spend_lakh": 0.0}, self.key)
        world.put("development.ledger", list(self.ledger), self.key)

    def load_canon(self, world, tick: Tick, canon) -> Result:
        self._put_quiet(world)
        return Result()

    def handover(self, world, tick: Tick, canon) -> None:
        pass

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        if self._legacy_interest:
            # T-0052 item 7: the first step after loading an old World moves the rebuilt interest into the saved dict
            for y, v in self._legacy_interest.items():
                self.interest_due.setdefault(y, v)
            self._legacy_interest = {}
        if self.cfg is None:
            self.init(world, tick)
        elif self.state is None:
            self.state = devkit.new_state(self.cfg)

        try:                                     # T-0069b B2: the budget's recapitalisation of the industry account, once
            rc = world.get("~government.recap", self.key)
        except KeyError:
            rc = None
        if rc and rc.get("label") and rc["label"] != getattr(self, "_recap_done", None) and self.state is not None:
            self.state["accounts"]["industry_jv"] += float(rc["amount_lakh"])
            self._recap_done = rc["label"]
            self._recap_amt = float(rc["amount_lakh"])          # T-0079: the ledger gets its deposit leg this month (the account and the ledger agreed only while no recap fell due)
        c = world.get("commodities.month", self.key)
        transfer = float(c.get("transfer_total_lakh", 0.0)) if c.get("active") else 0.0

        try:
            facts = world.get("~effects.facts", self.key)
            if facts is None:
                facts = {}
        except KeyError:
            facts = {}

        try:
            b = world.get("~econ.budget", self.key)
        except KeyError:
            b = None
        if isinstance(b, dict) and "year" in b and "revenue" in b:
            self.revenue[int(b["year"])] = float(b["revenue"])

        rc_cap = self.cfg.get("running_cost_cap", {})
        base_year = rc_cap.get("revenue_base_year")
        revenue_base = self.revenue.get(base_year) if base_year is not None else None
        revenue_now = self.revenue[max(self.revenue)] if self.revenue else None

        try:
            sm = world.get("~hazards.strike_mult", self.key)
            strike_mult = 1.0 if sm is None else float(sm)
        except KeyError:
            strike_mult = 1.0

        hz = (self.state or {}).get("hz") or {}
        caps = {("cloth", "west"): float(hz["quota"]["cap_lakh_pa"])} if hz.get("quota") else None        # A-IN12
        self.state, out = devkit.month_step(
            self.cfg, self.state, tick.label, transfer, facts, revenue_now, revenue_base, rng, strike_mult=strike_mult, caps=caps
        )
        try:                                     # T-0079 J4: the Export Promotion Board's monthly spend is paid from the industry account (what the account holds, no more)
            xs = float((world.get("~commodities.export_promotion", self.key) or {}).get("spend_lakh", 0.0))
        except KeyError:
            xs = 0.0
        if xs > 0 and out.get("active") and tick.year >= 1952:
            paid = min(xs, max(0.0, float(self.state["accounts"]["industry_jv"])))
            self.state["accounts"]["industry_jv"] -= paid
            out["accounts"]["industry_jv"] = self.state["accounts"]["industry_jv"]
            out["spent_lakh"]["industry_jv"] = float(out["spent_lakh"].get("industry_jv", 0.0)) + paid
            world.put("development.export_paid", {"paid_lakh": round(paid, 4)}, self.key)
        if getattr(self, "_recap_amt", 0.0):
            out["recap_lakh"] = self._recap_amt
            self._recap_amt = 0.0
        self.history[tick.label] = out

        if not out.get("active"):
            self._put_quiet(world)
            return Result()

        if tick.month == 12 and out.get("running_total_lakh", 0.0) > 0:
            entry = ledger_entry(tick.year + 1, out["running_total_lakh"])
            if not any(e["id"] == entry["id"] for e in self.ledger):
                self.ledger.append(entry)

        svc = None
        if tick.month == 12:
            self.state, svc = devkit.debt_service(self.state, tick.year + 1)
            if svc["interest_lakh"] > 0:
                self.interest_due[int(svc["year"])] = float(svc["interest_lakh"])
            if svc["total_lakh"] > 0:
                entry = debt_entry(tick.year + 1, svc["total_lakh"])
                if not any(e["id"] == entry["id"] for e in self.ledger):
                    self.ledger.append(entry)

        # the ledger-only keys (external loan/grant split, overdraft interest) are not published, so the World's
        # published month, and the parity record, are unchanged (T-0048 items 1 and 5)
        ledger_only = ("external_loan_lakh", "external_grant_lakh", "overdraft_interest_lakh", "works", "flows")
        world.put("development.month", {k: v for k, v in out.items() if k not in ledger_only}, self.key)
        world.put("development.health", {"cdr_cut_per_1000": out["cdr_cut_per_1000"]}, self.key)
        world.put("development.education", {"spend_lakh": out["education_running_lakh"]}, self.key)
        world.put("development.ledger", list(self.ledger), self.key)
        if tick.year >= 1952:                           # T-0058 (W02): from 1952 only, so the approved 1949-51 World state is unchanged (parity)
            pw = out["power"]                           # the share of the base load the supply cannot serve
            world.put("development.power", {"shortfall": power_shortfall(pw["supply_mw"], pw["base_load_mw"]), "supply_mw": pw["supply_mw"],
                                            "base_load_mw": pw["base_load_mw"], "factor": pw["factor"]}, self.key)

        if out.get("flows") is not None:
            from ..kits import training                  # T-0125 step 5 (B3, A-SK1..4): the skills stock, built from the fellows and the institutes; phase 4 reads skills_tfp
            sk, skout = training.step(self.state.get("skills"), tick.label, facts)
            self.state["skills"] = sk
            out["flows"].update(skout)
        if out.get("flows") is not None:                # T-0125 steps 2-3: what the new works and the thermal unit put into the economy, read next month by phase 4, econ_m and imports
            world.put("development.flows", out["flows"], self.key)

        if out.get("works") is not None:                # T-0087 item 1: the acres in use, read by agriculture (rice yield, Kuttanad flood loss)
            wk = out["works"]
            world.put("development.irrigation", {k: round(float(wk[k]), 1) for k in ("irrigated_acres", "protected_acres", "stabilised_acres")}, self.key)

        indicators = {
            "dev_account_edu_health_lakh": round(out["accounts"]["edu_health"], 1),
            "dev_account_industry_jv_lakh": round(out["accounts"]["industry_jv"], 1),
            "dev_account_private_credit_lakh": round(out["accounts"]["private_credit"], 1),
            "dev_spent_lakh": round(sum(out["spent_lakh"].values()), 1),
            "dev_running_cost_lakh": round(out["running_total_lakh"], 1),
            "dev_projects_open": int(sum(1 for s in out["projects"].values() if s in ("open", "running"))),
            "power_supply_mw": round(out["power"]["supply_mw"], 1),
            "power_factor": round(out["power"]["factor"], 3),
            "dev_jobs": int(round(out["jobs"] + out["private"]["jobs"])),
            "private_credit_capital_lakh": round(out["private"]["capital"], 1),
            "dev_cdr_cut_per_1000": round(out["cdr_cut_per_1000"], 3),
            "dev_external_secured_lakh": round(out["external_secured_lakh"], 1),
            "dev_debt_outstanding_lakh": round(out["debt_outstanding_lakh"], 1),
            "dev_reimbursed_lakh": round(out.get("reimbursed_lakh", 0.0), 1),
            "dev_plant_strikes": int(len(out.get("strikes", []))),
        }

        fl = out.get("flows")
        if fl is not None:                              # T-0125: indicators only once a new works or the thermal unit exists in the config
            th = fl.get("thermal") or {}
            indicators.update({
                "power_thermal_mw": round(float(th.get("mw", 0.0)), 1),
                "coal_imports_t": round(float(th.get("coal_t", 0.0)), 1),
                "coal_cost_lakh": round(float(th.get("coal_lakh", 0.0)), 3),
                "works_output_lakh": round(float(fl["output_lakh"]) * 12.0, 1),
                "works_jobs": int(round(float(fl["jobs"]))),
                "skills_stock": float(fl.get("skills_stock", 0.0)),
                "skills_tfp_pct": round(100.0 * float(fl.get("skills_tfp", 0.0)), 3),
                "rubber_kept_t": round(float(fl["rubber_t"]) * 12.0, 1),
                "cotton_imports_t": round(float(fl["cotton_t"]) * 12.0, 1),
                "cotton_cost_lakh": round(float(fl["cotton_india_lakh"]) + float(fl["cotton_abroad_lakh"]), 3),
            })

        events: list[dict] = []
        if tick.label == self.cfg.get("act_from"):
            events.append({
                "date": f"1 {MN[tick.month]}",
                "y": tick.year,
                "m": tick.month,
                "day": 1,
                "section": "economy",
                "marker": "S",
                "importance": "high",
                "text": (
                    "The Kerala Development Fund Act takes effect: 70% of the Commodity Stabilisation Fund passes to the "
                    "Development Fund (education and health 30, industry 30, private credit 10); the reserve keeps 30%."
                ),
                "run_id": getattr(world, "run_id", ""),
                "engine": self.key,
            })

        proj_map = {p["id"]: p for p in self.cfg.get("projects", [])}
        for ev in out.get("events", []):
            proj = proj_map.get(ev["id"], {})
            acc = proj.get("account")
            section = "economy" if acc == "industry_jv" else "society"
            importance = "high" if ev.get("kind") in ("start", "open", "finance secured") else "medium"
            events.append({
                "date": f"1 {MN[tick.month]}",
                "y": tick.year,
                "m": tick.month,
                "day": 1,
                "section": section,
                "marker": "S",
                "importance": importance,
                "text": event_text(ev),
                "run_id": getattr(world, "run_id", ""),
                "engine": self.key,
                "project": ev["id"],
            })

        posts: list[dict] = []
        for acc, amt in out.get("credited", {}).items():
            amt_f = float(amt)
            if amt_f > 0:
                posts.append({
                    "kind": "fund",
                    "frm": "rbk",
                    "to": "gov",
                    "amount_lakh": amt_f,
                    "sub": {"frm_sub": "stabilisation_fund", "to_sub": "stabilisation_fund"},
                    "instrument": "fund",
                    "direction": "decrease",
                    "ref": acc,
                })

        spent_total = float(sum(out.get("spent_lakh", {}).values()))
        if spent_total > 0:
            posts.append({
                "kind": "gov_purchase:development",
                "frm": "gov",
                "to": "firm",
                "amount_lakh": spent_total,
            })

        ext_loan = float(out.get("external_loan_lakh", 0.0))
        if ext_loan > 0:
            posts.append({
                "kind": "loan",
                "frm": "row",
                "to": "gov",
                "amount_lakh": ext_loan,
                "instrument": "gov_debt_ext",
            })

        ext_grant = float(out.get("external_grant_lakh", 0.0))
        if ext_grant > 0:
            posts.append({
                "kind": "aid_grant",
                "frm": "row",
                "to": "gov",
                "amount_lakh": ext_grant,
                "capital": True,
            })

        if svc is not None:
            # T-0048 item 8: the interest the kit computed in December y for year y+1 is paid in December y+1, the year it
            # is due. The principal leaves the kit's stock in December y (the kit's timing, PHASE-B), so it is posted then.
            due_interest = self.interest_due.pop(tick.year, 0.0)
            if due_interest > 0:
                posts.append({
                    "kind": "interest:external_debt",
                    "frm": "gov",
                    "to": "row",
                    "amount_lakh": float(due_interest),
                })
            if svc.get("principal_lakh", 0.0) > 0:
                posts.append({
                    "kind": "repay",
                    "frm": "gov",
                    "to": "row",
                    "amount_lakh": float(svc["principal_lakh"]),
                    "instrument": "gov_debt_ext",
                    "direction": "decrease",
                })

        bank_legs = tick.label >= str(load_leg_spec()["rebase"]["month"]) and world.mode_of(self.key, tick.year) == "native"
        posts.extend(account_posts(out, proj_map, bank_legs))

        res = Result(
            indicators=indicators,
            events=events,
            assumptions=["A-51c", "A-51d", "A-51g"],
            posts=posts,
        )
        self._stops(world, tick, rng, out, res)
        return res

    def _stops(self, world, tick: Tick, rng, out: dict, res: Result) -> None:
        """T-0125 (B2, A-IN12): the two draws that are a stop for the user. (1) A Western ceiling on cloth: from `quota.from`, once the mill's uncapped
        cloth exports to the West pass `threshold_lakh_pa`, a yearly hazard (base_pa x exports over the threshold, at most 0.6) that Britain or the US asks for a ceiling,
        as Japan 1957 and Hong Kong, India and Pakistan 1959; the ceiling is `ceiling_share` of the exports at the draw. (2) A Soviet offer
        (a credit for the thermal plant or a works, 2.5% over 12 years repaid in goods): a yearly hazard from `soviet.from`. Each is drawn only
        where its config exists, so no earlier month draws. In a run that is not autonomous the run halts for the user; in an autonomous one the
        quota applies at once and the Soviet offer is declined. The offer has no economic effect unless the user decides it (a steering directive)."""
        ps = self.cfg.get("port_study")
        if ps and self.state is not None:               # T-0125 step 8 (E1): the report of the port study, a verdict drawn once
            hz0 = self.state.setdefault("hz", {})
            if not hz0.get("vizhinjam") and any(ev.get("kind") == "complete" and ev.get("id") == ps["project"] for ev in out.get("events", [])):
                names = list(ps["verdicts"])
                w = [float(ps["verdicts"][n]) for n in names]
                pick = names[int(rng.choice(len(names), p=[x / sum(w) for x in w]))]
                hz0["vizhinjam"] = {"label": tick.label, "verdict": pick}
                txt = f"The Vizhinjam port study reports: {pick}. It goes to the Second Plan as a proposal."
                res.draws.append({"engine": self.key, "label": tick.label, "what": "vizhinjam port study", "kind": "proposal", "proposal": True, "importance": "major", "text": txt, "outcome": pick})
                res.events.append({"date": f"1 {MN[tick.month]}", "y": tick.year, "m": tick.month, "day": 1, "section": "economy", "marker": "S", "importance": "high", "text": txt,
                                   "run_id": getattr(world, "run_id", ""), "engine": self.key})
        hzc = self.cfg.get("hazards_1957")
        if not hzc or self.state is None:
            return
        hz = self.state.setdefault("hz", {})
        steer = getattr(world, "steer", None)
        if steer is not None:
            autonomous = bool((steer.get("autonomy") or {}).get("autonomous", False))
        else:                                            # no steering object: the same switch politics reads (world_adapters politics.autonomous)
            from .politics import _load_adapters
            autonomous = bool(_load_adapters().get("politics", {}).get("autonomous", False))
        q = hzc.get("quota") or {}
        fl = out.get("flows") or {}
        west = float(((fl.get("uncapped") or {}).get("cloth") or {}).get("west", 0.0)) * 12.0
        from .. import steer as _steer
        if q and tick.label >= str(q["from"]) and not hz.get("quota") and west >= float(q["threshold_lakh_pa"]):
            p_year = min(0.6, float(q["base_pa"]) * west / float(q["threshold_lakh_pa"]))
            u = float(rng.random())
            dq = _steer.declined(world, "western_quota", tick.label) if u < 1.0 - math.exp(-p_year / 12.0) else None
            if dq:                                      # B1: the user declined the ceiling at its halt (Kerala refuses it): recorded, no ceiling, no halt
                hz["quota"] = {"label": tick.label, "declined": dq["id"], "exports_lakh_pa": west}
                res.draws.append({"engine": self.key, "label": tick.label, "what": "western quota", "kind": "proposal", "proposal": True, "importance": "major",
                                  "p": round(p_year, 4), "declined": True, "text": f"A Western request for a ceiling on cloth exports is refused (declined by the user: {dq['id']})."})
            elif u < 1.0 - math.exp(-p_year / 12.0):
                cap = float(q["ceiling_share"]) * west
                hz["quota"] = {"label": tick.label, "cap_lakh_pa": cap, "exports_lakh_pa": west}
                txt = (f"Britain and the United States ask Kerala for a ceiling on cotton cloth sent to the West, as they did of Japan in 1957 and of Hong Kong, India and Pakistan in 1959: "
                       f"cloth exports to the West are held at Rs {cap:.0f} lakh a year (they ran at Rs {west:.0f} lakh).")
                res.draws.append({"engine": self.key, "label": tick.label, "what": "western quota", "kind": "proposal", "proposal": True, "importance": "major", "p": round(p_year, 4), "text": txt})
                res.events.append({"date": f"1 {MN[tick.month]}", "y": tick.year, "m": tick.month, "day": 1, "section": "economy", "marker": "S", "importance": "high", "text": txt,
                                   "run_id": getattr(world, "run_id", ""), "engine": self.key})
                if not autonomous and not world.halt:
                    world.halt = {"label": tick.label, "engine": self.key, "reason": f"western quota drawn: {txt} (a stop for the user)"}
        s = hzc.get("soviet") or {}
        if s and str(s["from"]) <= tick.label <= str(s["to"]) and int(hz.get("soviet_n", 0)) < int(s["max_offers"]):
            if float(rng.random()) < 1.0 - math.exp(-float(s["base_pa"]) / 12.0):
                hz["soviet_n"] = int(hz.get("soviet_n", 0)) + 1
                what = "a credit for the Kayamkulam plant" if float(rng.random()) < float(s.get("thermal_share", 0.5)) else "a credit for a factory"
                txt = f"The Soviet Union offers {what} at 2.5% over 12 years, repayable in tea, rubber and cashew."
                hz.setdefault("soviet", []).append({"label": tick.label, "what": what})
                res.draws.append({"engine": self.key, "label": tick.label, "what": "soviet offer", "kind": "proposal", "proposal": True, "importance": "major", "text": txt})
                res.events.append({"date": f"1 {MN[tick.month]}", "y": tick.year, "m": tick.month, "day": 1, "section": "economy", "marker": "S", "importance": "high", "text": txt,
                                   "run_id": getattr(world, "run_id", ""), "engine": self.key})
                dec = next((x for x in ((getattr(world, "steer", None) or {}).get("soviet") or []) if str(x.get("label")) == tick.label), None)
                if dec is None and _steer.declined(world, "soviet_offer", tick.label):     # B1: the generic form of a `soviet` entry with decision declined
                    dec = {"decision": "declined"}
                if dec:                                 # A-J3p: the user has decided this offer (a steer `soviet` entry): no halt on the rerun
                    hz["soviet"][-1]["decision"] = dec["decision"]
                    res.events[-1]["text"] += (" The Government signs it." if dec["decision"] == "signed" else " The Government declines it.")
                elif not autonomous and not world.halt:
                    world.halt = {"label": tick.label, "engine": self.key, "reason": f"soviet offer drawn: {txt} (a stop for the user)"}

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        data = {
            "state": self.state,
            "history": self.history,
            "ledger": self.ledger,
            "revenue": {str(k): v for k, v in self.revenue.items()},
            "interest_due": {str(k): v for k, v in self.interest_due.items()},
        }
        if getattr(self, "_recap_done", None) is not None:      # T-0104 step 4b: without it a loaded World applied the budget's recapitalisation again
            data["recap_done"], data["recap_amt"] = self._recap_done, getattr(self, "_recap_amt", 0.0)
        (folder / "development.json").write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        p = folder / "development.json"
        if p.is_file():
            data = json.loads(p.read_text(encoding="utf-8"))
            self.state = data.get("state")
            self.history = data.get("history", {})
            self.ledger = data.get("ledger", [])
            self.revenue = {int(k): float(v) for k, v in data.get("revenue", {}).items()}
            self.interest_due = {int(k): float(v) for k, v in data.get("interest_due", {}).items()}
            if "recap_done" in data:
                self._recap_done, self._recap_amt = data["recap_done"], float(data.get("recap_amt", 0.0))
            if "interest_due" not in data and self.state:
                # a World saved before T-0048 item 8: rebuild what the kit computed (T-0052 item 7). Kept apart from
                # `interest_due` so that re-saving the World unrun reproduces the saved files (test_approve_1951_parity)
                self._legacy_interest = devkit.interest_due_from_state(self.state, max(self.history) if self.history else None)
        if self.cfg is None:
            self.cfg = devkit.load(devkit.PATH, devkit.PROJECTS_PATH)
