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

PARAMS = paths.SIM / "params" / "banking.yaml"


def load(path: Path | None = None) -> dict:
    return yaml.safe_load(Path(path or PARAMS).read_text(encoding="utf-8"))


@dataclass
class BankBook:
    """The kit's own state (saved with money). Deposits and loans are read from the ledger each month; these are the rest."""
    n_small_open: int = 0
    small_capital: float = 0.0           # Rs lakh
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
    small_loans = loans_lakh * s["deposit_share"]
    return BankBook(n_small_open=int(s["count"]), small_capital=small_loans * s["capital_ratio_ref"])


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
    ref = float(s["capital_ratio_ref"])
    mult = (ref / max(cap_ratio, 1e-6)) ** float(s["hazard_power"])
    return min(float(s["p_month_cap"]), p_m * mult)


def mean_small_liabilities(cfg: dict, deposits: float, n_open: int) -> float:
    """Rs lakh of deposits in the average small bank still open."""
    return deposits * float(cfg["small_banks"]["deposit_share"]) / max(1, n_open)


def step_capital(book: BankBook, cfg: dict, small_loans: float, lending: float, loss: float = 0.0) -> None:
    """Retained margin on the small banks' loans less their loan losses (a year's rate over twelve) and `loss` (Rs lakh)."""
    s = cfg["small_banks"]
    margin = small_loans * float(cfg["lending_spread"]["value"]) / 12.0 * float(s["retain"])
    losses = small_loans * float(s["loan_loss_year"]["value"]) / 12.0
    book.small_capital = max(0.0, book.small_capital + margin - losses - loss)


def decay_panic(book: BankBook, cfg: dict) -> None:
    book.panic *= float(cfg["panic_decay"])


def add_panic(book: BankBook, cfg: dict, share_of_deposits: float) -> None:
    """A failure or a run of `share_of_deposits` of all deposits adds to the panic memory (capped at 1)."""
    book.panic = min(1.0, book.panic + float(cfg["panic_per_share"]) * max(0.0, share_of_deposits))
