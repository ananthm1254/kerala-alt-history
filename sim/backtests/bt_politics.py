"""Politics engine backtests (B1-B6) and calibration of the error structure. Usage (from sim/):

    ../.venv/Scripts/python backtests/bt_politics.py          # writes backtests/REPORT_politics.md, params/politics.yaml

Real data: constituency results 1957-2026 (``data/manual/kerala_elections/candidates.csv``, from the data-analytics
assembly dataset), the 2011 taluk base and constituency -> taluk map (``data/politics/geography``), and official
Bundestag results 2013-2025 (``data/manual/bundestag``).

**Fronts** are inferred from the data, not typed in: allies do not field candidates against each other. Seeds are the
CPI(M) (CPI before 1964) and the INC. A party joins a front when at most 15% of its seats also have a candidate of that
front and at least half have a candidate of the other. The BJP (BJS before 1980) seeds a third bloc the same way.
In a seat where a front has no party candidate, the best independent with at least 15% counts as the front's
(front-backed independents).

Tests
    B1  seat layer, 2011->2016, 2016->2021, 2021->2026 (the 140 seats of the 2008 delimitation): given the real
        statewide front shares, predict each seat's winner. Engine-like model = logit front shares regressed on the
        seat's community mix, urban share and literacy (fitted on the earlier election) + the earlier seat residual x
        rho_seat; benchmark = uniform swing. Accept: >= 80% winners right, front seat totals within +-10% of 140,
        not worse than uniform swing by more than 3 points.
    B2  community layer: no published community cross-tabs are in hand (the Lokniti 2021 report has toplines only:
        data gap D-PO-2). Reported: the community front preferences implied by the ecological regression, checked for
        direction against widely reported patterns (Muslims and Christians lean UDF; NDA support is Hindu).
    B3  fundamentals, 1991-2026 (the 1982 file labels most Congress (I) candidates IND, so 1982/1987 are dropped): the incumbent front's change in statewide share. Accept: "incumbent loses share"
        right in >= 75% of elections; leave-one-out MAE of the mean incumbent swing <= 3 points. Calibrates
        cost_of_ruling and sigma_nat.
    B4  dynamics sanity run of the alt engine (synthetic inputs, 60 years): turnout 60-85%, no party above 70% of the
        vote for long, bounded opinions, an election every term.
    B5  unit properties (also in tests/test_politics.py).
    B6  MMP allocation: official Bundestag votes 2013/2017/2021/2025 -> official seats per party, exactly. Plus the
        real ticket-splitting lower bound (same estimator as the engine's) for the MMP calibration.
"""
from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).parent
SIM = HERE.parent
sys.path.insert(0, str(SIM))

from kerala_sim.politics import systems  # noqa: E402
from kerala_sim.politics.params import DEFAULTS  # noqa: E402

CAND = SIM / "data" / "manual" / "kerala_elections" / "candidates.csv"
GEO = SIM / "data" / "politics" / "geography"
BT = SIM / "data" / "manual" / "bundestag"
FRONTS = ("LDF", "UDF", "NDA", "OTH")


# ============================================================================================ real Kerala data
def load_results() -> pd.DataFrame:
    d = pd.read_csv(CAND)
    d = d[d.ST_NAME == "Kerala"].copy()
    d["PARTY"] = d.PARTY.fillna("IND").str.strip()
    return d


def infer_fronts(d: pd.DataFrame, year: int) -> dict:
    """party -> front for one election, from who stands against whom."""
    s = d[d.YEAR == year]
    seats_of = {p: set(g.AC_NO) for p, g in s[s.PARTY != "IND"].groupby("PARTY")}
    seeds = {"LDF": "CPM" if year >= 1965 else "CPI", "UDF": "INC", "NDA": "BJP" if year >= 1980 else "BJS"}
    front = {v: k for k, v in seeds.items() if v in seats_of}
    for _ in range(4):
        changed = False
        for p, ss in seats_of.items():
            if p in front or len(ss) < 1:
                continue
            ov = {}
            for f in ("LDF", "UDF", "NDA"):
                fs = set().union(*[seats_of[q] for q, ff in front.items() if ff == f]) if any(
                    ff == f for ff in front.values()) else set()
                ov[f] = len(ss & fs) / len(ss)
            has_nda = any(ff == "NDA" for ff in front.values())
            for f in ("LDF", "UDF"):
                other = "UDF" if f == "LDF" else "LDF"
                if ov[f] <= 0.15 and ov[other] >= 0.5:
                    front[p] = f
                    changed = True
                    break
            else:
                if has_nda and ov["NDA"] <= 0.15 and ov["LDF"] >= 0.5 and ov["UDF"] >= 0.5:
                    front[p] = "NDA"
                    changed = True
        if not changed:
            break
    return front


def seat_fronts(d: pd.DataFrame, year: int) -> pd.DataFrame:
    """(AC_NO) x front vote shares and winner front for one election."""
    s = d[d.YEAR == year].copy()
    fr = infer_fronts(d, year)
    s["front"] = s.PARTY.map(fr).fillna("OTH")
    rows = []
    for ac, g in s.groupby("AC_NO"):
        tot = g.VOTES.sum()
        sh = {f: g[g.front == f].VOTES.sum() / tot for f in FRONTS}
        ind = g[(g.PARTY == "IND")].sort_values("VOTES", ascending=False)
        for f in ("LDF", "UDF"):
            if sh[f] == 0 and len(ind):
                top = ind.iloc[0]
                if top.VOTES / tot >= 0.15:
                    sh[f] = top.VOTES / tot
                    sh["OTH"] -= top.VOTES / tot
                    ind = ind.iloc[1:]
        win = g.sort_values("VOTES", ascending=False).iloc[0]
        wf = win.front if win.PARTY != "IND" else max(sh, key=sh.get)
        rows.append({"AC_NO": ac, "name": g.AC_NAME.iloc[0], "votes": tot, **sh, "winner": wf})
    return pd.DataFrame(rows).set_index("AC_NO")


def statewide(sf: pd.DataFrame) -> dict:
    return {f: float((sf[f] * sf.votes).sum() / sf.votes.sum()) for f in FRONTS}


def seat_features() -> pd.DataFrame:
    n = pd.read_csv(GEO / "constituency_names.csv")
    n = n[n.kla_no_2008.notna()].copy()
    t = pd.read_csv(GEO / "taluks_base.csv").set_index("taluk_id")
    X = []
    for _, r in n.iterrows():
        tr = t.loc[r.taluk_id]
        X.append({"AC_NO": int(r.kla_no_2008), "division": tr.division, "hindu_nsc": tr.hindu - min(tr.sc, tr.hindu),
                  "sc": min(tr.sc, tr.hindu), "muslim": tr.muslim, "christian": tr.christian, "urban": tr.urban,
                  "literacy": tr.literacy})
    return pd.DataFrame(X).set_index("AC_NO")


FEAT = ["sc", "muslim", "christian", "urban", "literacy"]       # hindu_nsc is the omitted share


LOGIT = ("LDF", "NDA", "OTH")          # log-ratios against the UDF (never small, unlike "others")


def _logit_shares(sf: pd.DataFrame) -> pd.DataFrame:
    sh = sf[list(FRONTS)].clip(lower=0.005)
    sh = sh.div(sh.sum(axis=1), axis=0)
    return np.log(sh[list(LOGIT)].div(sh["UDF"], axis=0))


def fit_struct(sf: pd.DataFrame, F: pd.DataFrame):
    """OLS of log(front/UDF) on seat features, weighted equally. Returns coef (fronts x features+1), residuals."""
    Y = _logit_shares(sf)
    idx = Y.index.intersection(F.index)
    A = np.column_stack([np.ones(len(idx)), F.loc[idx, FEAT].to_numpy()])
    coef, *_ = np.linalg.lstsq(A, Y.loc[idx].to_numpy(), rcond=None)
    res = Y.loc[idx].to_numpy() - A @ coef
    return coef, pd.DataFrame(res, index=idx, columns=Y.columns)


def predict(coef, F, idx, target: dict, votes, resid=None, rho=0.0, mc_sigma: float = 0.0):
    """Seat shares from the structural model + rho x earlier residual, intercepts shifted to hit statewide target."""
    A = np.column_stack([np.ones(len(idx)), F.loc[idx, FEAT].to_numpy()])
    base = A @ coef + (rho * resid.loc[idx].to_numpy() if resid is not None else 0.0)
    shift = np.zeros(3)
    w = votes.loc[idx].to_numpy()
    tgt = np.array([target[f] for f in LOGIT])
    tu = target["UDF"]
    for _ in range(200):
        z = np.column_stack([base + shift, np.zeros(len(idx))])          # LDF, NDA, OTH, UDF
        p = np.exp(z - z.max(1, keepdims=True))
        p /= p.sum(1, keepdims=True)
        cur = (p * w[:, None]).sum(0) / w.sum()
        shift += np.log(np.maximum(tgt, 1e-4) / np.maximum(cur[:3], 1e-4)) - np.log(tu / cur[3])
    p = pd.DataFrame(p, index=idx, columns=list(LOGIT) + ["UDF"])
    if mc_sigma:
        rng = np.random.default_rng(0)
        cnt = np.zeros(4)
        for _ in range(500):
            e = rng.normal(0, mc_sigma, (len(idx), 4))
            zz = z + e - e[:, [3]]
            cnt += np.bincount(zz.argmax(1), minlength=4)
        p.attrs["exp_seats"] = dict(zip(list(LOGIT) + ["UDF"], cnt / 500))
    return p[list(FRONTS)]


def b1(d, F):
    rows, persist, sig_seat, sig_div = [], [], [], []
    pairs = [(2011, 2016), (2016, 2021), (2021, 2026)]
    sfs = {y: seat_fronts(d, y) for y in (2011, 2016, 2021, 2026)}
    resid = {}
    for y in sfs:
        coef, r = fit_struct(sfs[y], F)
        resid[y] = (coef, r)
        sig_seat.append(float(r["LDF"].std() / np.sqrt(2)))      # log-ratio noise = two parties' seat errors
    for a, b in pairs:
        ra, rb = resid[a][1], resid[b][1]
        idx = ra.index.intersection(rb.index)
        persist.append(float(np.corrcoef(ra.loc[idx, "LDF"], rb.loc[idx, "LDF"])[0, 1]))
        sa_, sb_ = sfs[a], sfs[b]
        ii_all = sa_.index.intersection(sb_.index).intersection(F.index)
        dst = lambda sf, ii: float((sf.loc[ii, "LDF"] * sf.loc[ii, "votes"]).sum() / sf.loc[ii, "votes"].sum())
        d_state = dst(sb_, ii_all) - dst(sa_, ii_all)
        for dv in F.division.unique():
            ii = [i for i in ii_all if F.division[i] == dv]
            sig_div.append(dst(sb_, ii) - dst(sa_, ii) - d_state)      # regional swing beyond the statewide swing
    rho = float(np.clip(np.mean(persist), 0, 1))
    sig_full = float(np.mean(sig_seat))
    # seat-noise scale: the multiplier of the residual SD that best reproduces the front seat totals
    mults = (0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0)
    terr = np.zeros((len(pairs), len(mults)))
    for i, (a, b) in enumerate(pairs):
        sa, sb = sfs[a], sfs[b]
        idx = sa.index.intersection(sb.index).intersection(F.index)
        real_w = sb.loc[idx, "winner"]
        for k, mu in enumerate(mults):
            pr = predict(resid[a][0], F, idx, statewide(sb), sb.votes, resid[a][1], rho,
                         mc_sigma=mu * sig_full * np.sqrt(1 - rho ** 2))
            terr[i, k] = max(abs(pr.attrs["exp_seats"][f] - (real_w == f).sum()) for f in ("LDF", "UDF"))
    for i, (a, b) in enumerate(pairs):
        sa, sb = sfs[a], sfs[b]
        idx = sa.index.intersection(sb.index).intersection(F.index)
        tgt = statewide(sb)
        prev = statewide(sa)
        coef, r = resid[a]
        # rho fitted on the other pairs (leave-one-out)
        rho_loo = float(np.clip(np.mean([p for j, p in enumerate(persist) if j != i]), 0, 1))
        mu_loo = mults[int(np.argmin(np.delete(terr, i, 0).mean(0)))]
        sig_loo = mu_loo * sig_full
        models = {
            "uniform swing": sa.loc[idx, list(FRONTS)] + pd.Series({f: tgt[f] - prev[f] for f in FRONTS}),
            "structural (no seat memory)": predict(coef, F, idx, tgt, sb.votes),
            "engine-like (structure + rho x residual)": predict(coef, F, idx, tgt, sb.votes, r, rho_loo,
                                                                mc_sigma=sig_loo * np.sqrt(1 - rho_loo ** 2)),
        }
        real_w = sb.loc[idx, "winner"]
        for name, pr in models.items():
            w = pr[["LDF", "UDF", "NDA"]].idxmax(1)
            acc = float((w == real_w).mean())
            seats = {f: int((w == f).sum()) for f in ("LDF", "UDF", "NDA")}
            if "exp_seats" in pr.attrs:                 # the engine reports Monte Carlo expected seats
                seats = {f: int(round(pr.attrs["exp_seats"][f])) for f in ("LDF", "UDF", "NDA")}
            real = {f: int((real_w == f).sum()) for f in ("LDF", "UDF", "NDA")}
            rows.append({"pair": f"{a}->{b}", "model": name + (" [MC expected seats]" if "exp_seats" in pr.attrs else ""), "winners_right": round(acc, 3),
                         "seats LDF/UDF/NDA": f"{seats['LDF']}/{seats['UDF']}/{seats['NDA']}",
                         "real": f"{real['LDF']}/{real['UDF']}/{real['NDA']}",
                         "max_total_err": max(abs(seats[f] - real[f]) for f in seats)})
    tab = pd.DataFrame(rows)
    eng = tab[tab.model.str.startswith("engine")]
    us = tab[tab.model == "uniform swing"]
    ok = (eng.winners_right.mean() >= 0.80 and (eng.max_total_err <= 14).all()
          and eng.winners_right.mean() >= us.winners_right.mean() - 0.03)
    mu = mults[int(np.argmin(terr.mean(0)))]
    return {"table": tab, "rho_seat": round(rho, 3), "sigma_seat": round(mu * sig_full, 3), "sigma_seat_full": round(sig_full, 3),
            "seat_mult": mu, "terr": pd.DataFrame(terr, index=[f"{a}->{b}" for a, b in pairs], columns=mults).round(1),
            # share swing -> utility: d share ~ s(1-s) (e_LDF - e_UDF), and Var(e_LDF - e_UDF) = 2 sigma^2
            "sigma_div": round(float(np.sqrt(np.mean(np.square(sig_div))) / (0.43 * 0.57 * np.sqrt(2))), 3),
            "div_swings": [round(x, 3) for x in sig_div], "persist": [round(p, 3) for p in persist],
            "verdict": "PASS" if ok else "FAIL", "sfs": sfs, "coef": resid}


def b2(b1r, F):
    """Implied front shares for a seat made only of one community (ecological extrapolation; direction check only)."""
    out = []
    for y, (coef, _) in b1r["coef"].items():
        base = F[FEAT].mean().to_numpy()
        for comm, col in (("Hindu (non-SC)", None), ("SC", "sc"), ("Muslim", "muslim"), ("Christian", "christian")):
            x = base.copy()
            x[:3] = 0.0
            if col:
                x[FEAT.index(col)] = 1.0
            z = np.concatenate([coef[0] + x @ coef[1:], [0.0]])          # LOGIT order, then UDF
            p = np.exp(z - z.max())
            p /= p.sum()
            out.append({"year": y, "community": comm, **{f: round(float(v), 2) for f, v in zip(list(LOGIT) + ["UDF"], p)}})
    tab = pd.DataFrame(out)[["year", "community", *FRONTS]]
    m = tab.groupby("community")[list(FRONTS)].mean()
    checks = {"Muslims lean UDF": m.loc["Muslim", "UDF"] > m.loc["Muslim", "LDF"],
              "Christians lean UDF": m.loc["Christian", "UDF"] > m.loc["Christian", "LDF"],
              "NDA strongest among Hindus": m["NDA"].idxmax() in ("Hindu (non-SC)", "SC")}
    return {"table": tab, "checks": checks, "verdict": "WEAK (direction only; data gap D-PO-2)"}


def b3(d):
    years = sorted(y for y in d.YEAR.unique() if y >= 1987)
    sw = {y: statewide(seat_fronts(d, y)) for y in years}
    seats = {y: seat_fronts(d, y).winner.value_counts().to_dict() for y in years}
    rows = []
    for a, b in zip(years, years[1:]):
        if a < 1987:           # the 1982 file labels most Congress (I) candidates IND: unusable for fronts
            continue
        inc = max(("LDF", "UDF"), key=lambda f: seats[a].get(f, 0))
        rows.append({"election": b, "incumbent": inc, "share_before": round(sw[a][inc], 3),
                     "share_after": round(sw[b][inc], 3), "swing": round(sw[b][inc] - sw[a][inc], 3),
                     "LDF": round(sw[b]["LDF"], 3), "UDF": round(sw[b]["UDF"], 3), "NDA": round(sw[b]["NDA"], 3)})
    t = pd.DataFrame(rows)
    lose = float((t.swing < 0).mean())
    loo = [abs(t.swing.iloc[i] - t.swing.drop(t.index[i]).mean()) for i in range(len(t))]
    mae = float(np.mean(loo))
    mean_sw = float(t.swing.mean())
    s = float(np.mean(t.share_before))
    # approval falls cost x years (term 5) and enters utility as beta_inc x (G - 0.5); d share ~ beta_inc dG s(1-s)
    cost = float(-mean_sw / (DEFAULTS["beta_inc"] * 5 * s * (1 - s)))
    sig_nat = float(t.swing.std() / (s * (1 - s) * np.sqrt(2)))     # two-front log-ratio: Var = 2 sigma^2
    return {"table": t, "lose_rate": round(lose, 3), "mae": round(mae, 4), "cost_of_ruling": round(max(cost, 0.0), 4),
            "sigma_nat": round(sig_nat, 3), "verdict": "PASS" if lose >= 0.75 and mae <= 0.03 else "FAIL"}


# ============================================================================================ B6: Bundestag
LAND = {1: "Schleswig-Holstein", 2: "Hamburg", 3: "Niedersachsen", 4: "Bremen", 5: "Nordrhein-Westfalen", 6: "Hessen",
        7: "Rheinland-Pfalz", 8: "Baden-Württemberg", 9: "Bayern", 10: "Saarland", 11: "Berlin", 12: "Brandenburg",
        13: "Mecklenburg-Vorpommern", 14: "Sachsen", 15: "Sachsen-Anhalt", 16: "Thüringen"}
# Official seat distributions (Bundeswahlleiterin)
EXPECT = {2013: {"CDU": 255, "SPD": 193, "LINKE": 64, "GRUENE": 63, "CSU": 56},
          2017: {"CDU": 200, "SPD": 153, "AfD": 94, "FDP": 80, "LINKE": 69, "GRUENE": 67, "CSU": 46},
          2021: {"SPD": 206, "CDU": 152, "GRUENE": 118, "FDP": 92, "AfD": 83, "CSU": 45, "LINKE": 39, "SSW": 1},
          2025: {"CDU": 164, "AfD": 152, "SPD": 120, "GRUENE": 85, "LINKE": 64, "CSU": 44, "SSW": 1}}
RULE = {2013: "germany_2013", 2017: "germany_2013", 2021: "germany_2020", 2025: "germany_2023"}


def b6():
    pop = pd.read_csv(BT / "land_population.csv")
    rows, split = [], []
    for y in (2013, 2017, 2021, 2025):
        wk = pd.read_csv(BT / f"{y}_wk.csv")
        land = pd.read_csv(BT / f"{y}_land.csv")
        wk = wk[wk.party != "Uebrige"]
        winners = []
        lb = []
        for nr, g in wk.groupby("nr"):
            g = g.sort_values("erst", ascending=False)
            winners.append((nr, LAND[int(g.land.iloc[0])], g.party.iloc[0], g.erst.iloc[0] / g.erst.sum()))
            e, z = g.erst / g.erst.sum(), g.zweit / g.zweit.sum()
            lb.append(1 - np.minimum(e, z).sum())
        lv = {LAND[n]: {p: v for p, v in zip(g.party, g.zweit) if p != "Uebrige"} for n, g in land.groupby("nr")}
        rp = dict(zip(pop[pop.year == y].land, pop[pop.year == y].german_population)) if y < 2025 else None
        base = systems.RULES[RULE[y]]
        rule = systems.MMPRule(**{**base.__dict__, "exempt": ("SSW",)})
        res = systems.mmp_allocate(lv, winners, rule, rp)
        got = {p: v for p, v in res.seats.items() if v}
        rows.append({"year": y, "rule": RULE[y], "house": res.house, "exact": got == EXPECT[y],
                     "seats": ", ".join(f"{p} {v}" for p, v in sorted(got.items(), key=lambda x: -x[1])),
                     "uncovered": len(res.uncovered), "overhang": sum(res.overhang.values())})
        split.append({"year": str(y), "split_lower_bound": round(float(np.mean(lb)), 3)})
    t = pd.DataFrame(rows)
    return {"table": t, "split": pd.DataFrame(split), "verdict": "PASS" if t.exact.all() else "FAIL"}


# ============================================================================================ B4 / B5 (engine)
def b4(years: int = 60, seed: int = 7):
    """Dynamics sanity run from the 1946 back-fill state (or a fresh 1946 state) with synthetic inputs."""
    from kerala_sim.politics import backfill
    pw = backfill.initial_world(seed=seed, fit=False) if not backfill.STATE_DIR.exists() else \
        __import__("kerala_sim.politics.world", fromlist=["PoliticalWorld"]).PoliticalWorld.load(backfill.STATE_DIR)
    pw.reg = pw.reg.iloc[0:0].copy() if len(pw.reg) else pw.reg
    rng = np.random.default_rng(seed)
    rows = []
    for y in range(int(pw.year) + 1, int(pw.year) + 1 + years):
        inp = {"growth": float(rng.normal(0.035, 0.025)), "inflation": float(abs(rng.normal(0.05, 0.03))),
               "unemployment": 0.10, "union": 0.4}
        sig = pw.step_year(y, inp, rng)
        el = None
        if pw.due(y):
            r = pw.run_election(y, rng, mc=0)
            el = r
            rows.append({"year": y, "turnout": r["turnout"], "top_share": max(v["share"] for v in r["parties"].values()),
                         "enp": 1 / sum(v["share"] ** 2 for v in r["parties"].values()),
                         "gov": "/".join(pw.gov["parties"]), "approval": sig["approval"],
                         "x_sd": float(pw.X.std())})
    t = pd.DataFrame(rows)
    ok = (t.turnout.between(0.60, 0.85).all() and (t.top_share > 0.70).sum() <= 1 and t.x_sd.max() < 0.8
          and len(t) >= years // pw.term_years - 1)
    return {"table": t.round(3), "verdict": "PASS" if ok else "FAIL"}


def b5():
    from kerala_sim.politics import systems as S
    checks = {
        # quotients 53, 24, 23, 17.7, 10.6, 8.0, 7.67 take the seats
        "Sainte-Laguë (53/24/23 into 7 -> 3/2/2)": S.divisor({"A": 53, "B": 24, "C": 23}, 7) == {"A": 3, "B": 2, "C": 2},
        "D'Hondt textbook (100k/80k/30k/20k into 8 -> 4/3/1/0)":
            S.divisor({"A": 100, "B": 80, "C": 30, "D": 20}, 8, "dhondt") == {"A": 4, "B": 3, "C": 1, "D": 0},
        "largest remainder sums": sum(S.largest_remainder({"A": 3.3, "B": 2.2, "C": 1.5}, 10).values()) == 10,
    }
    return {"checks": checks, "verdict": "PASS" if all(checks.values()) else "FAIL"}


# ============================================================================================ main
def md(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    out = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(f"{v:.3g}" if isinstance(v, float) else str(v) for v in r) + " |")
    return "\n".join(out)


def run(engine_tests: bool = True):
    d = load_results()
    F = seat_features()
    r1 = b1(d, F)
    r2 = b2(r1, F)
    r3 = b3(d)
    r6 = b6()
    r5 = b5()
    fitted = {"sigma_seat": r1["sigma_seat"], "sigma_div": r1["sigma_div"], "rho_seat": r1["rho_seat"],
              "sigma_nat": r3["sigma_nat"], "cost_of_ruling": r3["cost_of_ruling"]}
    r4 = b4() if engine_tests else None
    return {"b1": r1, "b2": r2, "b3": r3, "b4": r4, "b5": r5, "b6": r6, "fitted": fitted}


def save_params(fitted: dict):
    doc = {"fitted": dt.date.today().isoformat(), "by": "backtests/bt_politics.py",
           "note": "error structure and cost of ruling from real Kerala results 1977-2026; other values are defaults "
                   "in kerala_sim/politics/params.py (A-PO register in ENGINES.md)", "values": fitted}
    (SIM / "params" / "politics.yaml").write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")


def report(r) -> str:
    r1, r2, r3, r4, r5, r6 = (r[k] for k in ("b1", "b2", "b3", "b4", "b5", "b6"))
    eng = r1["table"][r1["table"].model.str.startswith("engine")]
    us = r1["table"][r1["table"].model == "uniform swing"]
    L = [f"# Politics engine backtests\n\n*Generated {dt.date.today().isoformat()} by `sim/backtests/bt_politics.py`. "
         "Fitted values frozen in `sim/params/politics.yaml`.*\n",
         "| Id | Test | Result | Verdict |", "|---|---|---|---|",
         f"| B1 | seat winners from real statewide front shares, 2016/2021/2026 (140 seats) | engine-like "
         f"{eng.winners_right.mean():.0%} vs uniform swing {us.winners_right.mean():.0%}; worst front total error "
         f"{eng.max_total_err.max()} seats | **{r1['verdict']}** |",
         f"| B2 | community front preferences (ecological) | " + "; ".join(f"{k}: {'yes' if v else 'no'}" for k, v in r2['checks'].items())
         + f" | **{r2['verdict']}** |",
         f"| B3 | incumbent-front swing 1991-2026 | incumbent lost share in {r3['lose_rate']:.0%}; LOO MAE "
         f"{r3['mae'] * 100:.1f} pts | **{r3['verdict']}** |"]
    if r4:
        L.append(f"| B4 | 60-year dynamics run (synthetic inputs) | turnout {r4['table'].turnout.min():.0%}-"
                 f"{r4['table'].turnout.max():.0%}; top share max {r4['table'].top_share.max():.0%}; ENP "
                 f"{r4['table'].enp.min():.1f}-{r4['table'].enp.max():.1f} | **{r4['verdict']}** |")
    L += [f"| B5 | unit properties | {sum(r5['checks'].values())}/{len(r5['checks'])} | **{r5['verdict']}** |",
          f"| B6 | Bundestag 2013/2017/2021/2025 seat allocation | {int(r6['table'].exact.sum())}/4 exact | **{r6['verdict']}** |",
          "\n## Fitted values\n", "\n".join(f"- `{k}` = {v}" for k, v in r["fitted"].items()),
          f"\nSeat-residual persistence between elections (2011->16, 16->21, 21->26): {r1['persist']}. Seat noise: "
          f"{r1['seat_mult']} x the residual SD {r1['sigma_seat_full']} (the rest of the residual is local structure the "
          "taluk-level census mix cannot see; the multiplier minimises the front seat-total error, below).\n",
          md(r1["terr"].reset_index().rename(columns={"index": "pair"})), "",
          "\n## B1 seat layer\n", md(r1["table"]),
          "\nUniform swing uses each seat's own previous result; the engine-like model knows only the seat's census "
          "mix plus a decaying share (rho_seat) of its previous residual, which is what the engine carries between "
          "elections (`seat_err`). Composition is taluk-level (2011), so seats sharing a taluk look alike.\n",
          "\n## B2 community layer (ecological)\n", md(r2["table"]),
          "\nImplied shares for a hypothetical seat of one community; extrapolation, so only the direction is read.\n",
          "\n## B3 incumbent swing\n", md(r3["table"]),
          f"\ncost_of_ruling = -mean swing / (beta_inc x 5 x s(1-s)) = {r3['cost_of_ruling']}; sigma_nat = SD(swing) / "
          f"(s(1-s) sqrt 2) = {r3['sigma_nat']}; sigma_div from the regional swings beyond the statewide swing "
          f"(LDF share, 2011-2026, by division): {r['b1']['div_swings']}. No real Kerala economic series is used (fundamentals beyond the cost of ruling "
          "are untested: data gap D-PO-3).\n"]
    if r4:
        L += ["\n## B4 dynamics run\n", md(r4["table"])]
    L += ["\n## B5\n", "\n".join(f"- {k}: {'pass' if v else 'FAIL'}" for k, v in r5["checks"].items()),
          "\n## B6 MMP allocation\n", md(r6["table"]),
          "\nTicket-splitting lower bound (1 - sum min(first, second vote share), mean over constituencies; the same "
          "estimator the engine reports):\n", md(r6["split"])]
    return "\n".join(L) + "\n"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    r = run(engine_tests="--no-engine" not in sys.argv)
    save_params(r["fitted"])
    text = report(r)
    (HERE / "REPORT_politics.md").write_text(text, encoding="utf-8")
    print("\n".join(text.splitlines()[:14]))
    return r


if __name__ == "__main__":
    main()
