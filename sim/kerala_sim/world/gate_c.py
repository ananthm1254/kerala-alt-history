"""Gate C runs (T-0075a items 4 and 9): native months from the approved end-1951 World under the gate steer (sim/steer/gate_c.yaml: draft, not
canon; the general election of 1956 in February), with the government agent's choices, budgets, forks, CPI, approval and the 1956 election recorded.

`python -m kerala_sim.world.gate_c ensemble OUT_DIR [n_seeds] [procs]`  the 30-seed ensemble 1952-01..1956-12; writes OUT_DIR/summary.json, forks.json, seeds.json
`python -m kerala_sim.world.gate_c one SEED [end] [overrides.json]`      one seed to stdout (used by the calibration search)
`overrides.json` patches the government agent's config before the run: {"cost_scale": x, "base_scale": x, "choice": {"temperature": x}, "budget": {...}, "weights_scale": x}.
A halt after the 1956 election ("results are proposals for the user") is recorded and cleared so the run continues to the end; any other halt stops the run.
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from .. import paths
from . import steer as S
from .canon import CanonSource
from .catalogue import Catalogue
from .contract import Tick, labels
from .kits import agent as ag
from .runner import step_month

GATE_STEER = paths.SIM / "steer" / "gate_c.yaml"


def apply_overrides(gov, ov: dict) -> None:
    cfg = gov.cfg
    for k, v in (ov or {}).items():
        if k == "weights_scale":
            for fam in cfg["weights"].values():
                for t in ("w_ideo", "w_vote", "w_press", "w_crisis", "w_for", "w_lead"):
                    fam[t] = fam[t] * float(v)
        elif isinstance(v, dict):
            cfg.setdefault(k, {}).update(v)
        else:
            cfg[k] = v


def run_seed(task: tuple) -> dict:
    seed, end, ov = task
    steer = S.load_file(GATE_STEER, 1952)
    w = S.load_world(steer, seed)
    gov = w.by_key["government"]
    gov.stop_on_fork = False
    apply_overrides(gov, ov)
    cat = Catalogue.load()
    src = CanonSource()
    per_year: dict = {}
    chosen, forks, halts, election = [], [], [], None
    platforms, post_election = {}, []
    for lbl in labels("1952-01", end):
        y = int(lbl[:4])
        step_month(w, Tick(y, int(lbl[5:])), canon_source=src)
        Y = per_year.setdefault(str(y), {"exec": 0, "bills": 0, "acts_passed": 0, "by_kind": {}, "by_domain": {}, "budget": None, "cpi": None, "approval": None})
        st = w.state
        gs = st.get("government", {}).get("state") or {}
        for iss, v in (gs.get("salience") or {}).items():            # T-0076 item 6: the mean salience of each issue over the year's months
            Y.setdefault("_sal", {}).setdefault(iss, []).append(v)
        if lbl in ("1952-01", "1956-03"):
            platforms[lbl] = {"platforms": gs.get("platforms"), "promises": gs.get("promises"), "family": gs.get("family")}
        for c in (st.get("government", {}).get("choices") or []):
            if c["pass"] in ("executive", "legislative"):
                e = cat.by_id.get(c["id"], {})
                if lbl > "1956-03":
                    post_election.append({"id": c["id"], "platform": c["id"] in (gs.get("promises") or [])})
                Y["exec" if c["pass"] == "executive" else "bills"] += 1
                Y["by_kind"][e.get("kind")] = Y["by_kind"].get(e.get("kind"), 0) + 1
                Y["by_domain"][e.get("domain")] = Y["by_domain"].get(e.get("domain"), 0) + 1
                chosen.append({"id": c["id"], "label": lbl, "prob": c.get("prob"), "pass": c["pass"], "importance": e.get("importance")})
            elif c["pass"] == "vote" and c.get("passed"):
                Y["acts_passed"] += 1
        for f in (st.get("government", {}).get("forks") or []):
            forks.append({"label": lbl, **f})
        b = st.get("government", {}).get("budget") or {}
        if b.get("label") == lbl:
            Y["budget"] = {k: b.get(k) for k in ("envelope_lakh", "spending_lakh", "revenue_lakh", "deficit_lakh", "heads", "delta")}
        ind = w.history[lbl]["indicators"]
        Y["cpi"] = ind.get("cpi_1939_100")
        Y["approval"] = ind.get("govt_approval_pct")
        for p in (w.history[lbl].get("proposals") or []):
            if p.get("kind") == "general_election":
                election = {"label": lbl, **{k: p["result"].get(k) for k in ("seats", "shares", "turnout", "house", "system", "government")}}
        if w.halt:
            halts.append(dict(w.halt))
            if str(w.halt.get("reason", "")).startswith("general election held"):
                w.halt = None
            else:
                break
    for Y in per_year.values():
        Y["salience"] = {i: round(float(np.mean(v)), 3) for i, v in (Y.pop("_sal", None) or {}).items()}
    return {"seed": seed, "per_year": per_year, "chosen": chosen, "forks": forks, "halts": halts, "election": election, "last": lbl,
            "platforms": platforms, "post_election": post_election}


def summarise(results: list[dict]) -> dict:
    n = len(results)
    years = sorted({y for r in results for y in r["per_year"]})
    out: dict = {"seeds": n, "years": {}}
    for y in years:
        rows = [r["per_year"][y] for r in results if y in r["per_year"]]
        stat = lambda k: {"mean": round(float(np.mean([x[k] for x in rows])), 2), "min": min(x[k] for x in rows), "max": max(x[k] for x in rows)}
        kinds, doms = {}, {}
        for x in rows:
            for k, v in x["by_kind"].items():
                kinds[k] = kinds.get(k, 0) + v
            for k, v in x["by_domain"].items():
                doms[k] = doms.get(k, 0) + v
        bud = [x["budget"] for x in rows if x["budget"]]
        out["years"][y] = {"executive": stat("exec"), "bills_introduced": stat("bills"), "acts_passed": stat("acts_passed"),
                           "by_kind_mean": {k: round(v / len(rows), 2) for k, v in sorted(kinds.items(), key=lambda kv: str(kv[0]))},
                           "by_domain_mean": {k: round(v / len(rows), 2) for k, v in sorted(doms.items(), key=lambda kv: str(kv[0]))},
                           "deficit_lakh_mean": round(float(np.mean([b["deficit_lakh"] for b in bud])), 1) if bud else None,
                           "deficit_lakh_range": [min(b["deficit_lakh"] for b in bud), max(b["deficit_lakh"] for b in bud)] if bud else None,
                           "envelope_lakh_mean": round(float(np.mean([b["envelope_lakh"] for b in bud])), 1) if bud else None,
                           "spent_of_envelope_mean": round(float(np.mean([sum(b["delta"].values()) / b["envelope_lakh"] for b in bud if b["envelope_lakh"] and b["envelope_lakh"] > 0] or [0.0])), 3),
                           "salience_mean": {i: round(float(np.mean([x["salience"][i] for x in rows if i in (x.get("salience") or {})])), 3)
                                             for i in sorted({i for x in rows for i in (x.get("salience") or {})})},
                           "cpi_mean": round(float(np.mean([x["cpi"] for x in rows if x["cpi"] is not None])), 2),
                           "approval_mean": round(float(np.mean([x["approval"] for x in rows if x["approval"] is not None])), 2)}
    out["executive_per_year_overall"] = round(float(np.mean([out["years"][y]["executive"]["mean"] for y in years])), 2)
    out["bills_per_year_overall"] = round(float(np.mean([out["years"][y]["bills_introduced"]["mean"] for y in years])), 2)
    # forks (D5 section 9): a major or critical choice whose top probability was under 0.6 in a seed, and its share of seeds; and the ensemble test
    cat = Catalogue.load()
    by_id: dict = {}
    for r in results:
        for c in r["chosen"]:
            by_id.setdefault(c["id"], []).append(c["prob"])
    fork_ids = {}
    for r in results:
        for f in r["forks"]:
            fork_ids.setdefault(f["id"], set()).add(r["seed"])
    major = {i for i in by_id if cat.by_id.get(i, {}).get("importance") in ("major", "critical")}
    share = {i: round(len({r["seed"] for r in results if any(c["id"] == i for c in r["chosen"])}) / n, 3) for i in sorted(major)}
    out["forks"] = {i: {"seeds_flagged": len(s), "share_of_seeds": round(len(s) / n, 3), "mean_prob": round(float(np.mean([p for p in by_id.get(i, []) if p is not None] or [0])), 3),
                        "share_chosen": share.get(i), "modal_share": round(max(share.get(i, 0.0), 1 - share.get(i, 0.0)), 3)} for i, s in sorted(fork_ids.items())}
    out["unstable_choices_modal_below_0.6"] = ag.ensemble_unstable([[c["id"] for c in r["chosen"] if c["id"] in major] for r in results], 0.6)
    out["major_choice_shares"] = share
    el = [r["election"] for r in results if r["election"]]
    out["election_1956"] = {"held_in_seeds": len(el), "gov_parties": {}, "gov_type": {}, "seats_mean": {}}
    for e in el:
        g = e.get("government") or {}
        k = "+".join(sorted(g.get("parties") or []))
        out["election_1956"]["gov_parties"][k] = out["election_1956"]["gov_parties"].get(k, 0) + 1
        out["election_1956"]["gov_type"][str(g.get("type"))] = out["election_1956"]["gov_type"].get(str(g.get("type")), 0) + 1
        for p, s in (e.get("seats") or {}).items():
            out["election_1956"]["seats_mean"].setdefault(p, []).append(s)
    out["election_1956"]["seats_mean"] = {p: [round(float(np.mean(v)), 1), min(v), max(v)] for p, v in out["election_1956"]["seats_mean"].items()}
    # T-0076 item 3: platforms are redrawn at the 1956 election, and the next ministry's choices follow them
    post = [c for r in results for c in r.get("post_election", [])]
    p56 = [r["platforms"].get("1956-03") for r in results if r.get("platforms", {}).get("1956-03")]
    p52 = [r["platforms"].get("1952-01") for r in results if r.get("platforms", {}).get("1952-01")]
    changed = sum(1 for a, b in zip(p52, p56) if a.get("platforms") != b.get("platforms"))
    out["platforms"] = {"seeds_with_platforms_1952": len(p52), "seeds_with_platforms_1956": len(p56), "seeds_where_the_platforms_changed_by_1956": changed,
                        "choices_after_the_1956_election": len(post), "share_that_are_platform_items": round(sum(c["platform"] for c in post) / max(1, len(post)), 3),
                        "promise_items_in_force_1956_mean": round(float(np.mean([len(p.get("promises") or []) for p in p56])), 2) if p56 else None}
    out["system"] = sorted({str(e.get("system")) for e in el})
    out["halts"] = {}
    for r in results:
        for h in r["halts"]:
            out["halts"][h.get("reason", "?")] = out["halts"].get(h.get("reason", "?"), 0) + 1
    return out


def ensemble(out_dir: str, n_seeds: int = 30, procs: int = 10, end: str = "1956-12", ov: dict | None = None) -> dict:
    steer = S.load_file(GATE_STEER, 1952)
    seeds = [int(steer["seeds"]["canon"]) + i for i in range(n_seeds)]
    tasks = [(s, end, ov or {}) for s in seeds]
    with ProcessPoolExecutor(max_workers=procs) as ex:
        results = list(ex.map(run_seed, tasks))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    summ = summarise(results)
    (out / "summary.json").write_text(json.dumps(summ, indent=1, default=str), encoding="utf-8")
    (out / "forks.json").write_text(json.dumps([{"seed": r["seed"], "choices": [c["id"] for c in r["chosen"]], "forks": r["forks"]} for r in results], indent=1), encoding="utf-8")
    (out / "seeds.json").write_text(json.dumps([{k: r[k] for k in ("seed", "last", "halts", "election")} for r in results], indent=1, default=str), encoding="utf-8")
    (out / "chosen.json").write_text(json.dumps([{"seed": r["seed"], "chosen": r["chosen"]} for r in results], default=str), encoding="utf-8")
    return summ


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "one":
        ov = json.loads(Path(a[3]).read_text(encoding="utf-8")) if len(a) > 3 else {}
        print(json.dumps(run_seed((int(a[1]), a[2] if len(a) > 2 else "1955-12", ov)), default=str))
    else:
        s = ensemble(a[1], int(a[2]) if len(a) > 2 else 30, int(a[3]) if len(a) > 3 else 10)
        print(json.dumps({k: s[k] for k in ("seeds", "executive_per_year_overall", "bills_per_year_overall", "forks", "election_1956", "halts")}, indent=1, default=str))
