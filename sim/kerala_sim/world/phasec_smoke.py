"""Phase C smoke run (collab/PHASE-C-BATCH.md section 3; T-0069b item 12): native months from the approved end-1951 World, with a
summary of the government agent's choices (by year, kind and domain; top-5 probabilities of the first five), budgets, financing, bills,
forks and any halt; a multi-seed ensemble with the modal-choice share of each major choice (agent.ensemble_unstable); and the
wired-versus-unwired comparison of the budget and of the ledger's firm flows.
`python -m kerala_sim.world.phasec_smoke run 1952-01 1955-12 [seed]`, `... ensemble 1952-01 1955-12 5`, `... compare 1952-01 1953-12`.
Writes nothing to sim/runs; prints JSON. Critical forks are recorded but do not stop the run (stop_on_fork off)."""
from __future__ import annotations

import json
import sys

from .canon import CanonSource
from .catalogue import Catalogue
from .contract import Tick, labels
from .rng import Streams
from .runner import APPROVED_END_1951, make_world, step_month
from .state import World


def load_start(seed: int) -> World:
    w0 = make_world(seed=seed)
    w = World.load(APPROVED_END_1951, w0.engines, w0.modes)
    w.engines, w.owner, w.seed = w0.engines, w0.owner, seed
    w.streams = Streams(seed)
    w.halt = None
    w.run_id = "world-run"
    return w


def run_smoke(start: str = "1952-01", end: str = "1955-12", seed: int = 1952, stop_on_fork: bool = False, detail: bool = False) -> dict:
    w = load_start(seed)
    gov = w.by_key.get("government")
    if gov is not None:
        gov.stop_on_fork = stop_on_fork
    cat = Catalogue.load()
    src = CanonSource()
    S = {"seed": seed, "choices_per_year": {}, "by_kind": {}, "by_domain": {}, "first_five": [], "budgets": {}, "financing": {}, "recap": {},
         "bills_introduced": {}, "acts_passed": {}, "forks": [], "chosen": [], "halt": None, "indicators": {}, "ledger": {}}
    firm_nl = 0.0
    for lbl in labels(start, end):
        y, m = int(lbl[:4]), int(lbl[5:])
        step_month(w, Tick(y, m), canon_source=src)
        st = w.state
        if gov is not None:
            for c in st.get("government", {}).get("choices", []) or []:
                yr = S["choices_per_year"].setdefault(str(y), {"executive": 0, "legislative": 0, "vote": 0})
                yr[c["pass"]] = yr.get(c["pass"], 0) + 1
                if c["pass"] in ("executive", "legislative"):
                    e = cat.by_id.get(c["id"], {})
                    S["by_kind"][e.get("kind")] = S["by_kind"].get(e.get("kind"), 0) + 1
                    S["by_domain"][e.get("domain")] = S["by_domain"].get(e.get("domain"), 0) + 1
                    S["chosen"].append(c["id"])
                    if len(S["first_five"]) < 5:
                        S["first_five"].append({"label": lbl, "id": c["id"], "prob": c["prob"], "top5_alternatives": c.get("alternatives", [])})
                if c["pass"] == "legislative":
                    S["bills_introduced"][str(y)] = S["bills_introduced"].get(str(y), 0) + 1
                if c["pass"] == "vote" and c.get("passed"):
                    S["acts_passed"][str(y)] = S["acts_passed"].get(str(y), 0) + 1
            for f in st.get("government", {}).get("forks", []) or []:
                S["forks"].append({"label": lbl, **f})
            b = st.get("government", {}).get("budget") or {}
            if b.get("label") == lbl:
                S["budgets"][lbl] = {k: b.get(k) for k in ("envelope_lakh", "spending_lakh", "revenue_lakh", "deficit_lakh", "family")}
                S["financing"][lbl] = b.get("financing")
                if b.get("recap"):
                    S["recap"][lbl] = b["recap"]
        lm = st.get("ledger", {}).get("month") or {}
        firm_nl += float((lm.get("net_lending") or {}).get("firm", 0.0) or 0.0)
        if detail:
            S["indicators"][lbl] = {k: w.history[lbl]["indicators"].get(k) for k in ("cpi_kerala", "ledger_rbk_reserves_lakh", "econ_gdp_crore", "gov_in_force") if lbl in w.history}
        if w.halt:
            S["halt"] = w.halt
            break
    S["ledger"] = {"firm_net_lending_cumulative_lakh": round(firm_nl, 2)}
    S["econ_budget"] = {k: v for k, v in (w.state.get("econ", {}).get("budget") or {}).items() if k in ("year", "revenue", "expenditure")}
    return S


def run_ensemble(start: str = "1952-01", end: str = "1955-12", seeds=(1952, 1953, 1954, 1955, 1956)) -> dict:
    from .kits import agent as ag
    runs = [run_smoke(start, end, s) for s in seeds]
    cat = Catalogue.load()
    unstable = ag.ensemble_unstable([r["chosen"] for r in runs], float(ag.load_config()["forks"]["ensemble_modal_below"]))
    ids = sorted({i for r in runs for i in r["chosen"]})
    major = {i: round(sum(i in r["chosen"] for r in runs) / len(runs), 3) for i in ids if cat.by_id.get(i, {}).get("importance") in ("major", "critical")}
    return {"seeds": list(seeds), "chosen_per_seed": [len(r["chosen"]) for r in runs],
            "share_chosen_by_major_choice": major,
            "modal_share_major": {i: round(max(s, 1 - s), 3) for i, s in major.items()},
            "unstable_choices(modal<0.6)": unstable, "halts": [r["halt"] for r in runs],
            "forks_per_seed": [len(r["forks"]) for r in runs], "any_choice_ids": ids}


def run_compare(start: str = "1952-01", end: str = "1953-12", seed: int = 1952) -> dict:
    from .engines.econ import EconAnnual
    from .engines.firms_agent import FirmsAgent
    out = {}
    for name, wire, post in (("wired", True, True), ("unwired", False, True), ("no_firm_posts", True, False)):
        EconAnnual.WIRE_OVERRIDE, FirmsAgent.POST_LEDGER = wire, post
        try:
            out[name] = run_smoke(start, end, seed, detail=True)
        finally:
            EconAnnual.WIRE_OVERRIDE, FirmsAgent.POST_LEDGER = None, True
    return {k: {"ledger": v["ledger"], "econ_budget": v["econ_budget"], "budgets": v["budgets"],
                "indicators_1953_12": v["indicators"].get("1953-12"), "indicators_1952_12": v["indicators"].get("1952-12")} for k, v in out.items()}


if __name__ == "__main__":
    a = sys.argv[1:]
    mode = a[0] if a and a[0] in ("run", "ensemble", "compare") else "run"
    if a and a[0] in ("run", "ensemble", "compare"):
        a = a[1:]
    s, e = (a[0] if a else "1952-01"), (a[1] if len(a) > 1 else "1955-12")
    if mode == "ensemble":
        print(json.dumps(run_ensemble(s, e, tuple(range(1952, 1952 + int(a[2]) if len(a) > 2 else 1957))), indent=1))
    elif mode == "compare":
        print(json.dumps(run_compare(s, e), indent=1))
    else:
        print(json.dumps(run_smoke(s, e, int(a[2]) if len(a) > 2 else 1952), indent=1))
