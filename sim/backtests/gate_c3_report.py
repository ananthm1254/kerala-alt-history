"""Digest of a gate C ensemble (T-0076 item 6): choices and bills per year, the top chosen entries with their share of seeds and modal year, the
plausibility check (a late-ladder entry chosen before its precondition holds; an entry chosen whose premise param is unset), salience by issue and year.
Run from sim/: `python -m backtests.gate_c3_report runs/_gate_c3` (reads summary.json, chosen.json; prints Markdown).
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

from kerala_sim.world.catalogue import Catalogue, when_names


def main(d: str) -> str:
    d = Path(d)
    summ = json.loads((d / "summary.json").read_text(encoding="utf-8"))
    chosen = json.loads((d / "chosen.json").read_text(encoding="utf-8"))
    cat = Catalogue.load()
    n = len(chosen)
    out = [f"# Gate C attempt 2 digest ({n} seeds, 1952-01..1956-12)", "", "| Year | Executive mean (range) | Bills mean (range) | Acts passed | Deficit Rs lakh |", "|---|---|---|---|---|"]
    for y, v in summ["years"].items():
        e, b = v["executive"], v["bills_introduced"]
        out.append(f"| {y} | {e['mean']} ({e['min']}-{e['max']}) | {b['mean']} ({b['min']}-{b['max']}) | {v['acts_passed']['mean']} | {v['deficit_lakh_mean']} |")
    out += ["", f"Overall: executive {summ['executive_per_year_overall']} a year, bills {summ['bills_per_year_overall']} a year.", "", "## Salience by issue (mean over seeds and months)", ""]
    issues = sorted({i for v in summ["years"].values() for i in v.get("salience_mean", {})})
    out += ["| Year | " + " | ".join(issues) + " |", "|---|" + "---|" * len(issues)]
    for y, v in summ["years"].items():
        out.append(f"| {y} | " + " | ".join(str(v.get("salience_mean", {}).get(i, "")) for i in issues) + " |")
    seeds_by_id, years_by_id = collections.defaultdict(set), collections.defaultdict(list)
    for r in chosen:
        for c in r["chosen"]:
            seeds_by_id[c["id"]].add(r["seed"])
            years_by_id[c["id"]].append(int(c["label"][:4]))
    out += ["", "## Top chosen entries (share of seeds; modal year)", "", "| Entry | Pass | Share of seeds | Modal year |", "|---|---|---:|---:|"]
    top = sorted(seeds_by_id, key=lambda i: (-len(seeds_by_id[i]), i))
    for i in [t for t in top if not t.startswith("family.disaster")][:10]:
        yr = collections.Counter(years_by_id[i]).most_common(1)[0][0]
        e = cat.by_id.get(i, {})
        out.append(f"| {i} | {'bill' if e.get('kind') == 'act' else 'executive'} | {len(seeds_by_id[i]) / n:.2f} | {yr} |")
    out += ["", "## Plausibility", ""]
    unset = [i for i in seeds_by_id if any(nm.startswith("param.") for nm in when_names((cat.by_id.get(i, {}).get("available") or {}).get("when") or ""))]
    late = [i for i in seeds_by_id if (cat.by_id.get(i, {}).get("origin") in ("transplant", "mirror")) and not (cat.by_id.get(i, {}).get("available") or {}).get("when")
            and not (cat.by_id.get(i, {}).get("available") or {}).get("requires")]
    out.append(f"- Entries chosen whose premise param is unset in canon (must be none): {sorted(unset) or 'none'}.")
    out.append(f"- Transplant or mirror entries chosen with no precondition at all (must be none): {sorted(late) or 'none'}.")
    out.append(f"- Every chosen transplant or mirror entry, by share of seeds: " + "; ".join(f"{i} {len(seeds_by_id[i]) / n:.2f}" for i in top if cat.by_id.get(i, {}).get("origin") in ("transplant", "mirror")))
    out += ["", "## Platforms and the 1956 election", "", "```", json.dumps(summ.get("platforms"), indent=1), "```", "", "```", json.dumps(summ.get("election_1956"), indent=1), "```"]
    return "\n".join(out)


if __name__ == "__main__":
    t = main(sys.argv[1])
    Path(sys.argv[1], "digest.md").write_text(t, encoding="utf-8")
    print(t)
