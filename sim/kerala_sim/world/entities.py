"""Named entities (D14 section 4.2, build step 1): the record, the registry, save and load.

One dataclass for every kind (person, office, org, firm, institution, agency, group), kept in a Registry that the World
holds as `world.entities` and saves as plain JSON lines, `entities/<kind>.jsonl`, in the World folder. No engine reads
it yet (T-0106): it changes no simulated number. Ids are `<kind>:<slug>`; the old keys (a pid `P00042`, a name string)
sit in `aka` and resolve through `Registry.by_legacy`.
"""
from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path

import yaml

from .. import paths
from kerala_sim import yamlcache

KINDS = ("person", "office", "org", "firm", "institution", "agency", "group")
SOURCES = ("real", "transplant", "engine", "story")
CANONS = ("approved", "proposed", "draft")
MARKERS = ("R", "◇", "◆")
LINK_TYPES = ("holds", "member_of", "owns", "founded", "patron_of", "rival_of", "kin_of", "successor_of")
TIERS = ("A", "B", "C")
PARAMS_PATH = paths.SIM / "params" / "entities.yaml"
SUBDIR = "entities"


def slugify(text: str) -> str:
    t = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-") or "x"


def norm_name(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip().casefold()


def params() -> dict:
    """params/entities.yaml `values` (tier caps, thresholds)."""
    return dict(yamlcache.load(PARAMS_PATH)["values"])


@dataclass
class Entity:
    id: str
    kind: str
    name: str
    subtype: str = ""
    aka: list = field(default_factory=list)       # old names and legacy keys (P00042, the name string)
    source: str = "real"                          # real | transplant | engine | story
    marker: str = "R"                             # R | ◇ | ◆
    canon: str = "approved"                       # approved | proposed | draft
    tier: str = "C"                               # A | B | C
    start: str | None = None                      # birth or founding
    end: str | None = None                        # death, dissolution, merger
    end_reason: str | None = None
    seat: str | None = None
    community: str | None = None
    sector: str | None = None
    parent: str | None = None
    state: dict = field(default_factory=dict)
    traits: dict = field(default_factory=dict)
    links: list = field(default_factory=list)    # {type, to, start, end, ...}
    history: list = field(default_factory=list)  # append-only {label, type, text, run_id, draw}
    page: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Entity":
        names = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in d.items() if k in names})


class RegistryError(ValueError):
    pass


class Registry:
    """All entities of a World. Plain data only; deterministic order (by id) on save."""

    def __init__(self) -> None:
        self._by_id: dict[str, Entity] = {}
        self._legacy: dict[str, list[str]] = {}

    def __len__(self) -> int:
        return len(self._by_id)

    def __contains__(self, eid: str) -> bool:
        return eid in self._by_id

    def __iter__(self):
        return iter(sorted(self._by_id.values(), key=lambda e: e.id))

    # --- records
    def add(self, ent: Entity) -> Entity:
        if ent.id in self._by_id:
            raise RegistryError(f"duplicate entity id {ent.id}")
        if ent.kind not in KINDS:
            raise RegistryError(f"unknown kind {ent.kind} ({ent.id})")
        self._by_id[ent.id] = ent
        for k in ent.aka:
            self._index(k, ent.id)
        return ent

    def _index(self, key: str, eid: str) -> None:
        ids = self._legacy.setdefault(str(key), [])
        if eid not in ids:
            ids.append(eid)

    def get(self, eid: str) -> Entity | None:
        return self._by_id.get(eid)

    def by_legacy(self, key: str) -> Entity | None:
        """The one entity a legacy key (pid or name string) names; None if none. A shared key raises (a check failure)."""
        ids = self._legacy.get(str(key)) or []
        if not ids:
            return None
        if len(ids) > 1:
            raise RegistryError(f"legacy key {key!r} names several entities: {ids}")
        return self._by_id[ids[0]]

    def legacy_clashes(self) -> dict[str, list[str]]:
        return {k: v for k, v in self._legacy.items() if len(v) > 1}

    def add_aka(self, eid: str, key: str) -> None:
        ent = self._by_id[eid]
        if key not in ent.aka:
            ent.aka.append(key)
        self._index(key, eid)

    def by_kind(self, kind: str) -> list[Entity]:
        return [e for e in self if e.kind == kind]

    def by_tier(self, tier: str) -> list[Entity]:
        return [e for e in self if e.tier == tier]

    def unique_id(self, kind: str, slug: str) -> str:
        base = f"{kind}:{slug}"
        eid, n = base, 2
        while eid in self._by_id:
            eid, n = f"{base}-{n}", n + 1
        return eid

    # --- edges and history
    def link(self, src: str, type_: str, dst: str, start: str | None = None, end: str | None = None, **extra) -> bool:
        """Add a typed, dated edge src -> dst; False if the same edge already exists (idempotent)."""
        if type_ not in LINK_TYPES:
            raise RegistryError(f"unknown link type {type_}")
        ent = self._by_id[src]
        edge = {"type": type_, "to": dst, "start": start, "end": end}
        edge.update({k: v for k, v in extra.items() if v is not None})
        for e in ent.links:
            if e["type"] == type_ and e["to"] == dst and e.get("start") == start:
                return False
        ent.links.append(edge)
        return True

    def append_history(self, eid: str, label: str, type_: str, text: str, run_id: str = "", draw=None) -> None:
        self._by_id[eid].history.append({"label": label, "type": type_, "text": text, "run_id": run_id, "draw": draw})

    # --- save and load
    def save(self, folder: Path) -> None:
        """folder/entities/<kind>.jsonl, one JSON object per line, sorted by id. A kind with no entity writes no file
        (and an old file of it is removed), so an empty registry leaves no trace in the World folder."""
        out = Path(folder) / SUBDIR
        by_kind: dict[str, list[Entity]] = {}
        for e in self:
            by_kind.setdefault(e.kind, []).append(e)
        if not by_kind:
            if out.is_dir():
                for p in out.glob("*.jsonl"):
                    p.unlink()
            return
        out.mkdir(parents=True, exist_ok=True)
        for kind in KINDS:
            p = out / f"{kind}.jsonl"
            if kind in by_kind:
                text = "".join(json.dumps(e.to_dict(), ensure_ascii=False, sort_keys=True) + "\n" for e in by_kind[kind])
                p.write_text(text, encoding="utf-8", newline="\n")
            elif p.exists():
                p.unlink()

    @classmethod
    def load(cls, folder: Path) -> "Registry":
        reg = cls()
        src = Path(folder) / SUBDIR
        if not src.is_dir():
            return reg
        for kind in KINDS:
            p = src / f"{kind}.jsonl"
            if not p.is_file():
                continue
            for line in p.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    reg.add(Entity.from_dict(json.loads(line)))
        return reg

    def counts(self) -> dict:
        out: dict = {}
        for e in self:
            out.setdefault(e.kind, {"A": 0, "B": 0, "C": 0, "all": 0})
            out[e.kind][e.tier] = out[e.kind].get(e.tier, 0) + 1
            out[e.kind]["all"] += 1
        return out


def mod(world, key: str, neutral: float) -> float:
    """A feedback modifier published by the `actors` engine last month (D14 5.5), or `neutral` when it is absent or off. Owners call
    this and change nothing if the answer equals `neutral`, so a World without `actors` (every approved year) is bit-identical."""
    try:
        return float((((getattr(world, "state", None) or {}).get("actors") or {}).get("mod") or {}).get(key, neutral))
    except (TypeError, ValueError):
        return neutral


def mod_raw(world, key: str, neutral):
    """Like `mod` but returns the stored value as it is (a dict for the A-NE6 bias by domain), or `neutral`."""
    return (((getattr(world, "state", None) or {}).get("actors") or {}).get("mod") or {}).get(key, neutral)


# --- tiers (D14 4.4): rules, thresholds in params/entities.yaml
def apply_tiers(reg: Registry, cfg: dict | None = None) -> dict:
    """Assign tiers by rule. A: kinds/subtypes in `tier_a`, plus anyone holding a tier-A office; B: living persons with a
    seat or a page, and the kinds in `tier_b`; C: the rest. Caps: when over, the surplus (last by id) is demoted one step.
    Returns the number demoted."""
    cfg = cfg or params()
    a_offices = set(cfg.get("tier_a_offices", []))
    a_subtypes = set(cfg.get("tier_a_subtypes", []))
    b_subtypes = set(cfg.get("tier_b_subtypes", []))
    as_of = str(cfg.get("as_of", "9999"))
    house_from = int(cfg.get("house_from", 0))
    holders_a: set[str] = set()
    for e in reg:
        if e.kind == "office" and e.subtype in a_offices:
            holders_a.add(e.id)
    for e in reg:
        for ln in e.links:
            if ln["type"] == "holds" and ln["to"] in holders_a and (not ln.get("end") or str(ln["end"]) >= as_of):
                e.tier = "A"
    for e in reg:
        if e.tier == "A":
            continue
        dead = e.kind == "person" and e.end is not None and str(e.end)[:4] != "" and str(e.end) < as_of
        if e.kind in ("org", "agency", "firm", "institution") and e.subtype in a_subtypes:
            e.tier = "A"
        elif dead or e.end is not None and e.kind != "person":
            e.tier = "C"
        elif e.kind == "person" and ((e.seat and int(e.traits.get("last_seat_year") or 0) >= house_from) or e.page
                                     or any(l["type"] == "holds" for l in e.links)):
            e.tier = "B"
        elif e.kind in ("org", "agency", "firm", "institution") and (e.subtype in b_subtypes or e.page):
            e.tier = "B"
        elif e.kind == "office":
            e.tier = "B" if e.subtype in a_offices else "C"
        else:
            e.tier = "C"
    demoted = 0
    caps = {"A": int(cfg.get("cap_a", 150)), "B": int(cfg.get("cap_b", 2000))}
    for tier, nxt in (("A", "B"), ("B", "C")):
        members = reg.by_tier(tier)
        for e in members[caps[tier]:]:
            e.tier = nxt
            demoted += 1
    return {"demoted": demoted}


# --- world check rules (T-0106 item 4)
def _month(s) -> str:
    return str(s)[:7] if s else ""


def check_registry(reg: Registry, expect_keys: dict[str, str] | None = None) -> list[dict]:
    """Findings {id, severity, message}. `expect_keys`: legacy key -> where an engine uses it (every one must resolve)."""
    out: list[dict] = []
    for k, ids in sorted(reg.legacy_clashes().items()):
        out.append({"id": "entity-legacy-shared", "severity": "error", "message": f"legacy key {k!r} shared by {ids}"})
    for e in reg:
        for ln in e.links:
            if ln["to"] not in reg:
                out.append({"id": "entity-link-dangling", "severity": "error",
                            "message": f"{e.id} --{ln['type']}--> {ln['to']} does not exist"})
            if e.kind == "person" and ln["type"] == "holds" and e.end and ln.get("start") and _month(e.end) < _month(ln["start"]):
                out.append({"id": "entity-end-before-role", "severity": "error",
                            "message": f"{e.id} ends {e.end} before role {ln['to']} starts {ln['start']}"})
        if e.parent and e.parent not in reg:
            out.append({"id": "entity-parent-missing", "severity": "error", "message": f"{e.id} parent {e.parent} does not exist"})
    for key, where in sorted((expect_keys or {}).items()):
        try:
            if reg.by_legacy(key) is None:
                out.append({"id": "entity-key-unresolved", "severity": "error", "message": f"{key!r} ({where}) names no entity"})
        except RegistryError as exc:
            out.append({"id": "entity-legacy-shared", "severity": "error", "message": str(exc)})
    return out
