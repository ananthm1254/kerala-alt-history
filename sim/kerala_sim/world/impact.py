"""`world impact` (T-0104 step 0, framework review X3): what a change does to the headline indicators.

N seeds are run from a saved World twice, the baseline and the changed arm (same seeds), and the paired differences are
tabled per indicator, grouped by the engine that publishes it. The change is `--override <params file>=<yaml snippet or
file>`: the snippet is deep-merged into that file of sim/params/ for the changed arm only (the file is patched where the
code reads it, in a fresh process per run, so no module cache carries one arm into the other). `--ref` (a git checkout of
another code version) is not built: the override is what the review's X3 needs first. Nothing here is canon.

Each indicator is summarised over the months asked for: a flow (exports, imports, net lending) as the sum, a level as the
value at the last month. The mean difference is changed minus baseline, averaged over seeds; `diff/sd` is that mean over
the standard deviation of the paired differences (blank if both are zero, `inf` if only the spread is zero)."""
from __future__ import annotations

import math
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import yaml

# name, kind, source, publisher (None: found from the engine that put the indicator in the month record)
HEADLINE = [
    ("gdp_crore", "level", "gdp", "econ"),
    ("growth_per_head_pct", "level", "ind:econ_growth_per_head", None),
    ("cpi", "level", "ind:cpi_1939_100", None),
    ("poverty_pct", "level", "ind:hh_poverty_pct", None),
    ("gini", "level", "ind:hh_gini", None),
    ("unemployment_pct", "level", "ind:labour_unemployment_pct", None),
    ("rbk_reserves_lakh", "level", "ind:ledger_rbk_reserves_lakh", None),
    ("rbk_cover_months", "level", "ind:rbk_cover_months", None),
    ("rbk_notes_crore", "level", "ind:rbk_notes_crore", None),
    ("exports_lakh", "flow", "acc:exports", "accounts"),
    ("imports_lakh", "flow", "acc:imports", "accounts"),
    ("gov_net_lending_lakh", "flow", "ind:acc_gov_net_lending_lakh", None),
    ("bank_deposits_lakh", "level", "money:bank_deposits_lakh", "money"),
    ("bank_loans_lakh", "level", "ind:bank_loans_lakh", None),
    ("cpk_intention", "level", "ind:intention_cpk", None),
    ("govt_approval_pct", "level", "ind:govt_approval_pct", None),
]


def _deep_merge(base, over):
    if isinstance(base, dict) and isinstance(over, dict):
        out = dict(base)
        for k, v in over.items():
            out[k] = _deep_merge(base[k], v) if k in base else v
        return out
    return over


def parse_override(spec: str):
    """'<file>=<yaml snippet or path to a yaml file>' -> (params file name, mapping)."""
    if "=" not in spec:
        raise SystemExit("--override is <params file>=<yaml snippet or file>")
    name, body = spec.split("=", 1)
    name, body = name.strip(), body.strip()
    p = Path(body)
    try:
        is_file = bool(body) and p.is_file()
    except OSError:
        is_file = False
    data = yaml.safe_load(p.read_text(encoding="utf-8") if is_file else body)
    if not isinstance(data, dict):
        raise SystemExit(f"--override {name}: the snippet must be a yaml mapping")
    return name, data


def _install_override(name: str, patch: dict) -> None:
    """Make every Path.read_text of sim/params/<name> return the file with `patch` merged in (this process only)."""
    from .. import paths
    target = (paths.SIM / "params" / name).resolve()
    orig = Path.read_text

    def read_text(self, *a, **k):
        txt = orig(self, *a, **k)
        try:
            same = self.resolve() == target
        except OSError:
            same = False
        if not same:
            return txt
        return yaml.safe_dump(_deep_merge(yaml.safe_load(txt) or {}, patch), sort_keys=False)

    Path.read_text = read_text


def _month_values(w, label: str, rec: dict) -> dict:
    ind = rec["indicators"]
    st = w.state
    out: dict = {}
    for name, _kind, src, _eng in HEADLINE:
        v = None
        if src.startswith("ind:"):
            v = ind.get(src[4:])
        elif src.startswith("acc:"):
            v = (((st.get("accounts") or {}).get("month") or {}).get("external") or {}).get(src[4:])
        elif src.startswith("money:"):
            v = ((st.get("money") or {}).get("credit") or {}).get(src[6:])
        elif src == "gdp":
            ey = (st.get("econ") or {}).get("year") or {}
            pl = getattr(getattr(w.by_key.get("econ"), "model", None), "last_plan", None)
            if label.endswith("-12") and ey.get("gdp_crore") is not None:
                v = ey["gdp_crore"]                                   # the closed year
            elif pl is not None and pl.year == int(label[:4]):
                v = float(np.asarray(pl.Y).sum())                      # the planned year
        if isinstance(v, bool) or v is None or (isinstance(v, float) and math.isnan(v)):
            v = None
        out[name] = None if v is None else float(v)
    return out


def run_arm(task: tuple) -> dict:
    """One run: (from dir, steer file, seed, end, runs root, override or None). Top level, for a fresh worker process."""
    from_dir, steer_file, seed, end, root, override = task
    os.environ["KSIM_RUNS"] = str(root)
    from . import runner as R
    from . import steer as S
    from .canon import CanonSource
    from .. import paths
    for ov in override or ():                         # a list of (params file, mapping)
        _install_override(*ov)
    pub: dict[str, str] = {}
    orig_merge = R._merge_result_into_record

    def merge(res, record, top, mode, engine_key):
        if mode != "shadow":
            for k in res.indicators:
                pub.setdefault(k, engine_key)
        return orig_merge(res, record, top, mode, engine_key)

    R._merge_result_into_record = merge
    st = S.load_file(Path(steer_file))
    st["start_from"] = str(from_dir)
    w = S.load_world(st, seed, runs_root=paths.RUNS)
    start = S.first_label(w)
    vals: dict[str, dict] = {}
    orig_step = R.step_month

    def step(world, tick, *a, **k):
        rec = orig_step(world, tick, *a, **k)
        vals[tick.label] = _month_values(world, tick.label, world.history[tick.label])
        return rec

    R.step_month = step
    R.run(w, start, end, canon_source=CanonSource(runs_root=paths.RUNS))
    return {"seed": seed, "vals": vals, "pub": pub, "halt": w.halt}


def summarise(res: dict, first: str, last: str) -> dict:
    out = {}
    for name, kind, _src, _eng in HEADLINE:
        series = [v[name] for l, v in sorted(res["vals"].items()) if first <= l <= last and v.get(name) is not None]
        if not series:
            out[name] = None
        elif kind == "flow":
            out[name] = float(sum(series))
        else:
            out[name] = float(series[-1])
    return out


def impact(from_dir: Path, first: str, last: str, seeds: int, steer_file: Path, override=None, root: Path | None = None,
           procs: int | None = None, seed0: int | None = None) -> dict:
    """Baseline and changed arm over the same seeds (override None: both arms are the baseline, so every difference is 0)."""
    from .. import paths
    from . import steer as S
    root = Path(root) if root is not None else paths.RUNS
    canon = S.load_file(Path(steer_file))["seeds"]["canon"] if seed0 is None else seed0
    seed_list = [canon + i for i in range(seeds)]
    if override is not None and override and not isinstance(override[0], tuple):
        override = [override]                           # one (file, mapping) pair
    tasks = [(str(from_dir), str(steer_file), s, last, str(root), ov) for ov in (None, override) for s in seed_list]
    procs = procs if procs is not None else max(1, min(len(tasks), (os.cpu_count() or 2) - 1))
    if procs <= 1:
        results = [run_arm(t) for t in tasks]
    else:
        with ProcessPoolExecutor(max_workers=procs, max_tasks_per_child=1) as ex:
            results = list(ex.map(run_arm, tasks))
    base, chg = results[:seeds], results[seeds:]
    pub: dict[str, str] = {}
    for r in results:
        pub.update(r["pub"])
    sb, sc = [summarise(r, first, last) for r in base], [summarise(r, first, last) for r in chg]
    rows = []
    for name, kind, src, eng in HEADLINE:
        engine = eng or (pub.get(src[4:], "?") if src.startswith("ind:") else "?")
        b, c = [s[name] for s in sb], [s[name] for s in sc]
        if any(x is None for x in b + c):
            rows.append({"name": name, "kind": kind, "engine": engine, "base": None, "diff": None, "sd": None})
            continue
        d = np.array(c) - np.array(b)
        rows.append({"name": name, "kind": kind, "engine": engine, "base": float(np.mean(b)), "diff": float(d.mean()),
                     "sd": float(d.std(ddof=1)) if len(d) > 1 else 0.0})
    return {"first": first, "last": last, "seeds": seed_list, "rows": rows, "halts": [r["halt"] for r in results if r["halt"]]}


def report(res: dict, title: str = "") -> str:
    lines = [f"impact {title}: {res['first']}..{res['last']}, seeds {res['seeds'][0]}..{res['seeds'][-1]} ({len(res['seeds'])})",
             f"{'engine':10s} {'indicator':24s} {'kind':5s} {'baseline':>14s} {'mean diff':>14s} {'sd of diff':>12s} {'diff/sd':>8s}"]
    for r in sorted(res["rows"], key=lambda r: (r["engine"], r["name"])):
        if r["base"] is None:
            lines.append(f"{r['engine']:10s} {r['name']:24s} {r['kind']:5s} {'not published in the span':>14s}")
            continue
        if r["diff"] == 0 and r["sd"] == 0:
            ratio = ""
        elif r["sd"] == 0:
            ratio = "inf"
        else:
            ratio = f"{r['diff'] / r['sd']:.2f}"
        lines.append(f"{r['engine']:10s} {r['name']:24s} {r['kind']:5s} {r['base']:14.4f} {r['diff']:14.6f} {r['sd']:12.6f} {ratio:>8s}")
    if res["halts"]:
        lines.append(f"halts: {res['halts'][:2]}")
    return "\n".join(lines)
