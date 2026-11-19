"""Banking kit (T-0056, D11 R4): pure rules for the commercial banks' credit book, the lending rate and the small-bank failure hazard.

No World access and no randomness here; `money.py` calls these with the ledger's balances and its own stream. Parameters are
`params/banking.yaml`. Money amounts are Rs lakh, rates a share a year unless named otherwise.

Credit (A-BK-1): the banks' loans move toward target = cd_ratio x deposits x (1 - panic_k x panic) by `adjust` of the gap a month.
`panic` is the memory of recent failures and runs (it decays by `panic_decay` a month); it is how a failure reaches the supply of
credit. The credit index is the loans over the loans the unstressed rule would hold on the same deposits.

Failures (A-BK-2): the small banks hold `small_deposit_share` of the deposits in `n_small` banks; each fails in a month with
probability p = p_year-month x (cap_ref / capital_ratio)^power, capped. The capital ratio is the small banks' capital over their
loans; it is built by retained margin and eaten by loan losses and by the loss on a failure.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path

import yaml

from ... import paths
from kerala_sim import yamlcache

PARAMS = paths.SIM / "params" / "banking.yaml"


def load(path: Path | None = None) -> dict:
    return yamlcache.load(Path(path or PARAMS))


@dataclass
class BankBook:
    """The kit's own state (saved with money). Deposits and loans are read from the ledger each month; these are the rest."""
    n_small_open: int = 0
    small_capital: float = 0.0           # Rs lakh
    small_share: float = 0.0             # the small banks' share of all deposits and loans now (it shrinks as they fail; 0 = not yet set)
    panic: float = 0.0                   # 0 .. 1, memory of recent failures and runs
    failed_total: int = 0
    lost_total_lakh: float = 0.0
    cpi_hist: list = field(default_factory=list)

    def to_plain(self) -> dict:
        return asdict(self)

    @classmethod
    def from_plain(cls, d: dict) -> "BankBook":
        known = {k: d[k] for k in cls.__dataclass_fields__ if k in d}
        return cls(**known)


def opening_book(cfg: dict, deposits_lakh: float, loans_lakh: float) -> BankBook:
    s = cfg["small_banks"]
    small_loans = loans_lakh * float(s["deposit_share"]["value"])
    return BankBook(n_small_open=int(s["count"]), small_capital=small_loans * float(s["capital_ratio_ref"]["value"]), small_share=float(s["deposit_share"]["value"]))


def share(book: BankBook, cfg: dict) -> float:
    """The small banks' present share of deposits and loans (a book saved before T-0065 has none: the opening share)."""
    return book.small_share if book.small_share > 0.0 else float(cfg["small_banks"]["deposit_share"]["value"])


def fail_banks(book: BankBook, cfg: dict, n: int = 1) -> None:
    """`n` small banks close: the survivors keep their own capital and their own share of the business, so the group's capital and deposit share
    both scale by (open - n) / open and the ratio of capital to loans is unchanged by the closure itself (T-0065 item 1). The depositors' loss is
    theirs and the closed banks' own; it is not charged to the survivors' capital."""
    book.small_share = share(book, cfg)
    for _ in range(max(0, int(n))):
        o = book.n_small_open
        if o <= 0:
            break
        f = (o - 1) / o
        book.small_capital *= f
        book.small_share *= f
        book.n_small_open = o - 1


def lending_rate(bank_rate: float, cfg: dict) -> float:
    """A-BK-3: the lending rate is the bank rate plus a spread (weak)."""
    return float(bank_rate) + float(cfg["lending_spread"]["value"])


def deposit_rate(bank_rate: float, cfg: dict) -> float:
    return max(0.0, float(bank_rate) - float(cfg["deposit_rate_gap"]["value"]))


def cd_target(deposits: float, cfg: dict, panic: float = 0.0) -> float:
    """A-BK-1: loans the banks aim at on `deposits`, less the panic effect."""
    cd = float(cfg["cd_ratio"]["value"])
    return cd * deposits * max(0.0, 1.0 - float(cfg["panic_k"]["value"]) * panic)


def next_loans(loans: float, deposits: float, cfg: dict, panic: float = 0.0) -> float:
    """Loans after one month's adjustment toward the target."""
    target = cd_target(deposits, cfg, panic)
    return loans + float(cfg["adjust_per_month"]["value"]) * (target - loans)


def credit_index(loans: float, deposits: float, cfg: dict) -> float:
    """Loans over the unstressed rule's loans on the same deposits (1.0 = no squeeze); clamped to [0, 1.25]."""
    ref = cd_target(deposits, cfg, 0.0)
    return 0.0 if ref <= 0.0 else min(1.25, max(0.0, loans / ref))


def capital_ratio(book: BankBook, small_loans: float) -> float:
    return book.small_capital / small_loans if small_loans > 0 else 0.0


def failure_prob_month(cfg: dict, cap_ratio: float) -> float:
    """A-BK-2: the monthly failure probability of one small bank, raised as its capital ratio falls under the reference."""
    s = cfg["small_banks"]
    p_m = 1.0 - (1.0 - float(s["failure_rate_year"]["value"])) ** (1.0 / 12.0)
    ref = float(s["capital_ratio_ref"]["value"])
    mult = (ref / max(cap_ratio, 1e-6)) ** float(s["hazard_power"]["value"])
    return min(float(s["p_month_cap"]), p_m * mult)


def mean_small_liabilities(cfg: dict, deposits: float, book: BankBook) -> float:
    """Rs lakh of deposits in the average small bank still open (the group's present share over the banks open)."""
    return deposits * share(book, cfg) / max(1, book.n_small_open)


def step_capital(book: BankBook, cfg: dict, small_loans: float, lending: float) -> None:
    """Retained margin on the small banks' loans less their loan losses (a year's rate over twelve). Below the reference ratio the banks keep the
    whole margin (`retain_short`, no dividends: A-BK-2h); at or above it they keep `retain` (which covers the loan losses at the reference: tested) and
    pay out what lifts the ratio above the reference (A-BK-2d). Growing loans dilute the ratio; the retention rebuilds it, so it stays near the
    reference without being set (the 20-year kit test)."""
    s = cfg["small_banks"]
    ref = float(s["capital_ratio_ref"]["value"])
    keep = float(s["retain"]["value"]) if book.small_capital >= ref * small_loans else float(s["retain_short"]["value"])
    margin = small_loans * float(cfg["lending_spread"]["value"]) / 12.0 * keep
    losses = small_loans * float(s["loan_loss_year"]["value"]) / 12.0
    cap = book.small_capital + margin - losses
    book.small_capital = min(max(0.0, cap), small_loans * ref)


def decay_panic(book: BankBook, cfg: dict) -> None:
    book.panic *= float(cfg["panic_decay"]["value"])


def add_panic(book: BankBook, cfg: dict, share_of_deposits: float) -> None:
    """A failure or a run of `share_of_deposits` of all deposits adds to the panic memory (capped at 1)."""
    book.panic = min(1.0, book.panic + float(cfg["panic_per_share"]["value"]) * max(0.0, share_of_deposits))


# ---- D16 phase 5 (T-0113 step 2): credit that answers demand (A-BK-12 and following; parameters in params/phase567.yaml phase5.finance)
def loan_demand(fin: dict, output_annual_lakh: float, term_stock_lakh: float, lending_rate: float) -> float:
    """Loans firms and small enterprises ask for: working capital (a share of the borrowing sectors' annual output, falling with the lending rate by `rate_elasticity`
    about `rate_ref_lending`) plus the stock of term loans the register's bank-financed rows have built up."""
    wc = float(fin["working_capital_ratio"]) * max(float(output_annual_lakh), 0.0)
    wc *= (max(float(lending_rate), 1e-6) / float(fin["rate_ref_lending"])) ** float(fin["rate_elasticity"])
    return wc + max(float(term_stock_lakh), 0.0)


def loan_supply(fin: dict, cfg: dict, deposits: float, panic: float, small_share: float, cap_ratio: float, bank_rate: float, treasury_paper: float,
                room_scaled: bool = True) -> float:
    """Loans the banks can make: deposits x `ceiling` (loans plus treasury paper, of deposits), less the panic effect (A-BK-5's panic_k), the small banks' capital shortfall
    (their share x the shortfall of capital against the reference ratio), the Reserve Bank's rate (`rate_k` per unit of rate above `rate_ref_bank`), less what the banks hold of
    the treasury's paper. A-BK-12e: the factors scale the room left after the paper."""
    ref = float(cfg["small_banks"]["capital_ratio_ref"]["value"])
    short = max(0.0, 1.0 - float(cap_ratio) / ref) if ref > 0 else 0.0
    f = max(0.0, 1.0 - float(cfg["panic_k"]["value"]) * float(panic)) * max(0.0, 1.0 - float(small_share) * short)
    f *= max(0.0, 1.0 - float(fin["rate_k"]) * max(0.0, float(bank_rate) - float(fin["rate_ref_bank"])))
    # A-BK-12e (pilot 2026-11-19): panic, capital and the rate scale the banks' room for loans (deposits x ceiling less the paper held), not the gross
    # ceiling: scaling the gross figure and then taking the paper off in full put the whole cut on loans (a panic of 0.3 cut supply by three quarters).
    # `room_scaled` False is the pre-1959 rule, kept so the approved years replay (the caller passes the switch, money_v2.yaml credit_room_from).
    if not room_scaled:
        return max(0.0, float(fin["ceiling"]) * float(deposits) * f - max(float(treasury_paper), 0.0))
    return max(0.0, (float(fin["ceiling"]) * float(deposits) - max(float(treasury_paper), 0.0)) * f)


def next_term_stock(stock: float, new_bank_financed: float, fin: dict) -> float:
    """Term loans outstanding: the register's bank-financed investment added, repaid evenly over `term_months`."""
    return max(0.0, float(stock) + float(new_bank_financed) - float(stock) / float(fin["term_months"]))
