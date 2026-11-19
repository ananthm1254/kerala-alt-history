"""Every lagged channel a link reads is declared (2026-11-19). A link reads `world.lag[path]` (the A-LK-0 pattern: `<engine>.read(world,
label, link, path)` or `getattr(world, "lag", {}).get(path)`); the World fills the lag store only for paths some engine declares as
`~path` in its `reads` (World.snapshot_lag). An undeclared path leaves the store empty and the link silently does nothing: that was
abroad.links.remittance (econ_m) and distribution.links.ration_qty (agriculture) until 2026-11-19."""
from __future__ import annotations

import importlib
import re
from pathlib import Path

import yaml

from kerala_sim import paths

PKG = paths.SIM / "kerala_sim"
PATTERNS = (
    re.compile(r'\.read\(world,[^,]+,\s*"(\w+)",\s*"([\w.]+)"\)'),
    re.compile(r'lag", \{\}\)\.get\("([\w.]+)"\)'),
    re.compile(r'\.lag\.get\("([\w.]+)"\)'),
    re.compile(r'\b(?:links|fl|fin_links|_lk|lk)\.read\(world, "~?([\w.]+)"'),   # links.read / fin_links.read: the path first
)


def _declared() -> set[str]:
    out: set[str] = set()
    for e in yaml.safe_load((paths.SIM / "params" / "engines.yaml").read_text(encoding="utf-8")):
        cls = getattr(importlib.import_module(e["module"]), e["class"])
        out |= {r[1:] for r in (getattr(cls, "reads", ()) or ()) if r.startswith("~")}
    return out


def _lag_reads() -> list[tuple[str, str]]:
    hits = []
    for p in PKG.rglob("*.py"):
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for pat in PATTERNS:
                for m in pat.finditer(line):
                    hits.append((m.groups()[-1], f"{p.relative_to(paths.SIM)}:{i}"))
    return hits


def test_the_scan_finds_the_link_reads():
    found = {path for path, _ in _lag_reads()}
    assert {"abroad.month", "distribution.pds", "infra.power", "land.month", "prod.dist", "finance.rbk"} <= found


def test_every_lagged_link_read_is_declared():
    declared = _declared()
    missing = sorted({(path, where) for path, where in _lag_reads() if path not in declared})
    assert not missing, f"lagged reads no engine declares as ~path (the link would read nothing): {missing}"


# ------------------------------------------------------------------------------------------------ D42 O10: reach-arounds (2026-11-20)
# An engine's literal reads of ANOTHER engine's channels must be declared in its own `reads` (the loaded instance's, so reads added at
# run time count): `world.get("x.y")` / `_get(world, "x.y")` same-month as `x.y`, `world.get("~x.y")` and `world.lag.get("x.y")` as `~x.y`.
# A same-month read is an order edge (world/order.py), so an undeclared one works only by phase order. `world.state.get("x")` and
# `world.state["x"]` reach into another engine's state and are never declared: each is listed below with its reason. A new reach-around
# fails this test until it is declared or listed.
REACH = (
    ("get", re.compile(r'\bworld\.get\(\s*"(~?[\w.]+)"')),
    ("get", re.compile(r'\b_get\(\s*world,\s*"(~?[\w.]+)"')),
    ("get", re.compile(r'\bself\._get(?:_lag)?\(\s*world,\s*"(~?[\w.]+)"')),
    ("state", re.compile(r'\bworld\.state\.get\(\s*"(\w+)"')),
    ("state", re.compile(r'\bworld\.state\[\s*"(\w+)"')),
    ("lag", re.compile(r'\bworld\.lag\.get\(\s*"([\w.]+)"')),
    ("lag", re.compile(r'getattr\(world, "lag", \{\}\)\.get\(\s*"([\w.]+)"')),
)
_FIN = "finance (K3) builds its opening and its monthly views from other engines' state; it runs in the close phase after all of them, shadow to 1958, native from 1959 (D42 O10: declare when its links go live)"
ALLOWED = {
    ("actors", "state", "firms_agent"): "actors reads the firms' agent's state for the business lobby (deliberate; actors runs after firms_agent)",
    ("actors", "state", "development"): "actors reads development's project state for contractors (deliberate)",
    ("actors", "state", "builds"): "actors reads the builds register for its owners (deliberate)",
    ("actors", "state", "negotiations"): "actors reads the open negotiations (deliberate)",
    ("capacity_state", "same", "payroll.year"): "reads payroll.year as last month's: payroll runs later in the same phase; declaring it would reorder the engines and change the approved run",
    ("finance", "state", "drivers"): _FIN, ("finance", "state", "exchanges"): _FIN, ("finance", "state", "commodities"): _FIN,
    ("finance", "state", "accounts"): _FIN, ("finance", "state", "households"): _FIN, ("finance", "state", "society"): _FIN,
    ("finance", "state", "money"): _FIN, ("finance", "state", "rbk"): _FIN, ("finance", "state", "government"): _FIN,
    ("finance", "state", "foreign"): _FIN,
    ("households", "state", "money"): "money.credit through world.state (households declares money.credit; money runs earlier)",
    ("ledger", "same", "econ.year"): "the ledger's owner audit (audit_read): report-only, reads real then shadow state after the month",
    ("ledger", "same", "rbk.sheet"): "the ledger's owner audit (audit_read)",
    ("ledger", "same", "money.month"): "the ledger's owner audit (audit_read)",
    ("ledger", "same", "commodities.month"): "the ledger's owner audit (audit_read)",
}


def _instances() -> dict:
    from kerala_sim.world.runner import make_world
    out: dict = {}
    for e in make_world(seed=1).engines:
        m = out.setdefault(type(e).__module__, {"reads": set(), "keys": set()})
        m["reads"] |= set(getattr(e, "reads", ()) or ())
        m["keys"].add(e.key)
    return out


def _reach_arounds() -> list[tuple[str, str, str, str]]:
    hits = []
    for mod, m in _instances().items():
        f = paths.SIM / (mod.replace(".", "/") + ".py")
        if not f.is_file():
            continue
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            for kind, pat in REACH:
                for g in pat.finditer(line):
                    p = ("~" + g.group(1)) if kind == "lag" else g.group(1)
                    c = p.lstrip("~")
                    if c.split(".")[0] in m["keys"]:
                        continue                                        # its own channels
                    if kind == "state":
                        hits.append((mod.rsplit(".", 1)[-1], "state", c, f"{f.name}:{i}"))
                        continue
                    lagged = p.startswith("~")
                    ch = ".".join(c.split(".")[:2])
                    if ("~" if lagged else "") + ch in m["reads"] or p in m["reads"]:
                        continue
                    hits.append((mod.rsplit(".", 1)[-1], "lag" if lagged else "same", ch, f"{f.name}:{i}"))
    return hits


def test_reach_arounds_are_declared_or_listed():
    hits = _reach_arounds()
    bad = sorted({h for h in hits if h[:3] not in ALLOWED})
    assert not bad, f"undeclared reads of other engines' channels (declare them in `reads`, or list them in ALLOWED with a reason): {bad}"
    stale = sorted(set(ALLOWED) - {h[:3] for h in hits})
    assert not stale, f"ALLOWED entries no longer found in the code (remove them): {stale}"


def test_the_reach_scan_sees_a_known_reach_around():
    assert any(h[:3] == ("households", "state", "money") for h in _reach_arounds())
