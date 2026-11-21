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


def _digest_month(w, lbl: str, dig: dict) -> None:
    """T-0078/T-0079 digest items (collab/PHASE-1952-BATCH.md "Done when"), read from the World after a month."""
    ind = w.history[lbl]["indicators"]
    y, m = lbl[:4], lbl[5:]
    if m == "01":
        dig.setdefault("mmp_trigger_january", {})[y] = ind.get("ksc_majority_risk")
        dig.setdefault("cpk_chance_january", {})[y] = None
    if m in ("01", "12"):
        dig.setdefault("cpk_intention", {})[lbl] = ind.get("intention_cpk")
    if m == "12":
        pol = getattr(w.by_key.get("politics"), "pw", None)
        cv = getattr(pol, "covert", None)
        if cv:
            dig.setdefault("covert", {})[y] = {"us_budget_lakh": round(cv["us"]["budget"], 2), "ussr_budget_lakh": round(cv["ussr"]["budget"], 2),
                                               "exposures_to_date": len(cv["exposures"]), "cpk_line": round(cv["line"], 3), "cpk_chance": cv.get("chance")}
            dig["cpk_chance_january"][y] = cv.get("chance")
        ld = getattr(pol, "leaders", None)
        if ld:
            dig.setdefault("leaders", {})[y] = {k: [d["head"].get("name") or "(unnamed)", round(d["head"]["charisma"], 3)] for k, d in ld.items() if k in ("communist_party", "kerala_state_congress")}
        try:                                                              # T-0084: poverty and Gini of the old (econ) engine and of the household cells
            ey = w.state["econ"]["year"]
            dig.setdefault("econ_poverty_pct", {})[y] = round(float(ey["poverty_pct"]), 3)
            dig.setdefault("econ_gini", {})[y] = round(float(ey["gini"]), 4)
        except (KeyError, TypeError):
            pass
        for k in ("hh_poverty_pct", "hh_gini", "hh_deprived_k", "hh_deprived_pct", "hh_food_share_pct", "hh_unmet_lakh", "hh_kappa", "hh_deprivation_wl"):
            if ind.get(k) is not None:
                dig.setdefault(k, {})[y] = ind[k]
        bm = getattr(pol, "boom", None)
        if bm:
            dig.setdefault("boom_gap", {})[y] = round(bm.get("gap", 0.0), 4)
            dig.setdefault("bust_distress", {})[y] = round((bm.get("bust") or {}).get("distress", 0.0), 4)
        com = w.by_key.get("commodities")
        if getattr(com, "promo_on", False):
            dig.setdefault("export_stock_lakh", {})[y] = round(com.promo_stock, 2)
        gov = w.by_key.get("government")
        if getattr(gov, "plan", None):
            plan_entry = {"shares": gov.plan["shares"], "fulfilment": gov.plan["fulfilment"], "departure": gov.plan["departure"]}
            if "outlay_lakh" in gov.plan:
                plan_entry["outlay_lakh"] = gov.plan["outlay_lakh"]
                plan_entry["outlay_by_sector_lakh"] = dict(gov.plan.get("outlay_by_sector_lakh", {}))
            dig.setdefault("plan", {})[y] = plan_entry
        if pol:
            for mov in getattr(pol, "movements", []):
                if mov.key in ("tamil_taluk", "canara"):
                    dig.setdefault(f"mov_{mov.key}", {})[y] = {
                        "support": round(mov.national(pol.E.W), 4),
                        "own_support": round(mov.own_support(pol), 4),
                        "org": round(mov.org, 3),
                        "radicalism": round(mov.radicalism, 3),
                        "demand": mov.demand,
                    }
        neg = w.by_key.get("negotiations")
        if neg and getattr(neg, "outcomes", None):
            dig.setdefault("negotiations", {})[y] = dict(neg.outcomes)
    if lbl == "1953-04":
        leg = getattr(w.by_key.get("legislature"), "leg", None)
        sen = getattr(leg, "senate", None) if leg is not None else None
        if sen:
            seats: dict = {}
            for mem in sen["members"]:
                seats[str(mem.get("party"))] = seats.get(str(mem.get("party")), 0) + 1
            dig["senate_1953"] = seats
    b = (w.state.get("government", {}).get("budget") or {})
    if b.get("label") == lbl:
        gov = w.by_key.get("government")
        fin = dict(getattr(gov, "financing", {}) or {})
        dig.setdefault("deficits", {})[y] = {"deficit_lakh": b.get("deficit_lakh"), "revenue_lakh": b.get("revenue_lakh"),
                                            "financing_primary": (fin.get("primary")), "financing_mix": {k: round(v, 3) for k, v in (fin.get("mix") or {}).items()},
                                            "waterfall": b.get("waterfall"), "ration": b.get("ration"), "service_lines": b.get("service_lines")}
        if gov is not None:
            dig.setdefault("equalisation_account", {})[y] = getattr(gov, "equalisation_account_lakh", 0.0)
            dig.setdefault("debt_stocks", {})[y] = {"market_loans_lakh": round(gov.mkt["stock"], 2), "ways_means_lakh": round(gov.wm["stock"], 2), "adhoc_lakh": round(gov.wm.get("adhoc", 0.0), 2), "leaked_lakh": round(gov.wm.get("leaked", 0.0), 2)}
            sh = w.state.get("rbk", {}).get("sheet") or {}
            dig.setdefault("rbk", {})[y] = {"reserves_lakh": sh.get("reserves_lakh"), "cover_months": sh.get("cover_months")}
    _digest_1954(w, lbl, dig)




def _digest_1954(w, lbl: str, dig: dict) -> None:
    """T-0087 items for the 1954 comparison (collab/notes/1954-builds.md): rice output, plantation area, external debt, the high-range seats' Malayalam shares, and the hidden
    items' draws. The hidden items go under the key "hidden_1954" in the run record only; no month digest or page reads this dict."""
    if lbl < "1954-01":
        return
    y, m = lbl[:4], lbl[5:]
    try:
        out = w.get("agriculture.output", "digest")
        dig.setdefault("rice_output_t", {})[y] = dig.get("rice_output_t", {}).get(y, 0.0) + float(sum(out.get("rice", [])))
    except Exception:
        pass
    pol = getattr(w.by_key.get("politics"), "pw", None)
    if m == "12":
        try:
            area = w.get("plantations.area", "digest")
            dig.setdefault("plantation_planted_ha", {})[y] = {c: round(v["planted_ha"], 1) for c, v in area.items()}
            dig.setdefault("plantation_new_ha_w1e", {})[y] = {c: round(v, 1) for c, v in w.by_key["plantations"].new_ha.items()}
        except Exception:
            pass
        ind = w.history[lbl]["indicators"]
        dig.setdefault("ext_debt", {})[y] = {"dev_debt_outstanding_lakh": ind.get("dev_debt_outstanding_lakh"), "pfc_drawn_lakh": ind.get("pfc_drawn_lakh")}
        irr = None
        try:
            irr = w.get("development.irrigation", "digest")
        except Exception:
            pass
        dig.setdefault("works_acres", {})[y] = irr
    if m == "01" and y >= "1955":
        ind = w.history[lbl]["indicators"]
        dig.setdefault("debt_service_ratio", {})[str(int(y) - 1)] = ind.get("ext_debt_service_ratio")
    if pol is not None and m in ("12", "01") and (m == "12" or y == "1956"):
        names = list(pol.E.seats["name"])
        sh = {n: round(float(pol.E.seats.at[names.index(n), "malayalam"]), 4) for n in ("Devikulam", "Peerumade")}
        dig.setdefault("hidden_1954", {}).setdefault("malayalam_share", {})[lbl] = sh
    if pol is not None and getattr(pol, "highrange", None) and m == "12":
        hr = pol.highrange
        dig.setdefault("hidden_1954", {})["state_" + y] = {"exposed": hr.get("exposed"), "liberation": (hr.get("liberation") or {}).get("outcome"),
                                                            "deaths": (hr.get("liberation") or {}).get("deaths"), "families": round(sum(hr["settled"].values()))}


def run_seed(task: tuple) -> dict:
    seed, end, ov = task[:3]
    steer_path = task[3] if len(task) > 3 and task[3] else GATE_STEER
    steer = S.load_file(Path(steer_path))              # any year's steering file (2026-11-01: was 1952 only)
    dig: dict = {}
    w = S.load_world(steer, seed)
    start = S.first_label(w)
    gov = w.by_key["government"]
    gov.stop_on_fork = False
    apply_overrides(gov, ov)
    cat = Catalogue.load()
    src = CanonSource()
    per_year: dict = {}
    chosen, forks, halts, election = [], [], [], None
    platforms, post_election = {}, []
    for lbl in labels(start, end):
        y = int(lbl[:4])
        step_month(w, Tick(y, int(lbl[5:])), canon_source=src)
        _digest_month(w, lbl, dig)
        Y = per_year.setdefault(str(y), {"exec": 0, "bills": 0, "acts_passed": 0, "gov_votes_passed": 0, "by_kind": {}, "by_domain": {}, "budget": None, "cpi": None, "approval": None})
        st = w.state
        gs = st.get("government", {}).get("state") or {}
        for iss, v in (gs.get("salience") or {}).items():            # T-0076 item 6: the mean salience of each issue over the year's months
            Y.setdefault("_sal", {}).setdefault(iss, []).append(v)
        if lbl in (start, "1956-03"):
            platforms["start" if lbl == start else lbl] = {"platforms": gs.get("platforms"), "promises": gs.get("promises"), "family": gs.get("family")}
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
                Y["gov_votes_passed"] += 1          # T-0112 G6: the government agent's own bills that passed a vote (a part of the Acts)
        for f in (st.get("government", {}).get("forks") or []):
            forks.append({"label": lbl, **f})
        b = st.get("government", {}).get("budget") or {}
        if b.get("label") == lbl:
            Y["budget"] = {k: b.get(k) for k in ("envelope_lakh", "spending_lakh", "revenue_lakh", "deficit_lakh", "heads", "delta")}
        ind = w.history[lbl]["indicators"]
        Y["acts_passed"] += int(ind.get("leg_acts") or 0)             # T-0112 G6: the Acts the House passed in the month (the legislature engine's `leg_acts`), not only the government agent's votes
        Y["cpi"] = ind.get("cpi_1939_100")
        Y["approval"] = ind.get("govt_approval_pct")
        for p in (w.history[lbl].get("proposals") or []):
            if p.get("kind") == "general_election":
                election = {"label": lbl, **{k: p["result"].get(k) for k in ("seats", "shares", "turnout", "house", "system", "government")}}
                dig["ttnc_seats_1956"] = p["result"].get("seats", {}).get("ttnc", 0)
                dig["ttnc_share_1956"] = (p["result"].get("shares") or {}).get("ttnc")
        if w.halt:
            halts.append(dict(w.halt))
            if str(w.halt.get("reason", "")).startswith("general election held"):
                w.halt = None
            else:
                break
    for Y in per_year.values():
        Y["salience"] = {i: round(float(np.mean(v)), 3) for i, v in (Y.pop("_sal", None) or {}).items()}
    return {"seed": seed, "per_year": per_year, "chosen": chosen, "forks": forks, "halts": halts, "election": election, "last": lbl,
            "platforms": platforms, "post_election": post_election, "digest": dig}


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
        out["years"][y] = {"executive": stat("exec"), "bills_introduced": stat("bills"), "acts_passed": stat("acts_passed"), "gov_votes_passed": stat("gov_votes_passed"),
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
    # C14 (1961 builds): the key names the election's own year (it was "election_1956" whatever the year: the 1961 preview called its
    # election that); a span with no election keeps the key "election" with no years
    yrs = sorted({str(e.get("label", ""))[:4] for e in el if e.get("label")})
    ek = "election_" + "_".join(yrs) if yrs else "election"
    out["election_key"] = ek
    out[ek] = {"held_in_seeds": len(el), "years": yrs, "gov_parties": {}, "gov_type": {}, "seats_mean": {}}
    for e in el:
        g = e.get("government") or {}
        k = "+".join(sorted(g.get("parties") or []))
        out[ek]["gov_parties"][k] = out[ek]["gov_parties"].get(k, 0) + 1
        out[ek]["gov_type"][str(g.get("type"))] = out[ek]["gov_type"].get(str(g.get("type")), 0) + 1
        for p, s in (e.get("seats") or {}).items():
            out[ek]["seats_mean"].setdefault(p, []).append(s)
    out[ek]["seats_mean"] = {p: [round(float(np.mean(v)), 1), min(v), max(v)] for p, v in out[ek]["seats_mean"].items()}
    # T-0076 item 3: platforms are redrawn at the 1956 election, and the next ministry's choices follow them
    post = [c for r in results for c in r.get("post_election", [])]
    p56 = [r["platforms"].get("1956-03") for r in results if r.get("platforms", {}).get("1956-03")]
    p52 = [r["platforms"].get("start") for r in results if r.get("platforms", {}).get("start")]     # the run's first month (was 1952-01)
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


def summarise_digest(results: list) -> dict:
    """Means over seeds of the digest items (the report's headlines)."""
    def mean_by(key, field=None, sub=None):
        acc: dict = {}
        for r in results:
            for k, v in (r.get("digest", {}).get(key) or {}).items():
                x = v if field is None else (v or {}).get(field)
                if sub is not None:
                    x = (x or {}).get(sub)
                if isinstance(x, (int, float)):
                    acc.setdefault(k, []).append(float(x))
        return {k: [round(float(np.mean(v)), 4), round(min(v), 4), round(max(v), 4), len(v)] for k, v in sorted(acc.items())}
    out = {"cpk_intention_mean_min_max_n": mean_by("cpk_intention"), "mmp_trigger_january_ksc_majority_risk": mean_by("mmp_trigger_january"),
           "cpk_chance_of_majority": mean_by("cpk_chance_january"), "boom_gap": mean_by("boom_gap"), "export_stock_lakh": mean_by("export_stock_lakh"),
           "covert_us_budget_lakh": mean_by("covert", "us_budget_lakh"), "covert_ussr_budget_lakh": mean_by("covert", "ussr_budget_lakh"),
           "covert_exposures_to_date": mean_by("covert", "exposures_to_date"), "cpk_line": mean_by("covert", "cpk_line"),
           "plan_fulfilment": mean_by("plan", "fulfilment"), "plan_departure": mean_by("plan", "departure"), "deficit_lakh": mean_by("deficits", "deficit_lakh"),
           "bust_distress": mean_by("bust_distress"), "econ_poverty_pct": mean_by("econ_poverty_pct"), "econ_gini": mean_by("econ_gini"),
           **{k: mean_by(k) for k in ("hh_poverty_pct", "hh_gini", "hh_deprived_k", "hh_deprived_pct", "hh_food_share_pct", "hh_unmet_lakh", "hh_kappa", "hh_deprivation_wl")},
           "ration_subsidy_lakh": mean_by("deficits", "ration", "subsidy_lakh"), "ration_margin_lakh": mean_by("deficits", "ration", "margin_lakh"), "ration_econ_line_lakh": mean_by("deficits", "ration", "econ_line_lakh"), "ration_issue_price": mean_by("deficits", "ration", "issue_price"),
           "ration_economic_cost_rs_maund": mean_by("deficits", "ration", "economic_cost_rs_maund"),
           "debt_market_loans_lakh": mean_by("debt_stocks", "market_loans_lakh"), "debt_ways_means_lakh": mean_by("debt_stocks", "ways_means_lakh"), "debt_adhoc_bills_lakh": mean_by("debt_stocks", "adhoc_lakh"),
           "monetary_leak_to_date_lakh": mean_by("debt_stocks", "leaked_lakh"), "rbk_reserves_lakh": mean_by("rbk", "reserves_lakh"), "rbk_cover_months": mean_by("rbk", "cover_months")}
    for leg in ("deposits", "market", "ways_and_means", "monetised", "unfunded"):
        out[f"deficit_leg_{leg}_lakh"] = mean_by("deficits", "waterfall", leg)
    sen: dict = {}
    for r in results:
        for p, n in (r.get("digest", {}).get("senate_1953") or {}).items():
            sen.setdefault(p, []).append(n)
    out["senate_1953_seats_mean_min_max"] = {p: [round(float(np.mean(v)), 1), min(v), max(v)] for p, v in sen.items()}
    shares: dict = {}
    for r in results:
        for y, pl in (r.get("digest", {}).get("plan") or {}).items():
            for s, v in pl["shares"].items():
                shares.setdefault(y, {}).setdefault(s, []).append(v)
    out["plan_shares_mean"] = {y: {s: round(float(np.mean(v)), 3) for s, v in d.items()} for y, d in sorted(shares.items())}
    fin: dict = {}
    for r in results:
        for y, d in (r.get("digest", {}).get("deficits") or {}).items():
            k = d.get("financing_primary")
            fin.setdefault(y, {})[k] = fin.setdefault(y, {}).get(k, 0) + 1
    out["deficit_financing_primary_counts"] = fin
    lead: dict = {}
    for r in results:
        for y, d in (r.get("digest", {}).get("leaders") or {}).items():
            for party, (nm, _) in d.items():
                lead.setdefault(y, {}).setdefault(party, {})[nm] = lead.setdefault(y, {}).setdefault(party, {}).get(nm, 0) + 1
    out["party_heads_by_year_seed_counts"] = lead
    out["equalisation_account_lakh"] = mean_by("equalisation_account")
    out["plan_outlay_lakh"] = mean_by("plan", "outlay_lakh")
    for mov in ("tamil_taluk", "canara"):
        out[f"mov_{mov}_support"] = mean_by(f"mov_{mov}", "support")
        out[f"mov_{mov}_radicalism"] = mean_by(f"mov_{mov}", "radicalism")
        out[f"mov_{mov}_own_support"] = mean_by(f"mov_{mov}", "own_support")
        dem_acc = {}
        for r in results:
            for y, d in (r.get("digest", {}).get(f"mov_{mov}") or {}).items():
                dem = d.get("demand")
                if dem:
                    dem_acc.setdefault(y, {}).setdefault(dem, 0)
                    dem_acc[y][dem] += 1
        out[f"mov_{mov}_demand_counts"] = dem_acc
    ttnc_seats = [r.get("digest", {}).get("ttnc_seats_1956") for r in results if r.get("digest", {}).get("ttnc_seats_1956") is not None]
    if ttnc_seats:
        out["ttnc_seats_1956_mean_min_max"] = [round(float(np.mean(ttnc_seats)), 2), min(ttnc_seats), max(ttnc_seats)]
        sh = [r["digest"]["ttnc_share_1956"] for r in results if isinstance(r.get("digest", {}).get("ttnc_share_1956"), (int, float))]
        if sh:
            out["ttnc_vote_share_1956_mean_min_max"] = [round(float(np.mean(sh)), 4), round(min(sh), 4), round(max(sh), 4)]
    canon_seed = results[0]["seed"] if results else None
    for r in results:
        if r["seed"] == canon_seed:
            out["canon_seed_negotiations_1953"] = r.get("digest", {}).get("negotiations", {}).get("1953", {})
    return out


def ensemble(out_dir: str, n_seeds: int = 30, procs: int = 10, end: str = "1956-12", ov: dict | None = None, steer_path: str | None = None) -> dict:
    steer = S.load_file(Path(steer_path) if steer_path else GATE_STEER)
    seeds = [int(steer["seeds"]["canon"]) + i for i in range(n_seeds)]
    tasks = [(s, end, ov or {}, steer_path) for s in seeds]
    with ProcessPoolExecutor(max_workers=procs) as ex:
        results = list(ex.map(run_seed, tasks))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    summ = summarise(results)
    summ["digest"] = summarise_digest(results)
    (out / "digest_seeds.json").write_text(json.dumps([{"seed": r["seed"], **r.get("digest", {})} for r in results], indent=1, default=str), encoding="utf-8")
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
        steer_arg = None
        if "--steer" in a:                                 # T-0078/T-0079: the steering file is an argument, not an edit of GATE_STEER
            i = a.index("--steer")
            steer_arg = a[i + 1]
            a = a[:i] + a[i + 2:]
        end_arg = "1956-12"
        if "--end" in a:                                   # 2026-11-14: the end was fixed at 1956-12, so a 1957 preview failed (start after end)
            i = a.index("--end")
            end_arg = a[i + 1]
            a = a[:i] + a[i + 2:]
        s = ensemble(a[1], int(a[2]) if len(a) > 2 else 30, int(a[3]) if len(a) > 3 else 10, end=end_arg, steer_path=steer_arg)
        print(json.dumps({k: s[k] for k in ("seeds", "executive_per_year_overall", "bills_per_year_overall", "forks", s["election_key"], "halts")}, indent=1, default=str))
