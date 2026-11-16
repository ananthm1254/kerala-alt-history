"""D21 F1: the government payroll (sim/design/D21-public-finance.md section 3). Pure functions, no World.

A cadre has sanctioned posts, filled posts and an average basic pay. Each July the budget sanctions posts from the cadre's driver (pupils per
teacher, staff per bed, population per policeman, or growth with population); filled posts move towards the sanctioned ones at the recruitment
rate. The wage bill is filled x basic x 12 x (1 + DA) (A-PF-1..). Shadow in F1: the budget heads keep their totals; the payroll is published
beside them so its share of each head can be checked against the real band before F4 makes it live.
"""
from __future__ import annotations


def driver_target(c: dict, drivers: dict, base: dict) -> float:
    """Posts the driver asks for. `drivers`: the current driver values (school_age, beds, population); `base`: their values at the base year.
    kinds: ratio (driver / ratio: pupils per teacher, population per policeman), per_unit (driver x ratio: staff per bed), grow (posts0 x
    driver / base driver), fixed (posts0)."""
    kind = c["driver"]["kind"]
    if kind == "fixed":
        return float(c["posts0"])
    src = c["driver"]["of"]
    d = float(drivers.get(src) or 0.0)
    if kind == "grow":
        b = float(base.get(src) or 0.0)
        return float(c["posts0"]) * (d / b if b > 0 else 1.0)
    if kind == "ratio":
        return d * float(c["driver"].get("share", 1.0)) / float(c["driver"]["ratio"])
    if kind == "per_unit":
        return d * float(c["driver"]["ratio"])
    raise ValueError(f"unknown driver kind {kind}")


def sanction(posts: float, target: float, max_growth: float, freeze: bool = False) -> float:
    """The July sanction: towards the target, at most `max_growth` a year up (the budget's caution); cuts are not made (posts are not
    abolished); a freeze sanctions nothing new."""
    if freeze:
        return posts
    return max(posts, min(target, posts * (1.0 + max_growth)))


def fill_step(filled: float, posts: float, recruit_months: float) -> float:
    """One month of recruitment: a 1/recruit_months share of the vacancies is filled (vacancies above posts are not cut)."""
    if posts <= filled:
        return filled
    return filled + (posts - filled) / max(float(recruit_months), 1.0)


def wage_bill_lakh(filled: float, basic_rs_month: float, da_pct: float = 0.0, allow_share: float = 0.0, da_rs_month: float = 0.0) -> float:
    """A year's pay of a cadre at this month's strength, Rs lakh: filled x (basic x (1 + DA% + allowances) + flat DA) x 12 / 1e5."""
    return filled * (float(basic_rs_month) * (1.0 + float(da_pct) + float(allow_share)) + float(da_rs_month)) * 12.0 / 1e5
