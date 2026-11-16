from __future__ import annotations

import json
from pathlib import Path

from ..contract import BaseEngine, Result, Tick
from ..params_tree import ParamTree


class ParamsEngine(BaseEngine):
    key = "params"
    cadence = frozenset({"M"})
    writes = ("params.tree",)
    handles = ("act_passed", "policy_adopted")      # T-0069 (G02): the government agent's enactments set the instrument

    def handle(self, world, tick: Tick, event: dict, rng) -> Result:
        """Apply an enactment's instrument with `by: act:<id>` (acts) or `by: policy:<id>` (executive and money measures).
        Events from other sources without an `instrument` list change nothing. Params named in `new_params` are declared
        first (default None, so the tree has the param only from this month). History is never rewritten: a change dated
        before the param's latest one is skipped and noted in the result's assumptions."""
        res = Result()
        inst = event.get("instrument") or []
        if not inst:
            return res
        by = ("act:" if event.get("kind") == "act_passed" else "policy:") + str(event.get("policy"))
        for n in event.get("new_params") or []:
            if isinstance(n, dict) and n.get("param"):
                self.tree.declare(n["param"], unit=str(n.get("unit", "")), default=None, note=str(n.get("source", "")))
        for i in inst:
            if not isinstance(i, dict) or not i.get("param") or ("value" not in i and "delta" not in i) or not self.tree.has(i["param"]):
                continue
            cur = self.tree.value(i["param"], tick.label)
            if "value" in i:
                value = i["value"]
            else:                                          # T-0068b: a family step (tax rate, wage floor) is a change of the current value
                if not isinstance(cur, (int, float)) or isinstance(cur, bool):
                    continue
                value = cur * (1.0 + float(i["delta"])) if i.get("relative") else cur + float(i["delta"])
            r = float(event.get("ramp", 1.0) or 1.0)
            if r < 1.0 and isinstance(value, (int, float)) and not isinstance(value, bool) and isinstance(cur, (int, float)) and not isinstance(cur, bool):
                value = cur + r * (value - cur)        # item 10: low state capacity delivers only the ramp's share of the change
            try:
                self.tree.set(i["param"], tick.label, value, by)
            except Exception:
                res.assumptions.append(f"params: skipped {i['param']} ({by})")
        world.put("params.tree", self.tree.to_plain(), self.key)
        return res

    def __init__(self) -> None:
        self.tree = ParamTree.load()

    def init(self, world, tick: Tick) -> None:
        world.put("params.tree", self.tree.to_plain(), self.key)

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        res = Result()
        for d in ((getattr(world, "steer", None) or {}).get("directives") or []):       # T-0130: the user's `set_param` directives, in their month
            if not isinstance(d, dict) or "set_param" not in d or d.get("from") != tick.label:
                continue
            by = f"directive:{d['id']}"
            if any(c.by == by for c in self.tree.params[d["set_param"]].changes) if self.tree.has(d["set_param"]) else False:
                continue                                                                   # applied already (a re-step of the month after a load)
            self.tree.set(d["set_param"], tick.label, d["value"], by)                     # an unknown path or a date before the latest change raises: a pin that cannot act must not pass silently
            res.assumptions.append(f"params: {d['set_param']} set by {by} from {tick.label}")
        world.put("params.tree", self.tree.to_plain(), self.key)
        return res

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return self.step(world, tick, [], None)

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "tree.json").write_text(
            json.dumps(self.tree.to_plain(), indent=2), encoding="utf-8"
        )

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        p = folder / "tree.json"
        if p.is_file():
            data = json.loads(p.read_text(encoding="utf-8"))
            saved = ParamTree.from_plain(data)
            for path, prm in self.tree.params.items():        # a param declared in the files after the World was saved (a new engine's levers:
                if path not in saved.params:                   # D20 prod.*, D21 fiscal.* and payroll.*) joins it; the saved history of every
                    saved.params[path] = prm                   # param it already has wins (a resumed run keeps its own past)
            self.tree = saved
