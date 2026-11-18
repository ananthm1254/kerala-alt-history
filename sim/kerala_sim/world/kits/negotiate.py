"""K7 negotiation kit v1 (sim/BUILD-PLAN.md P1-2): menus as data (sim/params/negotiations/<year>.yaml), drawn with
kits.negotiate so the probabilities are the canon's. A-NG1: all of a year's menus are drawn at the year's first month,
in file order (as the canon did); A-NG2: a canon-setting outcome in a native year is a proposal, never applied."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import yaml

from ...paths import SIM
from ...monthly import kits
from .. import effects
from kerala_sim import yamlcache

FOLDER: Path | None = None


@dataclass(frozen=True)
class Menu:
    key: str
    title: str
    options: dict
    mods: dict
    mods_if: tuple
    kind: str = "menu"
    lo: int | None = None
    hi: int | None = None
    month: object = None        # str | {"from_menu": key} | None
    canon: bool = True
    requires: dict | None = None  # {menu: earlier key, equals: str | startswith: str}: else the result is void (A-NG4)
    effects: dict = field(default_factory=dict)


@dataclass
class MenuFile:
    year: str
    seed_offset: int
    menus: list                 # list[Menu] in file order


def load(year: str, folder: Path | None = None) -> MenuFile | None:
    """sim/params/negotiations/{year}.yaml (utf-8) or None if the file does not exist. Validate: keys unique; kind
    menu needs options; uniform_int needs lo and hi; mods_if refers only to menus earlier in the file (else ValueError)."""
    target_dir = folder or FOLDER or (SIM / "params" / "negotiations")
    path = target_dir / f"{year}.yaml"
    if not path.is_file():
        return None

    raw = yamlcache.load(path) or {}
    year_str = str(raw.get("year", year))
    seed_offset = int(raw.get("seed_offset", 2))
    menus_data = raw.get("menus") or []

    menus: list[Menu] = []
    seen_keys: set[str] = set()

    for m in menus_data:
        key = m["key"]
        if key in seen_keys:
            raise ValueError(f"Duplicate menu key: {key}")

        kind = m.get("kind", "menu")
        if kind == "menu":
            options = m.get("options")
            if not options or not isinstance(options, dict):
                raise ValueError(f"Menu '{key}' of kind 'menu' requires options dict")
        elif kind == "uniform_int":
            if m.get("lo") is None or m.get("hi") is None:
                raise ValueError(f"Menu '{key}' of kind 'uniform_int' requires lo and hi")
        else:
            raise ValueError(f"Unknown kind '{kind}' for menu '{key}'")

        mods_if = tuple(m.get("mods_if") or ())
        for item in mods_if:
            ref_menu = item.get("menu")
            if ref_menu not in seen_keys:
                raise ValueError(
                    f"mods_if in '{key}' refers to menu '{ref_menu}' which is not earlier in the file"
                )

        req = m.get("requires")
        if req is not None and (req.get("menu") not in seen_keys or not ({"equals", "startswith"} & set(req))):
            raise ValueError(f"requires in '{key}' must name an earlier menu and give equals or startswith")

        eff = m.get("effects") or {}
        effects.validate(eff, key, m.get("options") or {})

        menu = Menu(
            key=key,
            title=m.get("title", key),
            options=dict(m.get("options") or {}),
            mods=dict(m.get("mods") or {}),
            mods_if=mods_if,
            kind=kind,
            lo=m.get("lo"),
            hi=m.get("hi"),
            month=m.get("month"),
            canon=m.get("canon", True),
            requires=req,
            effects=eff,
        )
        menus.append(menu)
        seen_keys.add(key)

    return MenuFile(year=year_str, seed_offset=seed_offset, menus=menus)


def draw_menu(menu: Menu, rng, done: dict) -> dict:
    """menu: mods = dict(menu.mods) plus, for each mods_if item whose earlier outcome (done[item["menu"]]["outcome"])
    startswith item["startswith"] (or equals item["equals"] when given), mods[item["reason"]] = item["mult"];
    return kits.negotiate(rng, menu.title, menu.options, mods). Pass `mods` as {} when empty (kits returns mods or {}).
    uniform_int: {"outcome": str(int(rng.integers(menu.lo, menu.hi))), "probs": {f"uniform {lo}-{hi - 1}": 1.0},
    "draw": None}."""
    if menu.kind == "uniform_int":
        return {
            "negotiation": menu.title,
            "outcome": str(int(rng.integers(menu.lo, menu.hi))),
            "probs": {f"uniform {menu.lo}-{menu.hi - 1}": 1.0},
            "draw": None,
        }
    mods = dict(menu.mods)
    for item in menu.mods_if:
        earlier = str(done[item["menu"]]["outcome"])
        match = False
        if "equals" in item:
            match = (earlier == item["equals"])
        elif "startswith" in item:
            match = earlier.startswith(item["startswith"])
        if match:
            mods[item["reason"]] = item["mult"]
    return kits.negotiate(rng, menu.title, menu.options, mods if mods else {})


def month_of(menu: Menu, done: dict) -> str | None:
    """menu.month if a string; done[from_menu]["outcome"] if {"from_menu": k}; else None."""
    if isinstance(menu.month, str):
        return menu.month
    if isinstance(menu.month, dict) and "from_menu" in menu.month:
        ref_key = menu.month["from_menu"]
        if ref_key in done and "outcome" in done[ref_key]:
            return done[ref_key]["outcome"]
    return None


def requirement_met(menu: Menu, done: dict) -> bool:
    """True when the menu has no `requires`, or the earlier menu's outcome equals / starts with the given text."""
    req = menu.requires
    if not req:
        return True
    earlier = str(done[req["menu"]]["outcome"])
    return earlier == req["equals"] if "equals" in req else earlier.startswith(req["startswith"])


def draw_file(mf: MenuFile, rng) -> dict:
    """{key: result} for every menu in order (draw_menu with the results so far). A-NG4: a menu whose `requires` is not
    met is still drawn, so later draws do not shift, but its result gets "void": True and is never proposed."""
    results: dict = {}
    for m in mf.menus:
        results[m.key] = draw_menu(m, rng, results)
        if not requirement_met(m, results):
            results[m.key]["void"] = True
    return results
