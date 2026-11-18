from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

from ..runlog import _plain
from .contract import BaseEngine, Tick, parse_label
from .errors import OwnershipError, ShadowLeak, ParamError
from .modes import Modes
from .registry import check_ownership
from .entities import Registry
from .rng import Streams
from .. import paths
from kerala_sim import yamlcache

if TYPE_CHECKING:
    from .schema import Schema

ENGINE_VERSIONS = paths.SIM / "params" / "engine_versions.yaml"


def load_versions(path: Path | None = None) -> dict:
    """params/engine_versions.yaml: {engine: {v2_from: "YYYY-MM"}}; an empty file gives {} (T-0050 item 4)."""
    import yaml
    p = Path(path) if path is not None else ENGINE_VERSIONS
    if not p.is_file():
        return {}
    return yamlcache.load(p) or {}


def is_plain(v) -> bool:
    try:
        json.dumps(_plain(v))
        return True
    except (TypeError, ValueError, OverflowError):
        return False


_SKIP = object()


def _extract_plain(val):
    """The plain parts of `val`; what is not plain is left out. A None inside a dict is plain and kept (T-0054: a dropped
    None made a resumed run differ from the unbroken one)."""
    res = _extract_plain_(val)
    return None if res is _SKIP else res


def _extract_plain_(val):
    if isinstance(val, dict):
        res = {}
        for k, v in val.items():
            sub = _extract_plain_(v)
            if sub is not _SKIP:
                res[k] = sub
        return res
    elif is_plain(val):
        return _plain(val)
    else:
        return _SKIP


def _get_nested(store: dict, path: str):
    parts = path.split(".")
    curr = store
    for p in parts:
        if not isinstance(curr, dict) or p not in curr:
            return None, False
        curr = curr[p]
    return curr, True


def _set_nested(store: dict, path: str, val) -> None:
    parts = path.split(".")
    curr = store
    for p in parts[:-1]:
        if p not in curr or not isinstance(curr[p], dict):
            curr[p] = {}
        curr = curr[p]
    if parts:
        curr[parts[-1]] = val


def _pull_arrays(tree, prefix: str, out: dict, path: tuple = (), only: set | None = None):
    """A copy of `tree` with numpy arrays replaced by "__array__"; the arrays go to `out` under "<prefix>:<a>|<b>|..." (T-0054 item 1b:
    arrays are saved as arrays so world.json stays small). `only` = the dotted paths of the schema's array fields: with a schema just
    those are pulled (an unregistered array stays inline as before); with none (a loaded World has no schema) every array is."""
    if isinstance(tree, np.ndarray):
        if only is not None and ".".join(path) not in only:
            return tree
        out[prefix + ":" + "|".join(path)] = tree
        return "__array__"
    if isinstance(tree, dict):
        return {k: _pull_arrays(v, prefix, out, path + (str(k),), only) for k, v in tree.items()}
    return tree


def _push_array(tree: dict, path: list, arr) -> None:
    for k in path[:-1]:
        if not isinstance(tree.get(k), dict):
            tree[k] = {}
        tree = tree[k]
    tree[path[-1]] = arr


class World:
    def __init__(
        self,
        seed: int,
        engines: list[BaseEngine],
        modes: Modes,
        run_id: str = "",
        folder: Path | None = None,
        schema: Schema | None = None,
        versions: dict | None = None,
    ):
        self.seed = seed
        self.run_id = run_id
        self.folder = Path(folder) if folder is not None else None
        self.engines = engines
        self.by_key = {e.key: e for e in engines}
        self.modes = modes
        self.schema = schema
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
        self.queue: list[dict] = []          # events waiting for next month's handlers (contract v2, T-0040)
        self.versions: dict = dict(versions) if versions is not None else load_versions()
        self._v2_handed: set[str] = set()    # engines whose shadow twin has handed over (D11 R2, T-0050 item 4)
        self.streams = Streams(seed)
        self.entities = Registry()           # named entities (D14, T-0106): saved as entities/<kind>.jsonl; no engine reads it yet

    def v2(self, key: str, label) -> bool:
        """True from the engine's `v2_from` month on (params/engine_versions.yaml), for a month label "YYYY-MM"."""
        if isinstance(label, Tick):
            label = label.label
        frm = (self.versions.get(key) or {}).get("v2_from")
        return frm is not None and str(label) >= str(frm)

    def conditioned(self, key: str, year: int) -> bool:
        """True if the mode rule for (key, year) carries `condition: true` (T-0050 item 3)."""
        return self.modes.conditioned(key, year)

    def rng_decide(self, engine_key: str):
        """The `<engine>:decide` stream for decide-phase agents (contract v2), separate from the engine's step stream."""
        year = self.tick.year if self.tick is not None else 1947
        return self.streams.get(engine_key + ":decide", year)

    def mode_of(self, key: str, year: int) -> str:
        return self.modes.resolve(key, year)

    def param(self, path: str, label: str | None = None):
        """Value of a param at `label` (default: the current tick's label) from the params engine's tree.
        ParamError if there is no params engine or the path is unknown."""
        engine = self.by_key.get("params")
        if engine is None or not hasattr(engine, "tree"):
            raise ParamError("No params engine registered on World")
        if label is None:
            if self.tick is None:
                raise ParamError("Cannot get param value without label when World.tick is None")
            label = self.tick.label
        return engine.tree.value(path, label)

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

        if self.schema is not None and self.schema.has(path):
            self.schema.validate_value(path, value)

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
        """folder/world.json = {"seed","run_id","tick": label or None,"ledger","state": plain parts of self.state,
        "shadow": plain parts}; a value is "plain" if json.dumps succeeds on it after runlog._plain(); non-plain
        values are skipped here and each engine's own save(folder / key) is called."""
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        arrays_to_save: dict[str, np.ndarray] = {}
        only = set(self.schema.array_paths()) if self.schema is not None else None
        state_data = _extract_plain(_pull_arrays(self.state, "nstate", arrays_to_save, only=only)) or {}
        shadow_data = _extract_plain(_pull_arrays(self.shadow, "nshadow", arrays_to_save, only=only)) or {}
        # the lag store (T-0054 item 1c): the "~" reads after a load; entries that are not plain (a PlanView) are rebuilt by their engine
        lag_data = {}
        for key, val in self.lag.items():
            if isinstance(val, np.ndarray):
                arrays_to_save["lag:" + key] = val
                lag_data[key] = "__array__"
                continue
            pulled: dict[str, np.ndarray] = {}           # its arrays join the npz only if the entry is kept (a dropped entry must leave none)
            if isinstance(val, dict):
                val = _pull_arrays(val, "lag:" + key, pulled)
            if is_plain(val):
                lag_data[key] = _plain(val)         # whole: None values inside a dict are kept (_extract_plain drops them)
                arrays_to_save.update(pulled)
        if arrays_to_save:
            np.savez_compressed(folder / "arrays.npz", **arrays_to_save)

        data = {
            "seed": self.seed,
            "run_id": self.run_id,
            "tick": self.tick.label if self.tick is not None else None,
            "halt": self.halt,
            "ledger": _plain(self.ledger),
            "state": state_data,
            "shadow": shadow_data,
            "lag": lag_data,
            "initialised": sorted(self._initialised),     # sorted: sets have no stable order across processes
            "imported": sorted(self._imported),
            "handed_over": sorted(self._handed_over),
            "queue": _plain(self.queue),
            "v2_handed_over": sorted(self._v2_handed),
        }
        (folder / "world.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
        self.entities.save(folder)
        for engine in self.engines:
            engine.save(folder / engine.key)

    @classmethod
    def load(
        cls,
        folder: Path,
        engines: list[BaseEngine],
        modes: Modes,
        schema: Schema | None = None,
    ) -> World:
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
            schema=schema,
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
        world._v2_handed = set(data.get("v2_handed_over", []))
        world.queue = data.get("queue", [])
        world.lag = dict(data.get("lag", {}))            # an old save has none
        world.entities = Registry.load(folder)         # an old save has none
        for engine in world.engines:
            engine.load(folder / engine.key)

        npz_file = folder / "arrays.npz"
        if npz_file.exists():
            with np.load(npz_file) as npz:
                has_lag = "lag" in data          # an old save has no lag store: its lag: arrays (if any) are orphans and are not loaded
                for key in npz.files:
                    if key.startswith("lag:") and not has_lag:
                        continue
                    if key.startswith(("nstate:", "nshadow:")) or key.startswith("lag:"):
                        arr = np.array(npz[key])
                        if key.startswith("lag:"):
                            name, _, sub = key[len("lag:"):].partition(":")
                            if not sub and ":" not in key[len("lag:"):]:
                                world.lag[name] = arr
                            else:
                                _push_array(world.lag.setdefault(name, {}), sub.split("|"), arr)
                        else:
                            store = world.state if key.startswith("nstate:") else world.shadow
                            _push_array(store, key.split(":", 1)[1].split("|"), arr)
                        continue
                    arr = np.array(npz[key], dtype=np.float64)
                    if key.startswith("state:"):
                        p = key[len("state:") :]
                        _set_nested(world.state, p, arr)
                    elif key.startswith("shadow:"):
                        p = key[len("shadow:") :]
                        _set_nested(world.shadow, p, arr)

        return world
