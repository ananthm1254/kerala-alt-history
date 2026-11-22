"""Run Core v3 by hand and print a yearly table (collab/core-v3/HOW-TO-RUN.md).

From sim/, with PYTHONPATH=. :
  python tools/v3_run.py                                   default run, 10 years from the 1961-12 cut
  python tools/v3_run.py --years 5 --shocks --seed 7       one ensemble draw (shocks on)
  python tools/v3_run.py --set fx.border_mult=1.2@1963-07  a lever change from a month (repeatable)
  python tools/v3_run.py --set "growth.eps_world=[0,0,0,0,0,0,0,0,0,0,0,0,0]"   list values in YAML form (from the cut)
  python tools/v3_run.py --steer my_steer.yaml             a steering file: set_param: [{set_param, value, from}]
  python tools/v3_run.py --compare --set fx.border_mult=1.2@1963-07   the default run beside the changed run
  python tools/v3_run.py --find border                     search levers by name or note
  python tools/v3_run.py --show fx.border_mult             one lever: value, dated changes, note
  python tools/v3_run.py --politics                        also run politics, the legislature and government (slower)
"""
from __future__ import annotations

import argparse
import sys

import numpy as np
import yaml

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def parse_set(s: str, cut: str):
    name, rest = s.split("=", 1)
    val, _, frm = rest.partition("@")
    return name.strip(), yaml.safe_load(val), (frm.strip() or cut)


def levers_for(args) -> Levers:
    lv = Levers.load()
    for s in args.set or []:
        k, v, f = parse_set(s, args.cut)
        if k not in lv.t:
            sys.exit(f"unknown lever {k!r}: try --find")
        lv.set(k, v, f)
    if args.steer:
        d = yaml.safe_load(open(args.steer, encoding="utf-8")) or {}
        for x in (d.get("set_param") or []) + [x for x in (d.get("directives") or []) if "set_param" in x]:
            lv.set(x["set_param"], x["value"], str(x.get("from", args.cut)))
    return lv


def run(args, lv) -> dict:
    sim = build(levers=lv, seed=args.seed, shocks=args.shocks, politics=args.politics, legislature=args.politics, government=args.politics)
    acc = {}
    for _ in range(12 * args.years):
        r = sim.step()
        m, y = sim.m, sim.state.label[:4]
        a = acc.setdefault(y, dict(q=0.0, pop=0.0, u=0.0, n=0, X=0.0, M=0.0, plan=0.0, I=0.0))
        a["q"] += float(np.asarray(m["q"], float).sum()); a["pop"] += float(r["pop"]); a["u"] += float(r["unemployment"]); a["n"] += 1
        a["X"] += r["X"]; a["M"] += r["M"]; a["plan"] += float(m["Plan"]); a["I"] += float(m.get("I_real", 0.0))
        a.update(cpi=float(r["cpi"]), cover=float(r["cover"]), res=float(r.get("reserves", 0.0)), E=float(m["E"]))
        if args.politics and sim.state.label[5:7] == "12" and getattr(sim, "legislature", None) is not None:
            a["seats"] = dict(getattr(sim.legislature, "seats", {}) or {})
    return acc


def table(acc: dict) -> list[str]:
    out = ["year  growth%  perhead%  unemp%   I/Q    exports  imports  cover  reserves  Plan/mo   CPI    E"]
    prev = None
    for y, a in acc.items():
        n, Q = a["n"], a["q"]
        pc = Q / (a["pop"] / n)
        g = "    -        -   " if prev is None else f"{100*(Q/prev[0]-1):+7.1f}  {100*(pc/prev[1]-1):+7.1f} "
        out.append(f"{y}  {g} {100*a['u']/n:6.1f}  {a['I']/Q:6.3f}  {a['X']:7.0f}  {a['M']:7.0f}  {a['cover']:+5.2f}  {a['res']:8.0f}  {a['plan']/n:7.0f}  {a['cpi']:5.0f}  {a['E']:.2f}")
        prev = (Q, pc)
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--years", type=int, default=10)
    p.add_argument("--seed", type=int, default=1962)
    p.add_argument("--shocks", action="store_true")
    p.add_argument("--politics", action="store_true")
    p.add_argument("--cut", default="1961-12")
    p.add_argument("--set", action="append", help="lever=value[@YYYY-MM]")
    p.add_argument("--steer")
    p.add_argument("--compare", action="store_true")
    p.add_argument("--find")
    p.add_argument("--show")
    a = p.parse_args()
    if a.find or a.show:
        lv = Levers.load()
        for k, v in lv.t.items():
            if (a.show and k == a.show) or (a.find and (a.find.lower() in k.lower() or a.find.lower() in str(v.get("note", "")).lower())):
                print(f"{k} = {v['value']}  [{v.get('unit', '')}, {v['tier']}]")
                for c in v["changes"]:
                    print(f"    from {c['from']}: {c['value']}")
                if a.show:
                    print("   ", v.get("note", ""))
        return
    if a.compare:
        base = run(a, Levers.load())
        print("DEFAULT"); print("\n".join(table(base)))
        print("\nCHANGED"); print("\n".join(table(run(a, levers_for(a)))))
    else:
        print("\n".join(table(run(a, levers_for(a)))))


if __name__ == "__main__":
    main()
