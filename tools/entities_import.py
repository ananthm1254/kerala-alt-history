"""Fill the named-entity registry from what exists (T-0106, D14 step 1) and report.

  python tools/entities_import.py --world RUN_OR_WORLD_FOLDER [--out SCRATCH_FOLDER] [--save]

Takes the politicians roster of the World folder (politics/politicians.csv) when it has one, else state/politicians.csv;
imports every source (kerala_sim/world/entities_import.py); checks the registry; prints counts by kind and tier and the
keys that did not resolve. With --save writes entities/<kind>.jsonl into --out (never into an approved run).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sim"))
from kerala_sim.world import entities as E          # noqa: E402
from kerala_sim.world.entities_import import Importer   # noqa: E402


def build(world_folder: Path | None) -> tuple[Importer, dict]:
    roster = None
    if world_folder is not None:
        for cand in (world_folder / "world_approved", world_folder):
            if (cand / "politics" / "politicians.csv").is_file():
                roster = cand / "politics" / "politicians.csv"
                break
    imp = Importer()
    counts = imp.import_all(roster)
    return imp, counts


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--world", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--save", action="store_true")
    a = ap.parse_args(argv)
    imp, counts = build(Path(a.world) if a.world else None)
    reg = imp.reg
    print("imported rows:", counts)
    for kind, c in reg.counts().items():
        print(f"{kind:12s} all {c['all']:4d}  A {c['A']:3d}  B {c['B']:4d}  C {c['C']:4d}")
    print("total", len(reg))
    findings = E.check_registry(reg, imp.notes["expect_keys"])
    print("check findings:", len(findings))
    for f in findings[:15]:
        print(" ", f["id"], f["message"])
    print("created from a source (not in roster):", len(imp.notes["created_from_source"]))
    print("name clashes:", imp.notes["name_clash"][:5], " vacant party heads:", imp.notes.get("vacant_head"))
    if a.save:
        if not a.out:
            raise SystemExit("--save needs --out (a scratch folder)")
        reg.save(Path(a.out))
        print("saved to", a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
