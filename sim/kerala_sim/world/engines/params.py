from __future__ import annotations

import json
from pathlib import Path

from ..contract import BaseEngine, Result, Tick
from ..params_tree import ParamTree


class ParamsEngine(BaseEngine):
    key = "params"
    cadence = frozenset({"M"})
    writes = ("params.tree",)

    def __init__(self) -> None:
        self.tree = ParamTree.load()

    def init(self, world, tick: Tick) -> None:
        world.put("params.tree", self.tree.to_plain(), self.key)

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        world.put("params.tree", self.tree.to_plain(), self.key)
        return Result()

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
            self.tree = ParamTree.from_plain(data)
