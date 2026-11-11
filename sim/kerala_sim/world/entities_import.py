"""Importers for the entity registry (T-0106, D14 section 8 step 1). Each is idempotent: running it twice adds nothing.

Sources, in the order `import_all` runs them:
  roster      state/politicians.csv, or a run's politics/politicians.csv (pid, party, seat, community, death)
  people      params/people/*.yaml (named real people with a death rule)
  offices     state/registries/offices.yaml (head of state, PM, cabinet, speaker, senators, planning board) as `holds` links
  cabinet     params/cabinet.yaml appointments (dated `holds` links)
  community   params/community.yaml orgs
  leaders     params/leaders.yaml party heads, rivals and secretaries
  memberships state/registries/memberships.yaml (international and sport bodies)
  wiki        wiki/_meta/entities.yaml people and institutions (the seed list); `page` where a wiki page exists
No prose is parsed. `notes["created_from_source"]` lists people a source names that the roster did not hold.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

import yaml

from .. import paths
from . import entities as E

MARK = {"real": "R", "altered-real": "◇", "alternate": "◆"}


class Importer:
    def __init__(self, reg: E.Registry | None = None, root: Path | None = None) -> None:
        self.reg = reg if reg is not None else E.Registry()
        self.root = Path(root) if root is not None else paths.ROOT
        self.cfg = E.params()
        self.notes: dict[str, list] = {"created_from_source": [], "name_clash": [], "expect_keys": {}}

    # --- helpers
    def _yaml(self, rel: str):
        return yaml.safe_load((self.root / rel).read_text(encoding="utf-8")) or {}

    def _page(self, folder: str, title: str) -> str | None:
        slug = E.slugify(title)
        return f"{folder}/{slug}" if (self.root / "wiki" / folder / f"{slug}.md").is_file() else None

    def _find_person(self, name: str, pid: str | None = None) -> E.Entity | None:
        for key in (pid, name):
            if key:
                try:
                    ent = self.reg.by_legacy(key)
                except E.RegistryError:
                    self.notes["name_clash"].append(key)
                    return None
                if ent is not None and ent.kind == "person":
                    return ent
        return None

    def person(self, name: str, pid: str | None = None, source_file: str = "", **fields) -> E.Entity:
        """The person called `name` (or `pid`); created when missing. Fields fill blanks only."""
        name = re.sub(r"\s+", " ", name).strip()
        ent = self._find_person(name, pid)
        if ent is None:
            if source_file and not pid:
                self.notes["created_from_source"].append(f"{name} ({source_file})")
            eid = self.reg.unique_id("person", E.slugify(name))
            ent = self.reg.add(E.Entity(id=eid, kind="person", name=name, **{k: v for k, v in fields.items() if v is not None}))
        else:
            for k, v in fields.items():
                if v is not None and getattr(ent, k) in (None, "", [], {}):
                    setattr(ent, k, v)
        if name and name not in ent.aka and not self._name_taken(name, ent.id):
            self.reg.add_aka(ent.id, name)
        if pid and pid not in ent.aka:
            self.reg.add_aka(ent.id, pid)
        return ent

    def _name_taken(self, name: str, eid: str) -> bool:
        ids = self.reg._legacy.get(name) or []
        return any(i != eid for i in ids)

    def org(self, eid: str, name: str, subtype: str, **fields) -> E.Entity:
        ent = self.reg.get(eid)
        if ent is None:
            ent = self.reg.add(E.Entity(id=eid, kind="org", name=name, subtype=subtype, aka=[name],
                                         **{k: v for k, v in fields.items() if v is not None}))
        else:
            for k, v in fields.items():
                if v is not None and getattr(ent, k) in (None, "", [], {}):
                    setattr(ent, k, v)
            if name not in ent.aka:
                self.reg.add_aka(eid, name)
        return ent

    def party(self, key: str) -> E.Entity:
        names: dict = {}
        try:
            from ..politics.backfill import PARTIES_1946
            names = {p[0]: p[1] for p in PARTIES_1946}
        except Exception:                       # pragma: no cover - the names are cosmetic
            pass
        eid = f"org:party-{E.slugify(key)}"
        ent = self.reg.get(eid)
        if ent is None:
            ent = self.reg.add(E.Entity(id=eid, kind="org", name=names.get(key, key.replace("_", " ").title()), subtype="party",
                                         aka=[key], source="real" if key in names else "engine",
                                         marker="R" if key in names else "◆"))
        return ent

    def office(self, slug: str, name: str, subtype: str, parent: str | None = None) -> E.Entity:
        eid = f"office:{slug}"
        ent = self.reg.get(eid)
        if ent is None:
            ent = self.reg.add(E.Entity(id=eid, kind="office", name=name, subtype=subtype, parent=parent))
        return ent

    @staticmethod
    def _marker(m) -> str:
        m = str(m or "R").strip()
        return m if m in E.MARKERS else ("◆" if m in ("S", "sim") else "R")

    def hold(self, person: E.Entity, office: E.Entity, start, end=None, **extra) -> None:
        self.reg.link(person.id, "holds", office.id, str(start) if start else None, str(end) if end else None, **extra)

    # --- importers
    def import_roster(self, csv_path: Path | None = None) -> int:
        p = Path(csv_path) if csv_path else self.root / "state" / "politicians.csv"
        n = 0
        with p.open(encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                real = str(r.get("real")) == "True"
                m = re.match(r"died (\d{4})", r.get("status") or "")
                seats = [s for s in (r.get("seats") or "").split(";") if s]
                seat = seats[-1].split(":", 1)[1] if seats else None
                ent = self.person(r["name"], pid=r["pid"], source="real" if real else "engine",
                                  marker=self._marker(r.get("marker")), canon="approved",
                                  start=r.get("born") or None, seat=seat, community=r.get("community") or None,
                                  traits={"sex": r.get("sex"), "field": "politics", "first_elected": r.get("first_elected") or None,
                                          "last_seat_year": int(seats[-1].split(":", 1)[0]) if seats else None})
                if m and not ent.end:
                    ent.end, ent.end_reason = m.group(1), "death"
                if r.get("party"):
                    self.reg.link(ent.id, "member_of", self.party(r["party"]).id)
                self.notes["expect_keys"][r["pid"]] = "politics roster"
                n += 1
        return n

    def import_people(self) -> int:
        n = 0
        for f in sorted((self.root / "sim" / "params" / "people").glob("*.yaml")):
            for spec in (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("people", []):
                name = spec.get("name")
                if not name:
                    continue
                ent = self.person(name, source_file=f.name, source="real", marker="R", canon="approved")
                ent.traits.setdefault("death_rule", {k: spec.get(k) for k in ("kind", "q", "date") if spec.get(k) is not None})
                if spec.get("role"):
                    ent.traits.setdefault("role_note", spec["role"])
                self.notes["expect_keys"][name] = f"people {f.name}"
                n += 1
        return n

    def _holder(self, h: dict, src: str, field: str = "politics") -> E.Entity:
        m = self._marker(h.get("marker"))
        ent = self.person(h["name"], source_file=src, source="real" if m != "◆" else "engine", marker=m, canon="approved",
                          seat=h.get("seat") if h.get("seat") not in ("Nominated",) else None)
        return ent

    def import_offices(self) -> int:
        d = self._yaml("state/registries/offices.yaml")
        n = 0
        src = "offices.yaml"

        def add(slug, title, subtype, holders, default_from=None):
            nonlocal n
            off = self.office(slug, title, subtype)
            for h in holders:
                if not isinstance(h, dict) or not h.get("name"):
                    continue
                p = self._holder(h, src)
                self.hold(p, off, h.get("from") or default_from, h.get("to") or h.get("term_to"))
                self.notes["expect_keys"][h["name"]] = "offices.yaml"
                n += 1

        hs = d.get("head_of_state") or {}
        add("head-of-state", hs.get("title", "Head of state"), "head_of_state", hs.get("holders", []))
        pm = d.get("prime_minister") or {}
        add("prime-minister", pm.get("title", "Prime Minister"), "prime_minister", pm.get("holders", []))
        for h in d.get("cabinet") or []:
            title = h["office"]
            sub = "prime_minister" if title.startswith("Prime Minister") else "minister"
            slug = "prime-minister" if sub == "prime_minister" else "minister-" + E.slugify(title)
            add(slug, title if sub == "minister" else "Prime Minister", sub, [h])
        sp = d.get("speaker") or {}
        add("speaker", sp.get("title", "Speaker"), "speaker", sp.get("holders", []))
        sen = d.get("senate") or {}
        add("senator", sen.get("title", "Senator of Kerala"), "senator", sen.get("holders", []))
        pb = d.get("planning_board") or {}
        for h in pb.get("holders", []):
            t = h.get("office", "Member")
            add("planning-board-" + E.slugify(t), f"Kerala Planning Board: {t}", "planning_board_chair" if t == "Chairman" else "board_member", [h])
        return n

    def import_cabinet(self) -> int:
        d = self._yaml("sim/params/cabinet.yaml")
        n = 0
        for a in d.get("appointments", []):
            off = self.office("minister-" + E.slugify(a["portfolio"]), a["portfolio"], "minister")
            p = self.person(a["name"], source_file="cabinet.yaml", source="engine", marker="◆", canon="approved")
            self.hold(p, off, a.get("from"))
            self.notes["expect_keys"][a["name"]] = "cabinet.yaml"
            n += 1
        return n

    def import_community(self) -> int:
        d = self._yaml("sim/params/community.yaml")
        n = 0
        for key, o in (d.get("orgs") or {}).items():
            sub = "religious body" if str(o.get("issue")) == "religion" and "church" in key else "community body"
            self.org(key if key.startswith("org:") else "org:" + key, o["name"], sub, source="real", marker="R", canon="approved",
                     community=o.get("community"), traits={"membership": o.get("membership"), "cohesion": o.get("cohesion"),
                                                           "ally": o.get("ally"), "issue": o.get("issue")})
            self.reg.add_aka(key if key.startswith("org:") else "org:" + key, key)
            self.notes["expect_keys"][key] = "community.yaml"
            n += 1
        return n

    def import_leaders(self) -> int:
        d = self._yaml("sim/params/leaders.yaml")["values"]["leaders"]
        n = 0
        for pkey, spec in d.items():
            party = self.party(pkey)
            off = self.office(f"party-head-{E.slugify(pkey)}", f"Head of {party.name}", "party_head", parent=party.id)
            for role, items in (("head", [spec.get("head")]), ("rival", spec.get("rivals") or []), ("secretary", [spec.get("secretary")])):
                for it in items:
                    if not it or not it.get("name"):
                        continue
                    p = self.person(it["name"], pid=it.get("pid"), source_file="leaders.yaml", source="real", marker="R", canon="approved",
                                    start=str(it["born"]) if it.get("born") else None)
                    if it.get("charisma") is not None:
                        p.traits.setdefault("charisma", it["charisma"])
                    if role == "head":
                        self.hold(p, off, "1952")
                    elif role == "rival":
                        head = (spec.get("head") or {}).get("name")
                        hp = self._find_person(head) if head else None
                        if hp is not None:
                            self.reg.link(p.id, "rival_of", hp.id)
                    self.reg.link(p.id, "member_of", party.id)
                    n += 1
            if not (spec.get("head") or {}).get("name"):
                self.notes.setdefault("vacant_head", []).append(pkey)
        return n

    def import_memberships(self) -> int:
        d = self._yaml("state/registries/memberships.yaml")
        n = 0
        for key, v in d.items():
            if not isinstance(v, dict) or "name" not in v:
                continue
            self.org(f"org:{E.slugify(key)}", v["name"], "international body", source="real", marker="R", canon="approved",
                     start=str(v["exists_from"]) if v.get("exists_from") else None)
            self.reg.add_aka(f"org:{E.slugify(key)}", key)
            n += 1
        return n

    def import_wiki(self) -> int:
        d = self._yaml("wiki/_meta/entities.yaml")
        n = 0
        for rec in d.get("people") or []:
            m = MARK.get(rec.get("status"), "R")
            ent = self.person(rec["title"], source="real" if m != "◆" else "story", marker=m, canon="approved",
                              start=str(rec["born"]) if rec.get("born") else None, page=self._page("people", rec["title"]))
            ent.traits.setdefault("field", None)
            if rec.get("died") and not ent.end:
                ent.end, ent.end_reason = str(rec["died"]), "death"
            if not ent.page:
                ent.page = self._page("people", rec["title"])
            n += 1
        for rec in d.get("institutions") or []:
            m = MARK.get(rec.get("status"), "R")
            eid = f"institution:{E.slugify(rec['title'])}"
            ent = self.reg.get(eid) or self.reg.by_legacy(rec["title"])    # SNDP and NSS already came from community.yaml
            if ent is None:
                self.reg.add(E.Entity(id=eid, kind="institution", name=rec["title"], aka=[rec["title"]],
                                      source="real" if m != "◆" else "story", marker=m, canon="approved",
                                      start=str(rec["date"]) if rec.get("date") else None,
                                      page=self._page("institutions", rec["title"])))
            elif not ent.page:
                ent.page = self._page("institutions", rec["title"])
            n += 1
        return n

    def import_all(self, roster: Path | None = None) -> dict:
        out = {"roster": self.import_roster(roster)}
        out["people"] = self.import_people()
        out["offices"] = self.import_offices()
        out["cabinet"] = self.import_cabinet()
        out["community"] = self.import_community()
        out["leaders"] = self.import_leaders()
        out["memberships"] = self.import_memberships()
        out["wiki"] = self.import_wiki()
        E.apply_tiers(self.reg, self.cfg)
        return out
