from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

LAYERS = frozenset({"M", "Q", "A", "S", "D", "T", "L"})
PHASES = ("exo", "decide", "physical", "market", "public", "social", "opinion", "close")
FIRST_LABEL = "1947-08"


def label(year: int, month: int) -> str:
    return f"{year}-{month:02d}"


def parse_label(s: str) -> tuple[int, int]:
    y, m = s.split("-")
    return int(y), int(m)


def month_index(year: int, month: int) -> int:
    """Months since 1947-08 (1947-08 -> 0, 1948-01 -> 5)."""
    return (year - 1947) * 12 + (month - 8)


def labels(start: str, end: str) -> list[str]:
    """Inclusive list of month labels from start to end. Raise ValueError if end < start."""
    y1, m1 = parse_label(start)
    y2, m2 = parse_label(end)
    if (y2, m2) < (y1, m1):
        raise ValueError(f"end ({end}) cannot be earlier than start ({start})")
    out = []
    cy, cm = y1, m1
    while (cy, cm) <= (y2, m2):
        out.append(label(cy, cm))
        cm += 1
        if cm > 12:
            cm = 1
            cy += 1
    return out


@dataclass(frozen=True)
class Tick:
    year: int
    month: int

    @property
    def label(self) -> str:
        return label(self.year, self.month)

    @property
    def index(self) -> int:
        return month_index(self.year, self.month)

    @property
    def kickoff(self) -> bool:
        return self.month == 1


@dataclass
class Result:
    events: list[dict] = field(default_factory=list)
    draws: list[dict] = field(default_factory=list)
    indicators: dict = field(default_factory=dict)
    proposals: list[dict] = field(default_factory=list)
    registry: list[dict] = field(default_factory=list)
    assumptions: list[str] = field(default_factory=list)
    posts: list = field(default_factory=list)
    bus: list = field(default_factory=list)     # typed items (T-0050): dispatched to handles, logged, never in events

    def merge(self, other: "Result") -> None:
        """Extend the lists and update the indicators dict with other's (other wins on a key clash)."""
        self.events.extend(other.events)
        self.draws.extend(other.draws)
        self.indicators.update(other.indicators)
        self.proposals.extend(other.proposals)
        self.registry.extend(other.registry)
        self.assumptions.extend(other.assumptions)
        self.posts.extend(other.posts)
        self.bus.extend(other.bus)


class BaseEngine:
    """Base class every engine subclasses. Subclasses set the class attributes and override step()."""

    key: str = ""
    cadence: frozenset = frozenset({"M"})
    calendar_keys: tuple = ()      # calendar `engine:` keys this engine answers; empty means (key,)
    reads: tuple = ()              # "engine.field" paths; a leading "~" means last month's value
    writes: tuple = ()             # paths it owns; each must start with f"{key}."
    after: tuple = ()              # engine keys that must run before this one
    phase: str = ""                # empty means "as listed in engines.yaml"
    handles: tuple = ()
    posts: tuple = ()
    params: tuple = ()
    iterate: bool = False

    def answers(self) -> tuple:
        return self.calendar_keys or (self.key,)

    def init(self, world, tick: Tick) -> None:
        """Create this engine's state at the first tick. Default: nothing."""

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        raise NotImplementedError(f"{self.key}: step")

    def handle(self, world, tick: Tick, event: dict, rng) -> Result:
        raise NotImplementedError

    def solve(self, world, tick: Tick, it: int) -> float:
        raise NotImplementedError

    def load_canon(self, world, tick: Tick, canon) -> Result:
        raise NotImplementedError(f"{self.key}: no import mode")

    def handover(self, world, tick: Tick, canon) -> None:
        """Called once before the first native/shadow tick that follows an import tick. Default: nothing."""

    def save(self, folder: Path) -> None:
        """Save engine-held objects that are not plain JSON. Default: nothing."""

    def load(self, folder: Path) -> None:
        """Inverse of save. Default: nothing."""

    def export_state(self) -> dict:
        """The state a v2 successor needs (the twin side of the handover, D11 R2). Default: not provided."""
        raise NotImplementedError(f"{self.key}: export_state")

    def import_v2_state(self, state: dict) -> None:
        """Take over the state of the shadow twin at the first v2 month. Default: not provided."""
        raise NotImplementedError(f"{self.key}: import_v2_state")

    def handover_from_twin(self, world, twin) -> None:
        """Called once by the runner, before this engine's first step in a v2 month (`World.v2`), when a twin
        `<key>_v2` exists. Default: copy the twin's exported state into this engine."""
        self.import_v2_state(twin.export_state())
