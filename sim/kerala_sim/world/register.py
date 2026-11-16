"""D22 section 5 (G1): the owner and entity register. Pure functions and a small data class; no World, no draws.

Records
  owner   {id, name, class, community?, home?}             a family or house (`group:kandathil`), the state (`state:kerala`), a foreign
                                                           parent (`foreign:harrisons-crosfield`), an institution, the dispersed public
                                                           (`public:<class>`). `class` is one of OWNER_CLASSES.
  entity  {id, name, kind, sector, capital, listed?}       a company, bank, holding body, insurer, chit firm or society. `capital` is the
                                                           capital employed in Rs lakh at the opening's prices; a pure holding body has
                                                           capital 0 (its value is its holdings, so nothing is counted twice).
  link    {type, src, dst, share?, from, to?, source|assumption}
                                                           `holds` (equity, src owner or entity), `manages` (managing agency),
                                                           `operates` (entity -> prod work id), `lends`, `heads`. Links are dated and
                                                           append-only: a change closes a link (`to`) and opens another (A-FS-G2).

Ownership and control (D22 5.3, A-FS-G1)
  A[j, e] direct share of entity j in entity e; D[o, e] direct share of owner o in entity e (each column sums to at most 1).
  U = D (I - A)^-1: ultimate cash-flow rights (integrated ownership).
  Control by the weakest link (La Porta et al. 1999): an owner's voting rights in e are its direct share plus, for each entity j it
  controls, min(its rights in j, A[j, e]); it controls e if those rights are the largest and reach the threshold (0.20 listed, 0.50
  unlisted). A managing agency controls an entity unless some owner holds a majority of its voting rights (A-FS-G1: the agency
  override yields to a majority owner, so a state-majority company with private managing agents stays in the state's group).
  The ultimate controller follows controlling entities up to an owner. A group is the set of entities with the same ultimate controller.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass, field

import numpy as np

OWNER_CLASSES = ("state", "kerala_private", "household", "public", "cooperative", "institution",
                 "foreign_sterling", "foreign_indian", "foreign_other")
# the firms block's owner keys (econ/firms.py OWNERS) -> D22 owner classes (A-FS-O1)
FIRMS_OWNER_MAP = {"state": "state", "kerala": "kerala_private", "eur": "foreign_sterling", "outside": "foreign_indian",
                   "mission": "institution", "coop": "cooperative"}
LINK_TYPES = ("holds", "manages", "operates", "lends", "heads")


def _ym(label: str | None) -> tuple[int, int] | None:
    if label is None:
        return None
    s = str(label)
    y = int(s[:4])
    m = int(s[5:7]) if len(s) >= 7 else 1
    return y, m


def valid_at(link: dict, label: str) -> bool:
    """A link is valid in month `label` if from <= label and (no `to` or label < to)."""
    t = _ym(label)
    f = _ym(link.get("from")) or (0, 0)
    to = _ym(link.get("to"))
    return f <= t and (to is None or t < to)


@dataclass
class Register:
    owners: dict = field(default_factory=dict)       # id -> record
    entities: dict = field(default_factory=dict)     # id -> record
    links: list = field(default_factory=list)        # append-only
    meta: dict = field(default_factory=dict)

    # ----------------------------------------------------------------------------------------------------- building
    def add_owner(self, rec: dict) -> None:
        if rec["id"] in self.owners or rec["id"] in self.entities:
            raise ValueError(f"duplicate register id {rec['id']}")
        if rec.get("class") not in OWNER_CLASSES:
            raise ValueError(f"owner {rec['id']}: class {rec.get('class')!r} not in {OWNER_CLASSES}")
        self.owners[rec["id"]] = dict(rec)

    def add_entity(self, rec: dict) -> None:
        if rec["id"] in self.entities or rec["id"] in self.owners:
            raise ValueError(f"duplicate register id {rec['id']}")
        r = dict(rec)
        r.setdefault("capital", 0.0)
        r.setdefault("listed", False)
        self.entities[r["id"]] = r

    def add_link(self, rec: dict) -> None:
        if rec.get("type") not in LINK_TYPES:
            raise ValueError(f"link type {rec.get('type')!r}")
        if not (rec.get("source") or rec.get("assumption")):
            raise ValueError(f"link {rec} has neither source nor assumption")
        self.links.append(dict(rec))

    def close_link(self, index: int, label: str) -> None:
        """End link `index` at `label` (append-only: the record stays, only its `to` is set, once)."""
        if self.links[index].get("to") is not None:
            raise ValueError("link already closed; ownership history is never rewritten")
        self.links[index]["to"] = label

    def change_holding(self, src: str, dst: str, share: float, label: str, **why) -> None:
        """Close the valid `holds` link src -> dst (if any) and open a new one with `share` (0 closes only)."""
        for i, ln in enumerate(self.links):
            if ln["type"] == "holds" and ln["src"] == src and ln["dst"] == dst and valid_at(ln, label):
                self.close_link(i, label)
        if share > 0:
            self.add_link({"type": "holds", "src": src, "dst": dst, "share": float(share), "from": label, **why})

    # ----------------------------------------------------------------------------------------------------- reading
    def valid(self, label: str, type_: str | None = None) -> list[dict]:
        return [ln for ln in self.links if (type_ is None or ln["type"] == type_) and valid_at(ln, label)]

    def entity_ids(self, label: str | None = None) -> list[str]:
        out = []
        for eid, e in self.entities.items():
            if label is None or (valid_at({"from": e.get("start"), "to": e.get("end")}, label)):
                out.append(eid)
        return sorted(out)

    def matrices(self, label: str) -> tuple[list[str], list[str], np.ndarray, np.ndarray]:
        """(owner ids, entity ids, D, A) from the `holds` links valid at `label`."""
        ents = self.entity_ids(label)
        owns = sorted(self.owners)
        ei = {e: i for i, e in enumerate(ents)}
        oi = {o: i for i, o in enumerate(owns)}
        D = np.zeros((len(owns), len(ents)))
        A = np.zeros((len(ents), len(ents)))
        for ln in self.valid(label, "holds"):
            if ln["dst"] not in ei:
                continue
            if ln["src"] in oi:
                D[oi[ln["src"]], ei[ln["dst"]]] += ln["share"]
            elif ln["src"] in ei:
                A[ei[ln["src"]], ei[ln["dst"]]] += ln["share"]
            else:
                raise KeyError(f"holds link from unknown id {ln['src']}")
        return owns, ents, D, A

    def to_plain(self) -> dict:
        return {"meta": copy.deepcopy(self.meta), "owners": copy.deepcopy(self.owners),
                "entities": copy.deepcopy(self.entities), "links": copy.deepcopy(self.links)}

    @classmethod
    def from_plain(cls, d: dict) -> "Register":
        return cls(owners=copy.deepcopy(d.get("owners", {})), entities=copy.deepcopy(d.get("entities", {})),
                   links=copy.deepcopy(d.get("links", [])), meta=copy.deepcopy(d.get("meta", {})))


# --------------------------------------------------------------------------------------------------------- the algebra
def check_columns(D: np.ndarray, A: np.ndarray, tol: float = 1e-9) -> None:
    cols = D.sum(axis=0) + A.sum(axis=0)
    bad = np.where(cols > 1 + tol)[0]
    if len(bad):
        raise ValueError(f"holdings in entities {list(bad)} sum above 1: {cols[bad]}")


def integrated(D: np.ndarray, A: np.ndarray) -> np.ndarray:
    """U = D (I - A)^-1 (ultimate cash-flow rights). Refuses a cross-holding cycle that does not converge (spectral radius >= 1)."""
    n = A.shape[0]
    if n == 0:
        return D.copy()
    check_columns(D, A)
    rho = max(abs(np.linalg.eigvals(A))) if n else 0.0
    if rho >= 1 - 1e-12:
        raise ValueError(f"cross-holdings do not converge (spectral radius {rho:.6f})")
    return D @ np.linalg.inv(np.eye(n) - A)


def control_rights(D: np.ndarray, A: np.ndarray, thresholds: np.ndarray, rounds: int = 50) -> tuple[np.ndarray, np.ndarray]:
    """Weakest-link voting rights V (owner x entity) and the direct controller of each entity.

    V[o, e] = D[o, e] + sum over entities j controlled (ultimately) by o of min(V[o, j], A[j, e]). Iterated to a fixed point (a chain
    of length L settles in L rounds). Returns (V, ctrl) with ctrl[e] = owner index or -1 (no owner reaches the threshold)."""
    n_o, n_e = D.shape
    V = D.copy()
    ctrl = np.full(n_e, -1)
    for _ in range(rounds):
        ctrl_new = np.full(n_e, -1)
        for e in range(n_e):
            o = int(np.argmax(V[:, e])) if n_o else -1
            if o >= 0 and V[o, e] >= thresholds[e] - 1e-12 and np.sum(np.isclose(V[:, e], V[o, e])) == 1:
                ctrl_new[e] = o
        V_new = D.copy()
        for j in range(n_e):
            o = ctrl_new[j]
            if o < 0:
                continue
            for e in range(n_e):
                if A[j, e] > 0:
                    V_new[o, e] += min(V[o, j], A[j, e])
        if np.array_equal(ctrl_new, ctrl) and np.allclose(V_new, V):
            break
        V, ctrl = V_new, ctrl_new
    return V, ctrl


def analyse(reg: Register, label: str, threshold_listed: float = 0.20, threshold_unlisted: float = 0.50) -> dict:
    """Integrated ownership, control, groups and wedges at `label`."""
    owns, ents, D, A = reg.matrices(label)
    U = integrated(D, A)
    thr = np.array([threshold_listed if reg.entities[e].get("listed") else threshold_unlisted for e in ents])
    # dispersed holders (`public:*`, class public or household) vote but never control (A-FS-G1)
    mask = np.array([0.0 if (o.startswith("public:") or reg.owners[o]["class"] in ("public", "household")) else 1.0 for o in owns])
    V, ctrl = control_rights(D * mask[:, None], A, thr)
    managers = {}
    for ln in reg.valid(label, "manages"):
        managers.setdefault(ln["dst"], ln["src"])
    controller = {}
    for k, e in enumerate(ents):
        top = float(V[:, k].max()) if len(owns) else 0.0
        if e in managers and top <= 0.5:
            controller[e] = {"by": managers[e], "via": "managing agency", "rights": None}
        elif ctrl[k] >= 0:
            controller[e] = {"by": owns[ctrl[k]], "via": "votes", "rights": float(V[ctrl[k], k])}
        else:
            controller[e] = {"by": None, "via": "dispersed", "rights": top}
    groups: dict[str, list[str]] = {}
    for e, c in controller.items():
        if c["by"]:
            groups.setdefault(c["by"], []).append(e)
    wedge = {}
    for k, e in enumerate(ents):
        c = controller[e]
        if c["by"] in owns:
            o = owns.index(c["by"])
            ctrl_r = 1.0 if c["via"] == "managing agency" else float(V[o, k])   # the contract carries full control (A-FS-G1)
            wedge[e] = ctrl_r - float(U[o, k])
        else:
            wedge[e] = None
    return {"owners": owns, "entities": ents, "D": D, "A": A, "U": U, "V": V, "controller": controller, "groups": groups,
            "wedge": wedge}


def concentration(reg: Register, label: str, an: dict, bins: dict) -> dict:
    """Shares of modern capital: by owner class (cash-flow, entities through U plus bins) and the top 5, 10 and 20 owners by owned
    capital (cash-flow) and by controlled capital (the full capital of the entities each controls).

    bins: {sector: {owner_class: capital}} -- the unnamed remainder (A-FS-1)."""
    owns, ents, U = an["owners"], an["entities"], an["U"]
    cap = np.array([float(reg.entities[e].get("capital", 0.0)) for e in ents])
    owned = U @ cap if len(owns) else np.zeros(0)
    by_class: dict[str, float] = {c: 0.0 for c in OWNER_CLASSES}
    for i, o in enumerate(owns):
        by_class[reg.owners[o]["class"]] += float(owned[i])
    unowned = float(cap.sum() - owned.sum())                  # capital of entities not fully held by a register owner: the public
    by_class["public"] += unowned
    for sec, row in bins.items():
        for c, v in row.items():
            by_class[c] += float(v)
    total = sum(by_class.values())
    controlled = {o: 0.0 for o in owns}
    for e, c in an["controller"].items():
        if c["by"] in controlled:
            controlled[c["by"]] += float(reg.entities[e].get("capital", 0.0))
    # groups only: houses and foreign parents, not the state or the public
    is_group = lambda o: reg.owners[o]["class"] not in ("state", "public", "household") and not o.startswith("public:")   # noqa: E731
    owned_g = sorted(((float(owned[i]), o) for i, o in enumerate(owns) if is_group(o)), reverse=True)
    ctrl_g = sorted(((v, o) for o, v in controlled.items() if is_group(o)), reverse=True)
    top = lambda lst, n: sum(v for v, _ in lst[:n]) / total if total else 0.0   # noqa: E731
    return {"total_capital": total, "by_class": by_class,
            "share_by_class": {c: (v / total if total else 0.0) for c, v in by_class.items()},
            "top_owned": {n: top(owned_g, n) for n in (5, 10, 20)},
            "top_controlled": {n: top(ctrl_g, n) for n in (5, 10, 20)},
            "largest_owned": [(o, v) for v, o in owned_g[:10]]}
