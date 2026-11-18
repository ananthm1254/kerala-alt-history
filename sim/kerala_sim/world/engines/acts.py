"""The acts engine (D28, packet P1 of D27): every enactment's effects carried out on the dates they come into force.

Handles `bill_introduced` (files build requests), `act_passed` (the Legislature) and `policy_adopted` (the government: executive measures,
money measures, institutions, programmes). From `acts.contract_from` (1959-01) each enactment is put on the register with its
commencement and its effects (acts_contract.effects_of, merged from policy/catalogue/_effects.yaml), and each month the engine carries out
the effects that are due:

  set_param    a dated change of a lever in the params engine's tree, by act:<id> or policy:<id> (instrument items stay the params engine's)
  switch       <link>.live_from set to the effect's year from its month (A-AC-2)
  institution  a body on the register; its budget head goes to econ's ledger (acts.ledger) from the next planned year (A-AC-3)
  programme    as institution, spending built up linearly over build_up_years (A-AC-4); `drives` ramps a read lever in yearly steps
  build        a guard: while the build is open (policy/builds.yaml) a non-autonomous run halts at commencement; an autonomous run skips
               every effect of the entry not marked `independent` and logs a draw (A-AC-5)

Entries the approved World has in force as paper (since_in_force) act from the month the user sets acts.catch_up.<id> to 1 (P1-U2).
Runs in the exo phase after `params`, so the same month's engines see its changes. Off before 1959 (params/world_modes.yaml).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from .. import acts_contract as ac
from ..contract import BaseEngine, Result, Tick

MN = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")


class Acts(BaseEngine):
    key = "acts"
    cadence = frozenset({"M"})
    phase = "exo"
    after = ("params",)
    reads = ()
    writes = ("acts.register", "acts.institutions", "acts.programmes", "acts.builds", "acts.ledger")
    handles = ("bill_introduced", "act_passed", "policy_adopted")

    def __init__(self) -> None:
        self.register: list[dict] = []          # one record per enactment (or catch-up)
        self.requests: dict[str, list[str]] = {}  # build id -> enactment ids waiting on it
        self.bodies: list[dict] = []            # institutions and programmes in force
        self.catch_done: list[str] = []
        self._cat = None

    # ------------------------------------------------------------------ helpers
    def _catalogue(self):
        if self._cat is None:
            from ..catalogue import Catalogue
            self._cat = Catalogue.load()
        return self._cat

    @staticmethod
    def _tree(world):
        return getattr(world.by_key.get("params"), "tree", None)

    def _contract_from(self, world) -> str:
        tree = self._tree(world)
        if tree is not None and tree.has("acts.contract_from"):
            return str(tree.value("acts.contract_from", world.tick.label if world.tick else "1959-01"))
        return "1959-01"

    @staticmethod
    def _autonomous(world) -> bool:
        steer = getattr(world, "steer", None)
        if steer is not None:
            return bool((steer.get("autonomy") or {}).get("autonomous", False))
        from .politics import _load_adapters
        return bool(_load_adapters().get("politics", {}).get("autonomous", False))

    def _entry_for(self, event: dict) -> dict | None:
        """The entry an event enacts: inline `effects` (a pinned bill the user wrote) or the catalogue entry named by `policy`."""
        if event.get("effects"):
            return {"id": str(event.get("policy")), "title": event.get("title"), "effects": list(event["effects"]),
                    "commence": event.get("commence"), "new_params": list(event.get("new_params") or [])}
        pid = event.get("policy")
        if not pid or str(pid).startswith("budget:"):
            return None
        return self._catalogue().by_id.get(pid)

    def _schedule(self, entry: dict, label: str, by: str, kind: str) -> dict:
        effs = []
        for f in ac.effects_of(entry):
            if f.get("via") == "instrument" or f.get("type") == "budget_step":
                continue                       # the params engine and the budget pass carry these, as before P1
            due = ac.effect_label(label, entry.get("commence"), f.get("at"))
            effs.append({**f, "due": due, "state": "scheduled"})
        rec = {"id": entry["id"], "title": entry.get("title"), "by": by, "kind": kind, "handled": label,
               "commence": ac.effect_label(label, entry.get("commence")), "effects": effs,
               "new_params": [n for n in entry.get("new_params") or [] if isinstance(n, dict)],
               "cost": dict(entry.get("cost") or {}), "prior_cost": "cost" in (entry.get("prior_fields") or [])}
        self.register.append(rec)
        return rec

    # ------------------------------------------------------------------ events
    def handle(self, world, tick: Tick, event: dict, rng) -> Result:
        res = Result()
        if tick.label < self._contract_from(world):
            return res
        k = event.get("kind")
        entry = self._entry_for(event)
        if entry is None:
            return res
        if k == "bill_introduced":
            ob = ac.open_builds(entry)
            for b in ob:
                waiting = self.requests.setdefault(b, [])
                if entry["id"] not in waiting:
                    waiting.append(entry["id"])
            if ob:
                reg = ac.builds()
                txt = (f"Build request: the {entry.get('title') or entry['id']} needs "
                       + "; ".join(f"{b} ({reg[b]['title']}, {reg[b]['packet']})" for b in ob)
                       + f". If it passes, the run halts at its commencement until the build is done and tested (D28).")
                res.proposals.append({"engine": self.key, "kind": "build_request", "label": tick.label, "id": f"build-{entry['id']}",
                                      "policy": entry["id"], "builds": ob, "earliest": event.get("earliest"), "p": 1.0, "text": txt})
            return res
        by = ("act:" if k == "act_passed" else "policy:") + str(entry["id"])
        if any(r["by"] == by and r["handled"] == tick.label for r in self.register):
            return res                         # the same enactment handled twice in a month (a re-step after a load)
        self._schedule(entry, tick.label, by, k)
        return res

    # ------------------------------------------------------------------ the month
    def _catch_up(self, world, tick: Tick) -> None:
        tree = self._tree(world)
        if tree is None:
            return
        for e in self._catalogue().entries:
            if not e.get("since_in_force") or e["id"] in self.catch_done:
                continue
            path = f"acts.catch_up.{e['id']}"
            if tree.has(path) and float(tree.value(path, tick.label) or 0) > 0:
                self.catch_done.append(e["id"])
                self._schedule(e, tick.label, f"catchup:{e['id']}", "catch_up")

    def _apply_param(self, world, tick, rec, path, f, by) -> str:
        tree = self._tree(world)
        for n in rec.get("new_params") or []:
            if n.get("param") == path:
                tree.declare(path, unit=str(n.get("unit", "")), default=None, note=str(n.get("source", "")))
        if not tree.has(path):
            return "failed: unknown lever"
        cur = tree.value(path, tick.label)
        if "value" in f:
            value = f["value"]
        else:
            if not isinstance(cur, (int, float)) or isinstance(cur, bool):
                return "failed: delta on a value that is not a number"
            value = cur * (1.0 + float(f["delta"])) if f.get("relative") else cur + float(f["delta"])
        tree.set(path, tick.label, value, by)
        return "applied"

    def _apply(self, world, tick: Tick, rec: dict, f: dict, res: Result) -> str:
        t, by = f["type"], rec["by"]
        if t == "set_param":
            return self._apply_param(world, tick, rec, f["param"], f, by)
        if t == "switch":
            return self._apply_param(world, tick, rec, f"{f['link']}.live_from", {"value": int(tick.label[:4])}, by)
        if t in ("institution", "programme"):
            s, a, prior = ac.cost_of({"cost": rec.get("cost"), "prior_fields": ["cost"] if rec.get("prior_cost") else []}, f)
            first = tick.year if tick.month == 1 else tick.year + 1          # A-AC-3: econ plans each January
            body = {"type": t, "name": f["name"], "head": f["head"], "act": rec["id"], "by": by, "from": tick.label, "first_year": first,
                    "setup_lakh": s, "annual_lakh": a, "build_up_years": float(f.get("build_up_years", 1) or 1), "prior_cost": prior,
                    "posts": dict(f.get("posts") or {}), "drives": dict(f.get("drives") or {}) or None}
            if body["drives"]:
                tree = self._tree(world)
                body["drives"]["from"] = tree.value(body["drives"]["param"], tick.label)
            self.bodies.append(body)
            res.events.append({"date": f"1 {MN[tick.month]}", "y": tick.year, "m": tick.month, "day": 1, "iso": f"{tick.label}-01",
                               "period": tick.label, "section": "law", "run_id": getattr(world, "run_id", ""),
                               "marker": "S", "importance": "medium", "engine": self.key, "links": [],
                               "text": f"The {f['name']} is set up under the {rec.get('title') or rec['id']}"
                                       + (f" (Rs {a:g} lakh a year{', a placeholder cost' if prior else ''})" if a else "") + "."})
            return "applied"
        if t == "build":
            return "applied"                 # a guard: its check runs before any effect of the entry is applied
        return "failed: unknown type"

    def _drive(self, world, tick: Tick) -> None:
        """A programme's driven lever moves in yearly steps (each January from its first year) to its target at the end of the build-up."""
        if tick.month != 1:
            return
        tree = self._tree(world)
        for b in self.bodies:
            d = b.get("drives")
            if not d or tick.year < b["first_year"] or not isinstance(d.get("from"), (int, float)):
                continue
            share = min(1.0, (tick.year - b["first_year"] + 1) / b["build_up_years"])
            tree.set(d["param"], tick.label, float(d["from"]) + share * (float(d["to"]) - float(d["from"])), b["by"])

    def _ledger(self, tick: Tick) -> list[dict]:
        """Rows for econ's January plan: next year's (and, in January, this year's) spending of every body (A-AC-3, A-AC-4)."""
        years = [tick.year + 1] + ([tick.year] if tick.month == 1 else [])
        rows = []
        for b in self.bodies:
            for y in years:
                if y < b["first_year"]:
                    continue
                k = y - b["first_year"] + 1
                amt = b["annual_lakh"] * (min(1.0, k / b["build_up_years"]) if b["type"] == "programme" else 1.0)
                if y == b["first_year"]:
                    amt += b["setup_lakh"]
                if amt <= 0:
                    continue
                rows.append({"id": f"ACT-{_slug(b['act'])}-{_slug(b['head'])}-{y}", "year": y, "kind": "set_head", "head": b["head"],
                             "lakh": round(amt, 2), "rename_to": None, "title": f"{b['name']} ({b['type']})", "source": b["by"]})
        return rows

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        res = Result()
        if tick.label >= self._contract_from(world):
            self._catch_up(world, tick)
        reg = ac.builds()
        autonomous = self._autonomous(world)
        for rec in self.register:
            pending = [f for f in rec["effects"] if f["state"] in ("scheduled", "waiting for build") and f["due"] <= tick.label]
            if not pending:
                continue
            open_b = [f["id"] for f in rec["effects"] if f.get("type") == "build" and (reg.get(f["id"]) or {}).get("status") != "done"]
            for f in pending:
                if open_b and not f.get("independent"):
                    if autonomous:
                        f["state"] = "skipped: build open"
                        res.draws.append({"engine": self.key, "kind": "build_missing", "label": tick.label, "p": 1.0, "proposal": False,
                                          "what": rec["id"], "text": f"{rec['id']}: {f['type']} not carried out, build(s) {', '.join(open_b)} open (autonomous run, A-AC-5)"})
                        continue
                    f["state"] = "waiting for build"
                    if not getattr(world, "halt", None):
                        world.halt = {"label": tick.label, "engine": self.key,
                                      "reason": f"build needed: {rec.get('title') or rec['id']} commences in {tick.label} and needs "
                                                f"{', '.join(open_b)} (policy/builds.yaml); the run waits until the build is done and tested (D28)"}
                        res.proposals.append({"engine": self.key, "kind": "build_halt", "label": tick.label, "id": f"halt-{rec['id']}",
                                              "policy": rec["id"], "builds": open_b, "p": 1.0, "text": world.halt["reason"]})
                    continue
                try:
                    f["state"] = self._apply(world, tick, rec, f, res)
                except Exception as e:                       # a dated change that cannot act must not pass silently
                    f["state"] = f"failed: {e}"
                if f["state"] == "applied":
                    f["applied"] = tick.label
                else:
                    res.proposals.append({"engine": self.key, "kind": "effect_failed", "label": tick.label, "id": f"fail-{rec['id']}-{f['type']}",
                                          "p": 1.0, "text": f"{rec['id']}: effect {f['type']} failed ({f['state']})"})
        self._drive(world, tick)
        world.put("acts.register", [dict(r) for r in self.register], self.key)
        world.put("acts.institutions", [b for b in self.bodies if b["type"] == "institution"], self.key)
        world.put("acts.programmes", [b for b in self.bodies if b["type"] == "programme"], self.key)
        world.put("acts.builds", {b: {"title": reg[b]["title"], "packet": reg[b]["packet"], "status": reg[b].get("status"), "waiting": w}
                                  for b, w in sorted(self.requests.items()) if b in reg}, self.key)
        world.put("acts.ledger", self._ledger(tick), self.key)
        res.indicators = {"acts_on_register": len(self.register), "acts_bodies": len(self.bodies),
                          "acts_waiting_builds": sum(1 for r in self.register for f in r["effects"] if f["state"] == "waiting for build")}
        res.assumptions = ["A-AC-1", "A-AC-2", "A-AC-3", "A-AC-4", "A-AC-5"]
        return res

    # ------------------------------------------------------------------ persistence
    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "acts.json").write_text(json.dumps({"register": self.register, "requests": self.requests, "bodies": self.bodies,
                                                      "catch_done": self.catch_done}, indent=1, default=str), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "acts.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.register, self.requests = d["register"], d["requests"]
            self.bodies, self.catch_done = d["bodies"], d["catch_done"]
