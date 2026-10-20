"""Legislature engine backtests. Usage (from sim/):

    ../.venv/Scripts/python backtests/bt_legislature.py          # writes backtests/REPORT_legislature.md

The engine is run for many synthetic years and its yearly counts are compared with the real Kerala series in
``data/manual/legislature_*.csv`` (RESEARCH.md). Two houses:

* **dominant**: the canon 1946 house (Kerala State Congress 140 of 160), as in 1947-51;
* **narrow**: the same house with Congress members moved to the opposition until the government holds 53% of the seats,
  approval 0.42 and unrest 0.05: a stand-in for the 1957-70 Kerala Assemblies, whose ministries had small or shifting
  majorities. This is the house the 1957-79 real counts are compared with.

Each synthetic year gets a Poisson(5) programme of major government bills (controversy, length and policy shift drawn
at random) on top of the engine's own routine-bill stream, ordinances and money business. No fiscal inputs are needed
(the budget runs with counts only).

Tests (accept bars chosen before running; the report says pass or fail honestly):
    B1  sittings a year: narrow-house mean within the real Assembly range 50-72 and within 15% of the 1957-70 mean (67).
    B2  Acts a year: narrow-house mean within 20% of the 1958-79 full-year mean (35.4); its 10-90% interval overlaps 28-48.
    B2b money Acts a year: mean within the real range 3-9.
    B3  ordinances a year: mean within 4.5-9.5 (real 1958-69 elected-government years: mean 6.9, range 3-9).
    B4  no-confidence motions: narrow-house rate 0.15-0.6 a year (real 1957-2021: 18 motions, ~0.28 a year); dominant
        house below the narrow one and at most 0.2; carried share of voted motions at most 15% (real: 1 of 16).
    B5  adjournment motions debated: 0.1-1.0 a year (real 1957-79: 6 in ~20 years).
    B6  confidence divisions: members voting (incl. abstaining) 90-100% of the house, mean (real 16 votes: 91-100%).
    B7  bills passed per sitting: 0.35-0.70 (real Assemblies 1957-2006: 0.31-0.70; 1957-70: 0.48-0.53).
    B8  sessions a year: 2.0-3.6 (real 1957-2006: 2.1-3.3 a year).
    B9  constitution module: each form's median duration within the finished real cases (3.5-36 months) and the stall
        risk 2-30% (Pakistan I: dissolved without a constitution after 86 months).
    B10 constitution amendments: India's inputs (299 members, 395 articles) give India's totals. This is the calibration
        identity (A-LG-X7 was fitted to it): reported, not a test.
    C1  (check, no real series) dissent: share of government-party members rebelling in divisions on government bills.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from kerala_sim.legislature import Legislature
from kerala_sim.legislature.constitution import ConstitutionProcess
from kerala_sim.paths import BACKTESTS, MANUAL, RUNS, STATE
from kerala_sim.politics.world import PoliticalWorld

YEARS = 40
SEED = 20261020


def _house_narrow(leg, rng, share=0.53, approval=0.42, unrest=0.05):
    h = leg.house
    ksc = [m for m in h.members if m.party == "kerala_state_congress" and not m.minister and not m.speaker]
    rng.shuffle(ksc)
    need = sum(1 for m in h.members if m.party in h.gov) - int(round(share * len(h.members)))
    for m in ksc[:need]:
        m.party = "communist_party"
        m.pos = list(0.65 * np.asarray(h.parties["communist_party"]["pos"]) + 0.35 * np.asarray(m.pos))
    for k in h.parties:
        h.parties[k]["seats"] = sum(1 for m in h.members if m.party == k)
    h.approval, h.unrest = approval, unrest


def _programme(y, rng) -> list:
    out = []
    for j in range(int(rng.poisson(5))):
        tag = ["land", "wages", "prices", "caste", "language", "religion", "india", "general"][int(rng.integers(8))]
        ax = ["econ", "social", "identity", "crown", "india", "bloc"]
        shift = {a: float(rng.normal(0, 0.06)) for a in ax if rng.random() < 0.4} or {"econ": 0.05}
        out.append({"title": f"Synthetic Bill {y}-{j + 1}, {y}", "priority": int(rng.integers(1, 3)),
                    "urgency": float(rng.uniform(0.1, 0.8)), "controversy": float(rng.uniform(0.1, 0.8)),
                    "clauses": int(rng.integers(8, 60)), "tags": [tag], "shift": shift, "earliest": f"{y}-01"})
    return out


def simulate(kind: str, years: int = YEARS, seed: int = SEED) -> dict:
    rng = np.random.default_rng(seed + (0 if kind == "dominant" else 1))
    pw = PoliticalWorld.load(RUNS / "pol-1946-backfill-s1946", STATE / "politicians.csv")
    leg = Legislature.from_politics(pw, run_id=f"bt-leg-{kind}", rng=rng, start_iso="1950-01-01",
                                    first_budget_year=1950, lines={"communist_party": "parliamentary"})
    if kind == "narrow":
        _house_narrow(leg, rng)
    y0 = 1950
    for y in range(y0, y0 + years):
        leg.add_agenda(_programme(y, rng))
        for m in range(1, 13):
            leg.step((y, m), rng, [])
    rows = []
    for y in range(y0, y0 + years):
        st = leg.stats.get(str(y), {})
        money = sum(1 for a in leg.acts if a["year"] == y and a["kind"] in ("appropriation", "finance", "money"))
        sess = sum(1 for s in leg.sessions if s["year"] == y and s["dates"])
        rows.append({"year": y, "sittings": st.get("sittings", 0), "acts": st.get("acts", 0), "money_acts": money,
                     "ordinances": st.get("ordinances", 0), "no_confidence": st.get("no_confidence", 0),
                     "adj_admitted": st.get("adjournment_admitted", 0), "sessions": sess,
                     "bills_passed": st.get("bills_passed_assembly", 0)})
    df = pd.DataFrame(rows)
    nc_div, dissent = [], []
    house_n = len(leg.house.voting())
    for b in leg.bills.values():
        for d in b.divisions:
            if b.is_gov() and d["question"] in ("motion that the bill be passed", "motion to take into consideration"):
                gov_m = sum(sum(v.values()) - v.get("absent", 0) - v.get("walkout", 0)
                            for k, v in d["by_party"].items() if k in leg.house.gov)
                reb = sum(1 for r in d["rebels"] if r["party"] in leg.house.gov)
                if gov_m:
                    dissent.append(reb / gov_m)
    carried = sum(1 for p in leg.proposals if p["kind"] == "government_fall")
    # confidence divisions: re-run the no-confidence vote on this house to measure turnout (the engine draws few)
    from kerala_sim.legislature import bills as B
    from kerala_sim.legislature import votes as V
    gpos = np.asarray(leg.house.parties["kerala_state_congress"]["pos"])
    opp = np.asarray(leg.house.parties["communist_party"]["pos"])
    motion = B.Bill(key="nc", title="nc", kind="private", tags=["general"],
                    shift={a: float(v) for a, v in zip(["econ", "social", "identity", "crown", "india", "bloc"],
                                                       0.5 * (opp - gpos))})
    ln = {k: ("no" if v["gov"] else "aye") for k, v in leg.house.parties.items() if v.get("pos") is not None}
    for _ in range(300):
        d = V.division(leg.house, motion, gpos.tolist(), leg.P, rng, "nc", major=True, line_override=ln,
                       government_motion=False)
        nc_div.append({"voting": (d["ayes"] + d["noes"] + d["abstentions"]) / house_n,
                       "abst": d["abstentions"] / house_n, "carried": d["carried"]})
    return {"df": df, "dissent": dissent, "nc": pd.DataFrame(nc_div), "carried": carried,
            "nc_total": int(df.no_confidence.sum()), "leg": leg}


def real() -> dict:
    acts = pd.read_csv(MANUAL / "legislature_kerala_acts_by_year.csv", comment="#")
    ords = pd.read_csv(MANUAL / "legislature_kerala_ordinances_by_year.csv", comment="#")
    asm = pd.read_csv(MANUAL / "legislature_kerala_assemblies.csv", comment="#")
    nc = pd.read_csv(MANUAL / "legislature_kerala_no_confidence.csv", comment="#")
    k = asm[asm.body == "Kerala Legislative Assembly"].copy()
    k = k[k.term != "15th"]
    k["sit_yr"] = k.sittings / k.years
    k["bills_per_sitting"] = k.bills_passed / k.sittings
    k["sess_yr"] = k.sessions / k.years
    full = acts[acts.full_year == "yes"]
    house = {"2nd": 126, "3rd": 133, "4th": 133, "6th": 140, "7th": 140, "8th": 140, "9th": 140, "11th": 140,
             "14th": 140}   # elected seats; the one nominated member and the non-voting Speaker cancel out (P: seat totals by period)
    v = nc[nc.leave == "yes"].copy()
    v["voting"] = (v.ayes.fillna(0) + v.noes.fillna(0) + v.neutral.fillna(0)) / v.assembly.map(house)
    return {"sit_yr": k.sit_yr.tolist(), "sit_early": k[k.term.isin(["1st", "2nd", "3rd"])].sit_yr.mean(),
            "acts_mean": full.acts.mean(), "acts_lo": full.acts.min(), "acts_hi": full.acts.max(),
            "money_lo": full.money.min(), "money_hi": full.money.max(), "money_mean": full.money.mean(),
            "ord_mean": ords[ords.calibrate == "yes"].ordinances.mean(),
            "ord_lo": ords[ords.calibrate == "yes"].ordinances.min(), "ord_hi": ords[ords.calibrate == "yes"].ordinances.max(),
            "nc_rate": len(nc[nc.kind == "no_confidence"]) / (2021 - 1957 + 1 - 4),
            "nc_carried": f"{((nc.kind == 'no_confidence') & (nc.outcome == 'carried')).sum()} of "
                          f"{((nc.kind == 'no_confidence') & (nc.leave == 'yes')).sum()}",
            "nc_voting": v.voting.dropna().tolist(), "bps": k.bills_per_sitting.tolist(),
            "sess_yr": k.sess_yr.dropna().tolist()}


def constitution_checks(rng):
    pw = PoliticalWorld.load(RUNS / "pol-1946-backfill-s1946", STATE / "politicians.csv")
    leg = Legislature.from_politics(pw, run_id="bt-ca", rng=rng)
    cp = ConstitutionProcess(leg)
    forms = cp.form_options(rng, pw, 1948)
    am = leg.P["ca_amendments"]
    tabled = am["tabled_per_member_per_100_articles"] * 299 * 395 / 100
    return forms, tabled, tabled * am["moved_share"]


def main():
    R = real()
    sims = {k: simulate(k) for k in ("dominant", "narrow")}
    D, N = sims["dominant"]["df"], sims["narrow"]["df"]
    res = []

    def add(tid, what, real_txt, eng_txt, ok):
        res.append((tid, what, real_txt, eng_txt, "PASS" if ok else "FAIL"))

    m = N.sittings.mean()
    add("B1", "sittings a year", f"range {min(R['sit_yr']):.0f}-{max(R['sit_yr']):.0f}; 1957-70 mean {R['sit_early']:.0f}",
        f"narrow {m:.1f} (dominant {D.sittings.mean():.1f})",
        min(R["sit_yr"]) <= m <= max(R["sit_yr"]) and abs(m / R["sit_early"] - 1) <= 0.15)
    m = N.acts.mean()
    lo, hi = np.percentile(N.acts, [10, 90])
    add("B2", "Acts a year", f"mean {R['acts_mean']:.1f}, range {R['acts_lo']}-{R['acts_hi']} (1958-79 full years)",
        f"narrow {m:.1f} (10-90%: {lo:.0f}-{hi:.0f}); dominant {D.acts.mean():.1f}",
        abs(m / R["acts_mean"] - 1) <= 0.2 and lo <= R["acts_hi"] and hi >= R["acts_lo"])
    m = N.money_acts.mean()
    add("B2b", "money Acts a year", f"mean {R['money_mean']:.1f}, range {R['money_lo']}-{R['money_hi']}",
        f"narrow {m:.1f}; dominant {D.money_acts.mean():.1f}", 3 <= m <= 9)
    m = N.ordinances.mean()
    add("B3", "ordinances a year", f"mean {R['ord_mean']:.1f}, range {R['ord_lo']}-{R['ord_hi']} (1958-69)",
        f"narrow {m:.1f}; dominant {D.ordinances.mean():.1f}", 4.5 <= m <= 9.5)
    rn, rd = N.no_confidence.mean(), D.no_confidence.mean()
    car = sims["narrow"]["carried"] + sims["dominant"]["carried"]
    tot = sims["narrow"]["nc_total"] + sims["dominant"]["nc_total"]
    add("B4", "no-confidence motions a year", f"{R['nc_rate']:.2f} a year (1957-2021, sitting years); carried {R['nc_carried']}",
        f"narrow {rn:.2f}, dominant {rd:.2f}; carried {car} of {tot}",
        0.15 <= rn <= 0.6 and rd < rn and rd <= 0.2 and (tot == 0 or car / tot <= 0.15))
    m = N.adj_admitted.mean()
    add("B5", "adjournment motions debated a year", "6 in 1957-79 (~0.3 a year)", f"narrow {m:.2f}; dominant {D.adj_admitted.mean():.2f}",
        0.1 <= m <= 1.0)
    nv = sims["narrow"]["nc"]
    add("B6", "confidence divisions: share voting", f"mean {np.mean(R['nc_voting']):.2f} (range {min(R['nc_voting']):.2f}-"
        f"{max(R['nc_voting']):.2f}, 16 votes)", f"mean {nv.voting.mean():.2f}; abstaining {nv.abst.mean():.2f}",
        0.90 <= nv.voting.mean() <= 1.0)
    bps = (N.bills_passed.sum() / max(N.sittings.sum(), 1))
    add("B7", "bills passed per sitting", f"{min(R['bps']):.2f}-{max(R['bps']):.2f}", f"narrow {bps:.2f}; dominant "
        f"{D.bills_passed.sum() / max(D.sittings.sum(), 1):.2f}", 0.35 <= bps <= 0.70)
    m = N.sessions.mean()
    add("B8", "sessions a year (incl. special sittings)", f"{min(R['sess_yr']):.1f}-{max(R['sess_yr']):.1f}",
        f"narrow {m:.2f}; dominant {D.sessions.mean():.2f}", 2.0 <= m <= 3.6)
    forms, tabled, moved = constitution_checks(np.random.default_rng(SEED))
    meds = {f: v["duration_months"]["median"] for f, v in forms.items()}
    stalls = {f: v["duration_months"]["p_stall"] for f, v in forms.items()}
    add("B9", "constitution: median duration and stall risk by form", "finished 3.5-35.5 months; Pakistan I failed (86)",
        "; ".join(f"{f} {meds[f]} mo, stall {stalls[f]:.0%}" for f in forms),
        all(3.5 <= v <= 36 for v in meds.values()) and all(0.02 <= v <= 0.30 for v in stalls.values()))
    res.append(("B10", "constitution amendments, India's inputs", "7,635 tabled, 2,473 moved",
                f"{tabled:,.0f} tabled, {moved:,.0f} moved", "FIT (identity, not a test)"))
    ds = sims["narrow"]["dissent"] + sims["dominant"]["dissent"]
    res.append(("C1", "dissent: government members rebelling per division on government bills", "no real series (Norton 1975, qualitative: rare)",
                f"mean {np.mean(ds):.1%}; divisions with any rebel {np.mean([d > 0 for d in ds]):.0%}", "CHECK"))
    write(res, sims, R)
    for r in res:
        print(" | ".join(str(x) for x in r))


def write(res, sims, R):
    n_pass = sum(1 for r in res if r[4] == "PASS")
    n_test = sum(1 for r in res if r[4] in ("PASS", "FAIL"))
    L = ["# Legislature engine backtest", "",
         f"Generated by `backtests/bt_legislature.py` ({YEARS} synthetic years per house, seed {SEED}). Real series: "
         "`data/manual/legislature_*.csv` (sources in `kerala_sim/legislature/RESEARCH.md` and `data/SOURCES.md`).", "",
         f"**{n_pass} of {n_test} tests pass.** Parameters: `params/legislature.yaml` (A-LG ids).", "",
         "| Test | What | Real | Engine | Result |", "|---|---|---|---|---|"]
    for r in res:
        L.append("| " + " | ".join(str(x) for x in r) + " |")
    L += ["", "## How to read this", "",
          "- **These are in-sample checks.** The rates in `params/legislature.yaml` were set with these same real series "
          "in view (A-LG-C1, B1, O1, N2, N5), so a pass shows the engine reproduces the counts it was tuned to, not an "
          "out-of-sample forecast. No hold-out series exists yet (1980-2006 Kerala, or Travancore-Cochin by year, would be one).",
          "- The **narrow** house (government 53% of seats, approval 0.42) stands in for the 1957-70 Assemblies the real "
          "counts come from; the **dominant** house is the canon 1946 Assembly (Congress 140 of 160). Counts for the "
          "dominant house are what the engine produces for 1947-51.",
          "- Synthetic programmes: Poisson(5) major bills a year with random attributes; the engine adds routine bills, "
          "ordinances, supplementary demands and the budget. A real year's agenda (as in the demo) replaces the synthetic one.",
          "- **B6** measures turnout on a confidence vote drawn 300 times on the narrow house (the engine draws few real "
          "motions in 40 years).",
          "- **B9** uses the canon 1946 house and the politics engine's election machinery for an elected body.",
          "- **B10** is the calibration identity for A-LG-X7, not evidence.",
          "- **C1** has no real series to test against: early Kerala and Travancore division lists were not found "
          "(RESEARCH.md section 6). The rebellion parameters (A-LG-V4) are judgement.",
          "", "## Gaps", "",
          "- Question, walkout and division counts for the 1950s were not found; those rates are assumptions.",
          "- The no-confidence hazard is fitted to the frequency only; the real motions' timing (clustered before "
          "elections and after defections) is not modelled.",
          "- The Travancore Representative Body (36 sittings, 20 bills in ~15 months) and the Cochin Assembly (19 sittings, "
          "29 bills) ran at about half the engine's rate: they were transitional bodies, and the engine is calibrated "
          "to the Kerala Assembly, not to them.", ""]
    for k in ("dominant", "narrow"):
        d = sims[k]["df"]
        t = d.drop(columns=["year"]).describe().loc[["mean", "std", "min", "max"]].round(2)
        L += [f"### Yearly counts, {k} house", "", "| | " + " | ".join(t.columns) + " |",
              "|---" * (len(t.columns) + 1) + "|"]
        L += ["| " + i + " | " + " | ".join(f"{v:g}" for v in t.loc[i]) + " |" for i in t.index] + [""]
    (BACKTESTS / "REPORT_legislature.md").write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    main()
