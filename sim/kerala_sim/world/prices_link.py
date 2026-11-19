"""D42 O03 (A-D42-O03): money's CPI, the owner, for the engines that used econ.year's own annual CPI (abroad, fisheries, environment, infra,
distribution). Before `cpi_for_readers.from` (params/money_v2.yaml, 1959) every function returns the reader's old expression, so the approved
years are untouched.

Money's `cpi_kerala` is on a 1939 = 100 base; econ's index is about 1 in 1952. The readers keep bases on econ's scale (cpi0, cpi_ref, gdp0), so
money's figure is put on econ's scale by one fixed factor from the approved 1958: econ.year cpi 1958 over the mean of money's twelve 1958 months.

- `cpi`: money's latest month (`~money.month cpi_kerala`, the month before), for prices and monthly values;
- `cpi_year`: money's mean over the last closed year (`~money.month cpi_mean_last_year`), to deflate econ.year's annual nominal GDP, which is
  the same closed year (econ publishes econ.year in December);
- `cpi_rel`: `cpi` over a base.
Readers declare `~money.month`. prod.py:60-66 is deliberately not a reader: there econ's value added is deflated by econ's own CPI, a pair."""
from __future__ import annotations

from ..econ import monthly


def cfg() -> dict:
    return monthly.money_config().get("cpi_for_readers") or {}


def live(year: int) -> bool:
    return int(year) >= int(cfg().get("from", 9999))


def factor() -> float:
    ch = cfg()["chain"]
    return float(ch["econ_cpi"]) / float(ch["money_cpi_mean"])


def _legacy(ey: dict, default: float) -> float:
    return float((ey or {}).get("cpi", default) or default)


def _money(world, reader: str) -> dict:
    try:
        return world.get("~money.month", reader) or {}
    except KeyError:
        return {}


def cpi(world, reader: str, year: int, ey: dict, default: float = 1.0) -> float:
    """Money's CPI of the month before, on econ's scale; econ.year's own CPI before the switch year (or if money has not published)."""
    if not live(year):
        return _legacy(ey, default)
    c = _money(world, reader).get("cpi_kerala")
    return float(c) * factor() if c else _legacy(ey, default)


def cpi_year(world, reader: str, year: int, ey: dict, default: float = 1.0) -> float:
    """Money's mean CPI over the last closed year, on econ's scale (the deflator matching econ.year's annual nominal figures)."""
    if not live(year):
        return _legacy(ey, default)
    c = _money(world, reader).get("cpi_mean_last_year")
    return float(c) * factor() if c else _legacy(ey, default)


def cpi_rel(world, reader: str, year: int, ey: dict, base: float) -> float:
    """`cpi` over `base` (the reader's opening CPI); before the switch the old `econ.year cpi (or base) / base`."""
    return cpi(world, reader, year, ey, base) / max(float(base), 1e-12)


def mean_last_year(history: list, month: int) -> float | None:
    """The mean of the previous calendar year's twelve months from a monthly history that does not yet hold `month` of this year."""
    k = int(month) - 1                                   # this year's months already in the history
    if len(history) < k + 12:
        return None
    h = history[len(history) - k - 12: len(history) - k]
    return sum(float(x) for x in h) / 12.0
