"""The Malayalam Era (Kollavarsham) calendar: dates in ME alongside the Gregorian calendar (T-0080).

The Malayalam calendar is solar and sidereal. A month begins when the sun enters a sidereal sign (the sankranti),
on the same civil day if the sankranti falls before a cutoff time, otherwise on the next day (A-ME3). The year
begins on 1 Chingam (the sun's entry into Leo, mid-August), and ME = AD - 824 from 1 Chingam, AD - 825 before it.

    from kerala_sim import me_calendar as mc
    mc.to_me(datetime.date(1951, 9, 25))          # MEDate(1127, 2, 9) -> "1127 കന്നി 9" / "9 Kanni 1127"
    mc.from_me(1127, 2, 9)                         # datetime.date(1951, 9, 25)
    mc.dual("1951-09-25")                          # "25 September 1951 (9 Kanni 1127)"
    mc.dual("1947-08-15", "ml")                    # "1947 ഓഗസ്റ്റ് 15 (1122 കർക്കടകം 31)"
    mc.fiscal_label(1951)                          # "ME 1127", the financial year that begins in August 1951

The sun's position is Meeus's low-precision solar theory (A-ME1); the sidereal zodiac uses the Lahiri ayanamsa
(A-ME2). Parameters: sim/params/me_calendar.yaml. Published anchors: sim/data/me_calendar_anchors.csv.

The legislature engine's ``chingam_1`` (a fixed 17 August) and ``me_year`` are kept as they are, because approved
runs depend on them (A-ME4); new code should use this module.
"""
from __future__ import annotations

import datetime as dt
import math
from dataclasses import dataclass
from functools import lru_cache

import yaml

from .paths import ROOT

PARAMS = ROOT / "sim" / "params" / "me_calendar.yaml"
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
             "November", "December"]
MONTHS_GREG_ML = ["ജനുവരി", "ഫെബ്രുവരി", "മാർച്ച്", "ഏപ്രിൽ", "മേയ്", "ജൂൺ", "ജൂലൈ", "ഓഗസ്റ്റ്", "സെപ്റ്റംബർ",
                  "ഒക്ടോബർ", "നവംബർ", "ഡിസംബർ"]
J2000 = 2451545.0


@lru_cache(maxsize=1)
def params() -> dict:
    with open(PARAMS, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def months() -> list[dict]:
    return params()["months"]


# ----------------------------------------------------------------------------------------------- the sun's position
def julian_day(t: dt.datetime) -> float:
    """Julian Day of a naive UTC datetime."""
    return t.toordinal() + 1721424.5 + (t.hour + t.minute / 60 + t.second / 3600 + t.microsecond / 3.6e9) / 24


def sun_tropical_longitude(t_utc: dt.datetime) -> float:
    """Apparent geocentric longitude of the sun, degrees (Meeus ch. 25, low precision)."""
    jde = julian_day(t_utc) + params()["sun"]["delta_t_seconds"] / 86400
    T = (jde - J2000) / 36525
    L0 = 280.46646 + 36000.76983 * T + 0.0003032 * T * T
    M = math.radians(357.52911 + 35999.05029 * T - 0.0001537 * T * T)
    C = ((1.914602 - 0.004817 * T - 0.000014 * T * T) * math.sin(M) + (0.019993 - 0.000101 * T) * math.sin(2 * M)
         + 0.000289 * math.sin(3 * M))
    omega = math.radians(125.04 - 1934.136 * T)
    return (L0 + C - 0.00569 - 0.00478 * math.sin(omega)) % 360


def ayanamsa(t_utc: dt.datetime) -> float:
    a = params()["ayanamsa"]
    years = (julian_day(t_utc) - J2000) / 365.25
    return a["j2000_deg"] + a["rate_deg_per_year"] * years


def sun_sidereal_longitude(t_utc: dt.datetime) -> float:
    return (sun_tropical_longitude(t_utc) - ayanamsa(t_utc)) % 360


def sankranti(near: dt.date, deg: float) -> dt.datetime:
    """The UTC instant the sun's sidereal longitude reaches ``deg``, searched within 20 days of ``near``."""
    def off(t):                                  # signed angular distance past the target, in (-180, 180]
        return (sun_sidereal_longitude(t) - deg + 180) % 360 - 180
    lo = dt.datetime.combine(near, dt.time()) - dt.timedelta(days=20)
    hi = lo + dt.timedelta(days=40)
    if not (off(lo) < 0 <= off(hi)):
        raise ValueError(f"no sankranti for {deg} deg near {near}")
    for _ in range(40):                          # bisection to well under a second
        mid = lo + (hi - lo) / 2
        if off(mid) < 0:
            lo = mid
        else:
            hi = mid
    return hi


# ------------------------------------------------------------------------------------------------------ month starts
def sun_times(d: dt.date) -> tuple[float, float]:
    """Sunrise and sunset at the rule's place, in local hours (NOAA's approximate equations; about a minute)."""
    rule = params()["day_rule"]
    lat, lon, tz = rule["place"]["lat"], rule["place"]["lon"], rule["timezone_hours"]
    n = d.timetuple().tm_yday
    g = 2 * math.pi / 365 * (n - 1)
    eqt = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g)
                    - 0.040849 * math.sin(2 * g))
    decl = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g)
            + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    phi = math.radians(lat)
    ha = math.degrees(math.acos(math.cos(math.radians(90.833)) / (math.cos(phi) * math.cos(decl))
                                - math.tan(phi) * math.tan(decl)))
    noon = 720 - 4 * lon - eqt                    # minutes UTC
    rise, sett = noon - 4 * ha, noon + 4 * ha
    return rise / 60 + tz, sett / 60 + tz


def _local_day(t_utc: dt.datetime) -> dt.date:
    """The civil day on which a sankranti at ``t_utc`` begins its month (A-ME3): the same day if it falls within the
    first three fifths of the daytime there, else the next day. A sankranti before sunrise belongs to that day."""
    rule = params()["day_rule"]
    local = t_utc + dt.timedelta(hours=rule["timezone_hours"])
    rise, sett = sun_times(local.date())
    cutoff = rise + rule["fraction_of_daytime"] * (sett - rise)
    hour = local.hour + local.minute / 60 + local.second / 3600
    return local.date() if hour < cutoff else local.date() + dt.timedelta(days=1)


def _check_range(year: int):
    lo, hi = params()["era"]["range"]
    if not lo <= year <= hi:
        raise ValueError(f"year {year} outside the calendar's range {lo}-{hi}")


@lru_cache(maxsize=1024)
def month_starts(me_year: int) -> tuple[dt.date, ...]:
    """The 12 Gregorian dates of 1 Chingam ... 1 Karkidakam of ``me_year``, then 1 Chingam of the next year."""
    g = me_year + params()["era"]["offset_from_chingam"]          # the Gregorian year in which the ME year begins
    _check_range(g)
    out = []
    near = dt.date(g, 8, 17)
    for mo in months() + [months()[0]]:
        start = _local_day(sankranti(near, mo["deg"]))
        out.append(start)
        near = start + dt.timedelta(days=30)
    return tuple(out)


def chingam_1(gregorian_year: int) -> dt.date:
    """1 Chingam of the ME year that begins in ``gregorian_year``."""
    return month_starts(gregorian_year - params()["era"]["offset_from_chingam"])[0]


# ---------------------------------------------------------------------------------------------------------- dates
@dataclass(frozen=True)
class MEDate:
    year: int
    month: int          # 1-12, Chingam = 1
    day: int

    @property
    def name_ml(self) -> str:
        return months()[self.month - 1]["ml"]

    @property
    def name_en(self) -> str:
        return months()[self.month - 1]["en"]

    def format(self, lang: str = "en") -> str:
        """"9 Kanni 1127" (en) or "1127 കന്നി 9" (ml)."""
        return f"{self.year} {self.name_ml} {self.day}" if lang == "ml" else f"{self.day} {self.name_en} {self.year}"

    def __str__(self) -> str:
        return self.format()


def me_year_of(d: dt.date) -> int:
    off = params()["era"]["offset_from_chingam"]
    return d.year - off if d >= chingam_1(d.year) else d.year - off - 1


def to_me(d: dt.date | str) -> MEDate:
    if isinstance(d, str):
        d = dt.date.fromisoformat(d)
    y = me_year_of(d)
    starts = month_starts(y)
    for i in range(12):
        if starts[i] <= d < starts[i + 1]:
            return MEDate(y, i + 1, (d - starts[i]).days + 1)
    raise AssertionError(f"{d} not within ME {y}")


def from_me(year: int, month: int, day: int) -> dt.date:
    starts = month_starts(year)
    if not 1 <= month <= 12:
        raise ValueError(f"month {month} not in 1-12")
    d = starts[month - 1] + dt.timedelta(days=day - 1)
    if not 1 <= day or d >= starts[month]:
        raise ValueError(f"{months()[month - 1]['en']} {year} has {(starts[month] - starts[month - 1]).days} days")
    return d


def month_length(year: int, month: int) -> int:
    s = month_starts(year)
    return (s[month] - s[month - 1]).days


# ------------------------------------------------------------------------------------------------------- formatting
def gregorian(d: dt.date, lang: str = "en") -> str:
    return f"{d.year} {MONTHS_GREG_ML[d.month - 1]} {d.day}" if lang == "ml" else \
        f"{d.day} {MONTHS_EN[d.month - 1]} {d.year}"


def dual(d: dt.date | str, lang: str = "en") -> str:
    """"25 September 1951 (9 Kanni 1127)" or, in Malayalam, "1951 സെപ്റ്റംബർ 25 (1127 കന്നി 9)"."""
    if isinstance(d, str):
        d = dt.date.fromisoformat(d)
    return f"{gregorian(d, lang)} ({to_me(d).format(lang)})"


def span(year: int, month: int, lang: str = "en") -> str:
    """The ME months a Gregorian month spans: "1127 Chingam–Kanni" (or across a year end, "1126 Karkidakam–1127
    Chingam")."""
    a = to_me(dt.date(year, month, 1))
    nxt = dt.date(year + (month == 12), month % 12 + 1, 1)
    b = to_me(nxt - dt.timedelta(days=1))
    name = (lambda m: m.name_ml) if lang == "ml" else (lambda m: m.name_en)
    if a.year == b.year:
        return f"{a.year} {name(a)}–{name(b)}" if a.month != b.month else f"{a.year} {name(a)}"
    return f"{a.year} {name(a)}–{b.year} {name(b)}"


def fiscal_label(year: int) -> str:
    """The financial year that begins in August of ``year`` ("ME 1127" for 1951); equals the legacy ``year - 824``."""
    return f"ME {year - params()['era']['offset_from_chingam']}"
