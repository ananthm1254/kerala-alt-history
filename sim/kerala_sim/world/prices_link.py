"""D42 O03 (A-D42-O03): money's CPI, the owner, for the engines that used econ.year's own annual CPI (abroad, fisheries, environment, infra,
distribution). Before `cpi_for_readers.from` (params/money_v2.yaml, 1959) every function returns the reader's old expression, so the approved
years are untouched.

Money's `cpi_kerala` is on a 1939 = 100 base; econ's index is about 1 in 1952. The readers keep bases on econ's scale (cpi0, cpi_ref, gdp0), so
money's figure is put on econ's scale by one fixed factor from the approved 1958: econ.year cpi 1958 over the mean of money's twelve 1958 months.

- `cpi`: money's latest month (`~money.month cpi_kerala`, the month before), for prices and monthly values;
- `cpi_year`: money's mean over the year econ.year describes (`~money.month cpi_year_mean`, of year `cpi_year_mean_of`), to deflate
  econ.year's annual nominal GDP. econ closes and publishes econ.year in December, so a reader in month m+1 sees, for months 1-11, the year
  before and, in December's record, the year just ending: money publishes the year before's mean in months 1-11 and this year's (its eleven
  months and December's) in December;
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
    mo = _money(world, reader)
    c = mo.get("cpi_year_mean")
    if not c or ((ey or {}).get("year") is not None and int(mo.get("cpi_year_mean_of", -1)) != int(float(ey["year"]))):
        return _legacy(ey, default)                     # no mean, or not the year econ.year describes
    return float(c) * factor()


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


def closed_year_mean(history: list, year: int, month: int, cpi_now: float) -> tuple[int, float | None]:
    """(year, mean CPI) of the year econ.year will describe when this month's record is read: in December this year (its eleven months in
    the history and `cpi_now`), else the year before."""
    if int(month) == 12:
        if len(history) < 11:
            return int(year), None
        return int(year), (sum(float(x) for x in history[-11:]) + float(cpi_now)) / 12.0
    return int(year) - 1, mean_last_year(history, month)
