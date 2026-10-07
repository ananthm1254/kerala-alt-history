"""Reproducible runs.

Every simulation that canon cites is executed inside a ``Run``:

    with Run("demo", period="1757", seed=1757, inputs={...}) as run:
        rng = run.rng
        ...
        run.save_table("population", df)
        run.summary = "Population 2.48M"

This writes ``sim/runs/<run_id>/`` (inputs.yaml, outputs, summary.md) and appends a row to
``sim/runs/LOG.md``. Run ids look like ``demo-1757-s1757``; reruns with the same id overwrite the
folder only when ``overwrite=True`` (canon must cite a stable result).
"""
from __future__ import annotations

import datetime as dt
import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from .paths import RUNS


@dataclass
class Run:
    engine: str
    period: str
    seed: int
    inputs: dict = field(default_factory=dict)
    shocks: list = field(default_factory=list)
    tag: str = ""
    overwrite: bool = False
    log: bool = True
    summary: str = ""

    def __post_init__(self):
        self.run_id = f"{self.engine}-{self.period}" + (f"-{self.tag}" if self.tag else "") + f"-s{self.seed}"
        self.dir: Path = RUNS / self.run_id
        self.rng = np.random.default_rng(self.seed)

    def __enter__(self):
        if self.dir.exists() and not self.overwrite and any(self.dir.iterdir()):
            raise FileExistsError(f"run {self.run_id} exists; pass overwrite=True or change seed/tag")
        self.dir.mkdir(parents=True, exist_ok=True)
        meta = {"run_id": self.run_id, "engine": self.engine, "period": self.period, "seed": self.seed,
                "date_run": dt.date.today().isoformat(), "inputs": _plain(self.inputs),
                "shocks": _plain(self.shocks)}
        (self.dir / "inputs.yaml").write_text(yaml.safe_dump(meta, sort_keys=False, allow_unicode=True),
                                               encoding="utf-8")
        return self

    def save_table(self, name: str, df: pd.DataFrame) -> Path:
        p = self.dir / f"{name}.csv"
        df.to_csv(p, index=False)
        return p

    def save_json(self, name: str, obj) -> Path:
        p = self.dir / f"{name}.json"
        p.write_text(json.dumps(_plain(obj), indent=1), encoding="utf-8")
        return p

    def __exit__(self, exc_type, exc, tb):
        if exc_type is not None:
            return False
        (self.dir / "summary.md").write_text(f"# {self.run_id}\n\n{self.summary}\n", encoding="utf-8")
        if self.log:
            append_log(self)
        return False


def append_log(run: Run) -> None:
    log = RUNS / "LOG.md"
    shocks = "; ".join(s.get("id", str(s)) if isinstance(s, dict) else str(s) for s in run.shocks) or "—"
    row = (f"| {run.run_id} | {dt.date.today().isoformat()} | {run.engine} | {run.period} | {run.seed} | "
           f"{shocks} | {run.summary.splitlines()[0] if run.summary else ''} |\n")
    text = log.read_text(encoding="utf-8")
    # replace an existing row for the same id (overwrite runs), else append
    lines = [l for l in text.splitlines(keepends=True) if not l.startswith(f"| {run.run_id} |")]
    log.write_text("".join(lines).rstrip("\n") + "\n" + row, encoding="utf-8")


def _plain(o):
    if isinstance(o, dict):
        return {str(k): _plain(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_plain(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return o
