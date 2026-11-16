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
    if kind == "add":                                                  # F5: posts0 + driver x ratio (staff per Rs lakh of Plan schemes completed)
        return float(c["posts0"]) + d * float(c["driver"]["ratio"])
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


# ---- D21 F2: pay awards and pay revisions (A-PF-5, A-PF-6) ----

def award(da_pct: float, w: float, share: float = 1.0) -> float:
    """A-PF-5: a settlement of the government employees' bargaining unit (labour unit `public`) raising its wage index by `w` is paid as
    dearness allowance: total pay basic x (1 + DA) rises by w x share, the basic stays. Returns the new DA (fraction of basic)."""
    return (1.0 + float(da_pct)) * (1.0 + float(w) * float(share)) - 1.0


def revise(da_pct: float, merge_share: float = 1.0, fitment: float = 0.0) -> tuple[float, float]:
    """A-PF-6: a pay revision merges `merge_share` of the DA into the basic and adds `fitment` on the new basic. Total pay before the
    fitment is unchanged. Returns (the basic multiplier, the DA left as a fraction of the new basic)."""
    m = 1.0 + float(da_pct) * float(merge_share)
    left = float(da_pct) * (1.0 - float(merge_share)) / m
    return m * (1.0 + float(fitment)), left / (1.0 + float(fitment))


def months_between(a: str, b: str) -> int:
    """Whole months from label a ('YYYY-MM') to label b."""
    return (int(b[:4]) - int(a[:4])) * 12 + int(b[5:7]) - int(a[5:7])


def commission_due(da_award: float, months_since: int, rev: dict, force: bool = False) -> bool:
    """A-PF-6: a pay commission is appointed when the DA awarded since the last revision reaches `da_trigger` of the basic, or
    `max_years` have passed with some DA awarded, or an event forces one (lever payroll.revision.force)."""
    if force:
        return True
    return da_award >= float(rev["da_trigger"]) or (da_award > 0 and months_since >= 12 * float(rev["max_years"]))


def add_months(label: str, k: int) -> str:
    """'YYYY-MM' plus k months."""
    n = int(label[:4]) * 12 + int(label[5:7]) - 1 + int(k)
    return f"{n // 12:04d}-{n % 12 + 1:02d}"


# ---- D21 F5: pensions (A-PF-11) ----

def pension_step(pensioners: float, filled_pensionable: float, retire_rate: float, exit_rate: float) -> float:
    """One month: retirements (filled pensionable posts x retire_rate a year) join the pensioners; pensioners leave at exit_rate a year."""
    return pensioners + (filled_pensionable * float(retire_rate) - pensioners * float(exit_rate)) / 12.0


def pension_bill_lakh(pensioners: float, avg_basic_rs_month: float, replacement: float, da_pct: float = 0.0, da_relief: float = 1.0) -> float:
    """A year's pensions at this month's stock, Rs lakh: pensioners x replacement x average basic x (1 + DA relief share x DA) x 12 / 1e5."""
    return pensioners * float(replacement) * float(avg_basic_rs_month) * (1.0 + float(da_relief) * float(da_pct)) * 12.0 / 1e5
