"""Multi-year check of the World's economy (T-0108 step 3): N seeds, 1956-01 to 1960-12 by default, from the approved 1955 World with the
test steering (sim/tests/fixtures/steer-1956-test.yaml, NOT CANON), a per-year table of the headline economic series, optionally beside a second
arm with a params override (the same seeds). Run it after every economic phase so a change is checked over five years, not one.

    python tools/multi_year.py run  --seeds 5 --tag base                          # table of one arm
    python tools/multi_year.py run  --seeds 5 --tag off --override "world_adapters.yaml=phase3: {live_from: 9999}"
    python tools/multi_year.py compare base off                                   # per-year table of two stored arms, side by side

Runs go to a scratch folder (`--out`, default $KSIM_SCRATCH or C:/Users/anant/kerala-oc/multi-year), never sim/runs/. Set KSIM_RUNS to a runs
root that holds the approved 1955 World. The slow test `sim/tests/test_multi_year.py` calls `run_arm` for one seed."""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SIM = ROOT / "sim"
sys.path.insert(0, str(SIM))

DEFAULT_OUT = Path(os.environ.get("KSIM_SCRATCH") or "C:/Users/anant/kerala-oc/multi-year")
STEER = SIM / "tests" / "fixtures" / "steer-1956-test.yaml"
FROM_WORLD = "world-1955-01_1955-12-steer-s1955/world_approved"

IND_KEEP = ("cpi_1939_100", "cpi_yoy", "labour_unemployment_pct", "hh_poverty_pct", "hh_gini", "hh_saving_lakh", "hh_cons_posted_lakh",
            "rbk_cover_months", "rbk_notes_crore", "bank_loans_lakh", "agri_wage_index", "econ_gdp_crore", "econ_growth_per_head",
            "econ_m_wage_lakh", "econ_m_output_value_lakh", "hh_money_lakh")


def _flat(d, prefix="", out=None, depth=0):
    out = {} if out is None else out
    if isinstance(d, dict) and depth < 4:
        for k, v in d.items():
            _flat(v, f"{prefix}{k}.", out, depth + 1)
    elif isinstance(d, (int, float)) and not isinstance(d, bool) and not (isinstance(d, float) and math.isnan(d)):
        out[prefix[:-1]] = float(d)
    return out


def month_values(w, label: str) -> dict:
    """One month's numbers: the national accounts, the RBK sheet, money's credit block, the econ year block and a few indicators."""
    st = w.state
    out = {}
    out.update({f"acc.{k}": v for k, v in _flat((st.get("accounts") or {}).get("month") or {}).items()})
    out.update({f"rbk.{k}": v for k, v in _flat((st.get("rbk") or {}).get("sheet") or {}).items()})
    out.update({f"credit.{k}": v for k, v in _flat((st.get("money") or {}).get("credit") or {}).items()})
    out.update({f"year.{k}": v for k, v in _flat((st.get("econ") or {}).get("year") or {}).items()})
    for sect in ("phase3", "phase4"):                                  # T-0109 blocks, live or shadow
        for src in (st.get(sect), (getattr(w, "shadow", None) or {}).get(sect)):
            if isinstance(src, dict):
                out.update({f"{sect}.{k}": v for k, v in _flat(src).items()})
    ind = w.history[label]["indicators"]
    out.update({f"ind.{k}": float(ind[k]) for k in IND_KEEP if isinstance(ind.get(k), (int, float))})
    pol = (st.get("rbk_policy") or {}).get("policy") or {}
    out["pol.peg_rate"] = float(pol.get("peg_rate") or 1.0)
    out["pol.bank_rate_add"] = float(pol.get("bank_rate_add") or 0.0)
    out["pol.licence_cut"] = float(pol.get("licence_cut") or 0.0)
    out["pol.n_decisions"] = float(len(pol.get("decisions") or []))
    out["pol.kinds"] = ",".join(d["kind"] for d in pol.get("decisions") or [])
    ey = (st.get("econ") or {}).get("year") or {}
    pl = getattr(getattr(w.by_key.get("econ"), "model", None), "last_plan", None)
    if pl is not None and pl.year == int(label[:4]):
        out["plan.gdp_crore"] = float(sum(float(x) for x in pl.Y))
    if ey.get("gdp_crore") is not None and int(ey.get("year", 0)) == int(label[:4]):
        out["closed.gdp_crore"] = float(ey["gdp_crore"])
    return out


def run_arm(task: tuple) -> dict:
    """One seed: (steer file, from dir, seed, first, last, runs root, overrides). Top level so a fresh worker process can run it."""
    steer_file, from_dir, seed, last, root, overrides = task
    os.environ["KSIM_RUNS"] = str(root)
    from kerala_sim import paths
    from kerala_sim.world import impact as I, runner as R, steer as S
    from kerala_sim.world.canon import CanonSource
    for ov in overrides or ():
        I._install_override(*ov)
    st = S.load_file(Path(steer_file))
    st["start_from"] = str(from_dir)
    w = S.load_world(st, seed, runs_root=paths.RUNS)
    vals: dict[str, dict] = {}
    orig = R.step_month

    def step(world, tick, *a, **k):
        rec = orig(world, tick, *a, **k)
        vals[tick.label] = month_values(world, tick.label)
        return rec

    R.step_month = step
    R.run(w, S.first_label(w), last, canon_source=CanonSource(runs_root=paths.RUNS))
    return {"seed": seed, "vals": vals, "halt": w.halt}


def run(seeds: int, last: str = "1960-12", overrides=None, root=None, procs=None, steer=STEER, seed0=None) -> list[dict]:
    from kerala_sim import paths
    from kerala_sim.world import steer as S
    root = Path(root) if root else paths.RUNS
    base = S.load_file(Path(steer))["seeds"]["canon"] if seed0 is None else seed0
    tasks = [(str(steer), str(root / FROM_WORLD), base + i, last, str(root), overrides) for i in range(seeds)]
    procs = procs or max(1, min(len(tasks), (os.cpu_count() or 2) - 1))
    if procs <= 1:
        return [run_arm(t) for t in tasks]
    with ProcessPoolExecutor(max_workers=procs, max_tasks_per_child=1) as ex:
        return list(ex.map(run_arm, tasks))


# ---- the table -----------------------------------------------------------------------------------------------------------------------

def _mean(xs):
    xs = [x for x in xs if x is not None and not (isinstance(x, float) and math.isnan(x))]
    return sum(xs) / len(xs) if xs else None


def year_rows(res: dict) -> dict:
    """One seed's per-year figures: {year: {name: value}}."""
    v = res["vals"]
    years = sorted({int(l[:4]) for l in v})
    out = {}
    prev_gdp = None
    for y in years:
        labs = sorted(l for l in v if l.startswith(f"{y}-"))
        dec = v[labs[-1]]
        g = lambda k, lab=labs[-1]: v[lab].get(k)
        sm = lambda k: sum(v[l].get(k) or 0.0 for l in labs)
        gdp = dec.get("closed.gdp_crore") or dec.get("plan.gdp_crore")
        L = gdp * 100.0 if gdp else None                                  # GDP in lakh
        r = {"months": len(labs), "gdp_crore": gdp, "real_growth_pct": dec.get("year.real_growth_pct"),
             "nominal_growth_pct": (gdp / prev_gdp - 1) * 100 if gdp and prev_gdp else None, "cpi": dec.get("ind.cpi_1939_100")}
        prev_gdp = gdp
        if L:
            r["exports_gdp"] = sm("acc.external.exports") / L * 100
            r["imports_gdp"] = sm("acc.external.imports") / L * 100
            r["rubber_exp_gdp"] = sm("acc.external.exports_by_good.rubber") / L * 100
            imp = sm("acc.external.imports") or 1.0
            mix = {"food": ("rice", "sugar", "other_food"), "cloth": ("cloth",), "fuel": ("kerosene_fuel", "fuel_inputs"), "machinery": ("machinery",),
                   "other": ("raw_cashew", "intermediates", "other_consumer")}
            for k, goods in mix.items():
                r[f"imp_{k}_pct"] = sum(sm(f"acc.external.imports_by_good.{x}") for x in goods) / imp * 100
            dep = [v[l].get("credit.bank_deposits_lakh") for l in labs if v[l].get("credit.bank_deposits_lakh") is not None]   # the money engine's A-BK-9b deposits
            notes = dec.get("rbk.notes_lakh") or 0.0
            r["deposits_lakh"] = dep[-1] if dep else None
            r["money_gdp"] = ((dep[-1] if dep else 0.0) + notes) / L * 100
            r["deposits_gdp"] = (dep[-1] if dep else 0.0) / L * 100
            if dep:
                mean = sum(dep) / len(dep)
                r["dep_swing_pct"] = (max(dep) - min(dep)) / mean * 100 if mean else None
                r["dep_min"], r["dep_max"] = min(dep), max(dep)
            r["gov_net_lending_gdp"] = sm("acc.government.net_lending") / L * 100
            r["debt_gdp"] = ((dec.get("acc.stocks.debt_domestic") or 0.0) + (dec.get("acc.stocks.debt_external") or 0.0)) / L * 100
            r["wage_share"] = (sm("acc.income.wages_private") + sm("acc.income.wages_public")) / (sm("acc.output.total") or 1.0) * 100
            r["saving_rate"] = sm("ind.hh_saving_lakh") / L * 100 if any("ind.hh_saving_lakh" in v[l] for l in labs) else None   # financial (money kept)
            if any("acc.income.household_saving_gross" in v[l] for l in labs):                                            # A-HH-S1: gross, with dwellings and own business
                r["saving_gross"] = (sm("ind.hh_saving_lakh") + sm("acc.income.household_investment") + sm("acc.income.household_share_purchases")) / L * 100
        cov = [v[l].get("rbk.cover_months") for l in labs if v[l].get("rbk.cover_months") is not None]
        covn = [v[l].get("rbk.cover_nonindia_months") for l in labs if v[l].get("rbk.cover_nonindia_months") is not None]
        r["cover_dec"], r["cover_min"] = (cov[-1], min(cov)) if cov else (None, None)
        r["cover_ni_dec"], r["cover_ni_min"] = (covn[-1], min(covn)) if covn else (None, None)
        r["reserves_lakh"] = dec.get("rbk.reserves_lakh")
        r["notes_lakh"] = dec.get("rbk.notes_lakh")
        r["poverty_pct"] = dec.get("ind.hh_poverty_pct")
        r["unemployment_pct"] = dec.get("ind.labour_unemployment_pct")
        r["peg_rate"] = dec.get("pol.peg_rate")
        r["policy_actions"] = sum(v[l].get("pol.n_decisions") or 0 for l in labs)
        r["policy_kinds"] = ",".join(k for l in labs for k in (v[l].get("pol.kinds") or "").split(",") if k)
        # T-0109 phases 3 and 4 (shadow in 1956, live from 1957): annual figures of the published series
        ub = dec.get("phase4.shadow.unemployment_rate")
        r["p4_unemp"] = None if ub is None else ub * 100
        oldb = sm("phase4.shadow.old_wage_bill_lakh")
        r["bill_ratio"] = sm("phase4.shadow.wage_bill_lakh") / oldb if oldb else None
        ag = [v[l].get("phase4.shadow.agri_wage_share") for l in labs if v[l].get("phase4.shadow.agri_wage_share") is not None]
        r["agri_wage_share"] = sum(ag) / len(ag) * 100 if ag else None
        ix = [sum(x for k, x in v[l].items() if k.startswith("phase3.shadow.index.")) / 5 for l in labs if any(k.startswith("phase3.shadow.index.") for k in v[l])]
        r["p3_index"] = sum(ix) / len(ix) if ix else None
        sf = [v[l].get("phase3.shadow.saving_rate_pct") for l in labs if v[l].get("phase3.shadow.saving_rate_pct") is not None]
        r["p3_saving_pct"] = sum(sf) / len(sf) if sf else None
        r["p4_extra_lakh"] = sm("phase4.shadow.extra_lakh.modern_mfg") + sm("phase4.shadow.extra_lakh.plantations") + sm("phase4.shadow.extra_lakh.cashew") + sm("phase4.shadow.extra_lakh.coconut_coir")
        out[y] = r
    return out


def table(results: list[dict]) -> dict:
    per = [year_rows(r) for r in results]
    years = sorted(set().union(*[set(p) for p in per]))
    out = {}
    for y in years:
        keys = set().union(*[set(p.get(y, {})) for p in per])
        out[y] = {}
        for k in keys:
            vals = [p[y].get(k) for p in per if y in p]
            if k == "policy_kinds":
                out[y][k] = ",".join(sorted({x for s in vals if s for x in s.split(",")}))
            else:
                out[y][k] = _mean(vals)
    return out


COLS = [("gdp_crore", "GDP cr", 7, 0), ("real_growth_pct", "real g%", 7, 2), ("nominal_growth_pct", "nom g%", 7, 1), ("cpi", "CPI", 6, 0),
        ("exports_gdp", "X/GDP", 6, 1), ("imports_gdp", "M/GDP", 6, 1), ("rubber_exp_gdp", "rub/GDP", 7, 2), ("imp_food_pct", "M food", 6, 0),
        ("imp_cloth_pct", "cloth", 5, 0), ("imp_fuel_pct", "fuel", 5, 0), ("imp_machinery_pct", "mach", 5, 0), ("imp_other_pct", "other", 5, 0),
        ("money_gdp", "money/GDP", 9, 1), ("deposits_lakh", "deposits", 8, 0), ("dep_swing_pct", "dep swing%", 10, 1), ("cover_dec", "cover", 6, 1),
        ("cover_ni_dec", "cov-nonIN", 9, 1), ("cover_ni_min", "cov-min", 7, 1), ("reserves_lakh", "reserves", 8, 0), ("notes_lakh", "notes", 8, 0),
        ("gov_net_lending_gdp", "netlend%", 8, 2), ("debt_gdp", "debt/GDP", 8, 1), ("poverty_pct", "poverty", 7, 1), ("unemployment_pct", "unemp", 6, 2),
        ("wage_share", "wage sh", 7, 1), ("saving_rate", "save%", 6, 1), ("saving_gross", "gsave%", 6, 1), ("peg_rate", "peg", 6, 3), ("policy_actions", "rbk acts", 8, 1),
        ("p3_index", "dem idx", 7, 3), ("p3_saving_pct", "p3 sav%", 7, 1), ("p4_unemp", "p4 unemp", 8, 2), ("bill_ratio", "bill n/o", 8, 3), ("agri_wage_share", "agri wsh", 8, 1),
        ("p4_extra_lakh", "extra out", 9, 0)]


def fmt(tab: dict, extra: list[str] | None = None) -> str:
    cols = list(COLS) + [(k, k.split(".", 1)[1][:14], 14, 2) for k in (extra or [])]
    lines = ["year " + " ".join(f"{c[1]:>{c[2]}s}" for c in cols)]
    for y, r in tab.items():
        cells = []
        for key, _n, wd, dp in cols:
            x = r.get(key)
            cells.append(f"{'':>{wd}s}" if x is None else f"{x:{wd}.{dp}f}")
        lines.append(f"{y} " + " ".join(cells) + (f"  [{r['policy_kinds']}]" if r.get("policy_kinds") else ""))
    return "\n".join(lines)


def extra_keys(tab: dict) -> list[str]:
    return []


def _save(res: list[dict], out: Path, tag: str) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    p = out / f"{tag}.json"
    p.write_text(json.dumps(res), encoding="utf-8")
    return p


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--seeds", type=int, default=5)
    r.add_argument("--last", default="1960-12")
    r.add_argument("--tag", default="arm")
    r.add_argument("--override", action="append", default=[], help="<params file>=<yaml snippet or file>, repeatable")
    r.add_argument("--out", default=str(DEFAULT_OUT))
    r.add_argument("--procs", type=int, default=None)
    c = sub.add_parser("compare")
    c.add_argument("a")
    c.add_argument("b")
    c.add_argument("--out", default=str(DEFAULT_OUT))
    t = sub.add_parser("show")
    t.add_argument("tag")
    t.add_argument("--out", default=str(DEFAULT_OUT))
    a = ap.parse_args(argv)
    if a.cmd == "run":
        from kerala_sim.world import impact as I
        ovs = [I.parse_override(s) for s in a.override] or None
        res = run(a.seeds, a.last, ovs, procs=a.procs)
        _save(res, Path(a.out), a.tag)
        halts = [x["halt"] for x in res if x["halt"]]
        tab = table(res)
        print(f"{a.tag}: {len(res)} seeds, to {a.last}" + (f", HALTS {halts[:2]}" if halts else ""))
        print(fmt(tab, extra_keys(tab)))
    elif a.cmd == "show":
        tab = table(json.loads((Path(a.out) / f"{a.tag}.json").read_text(encoding="utf-8")))
        print(fmt(tab, extra_keys(tab)))
    else:
        ta = table(json.loads((Path(a.out) / f"{a.a}.json").read_text(encoding="utf-8")))
        tb = table(json.loads((Path(a.out) / f"{a.b}.json").read_text(encoding="utf-8")))
        print(f"== {a.a}\n{fmt(ta, extra_keys(ta))}\n== {a.b}\n{fmt(tb, extra_keys(tb))}")


if __name__ == "__main__":
    main()
