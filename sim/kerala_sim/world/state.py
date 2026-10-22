from __future__ import annotations

import copy
import json
from pathlib import Path

from ..runlog import _plain
from .contract import BaseEngine, Tick, parse_label
from .errors import OwnershipError, ShadowLeak
from .modes import Modes
from .registry import check_ownership
from .rng import Streams


def is_plain(v) -> bool:
    try:
        json.dumps(_plain(v))
        return True
    except (TypeError, ValueError, OverflowError):
        return False


def _extract_plain(val):
    if isinstance(val, dict):
        res = {}
        for k, v in val.items():
            sub = _extract_plain(v)
            if sub is not None:
                res[k] = sub
        return res
    elif is_plain(val):
        return _plain(val)
    else:
        return None


class World:
    def __init__(
        self,
        seed: int,
        engines: list[BaseEngine],
        modes: Modes,
        run_id: str = "",
        folder: Path | None = None,
    ):
        self.seed = seed
        self.run_id = run_id
        self.folder = Path(folder) if folder is not None else None
        self.engines = engines
        self.by_key = {e.key: e for e in engines}
        self.modes = modes
        self.state: dict[str, dict] = {}
        self.shadow: dict[str, dict] = {}
        self.lag: dict[str, object] = {}
        self.history: dict[str, dict] = {}
        self.ledger: list[dict] = []
        self.tick: Tick | None = None
        self.owner: dict[str, str] = check_ownership(engines) if engines else {}
        self.halt: dict | None = None
        self._initialised: set[str] = set()
        self._imported: set[str] = set()
        self._handed_over: set[str] = set()
        self.streams = Streams(seed)

    def mode_of(self, key: str, year: int) -> str:
        return self.modes.resolve(key, year)

    def get(self, path: str, reader: str):
        """Read a path like \"agriculture.food\" or \"agriculture.food.shortfall\".
        - \"~x.y\" -> return self.lag[\"x.y\"] (KeyError if missing).
        - Split on \".\"; the first part is the engine key, the rest are nested dict keys.
        - If the owning engine (first part) is in shadow mode this year and `reader` is NOT in shadow mode,
          raise ShadowLeak. A shadow reader reads shadow values first, then real state.
        - Missing path -> KeyError with the path in the message."""
        year = self.tick.year if self.tick is not None else 1947
        if path.startswith("~"):
            clean_path = path[1:]
            owner_key = clean_path.split(".")[0]
            owner_mode = self.mode_of(owner_key, year)
            reader_mode = self.mode_of(reader, year)
            if owner_mode == "shadow" and reader_mode != "shadow":
                raise ShadowLeak(
                    f"Reader '{reader}' (not in shadow) cannot read shadow engine '{owner_key}' path '{path}'"
                )
            if clean_path not in self.lag:
                raise KeyError(f"Lagged path '{path}' not found in lag")
            return self.lag[clean_path]

        parts = path.split(".")
        owner_key = parts[0]
        subkeys = parts[1:]

        owner_mode = self.mode_of(owner_key, year)
        reader_mode = self.mode_of(reader, year)

        if owner_mode == "shadow" and reader_mode != "shadow":
            raise ShadowLeak(
                f"Reader '{reader}' (not in shadow) cannot read shadow engine '{owner_key}' path '{path}'"
            )

        if reader_mode == "shadow":
            stores = [self.shadow, self.state]
        else:
            stores = [self.state]

        for store in stores:
            if owner_key in store:
                curr = store[owner_key]
                found = True
                for k in subkeys:
                    if isinstance(curr, dict) and k in curr:
                        curr = curr[k]
                    else:
                        found = False
                        break
                if found:
                    return curr

        raise KeyError(f"Path '{path}' not found")

    def put(self, path: str, value, writer: str) -> None:
        """Write a path. The path, or one of its parents, must be in the writer engine's `writes`; otherwise
        OwnershipError. If the writer is in shadow mode this year, write into self.shadow, else self.state.
        Create nested dicts as needed."""
        writer_eng = self.by_key.get(writer)
        allowed_writes = getattr(writer_eng, "writes", ()) if writer_eng else ()

        parts = path.split(".")
        candidates = [".".join(parts[:i]) for i in range(len(parts), 0, -1)]
        if not any(c in allowed_writes for c in candidates):
            raise OwnershipError(
                f"Engine '{writer}' does not own path '{path}' (allowed: {allowed_writes})"
            )

        year = self.tick.year if self.tick is not None else 1947
        mode = self.mode_of(writer, year)
        target = self.shadow if mode == "shadow" else self.state

        owner_key = parts[0]
        subkeys = parts[1:]

        if owner_key not in target or not isinstance(target[owner_key], dict):
            target[owner_key] = {}
        curr = target[owner_key]

        for k in subkeys[:-1]:
            if k not in curr or not isinstance(curr[k], dict):
                curr[k] = {}
            curr = curr[k]

        if subkeys:
            curr[subkeys[-1]] = value
        else:
            target[owner_key] = value

    def snapshot_lag(self) -> None:
        """For every \"~path\" any engine reads, copy (copy.deepcopy) the current value into self.lag[path without ~],
        if the path exists; skip silently if it does not exist yet."""
        year = self.tick.year if self.tick is not None else 1947
        for eng in self.engines:
            for r in getattr(eng, "reads", ()):
                if not r.startswith("~"):
                    continue
                clean = r[1:]
                parts = clean.split(".")
                owner_key = parts[0]
                subkeys = parts[1:]

                owner_mode = self.mode_of(owner_key, year)
                stores = [self.shadow, self.state] if owner_mode == "shadow" else [self.state]

                found = False
                val = None
                for store in stores:
                    if owner_key in store:
                        curr = store[owner_key]
                        ok = True
                        for k in subkeys:
                            if isinstance(curr, dict) and k in curr:
                                curr = curr[k]
                            else:
                                ok = False
                                break
                        if ok:
                            val = curr
                            found = True
                            break
                if found:
                    self.lag[clean] = copy.deepcopy(val)

    def save(self, folder: Path) -> None:
        """folder/world.json = {\"seed\",\"run_id\",\"tick\": label or None,\"ledger\",\"state\": plain parts of self.state,
        \"shadow\": plain parts}; a value is \"plain\" if json.dumps succeeds on it after runlog._plain(); non-plain
        values are skipped here and each engine's own save(folder / key) is called."""
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        data = {
            "seed": self.seed,
            "run_id": self.run_id,
            "tick": self.tick.label if self.tick is not None else None,
            "halt": self.halt,
            "ledger": _plain(self.ledger),
            "state": _extract_plain(self.state),
            "shadow": _extract_plain(self.shadow),
            "initialised": list(self._initialised),
            "imported": list(self._imported),
            "handed_over": list(self._handed_over),
        }
        (folder / "world.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
        for engine in self.engines:
            engine.save(folder / engine.key)

    @classmethod
    def load(cls, folder: Path, engines: list[BaseEngine], modes: Modes) -> World:
        """Inverse of save: rebuild a World with the given engines and modes, restore state/shadow/ledger/tick,
        then call engine.load(folder / key) for each engine."""
        folder = Path(folder)
        data = json.loads((folder / "world.json").read_text(encoding="utf-8"))
        world = cls(
            seed=data["seed"],
            engines=engines,
            modes=modes,
            run_id=data.get("run_id", ""),
            folder=folder,
        )
        world.ledger = data.get("ledger", [])
        world.halt = data.get("halt")
        world.state = data.get("state", {})
        world.shadow = data.get("shadow", {})
        tick_label = data.get("tick")
        if tick_label:
            y, m = parse_label(tick_label)
            world.tick = Tick(y, m)
        else:
            world.tick = None
        world._initialised = set(
            data.get("initialised", list(world.state.keys()) + list(world.shadow.keys()))
        )
        world._imported = set(data.get("imported", []))
        world._handed_over = set(data.get("handed_over", []))
        for engine in world.engines:
            engine.load(folder / engine.key)
        return world
