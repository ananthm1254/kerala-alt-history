"""Moving festival dates computed, not looked up (the panchang sites were unreachable, 2026-10-20).

* Onam (Thiruvonam): the day in Chingam (Sun in sidereal Leo, 120-150 deg) on which the Moon is in the Thiruvonam
  (Shravana) nakshatra, 280-293.33 deg sidereal, at Kerala sunrise (about 06:15 IST); the second such day when there
  are two.
* Thrissur Pooram: the day in Medam (Sun 0-30 deg sidereal) with the Moon in Pooram (Purva Phalguni, 133.33-146.67)
  at sunset; the second when there are two.
* Vishu: 1 Medam, the day of the Sun's sidereal ingress (the next day if it falls after sunset).
* Easter: the Gregorian computus. Eid al-Fitr and Eid al-Adha: the tabular Islamic calendar (Kerala's sighting can
  differ by a day or two).

Ephemeris: low-precision Sun (Meeus ch. 25) and Moon (Meeus ch. 47, the 24 largest longitude terms; about 0.05 deg),
Lahiri ayanamsa 23.85 deg at J2000 moving 50.29" a year. Dates are good to about a day near star boundaries (A-CA1).
"""
from __future__ import annotations

import datetime as dt
import math

SUNRISE_UT = 0.75 / 24      # 06:15 IST
NOON_UT = 6.75 / 24
SUNSET_UT = 13.0 / 24       # 18:30 IST


def jd(d: dt.date, frac: float = 0.0) -> float:
    return d.toordinal() + 1721424.5 + frac


def _sun_lon(J: float) -> float:
    T = (J - 2451545.0) / 36525
    L0 = 280.46646 + 36000.76983 * T
    M = math.radians(357.52911 + 35999.05029 * T)
    C = (1.914602 - 0.004817 * T) * math.sin(M) + 0.019993 * math.sin(2 * M) + 0.000289 * math.sin(3 * M)
    return (L0 + C) % 360


_MOON = [  # (D, M, M', F, coefficient 1e-6 deg)
    (0, 0, 1, 0, 6288774), (2, 0, -1, 0, 1274027), (2, 0, 0, 0, 658314), (0, 0, 2, 0, 213618), (0, 1, 0, 0, -185116),
    (0, 0, 0, 2, -114332), (2, 0, -2, 0, 58793), (2, -1, -1, 0, 57066), (2, 0, 1, 0, 53322), (2, -1, 0, 0, 45758),
    (0, 1, -1, 0, -40923), (1, 0, 0, 0, -34720), (0, 1, 1, 0, -30383), (2, 0, 0, -2, 15327), (0, 0, 1, 2, -12528),
    (0, 0, 1, -2, 10980), (4, 0, -1, 0, 10675), (0, 0, 3, 0, 10034), (4, 0, -2, 0, 8548), (2, 1, -1, 0, -7888),
    (2, 1, 0, 0, -6766), (1, 0, -1, 0, -5163), (1, 1, 0, 0, 4987), (2, -1, 1, 0, 4036)]


def _moon_lon(J: float) -> float:
    T = (J - 2451545.0) / 36525
    Lp = 218.3164477 + 481267.88123421 * T
    D = 297.8501921 + 445267.1114034 * T
    M = 357.5291092 + 35999.0502909 * T
    Mp = 134.9633964 + 477198.8675055 * T
    F = 93.2720950 + 483202.0175233 * T
    s = sum(c * math.sin(math.radians(a * D + b * M + e * Mp + f * F)) for a, b, e, f, c in _MOON)
    return (Lp + s / 1e6) % 360


def ayanamsa(J: float) -> float:
    return 23.85 + (J - 2451545.0) / 365.25 * 50.29 / 3600


def sid(lon: float, J: float) -> float:
    return (lon - ayanamsa(J)) % 360


def _star_day(year: int, sun_lo: float, sun_hi: float, star_lo: float, star_hi: float) -> dt.date | None:
    d = dt.date(year, 1, 1)
    first = None
    while d.year == year:
        J = jd(d, SUNRISE_UT)
        if sun_lo <= sid(_sun_lon(J), J) < sun_hi:
            first = first or d
            if star_lo <= sid(_moon_lon(J), J) < star_hi:
                return d
        d += dt.timedelta(days=1)
    d = first
    while d and d.year == year:              # the star missed every sunrise: take the day it holds at noon
        J = jd(d, NOON_UT)
        if sun_lo <= sid(_sun_lon(J), J) < sun_hi and star_lo <= sid(_moon_lon(J), J) < star_hi:
            return d
        d += dt.timedelta(days=1)
    return None


def onam(year: int) -> dt.date | None:
    """Thiruvonam at sunrise in Chingam; when the star comes twice in Chingam, the second (as in 2016 and 2024).
    Checked against 13 known dates (1934, 1935, 1954, 2015-2024): 11 exact, 1935 and 1954 one day late (A-CA1)."""
    d, runs = dt.date(year, 7, 20), []
    while d.month < 11:
        J = jd(d, SUNRISE_UT)
        if 120.0 <= sid(_sun_lon(J), J) < 150.0 and 280.0 <= sid(_moon_lon(J), J) < 280.0 + 40 / 3:
            if runs and (d - runs[-1][-1]).days == 1:
                runs[-1].append(d)
            else:
                runs.append([d])
        d += dt.timedelta(days=1)
    return runs[-1][0] if runs else None


def pooram(year: int) -> dt.date | None:
    """Pooram star at sunset in Medam; the second occurrence when there are two (2019). Checked against 2018, 2019,
    2022-2024: 4 of 5 exact, 2022 one day late (A-CA1; the known dates are prior knowledge)."""
    d, runs = dt.date(year, 4, 1), []
    while d.month < 6:
        J = jd(d, SUNSET_UT)
        if 0.0 <= sid(_sun_lon(J), J) < 30.0 and 400 / 3 <= sid(_moon_lon(J), J) < 440 / 3:
            if runs and (d - runs[-1][-1]).days == 1:
                runs[-1].append(d)
            else:
                runs.append([d])
        d += dt.timedelta(days=1)
    if not runs:                              # the star slipped between two sunsets: take the sunrise day
        return _star_day(year, 0.0, 30.0, 400 / 3, 440 / 3)
    return runs[-1][0]


def vishu(year: int) -> dt.date:
    d = dt.date(year, 4, 5)
    while True:
        J0, J1 = jd(d, SUNRISE_UT), jd(d + dt.timedelta(days=1), SUNRISE_UT)
        a, b = sid(_sun_lon(J0), J0), sid(_sun_lon(J1), J1)
        if a > 300 and b < 60:               # ingress during this day (sunrise to next sunrise)
            Js = jd(d, SUNSET_UT)
            return d if sid(_sun_lon(Js), Js) < 60 else d + dt.timedelta(days=1)
        d += dt.timedelta(days=1)


def easter(year: int) -> dt.date:
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return dt.date(year, month, day)


def hijri_to_date(hy: int, hm: int, hd: int) -> dt.date:
    """Tabular (civil) Islamic calendar."""
    J = hd + math.ceil(29.5 * (hm - 1)) + (hy - 1) * 354 + (3 + 11 * hy) // 30 + 1948439.5 - 1
    return dt.date.fromordinal(int(J - 1721424.5))


def eids(year: int) -> dict:
    out = {}
    for hy in range(year - 622 + int((year - 622) * 0.0307) - 2, year - 622 + int((year - 622) * 0.0307) + 3):
        for name, (m, d) in (("Eid al-Fitr", (10, 1)), ("Eid al-Adha", (12, 10))):
            g = hijri_to_date(hy, m, d)
            if g.year == year:
                out.setdefault(name, []).append(g)
    return out


def year_dates(year: int) -> dict:
    return {"Onam": onam(year), "Vishu": vishu(year), "Thrissur Pooram": pooram(year), "Easter": easter(year),
            **{k: v for k, v in eids(year).items()}}
