"""K7 negotiations in the World (P1-2). Import (1947-49): the canon run's k7.json outcomes as state, nothing emitted.
Native: at the first native month of a year with a menu file, draw the whole file (A-NG1) with this engine's World
rng; each month, every drawn menu whose month is this month (or, with no month, the first native month) with
canon true becomes a proposal (A-NG2); canon false outcomes become draws only. A year without a file draws nothing.

Class attribute FOLDER (Path | None) makes the menus folder configurable; when set, load() reads from FOLDER."""
from __future__ import annotations

import json
import re
from pathlib import Path

from ..contract import BaseEngine, Result, Tick
from ..kits.negotiate import load, draw_file, month_of
from ..effects import effects_of


class Negotiations(BaseEngine):
    key = "negotiations"
    cadence = frozenset({"M"})
    writes = ("negotiations.outcomes", "negotiations.resolved")
    FOLDER: Path | None = None

    def __init__(self) -> None:
        self.outcomes: dict[str, str] = {}
        self.drawn_years: set[str] = set()
        self.pending: dict[str, list] = {}
        self._seen_runs: set[str] = set()
        self._menus: dict = {}
        self.pins: dict[str, str] = {}           # menu key -> pinned outcome (T-0042: a directive, empty by default)

    def set_pins(self, pins: dict[str, str]) -> None:
        """Merge pins (menu key -> outcome) into self.pins. A pinned menu that is already drawn and pending (a
        rollback) takes its pinned outcome now; one drawn later takes it in step."""
        for k, v in pins.items():
            self.pins[k] = v
        for items in self.pending.values():
            for item in items:
                if item[0] in pins:
                    self._pin(item[0], item[2])

    def _pin(self, key: str, r: dict) -> None:
        """Keep the draw r of menu `key` but give it the pinned outcome; the draw record gets "pinned": True. The
        pinned outcome must be one of the menu's options (or a value in a uniform menu's range)."""
        outcome = self.pins[key]
        probs = r.get("probs") or {}
        ok = outcome in probs or any(
            (m := re.fullmatch(r"uniform (\d+)-(\d+)", k)) and str(outcome).isdigit()
            and int(m.group(1)) <= int(outcome) <= int(m.group(2)) for k in probs)
        if not ok:
            raise ValueError(f"pin {key}: outcome {outcome!r} is not one of the menu's options {sorted(probs)}")
        r["outcome"] = outcome
        r["pinned"] = True

    def load_canon(self, world, tick: Tick, canon) -> Result:
        for run in canon.spans():
            if run.span not in self._seen_runs and run.last < tick.label:
                self._seen_runs.add(run.span)
                for k, v in run.k7().items():
                    self.outcomes[k] = v["outcome"]
        if canon.covers(tick.label):
            cur_run = canon.run_for(tick.label)
            if cur_run.span not in self._seen_runs:
                self._seen_runs.add(cur_run.span)
                for k, v in cur_run.k7().items():
                    self.outcomes[k] = v["outcome"]
        world.put("negotiations.outcomes", dict(self.outcomes), self.key)
        world.put("negotiations.resolved", [], self.key)
        return Result()

    def handover(self, world, tick: Tick, canon) -> None:
        if canon is not None:
            for run in canon.spans():
                if run.span not in self._seen_runs and run.last < tick.label:
                    self._seen_runs.add(run.span)
                    for k, v in run.k7().items():
                        self.outcomes[k] = v["outcome"]
        world.put("negotiations.outcomes", dict(self.outcomes), self.key)
        world.put("negotiations.resolved", [], self.key)

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        y = str(tick.year)
        if y not in self.drawn_years:
            mf = load(y, folder=self.FOLDER)
            self.drawn_years.add(y)
            if mf:
                for menu in mf.menus:
                    self._menus[menu.key] = menu
                results = draw_file(mf, rng)
                for k in self.pins:
                    if k in results:
                        self._pin(k, results[k])
                for menu in mf.menus:
                    lbl = month_of(menu, results) or tick.label
                    if lbl < tick.label:
                        lbl = tick.label
                    self.pending.setdefault(lbl, []).append((menu.key, menu.canon, results[menu.key]))
        draws = []
        proposals = []
        resolved = []
        for (k, canon_flag, r) in self.pending.pop(tick.label, []):
            draws.append({"kind": "negotiation", "id": k, **r})
            if r.get("void"):                                  # A-NG4: its condition failed; drawn, never used
                continue
            self.outcomes[k] = r["outcome"]
            menu = self._menus.get(k)
            if menu is None:
                mf = load(y, folder=self.FOLDER)
                if mf:
                    for m in mf.menus:
                        self._menus[m.key] = m
                menu = self._menus.get(k)
            resolved.append({
                "key": k,
                "outcome": r["outcome"],
                "label": tick.label,
                "year": y,
                "effects": effects_of(menu, r["outcome"]),
            })
            if canon_flag:
                proposals.append({
                    "engine": "negotiations",
                    "kind": "negotiation",
                    "id": f"k7-{k}-{y}",
                    "p": r["probs"].get(r["outcome"], 1.0) if isinstance(r.get("probs"), dict) else 1.0,
                    "text": f"{r.get('negotiation', k)}: {r['outcome']}",
                    "options": r.get("probs", {}),
                })
        world.put("negotiations.outcomes", dict(self.outcomes), self.key)
        world.put("negotiations.resolved", resolved, self.key)
        return Result(draws=draws, proposals=proposals, assumptions=["A-NG1", "A-NG2", "A-NG4"])

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        data = {
            "outcomes": self.outcomes,
            "drawn_years": sorted(self.drawn_years),
            "pending": self.pending,
            "seen_runs": sorted(self._seen_runs),
            "pins": dict(self.pins),
        }
        (folder / "negotiations.json").write_text(
            json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        p = folder / "negotiations.json"
        if p.is_file():
            data = json.loads(p.read_text(encoding="utf-8"))
            self.outcomes = dict(data.get("outcomes", {}))
            self.drawn_years = set(data.get("drawn_years", []))
            self.pending = {lbl: list(items) for lbl, items in data.get("pending", {}).items()}
            self._seen_runs = set(data.get("seen_runs", []))
            self.pins = dict(data.get("pins", {}))
