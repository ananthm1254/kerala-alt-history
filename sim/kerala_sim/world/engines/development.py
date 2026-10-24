"""Development engine v1 (timeline/1951/_year.md part 1, approved 2026-10-22: B1, B4, C1, D1, D2). Runs the
Development Fund kit each month from the commodities transfer; puts the running costs into the budget (a yearly ledger
entry), the health projects' death-rate cut into population, and the education projects' running costs into the
society engine's school spending. A-51c, A-51d, A-51g."""
from __future__ import annotations

import json
from pathlib import Path

from ..contract import BaseEngine, Result, Tick
from ..kits import development as devkit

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
        return f"{n}: {src} declines, and the Development Fund pays that share."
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


class Development(BaseEngine):
    key = "development"
    cadence = frozenset({"M"})
    reads = ("commodities.month", "~effects.facts", "~econ.budget", "~hazards.strike_mult")
    writes = ("development.month", "development.health", "development.education", "development.ledger")
    posts = ("fund", "gov_purchase:development", "loan", "interest:external_debt", "repay", "aid_grant", "deposit")

    def __init__(self) -> None:
        self.cfg: dict | None = None
        self.state: dict | None = None
        self.history: dict[str, dict] = {}
        self.ledger: list[dict] = []
        self.revenue: dict[int, float] = {}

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
        if self.cfg is None:
            self.init(world, tick)
        elif self.state is None:
            self.state = devkit.new_state(self.cfg)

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

        self.state, out = devkit.month_step(
            self.cfg, self.state, tick.label, transfer, facts, revenue_now, revenue_base, rng, strike_mult=strike_mult
        )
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
            if svc["total_lakh"] > 0:
                entry = debt_entry(tick.year + 1, svc["total_lakh"])
                if not any(e["id"] == entry["id"] for e in self.ledger):
                    self.ledger.append(entry)

        world.put("development.month", {k: v for k, v in out.items() if k not in ("external_loan_lakh", "external_grant_lakh")}, self.key)
        world.put("development.health", {"cdr_cut_per_1000": out["cdr_cut_per_1000"]}, self.key)
        world.put("development.education", {"spend_lakh": out["education_running_lakh"]}, self.key)
        world.put("development.ledger", list(self.ledger), self.key)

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
            if svc.get("interest_lakh", 0.0) > 0:
                posts.append({
                    "kind": "interest:external_debt",
                    "frm": "gov",
                    "to": "row",
                    "amount_lakh": float(svc["interest_lakh"]),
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

        return Result(
            indicators=indicators,
            events=events,
            assumptions=["A-51c", "A-51d", "A-51g"],
            posts=posts,
        )

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        data = {
            "state": self.state,
            "history": self.history,
            "ledger": self.ledger,
            "revenue": {str(k): v for k, v in self.revenue.items()},
        }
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
        if self.cfg is None:
            self.cfg = devkit.load(devkit.PATH, devkit.PROJECTS_PATH)
