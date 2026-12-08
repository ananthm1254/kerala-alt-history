"""Pre-flight audit of the dated levers due in a year, so no pre-dated change fires unasked (read only).

    python tools/audit_year_levers.py 1965                 # the year and next January, on the approved 1964-12 lever table
    python tools/audit_year_levers.py 1965 --run RUN       # on a run's latest snapshot instead
    python tools/audit_year_levers.py 1965 --strict-b3     # exit 2 while a Kingdom policy decision is unreviewed

Sources: the pickled sim's lever table (what the engine will run: it keeps the steers' holds), else sim/policy/params/core_v3*.yaml;
the Rust engine's config/kerala_full/policy_levers.toml. Buckets (user 2026-12-07: no automatic Kingdom decisions, builds B3):
  exogenous    India, aid, foreign investors, the weather and crop records: may fire on its own
  kingdom      any other policy-tier lever: HOLD or USER DECISION
  calibration  tier calibration
A kingdom row is reviewed when a steer has a set_param at the same lever and month, or the change leaves the value as it was.
"""
from __future__ import annotations

import argparse
import pickle
import sys
import tomllib
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "sim" / "runs"
RUST_TOML = ROOT / "rust" / "kerala_econ" / "config" / "kerala_full" / "policy_levers.toml"

EXOGENOUS = ("worldev.", "world.", "india.", "aid.", "fdi.", "rice.crop_real", "rice.supply_factor", "rice.allotment", "diffusion.avail",
             "hyv.", "infra.irr_ref", "env.bund_ref", "foodp.", "ration.wheat_allot", "credit.proj.share", "gulf.", "oil.")
KINGDOM_FDI = ("fdi.ftz", "fdi.hol", "fdi.tax_holiday")          # the Kingdom's own choices inside an exogenous family
LABEL = {"exogenous": "exogenous", "kingdom": "KINGDOM (hold / user)", "calibration": "calibration"}


def classify(name: str, tier: str | None) -> str:
    if tier == "calibration":
        return "calibration"
    if name.startswith(EXOGENOUS) and not name.startswith(KINGDOM_FDI):
        return "exogenous"
    return "kingdom"


def _sim_paths() -> None:
    for p in (ROOT / "sim", ROOT / "rust" / "kerala_econ" / "target" / "pymodule"):
        if str(p) not in sys.path:
            sys.path.append(str(p))


def yaml_table() -> dict:
    _sim_paths()
    from kerala_sim.core_v3.levers import Levers
    return Levers.load().t


def find_pickle(year: int, run_dir: Path | None) -> Path | None:
    """A run's latest snapshot, else the latest approved December before `year`."""
    if run_dir is not None:
        d = Path(run_dir) if Path(run_dir).exists() else RUNS / str(run_dir)
        if (d / "sim.pkl").is_file():
            return d / "sim.pkl"
        snaps = sorted((d / "snapshots").glob("*/sim.pkl"))
        if not snaps:
            raise SystemExit(f"no pickle under {d}")
        return snaps[-1]
    c = sorted(p for p in (RUNS / "v3-approved").glob("*-12/sim.pkl") if p.parent.name[:4].isdigit() and int(p.parent.name[:4]) < year)
    return c[-1] if c else None


def steer_settled() -> dict:
    """(lever, 'YYYY-MM') -> (steer file name, value) for every set_param of every steer."""
    out: dict = {}
    for p in sorted((ROOT / "sim" / "steer").glob("[0-9][0-9][0-9][0-9].yaml")):
        for d in (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("directives") or []:
            if d.get("set_param") and d.get("from"):
                out[(d["set_param"], str(d["from"])[:7])] = (p.name, d.get("value"))
    return out


def short(v, n: int = 28) -> str:
    s = str(v).replace("\n", " ").replace("|", "/")
    return s if len(s) <= n else s[: n - 3] + "..."


def change_text(old, new) -> str:
    if isinstance(old, list) and isinstance(new, list) and len(old) == len(new) and len(str(old)) > 28:
        diff = [f"[{i}] {short(a, 14)} -> {short(b, 14)}" for i, (a, b) in enumerate(zip(old, new)) if a != b]
        return "; ".join(diff[:4]) or "unchanged list"
    return f"{short(old)} -> {short(new)}"


def audit_year_levers(year: int, run_dir: Path | None = None, use_pickle: bool = True) -> list[dict]:
    """Every dated change from YYYY-01 to (YYYY+1)-01, sorted by month."""
    lo, hi = f"{year}-01", f"{year + 1}-01"
    table = dict(fresh := yaml_table())
    pkl = find_pickle(year, run_dir) if use_pickle else None
    src = "yaml"
    pickled: set = set()
    if pkl is not None:
        _sim_paths()
        with pkl.open("rb") as f:
            lv = pickle.load(f).levers.t
        table.update(lv)                                   # existing levers keep the pickle's changes (year.sync_levers)
        pickled = set(lv)
        src = f"pickle {pkl.parent.name}"
    toml = tomllib.loads(RUST_TOML.read_text(encoding="utf-8")).get("levers", {}) if RUST_TOML.is_file() else {}
    entries = [(k, v, src if k in pickled else "yaml", v.get("tier")) for k, v in table.items()]
    entries += [(k, {"value": v.get("default"), "changes": v.get("changes") or []}, "rust toml", v.get("tier")) for k, v in toml.items()]
    # a yaml change the pickled table does not carry will not fire: report it apart
    for k in pickled & set(fresh):
        have = {str(c["from"]) for c in table[k]["changes"]}
        extra = [c for c in fresh[k]["changes"] if str(c["from"]) not in have]
        if extra:
            entries.append((k, {"value": table[k]["value"], "changes": extra, "note": table[k].get("note", "")},
                            "yaml only (not in the pickled table: will not fire)", table[k].get("tier")))
    settled = steer_settled()
    rows: list = []
    for k, v, source, tier in entries:
        prev = v.get("value")
        for c in sorted(v.get("changes") or [], key=lambda c: str(c["from"])):
            m, new = str(c["from"])[:7], c["value"]
            held = bool(c.get("held"))
            if lo <= m <= hi:
                bucket = classify(k, tier)
                st = settled.get((k, m))
                if st:
                    new, status = st[1] if st[1] is not None else new, f"set in steer {st[0]}"
                elif held:
                    status = "OPEN"
                elif new == prev:
                    status = "no change"
                elif "will not fire" in source:
                    status = "inert"
                else:
                    status = "OPEN" if bucket == "kingdom" else "fires"
                rows.append({"month": m, "lever": k, "old": prev, "new": new, "bucket": bucket, "status": status, "source": source,
                             "note": str(v.get("note", ""))})
            if not held:
                prev = new
    return sorted(rows, key=lambda r: (r["month"], r["bucket"] != "kingdom", r["lever"]))


def unreviewed(rows: list[dict]) -> list[dict]:
    return [r for r in rows if r["bucket"] == "kingdom" and r["status"] == "OPEN"]


def markdown(rows: list[dict], note_chars: int = 70) -> str:
    out = ["| month | lever | old -> new | bucket | source/note |", "|---|---|---|---|---|"]
    for r in rows:
        note = f"{r['status']}; {r['source']}" + (f"; {short(r['note'], note_chars)}" if note_chars and r["note"] else "")
        out.append(f"| {r['month']} | `{r['lever']}` | {change_text(r['old'], r['new'])} | {LABEL[r['bucket']]} | {note} |")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("year", type=int)
    ap.add_argument("--run", help="run id or path: use its latest snapshot's lever table")
    ap.add_argument("--strict-b3", action="store_true", help="exit 2 if a Kingdom policy decision is unreviewed")
    ap.add_argument("--notes", type=int, default=70, help="characters of the lever note (0: none)")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    rows = audit_year_levers(a.year, a.run)
    open_ = unreviewed(rows)
    print(f"Dated levers {a.year}-01 to {a.year + 1}-01: {len(rows)} changes, {len(open_)} unreviewed Kingdom decisions\n")
    print(markdown(rows, a.notes) if rows else "_(none)_")
    sys.exit(2 if a.strict_b3 and open_ else 0)


if __name__ == "__main__":
    main()
