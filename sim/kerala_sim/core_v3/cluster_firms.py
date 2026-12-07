"""A17 (1964 builds, V3-401): the steer route for new companies in named taluks, for the Rust engine (econ_rs.mode 2).

A steer item `spawn_company` (top level of `sim/steer/YYYY.yaml`, a list) is validated against the catalogue files and scheduled for its month:

    - id: cl-canara-pharma                       # unique; applied once
      spawn_company:
        company_id: canara_pharma                # the Rust company id
        name: Canara Pharmaceuticals Ltd
        recipe: pharma_formulation               # its line (also its only expansion recipe unless can_expand is given)
        taluk: mangalore                         # where the plant stands (taluks.toml id)
        from: "1964-01"                          # the month the company is formed
        kind: private_dom                        # soe | private_dom (default private_dom)
        ownership: {dom_priv: 1.0}               # state, dom_priv, indian_ext, foreign_fdi; sums to 1
        bank: federal_bank                       # travancore_bank | federal_bank | south_indian_bank | other_banks
        equity_lakh: 30                          # paid in at formation, by the owners' shares
        loan_lakh: 50                            # development-bank term loan at formation (interest and repayment on the book)
        capex_lakh: 70                           # the first plant, ordered at formation
        build_months: 18
        dividend_payout: 0.3
        max_leverage: 3.0
        tranches: [{from: "1964-07", equity_lakh: 10, loan_lakh: 20, capex_lakh: 30}]   # later money and plant, same taluk

Each becomes Rust directives (`SpawnCompany`, `FundCompany`, `AddFacilityProject` with the taluk) queued for the month they are due.
A steer item `set_location` {recipe, shares: {taluk: share}, from} becomes a `SetLocation` directive.
"""
from __future__ import annotations

import re
import tomllib
from functools import lru_cache
from pathlib import Path

CONFIG = Path(__file__).resolve().parents[3] / "rust" / "kerala_econ" / "config" / "kerala_full"
OWNERS = ("state", "dom_priv", "indian_ext", "foreign_fdi")
BANKS = ("travancore_bank", "federal_bank", "south_indian_bank", "other_banks")
KINDS = ("soe", "private_dom")
_ID = re.compile(r"^[a-z][a-z0-9_]*$")
_MONTH = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


@lru_cache(maxsize=1)
def names() -> tuple[frozenset, frozenset]:
    """(recipe ids, taluk ids) from the catalogue files."""
    rec = tomllib.loads((CONFIG / "recipes.toml").read_text(encoding="utf-8"))
    tal = tomllib.loads((CONFIG / "taluks.toml").read_text(encoding="utf-8"))
    return frozenset(r["id"] for r in rec["recipe"]), frozenset(t["id"] for t in tal["taluk"])


def _num(spec: dict, key: str, lo: float = 0.0, default: float | None = None) -> float:
    v = spec.get(key, default)
    if v is None or isinstance(v, bool) or not isinstance(v, (int, float)) or v < lo or v != v:
        raise ValueError(f"spawn_company {spec.get('company_id')}: {key} must be a number >= {lo}, got {v!r}")
    return float(v)


def _month(x, what: str) -> str:
    if not isinstance(x, str) or not _MONTH.match(x):
        raise ValueError(f"{what}: month must be 'YYYY-MM', got {x!r}")
    return x


def validate(spec: dict) -> dict:
    """The checked, normalised spec (raises ValueError saying what is wrong)."""
    recipes, taluks = names()
    cid = spec.get("company_id")
    if not isinstance(cid, str) or not _ID.match(cid):
        raise ValueError(f"spawn_company: company_id {cid!r} must be lower-case letters, digits and underscores")
    if spec.get("recipe") not in recipes:
        raise ValueError(f"spawn_company {cid}: unknown recipe {spec.get('recipe')!r}")
    if spec.get("taluk") not in taluks:
        raise ValueError(f"spawn_company {cid}: unknown taluk {spec.get('taluk')!r}")
    kind = spec.get("kind", "private_dom")
    if kind not in KINDS:
        raise ValueError(f"spawn_company {cid}: kind {kind!r} not in {KINDS}")
    own = dict(spec.get("ownership") or ({"state": 1.0} if kind == "soe" else {"dom_priv": 1.0}))
    if set(own) - set(OWNERS) or abs(sum(float(v) for v in own.values()) - 1.0) > 1e-6 or any(float(v) < 0 for v in own.values()):
        raise ValueError(f"spawn_company {cid}: ownership {own} must use {OWNERS}, non-negative, summing to 1")
    bank = spec.get("bank", "federal_bank")
    if bank not in BANKS:
        raise ValueError(f"spawn_company {cid}: bank {bank!r} not in {BANKS}")
    out = {"company_id": cid, "name": str(spec.get("name", cid)), "recipe": spec["recipe"], "taluk": spec["taluk"], "kind": kind,
           "ownership": {k: float(v) for k, v in own.items()}, "bank": bank, "from": _month(spec.get("from"), f"spawn_company {cid}: from"),
           "equity_lakh": _num(spec, "equity_lakh"), "loan_lakh": _num(spec, "loan_lakh"), "capex_lakh": _num(spec, "capex_lakh"),
           "build_months": int(_num(spec, "build_months", 1, 12)), "dividend_payout": min(1.0, _num(spec, "dividend_payout", 0.0, 0.3)),
           "max_leverage": _num(spec, "max_leverage", 0.0, 3.0), "can_expand": list(spec.get("can_expand") or [spec["recipe"]]),
           "tranches": []}
    if any(r not in recipes for r in out["can_expand"]):
        raise ValueError(f"spawn_company {cid}: can_expand names an unknown recipe")
    for t in spec.get("tranches") or []:
        t = dict(t)
        t.setdefault("company_id", cid)
        out["tranches"].append({"from": _month(t.get("from"), f"spawn_company {cid}: tranche from"), "equity_lakh": _num(t, "equity_lakh", 0.0, 0.0),
                                "loan_lakh": _num(t, "loan_lakh", 0.0, 0.0), "capex_lakh": _num(t, "capex_lakh", 0.0, 0.0),
                                "build_months": int(_num(t, "build_months", 1, out["build_months"]))})
        if out["tranches"][-1]["from"] <= out["from"]:
            raise ValueError(f"spawn_company {cid}: a tranche must come after the formation month")
    return out


def blueprint(s: dict) -> str:
    """The `[[company]]` TOML of a validated spec: an empty plant in the taluk (capacity 0) the first project fills."""
    own = ", ".join(f"{k} = {v}" for k, v in s["ownership"].items())
    ex = ", ".join(f'"{r}"' for r in s["can_expand"])
    return (f'[[company]]\nid = "{s["company_id"]}"\nname = "{s["name"]}"\nkind = "{s["kind"]}"\nbank = "{s["bank"]}"\nownership = {{ {own} }}\n'
            f'deposit_weight = 0.0\ndividend_payout = {s["dividend_payout"]}\nmax_leverage = {s["max_leverage"]}\ncan_expand_recipes = [{ex}]\n'
            f'facilities = [{{ recipe = "{s["recipe"]}", capacity = 0.0, taluk = "{s["taluk"]}" }}]\n')


def schedule(sim, spec: dict) -> list:
    """Validates a `spawn_company` steer item and stores its dated directives in `sim.state.hist["rs_scheduled"]` (list of {from, directive, tag})."""
    from .econ_rs_core import directive
    s = validate(spec)
    q = sim.state.hist.setdefault("rs_scheduled", [])
    cid = s["company_id"]
    if any(x.get("tag") == f"spawn:{cid}" for x in q):
        raise ValueError(f"spawn_company {cid}: scheduled twice")
    d = [(s["from"], directive("SpawnCompany", toml=blueprint(s)))]

    def money(frm, eq, ln, cx, bm):
        out = []
        if eq > 0 or ln > 0:
            out.append((frm, directive("FundCompany", company_id=cid, equity_lakh=eq, loan_lakh=ln)))
        if cx > 0:
            out.append((frm, directive("AddFacilityProject", company_id=cid, recipe_id=s["recipe"], capex_lakh=cx, build_months=bm, taluk_id=s["taluk"])))
        return out
    d += money(s["from"], s["equity_lakh"], s["loan_lakh"], s["capex_lakh"], s["build_months"])
    for t in s["tranches"]:
        d += money(t["from"], t["equity_lakh"], t["loan_lakh"], t["capex_lakh"], t["build_months"])
    q += [{"from": f, "directive": x, "tag": f"spawn:{cid}"} for f, x in d]
    return d


def schedule_location(sim, spec: dict) -> None:
    from .econ_rs_core import directive
    recipes, taluks = names()
    r, sh = spec.get("recipe"), spec.get("shares") or {}
    if r not in recipes or not sh or set(sh) - taluks or any(not isinstance(v, (int, float)) or v < 0 for v in sh.values()) or sum(sh.values()) <= 0:
        raise ValueError(f"set_location: recipe {r!r} and shares {sh!r} must name known recipe and taluks with positive total")
    sim.state.hist.setdefault("rs_scheduled", []).append({"from": _month(spec.get("from"), "set_location: from"), "tag": f"loc:{r}",
                                                          "directive": directive("SetLocation", recipe_id=r, shares=[[k, float(v)] for k, v in sh.items()])})


def schedule_unlock(sim, spec: dict) -> None:
    """A steer item `unlock_recipe` {recipe, from}: opens a recipe whose era has not come (the cluster lines are tagged 1970s and 1980s in the catalogue)."""
    from .econ_rs_core import directive
    r = spec.get("recipe")
    if r not in names()[0]:
        raise ValueError(f"unlock_recipe: unknown recipe {r!r}")
    sim.state.hist.setdefault("rs_scheduled", []).append({"from": _month(spec.get("from"), "unlock_recipe: from"), "tag": f"unlock:{r}",
                                                          "directive": directive("UnlockRecipe", recipe_id=r)})


# A19/A23 (1964 builds, V3-420, D-270/D-271): the Plan-halt cluster policies and the era variants, as steer items. Each is {..., from: "YYYY-MM"}.
TIERS = {"small": 0, "medium": 1, "major": 2}


def _variants() -> dict:
    ov = tomllib.loads((CONFIG / "overlay.toml").read_text(encoding="utf-8"))
    return {v["id"]: v["recipe"] for v in ov.get("variant", [])}


def _taluk_list(spec: dict, key: str, what: str) -> list:
    _, taluks = names()
    t = spec.get(key) or []
    if isinstance(t, str):
        t = [t]
    if not t or set(t) - taluks:
        raise ValueError(f"{what}: {key} must name known taluks, got {t!r}")
    return list(t)


def _recipe_list(spec: dict, what: str) -> list:
    r = spec.get("recipes") or []
    if set(r) - names()[0]:
        raise ValueError(f"{what}: unknown recipes {sorted(set(r) - names()[0])}")
    return list(r)


def schedule_policy(sim, kind: str, spec: dict) -> None:
    """Validates one cluster steer item (`recipe_variant`, `cluster_estate`, `cluster_designate`, `cluster_tax_holiday`, `cluster_supplier`,
    `cluster_anchor`) and stores its dated Rust directive in `sim.state.hist["rs_scheduled"]`."""
    from .econ_rs_core import directive
    frm = _month(spec.get("from"), f"{kind}: from")
    recipes, taluks = names()
    if kind == "recipe_variant":
        v, r = spec.get("variant", ""), spec.get("recipe")
        if r not in recipes or (v and _variants().get(v) != r):
            raise ValueError(f"recipe_variant: variant {v!r} is not a variant of recipe {r!r} (known: {_variants()})")
        d = directive("SetRecipeVariant", recipe_id=r, variant=v or "")
    elif kind == "cluster_estate":
        t = spec.get("tier", "major")
        t = TIERS.get(t, t)
        if t not in (0, 1, 2) or spec.get("taluk") not in taluks:
            raise ValueError(f"cluster_estate: taluk {spec.get('taluk')!r} and tier {t!r} (small, medium, major) must be known")
        d = directive("AddEstate", taluk_id=spec["taluk"], tier=int(t))
    elif kind == "cluster_designate":
        d = directive("DesignateCluster", taluks=_taluk_list(spec, "taluks", kind), recipes=_recipe_list(spec, kind))
    elif kind == "cluster_tax_holiday":
        m = int(_num(spec, "months", 1, 60))
        d = directive("SetSiteTaxHoliday", taluks=_taluk_list(spec, "taluks", kind), recipes=_recipe_list(spec, kind), months=m)
    elif kind == "cluster_supplier":
        d = directive("AddSupplierProg", taluk_id=_taluk_list(spec, "taluks" if "taluks" in spec else "taluk", kind)[0], recipes=_recipe_list(spec, kind))
    elif kind == "cluster_anchor":
        if spec.get("recipe") not in recipes or spec.get("taluk") not in taluks:
            raise ValueError(f"cluster_anchor: unknown recipe {spec.get('recipe')!r} or taluk {spec.get('taluk')!r}")
        d = directive("SetAnchor", recipe_id=spec["recipe"], taluk_id=spec["taluk"], mandate=bool(spec.get("mandate", False)),
                      pref_lakh=_num(spec, "pref_lakh", 0.0, 0.0), pref_months=int(_num(spec, "pref_months", 0, 0)))
    else:
        raise ValueError(f"unknown cluster steer item {kind}")
    sim.state.hist.setdefault("rs_scheduled", []).append({"from": frm, "tag": f"{kind}:{frm}", "directive": d})


POLICY_ITEMS = ("recipe_variant", "cluster_estate", "cluster_designate", "cluster_tax_holiday", "cluster_supplier", "cluster_anchor")


def due(sim, label: str) -> list:
    """The scheduled directives whose month has come (removed from the schedule), in order."""
    q = sim.state.hist.get("rs_scheduled") or []
    now = [x["directive"] for x in q if x["from"] <= label]
    sim.state.hist["rs_scheduled"] = [x for x in q if x["from"] > label]
    return now
