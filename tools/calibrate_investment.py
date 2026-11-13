"""D16 4.1 (T-0113): the one calibration of the investment register's level. Runs 1956-01 to 1957-12 from the approved 1955 World (seed 1956, test steering file) with phase 5 in
shadow and finds the factor on the two residual rows (small enterprise, housing) that makes the year 1957 register total the plan's investment (`econ.year investment_share` x
output). Writes `phase5.residual_scale` into sim/params/phase567.yaml. Run once; the value is then fixed (A-IN-4b). Use --dry to print only.

    python tools/calibrate_investment.py [--dry] [--seed 1956]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sim"))


def measure(seed: int, scale: float = 1.0) -> dict:
    from kerala_sim import paths
    from kerala_sim.world import impact as I, runner as R, steer as S
    from kerala_sim.world.canon import CanonSource
    from kerala_sim import yamlcache
    yamlcache.clear()                                                  # the override is read through Path.read_text; a cached parse would hide it
    I._install_override("phase567.yaml", {"phase5": {"residual_scale": scale, "live_from": 9999}})
    st = S.load_file(paths.SIM / "tests" / "fixtures" / "steer-1956-test.yaml")
    st["start_from"] = str(paths.RUNS / "world-1955-01_1955-12-steer-s1955" / "world_approved")
    w = S.load_world(st, seed, runs_root=paths.RUNS)
    R.run(w, S.first_label(w), "1957-12", canon_source=CanonSource(runs_root=paths.RUNS))
    s = w.state
    iv = s["investment"]["year"]
    ey = s["econ"]["year"]
    plan_I = float(ey["investment_share"]) * float(ey["gdp_crore"]) * 100.0
    fixed = sum(v for k, v in iv["by_investor"].items() if k not in ("small_enterprise", "housing"))
    resid = sum(iv["by_investor"].get(k, 0.0) for k in ("small_enterprise", "housing"))
    return {"machinery_import_lakh": float(iv["by_goods"].get("machinery_import", 0.0)), "plan_I_lakh": plan_I, "fixed_lakh": fixed, "residual_lakh": resid, "scale": (plan_I - fixed) / resid, "by_investor": iv["by_investor"]}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--seed", type=int, default=1956)
    a = ap.parse_args()
    m = measure(a.seed)
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in m.items()})
    if a.dry:
        return
    m2 = measure(a.seed, m["scale"])                                          # second pass at the calibrated scale: the machinery imports follow the register (A-IN-8)
    import yaml
    content = float(yaml.safe_load(open(ROOT / "sim" / "params" / "imports_by_good.yaml", encoding="utf-8").read())["content"]["machinery"])
    mscale = content * m2["plan_I_lakh"] / m2["machinery_import_lakh"]
    print({"total_at_scale": round(m2["fixed_lakh"] + m2["residual_lakh"], 1), "plan_I_lakh": round(m2["plan_I_lakh"], 1), "machinery_import_lakh": round(m2["machinery_import_lakh"], 1), "machinery_scale": round(mscale, 4)})
    p = ROOT / "sim" / "params" / "phase567.yaml"
    txt = open(p, encoding="utf-8").read()                       # not Path.read_text: the override installed by measure() would hand back the merged, comment-less dump
    new, n = re.subn(r"(\n  residual_scale: )[0-9.]+", lambda mo: f"{mo.group(1)}{m['scale']:.4f}", txt, count=1)
    assert n == 1
    new, n = re.subn(r"(machinery_scale: )[0-9.]+", lambda mo: f"{mo.group(1)}{mscale:.4f}", new, count=1)
    assert n == 1
    open(p, "w", encoding="utf-8", newline="").write(new)
    print(f"residual_scale = {m['scale']:.4f} written to {p}")


if __name__ == "__main__":
    main()
