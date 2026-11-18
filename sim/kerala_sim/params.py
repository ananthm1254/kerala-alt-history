"""Frozen engine parameters. Backtests write them; canon runs read them (never refit silently)."""
from __future__ import annotations

import yaml

from .paths import SIM
from kerala_sim import yamlcache

PARAMS = SIM / "params"


def save(name: str, values: dict, meta: dict | None = None) -> None:
    PARAMS.mkdir(exist_ok=True)
    doc = {"meta": meta or {}, "values": {k: (float(v) if hasattr(v, "__float__") else v) for k, v in values.items()}}
    (PARAMS / f"{name}.yaml").write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")


def load(name: str) -> dict:
    return yamlcache.load((PARAMS / f"{name}.yaml"))["values"]


def demography():
    from .engines.demography import DemogParams
    v = load("demography")
    return DemogParams(cbr=v["cbr"], cdr_pre=v["cdr_pre"], cdr_floor=v["cdr_floor"], T0=v["T0"], D=v["D"],
                       w=v["w"], f=(0.0, v["f_christian"], v["f_muslim"]), conv=v["conv"])


def fiscal():
    from .engines.economy import FiscalParams
    return FiscalParams(rho=load("fiscal")["rho"])


def military():
    from .engines.military import MilParams
    v = load("military")
    return MilParams(q=v["q"], F=v["F"], Qe=v["Qe"], beta=v["beta"])


def society():
    """Literacy block fitted by backtests/bt_society.py; other society parameters are assumptions (defaults)."""
    from .engines.society import SocietyParams, STRATA
    v = load("society")
    p = SocietyParams()
    p.T = v["T"]
    p.trad_m = {s: v[f"trad_m_{s}"] for s in STRATA}
    p.trad_f = {s: v[f"trad_f_{s}"] for s in STRATA}
    return p
