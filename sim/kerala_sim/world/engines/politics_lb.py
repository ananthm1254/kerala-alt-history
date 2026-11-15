"""The politics engine's local-body layer (D19, T-0127): a mixin so the engine file stays small. Everything is gated by date
(`politics.local_bodies.from` in params/world_adapters.yaml, default 1959-01), so a run before it is untouched: no draw, no state, no file.
The pure functions are in kerala_sim/politics/localbodies.py; assumptions A-LB-* are registered in sim/ENGINES.md.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from ...politics import localbodies as lb

LB_DIR = "local_bodies"
DEFAULT_FROM = "1959-01"


class LocalBodiesMixin:
    # ------------------------------------------------------------------ config and state
    def _lb_cfg(self) -> dict:
        from .politics import _load_adapters
        return (_load_adapters().get("politics", {}) or {}).get("local_bodies") or {}

    def _lb_active(self, label: str) -> bool:
        return label >= str(self._lb_cfg().get("from", DEFAULT_FROM)) and getattr(self, "pw", None) is not None

    def _lb_df(self) -> pd.DataFrame:
        if getattr(self, "_lb_bodies", None) is None:
            self._lb_bodies = lb.load_bodies()
        return self._lb_bodies

    def _lb_reset_out(self) -> None:
        self._lb_out = {"indicators": {}, "events": [], "draws": [], "assumptions": [], "proposals": []}

    # ------------------------------------------------------------------ step 2: the figures, every January
    def _lb_pre(self, world, tick) -> None:
        """Called every month before the vote model runs: from `local_bodies.from`, each January slice this month's demography.N and household
        cells to the bodies (A-LB-4..A-LB-6)."""
        self._lb_reset_out()
        if not self._lb_active(tick.label) or tick.month != 1:
            return
        if world.mode_of("demography", tick.year) != "native":
            return
        try:
            N = world.get("demography.N", self.key)
        except KeyError:
            return
        from ...econ import regions
        from ...econ.state import SECTORS
        from .. import crosswalk
        cfg = self._lb_cfg()
        bodies = self._lb_df()
        tids = self._lb_tids()
        if "tag" not in bodies.columns:
            bodies["tag"] = lb.econ_tags(bodies, regions.build(tick.year), SECTORS)
        slots = {int(k): v for k, v in crosswalk.taluk_slots(1949).items()}
        hh = world.by_key.get("households")
        cells = getattr(hh, "cells_view", None) if (hh is not None and world.mode_of("households", tick.year) == "native") else None
        min_age = int((self._lb_adapters().get("roll_min_age", 21)))
        fig = lb.figures(bodies, N, slots, tids, cells, float(cfg.get("household_size", 5.5)), min_age, bodies["tag"].tolist())
        fig["label"] = tick.label
        self._lb_fig = fig
        k = bodies.kind
        ind = {f"lb_bodies_{kind}": int((k == kind).sum()) for kind in lb.KINDS}
        ind["lb_pop_town_m"] = round(float(fig["pop_u"][:, 1].sum()) / 1e6, 4)
        ind["lb_pop_city_m"] = round(float(fig["pop_u"][:, 2].sum()) / 1e6, 4)
        ind["lb_adults_m"] = round(float(fig["adults_c"].sum()) / 1e6, 4)
        self._lb_out["indicators"] = ind
        self._lb_out["assumptions"] = ["A-LB-1", "A-LB-4", "A-LB-5", "A-LB-6"]

    def _lb_adapters(self) -> dict:
        from .politics import _load_adapters
        return _load_adapters().get("politics", {}) or {}

    def _lb_tids(self) -> list[str]:
        if getattr(self, "_lb_tids_c", None) is None:
            from . import demography as dm
            self._lb_tids_c = [str(x) for x in dm.Geo().base.taluk_id]
        return self._lb_tids_c

    # ------------------------------------------------------------------ the engine's hooks at the end of the step
    def _lb_finish(self, indicators: dict, res_draws: list, events: list, assumptions: list, proposals: list) -> None:
        o = getattr(self, "_lb_out", None)
        if not o:
            return
        indicators.update(o["indicators"])
        res_draws.extend(o["draws"])
        events.extend(o["events"])
        proposals.extend(o["proposals"])
        for a in o["assumptions"]:
            if a not in assumptions:
                assumptions.append(a)

    # ------------------------------------------------------------------ save / load (a folder only once the layer has run)
    def _lb_save(self, folder: Path) -> None:
        fig = getattr(self, "_lb_fig", None)
        if fig is None:
            return
        d = Path(folder) / LB_DIR
        d.mkdir(parents=True, exist_ok=True)
        b = self._lb_df()
        cols = {"body_id": b.body_id.to_numpy(), "pop": fig["pop"], "households": fig["households"], "income_head": fig["income_head"],
                "female": fig["female"], "tag": fig["tag"]}
        for c in range(5):
            cols[f"pop_c{c}"] = fig["pop_c"][:, c]
            cols[f"adults_c{c}"] = fig["adults_c"][:, c]
        for c in range(3):
            cols[f"pop_u{c}"] = fig["pop_u"][:, c]
            cols[f"band{c}"] = fig["bands"][:, c]
        for c in range(6):
            cols[f"class_mix{c}"] = fig["class_mix"][:, c]
        pd.DataFrame(cols).to_csv(d / "figures.csv", index=False, float_format="%.6g")
        (d / "state.json").write_text(json.dumps({"label": fig["label"]}), encoding="utf-8")

    def _lb_load(self, folder: Path) -> None:
        d = Path(folder) / LB_DIR
        f = d / "figures.csv"
        if not f.is_file():
            return
        b = self._lb_df()
        t = pd.read_csv(f, keep_default_na=False)
        st = json.loads((d / "state.json").read_text(encoding="utf-8"))
        g = lambda p, n: np.stack([pd.to_numeric(t[f"{p}{i}"], errors="coerce").to_numpy() for i in range(n)], axis=1)   # noqa: E731
        self._lb_fig = {"pop": pd.to_numeric(t["pop"], errors="coerce").to_numpy(), "households": pd.to_numeric(t["households"], errors="coerce").to_numpy(),
                        "income_head": pd.to_numeric(t["income_head"], errors="coerce").to_numpy(), "female": pd.to_numeric(t["female"], errors="coerce").to_numpy(),
                        "pop_c": g("pop_c", 5), "adults_c": g("adults_c", 5), "pop_u": g("pop_u", 3), "bands": g("band", 3),
                        "class_mix": g("class_mix", 6), "tag": t["tag"].tolist(), "label": st["label"]}
        if "tag" not in b.columns:
            b["tag"] = t["tag"].tolist()
