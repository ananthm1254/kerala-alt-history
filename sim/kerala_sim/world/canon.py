"""Read-only access to approved canon runs (sim/params/canon_runs.yaml) for the World's import mode."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
import pandas as pd
import yaml

from .. import paths
from .contract import labels
from kerala_sim import yamlcache

CANON_RUNS = paths.SIM / "params" / "canon_runs.yaml"


@dataclass
class CanonMonth:
    label: str
    record: dict                                   # months.json[label], unchanged
    indicators_row: dict | None = None             # indicators.csv row for label (NaN -> None), or None if absent
    leg_events: list = field(default_factory=list) # leg run events whose "period" == label, in file order
    leg_indicators: dict | None = None             # leg run indicators.csv row whose "month" == label (NaN -> None)

    def __getitem__(self, k):                      # so engines may write canon.month(l)["food"]
        return self.record[k]


@dataclass
class CanonRun:
    span: str                  # "1947-08..1948-12"
    first: str                 # first label of the span
    last: str                  # last label of the span
    month_dir: Path            # sim/runs/<month run>
    leg_dir: Path | None
    preview_dir: Path | None
    _cached_k7: dict | None = field(default=None, init=False, repr=False)
    _cached_draws: dict | None = field(default=None, init=False, repr=False)
    _cached_budgets: dict | None = field(default=None, init=False, repr=False)
    _cached_summary: str | None = field(default=None, init=False, repr=False)
    _cached_preview: dict | None = field(default=None, init=False, repr=False)

    def k7(self) -> dict:                          # json of month_dir/"k7.json" ({} if missing)
        if self._cached_k7 is None:
            p = self.month_dir / "k7.json"
            self._cached_k7 = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
        return self._cached_k7

    def draws_fixed(self) -> dict:                 # month_dir/"draws_fixed.json" ({} if missing)
        if self._cached_draws is None:
            p = self.month_dir / "draws_fixed.json"
            self._cached_draws = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
        return self._cached_draws

    def budgets(self) -> dict:                     # {"budget_1124": {...}, ...} for every month_dir/"budget_*.json"
        if self._cached_budgets is None:
            out = {}
            if self.month_dir.is_dir():
                for p in sorted(self.month_dir.glob("budget_*.json")):
                    out[p.stem] = json.loads(p.read_text(encoding="utf-8"))
            self._cached_budgets = out
        return self._cached_budgets

    def summary(self) -> str:                      # month_dir/"summary.md" text ("" if missing)
        if self._cached_summary is None:
            p = self.month_dir / "summary.md"
            self._cached_summary = p.read_text(encoding="utf-8") if p.is_file() else ""
        return self._cached_summary

    def politics_dir(self) -> Path:                # month_dir/"politics" (FileNotFoundError if missing)
        p = self.month_dir / "politics"
        if not p.is_dir():
            raise FileNotFoundError(f"politics directory not found at {p}")
        return p

    def legislature_state(self) -> Path | None:    # leg_dir/"legislature_state.json" if it exists
        if self.leg_dir is not None:
            p = self.leg_dir / "legislature_state.json"
            if p.is_file():
                return p
        return None

    def preview(self) -> dict:                     # preview_dir/"kickoff.json" ({} if missing)
        if self._cached_preview is None:
            if self.preview_dir is not None:
                p = self.preview_dir / "kickoff.json"
                self._cached_preview = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
            else:
                self._cached_preview = {}
        return self._cached_preview


class CanonSource:
    """Pass an instance as `canon_source` to runner.run. Reads lazily and caches each file once."""

    def __init__(self, path: Path = CANON_RUNS, runs_root: Path | None = None):
        # runs_root defaults to paths.RUNS; tests may pass another folder
        if runs_root is None:
            runs_root = paths.RUNS
        self.runs_root = Path(runs_root)
        self.path = Path(path)

        data = yamlcache.load(self.path) or []
        self._runs: list[CanonRun] = []
        self._label_to_run: dict[str, CanonRun] = {}

        for item in data:
            span_str = item["span"]
            first, last = span_str.split("..", 1)
            span_labels = labels(first, last)

            for lbl in span_labels:
                if lbl in self._label_to_run:
                    raise ValueError(f"Overlapping span: label {lbl} already covered")

            month_p = self.runs_root / item["month"] if "month" in item and item["month"] else None
            leg_p = self.runs_root / item["leg"] if "leg" in item and item["leg"] else None
            preview_p = self.runs_root / item["preview"] if "preview" in item and item["preview"] else None

            run = CanonRun(
                span=span_str,
                first=first,
                last=last,
                month_dir=month_p,
                leg_dir=leg_p,
                preview_dir=preview_p,
            )
            self._runs.append(run)
            for lbl in span_labels:
                self._label_to_run[lbl] = run

        self._months_json_cache: dict[Path, dict] = {}
        self._month_indicators_cache: dict[Path, dict[str, dict]] = {}
        self._leg_events_cache: dict[Path, dict[str, list]] = {}
        self._leg_indicators_cache: dict[Path, dict[str, dict]] = {}
        self._month_cache: dict[str, CanonMonth] = {}

    def spans(self) -> list[CanonRun]:
        return list(self._runs)

    def covers(self, label: str) -> bool:
        return label in self._label_to_run

    def run_for(self, label: str) -> CanonRun:
        if label not in self._label_to_run:
            raise KeyError(f"No canon run covers label {label}")
        return self._label_to_run[label]

    def last_label(self, label: str) -> str:
        return self.run_for(label).last

    def first_label(self) -> str:
        if not self._runs:
            raise ValueError("No canon spans defined")
        return min(r.first for r in self._runs)

    def last_canon_label(self) -> str:
        if not self._runs:
            raise ValueError("No canon spans defined")
        return max(r.last for r in self._runs)

    def month(self, label: str) -> CanonMonth:
        if label in self._month_cache:
            return self._month_cache[label]

        if not self.covers(label):
            raise KeyError(f"Label {label} is not covered by any canon run")

        run = self.run_for(label)

        if run.month_dir not in self._months_json_cache:
            p = run.month_dir / "months.json"
            if not p.is_file():
                raise FileNotFoundError(f"months.json not found in {run.month_dir}")
            self._months_json_cache[run.month_dir] = json.loads(p.read_text(encoding="utf-8"))

        months_data = self._months_json_cache[run.month_dir]
        if label not in months_data:
            raise KeyError(f"Label {label} not found in months.json of run {run.span}")
        record = months_data[label]

        if run.month_dir not in self._month_indicators_cache:
            p = run.month_dir / "indicators.csv"
            ind_by_period = {}
            if p.is_file():
                df = pd.read_csv(p)
                for _, row in df.iterrows():
                    row_dict = self._clean_row(row.to_dict())
                    if "period" in row_dict:
                        ind_by_period[str(row_dict["period"])] = row_dict
            self._month_indicators_cache[run.month_dir] = ind_by_period

        indicators_row = self._month_indicators_cache[run.month_dir].get(label)

        leg_events = []
        if run.leg_dir is not None:
            if run.leg_dir not in self._leg_events_cache:
                p = run.leg_dir / "events.json"
                ev_by_period: dict[str, list] = {}
                if p.is_file():
                    ev_data = json.loads(p.read_text(encoding="utf-8"))
                    for ev in ev_data:
                        prd = ev.get("period")
                        if prd:
                            ev_by_period.setdefault(str(prd), []).append(ev)
                self._leg_events_cache[run.leg_dir] = ev_by_period
            leg_events = self._leg_events_cache[run.leg_dir].get(label, [])

        leg_indicators = None
        if run.leg_dir is not None:
            if run.leg_dir not in self._leg_indicators_cache:
                p = run.leg_dir / "indicators.csv"
                leg_ind_by_month = {}
                if p.is_file():
                    df = pd.read_csv(p)
                    for _, row in df.iterrows():
                        row_dict = self._clean_row(row.to_dict())
                        if "month" in row_dict:
                            leg_ind_by_month[str(row_dict["month"])] = row_dict
                self._leg_indicators_cache[run.leg_dir] = leg_ind_by_month
            leg_indicators = self._leg_indicators_cache[run.leg_dir].get(label)

        cm = CanonMonth(
            label=label,
            record=record,
            indicators_row=indicators_row,
            leg_events=leg_events,
            leg_indicators=leg_indicators,
        )
        self._month_cache[label] = cm
        return cm

    @staticmethod
    def _clean_row(row_dict: dict) -> dict:
        out = {}
        for k, v in row_dict.items():
            if pd.isna(v):
                out[k] = None
            elif hasattr(v, "item"):
                val = v.item()
                out[k] = None if pd.isna(val) else val
            else:
                out[k] = v
        return out
