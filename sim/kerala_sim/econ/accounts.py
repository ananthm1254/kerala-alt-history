"""SAM-lite over 6 institutions and the invariant checks (DESIGN section 4). Every check raises ``InvariantError``.

    sam[d, i, j] = payment received by institution i from institution j   (current, capital and financial flows)
    receipts_i = sum_j sam[i, j]  (row sum) ;  outlays_i = sum_j sam[j, i]  (column sum)
    (1) row sums = column sums for every institution                           (A-EC2: tolerance 1e-9 relative)
    (2) nfa_t = nfa_{t-1} + saving - investment + valuation ; sum_i nfa_t = 0   (stocks follow flows)
    (3) sum over regions of gva = gva_nat                                        (regions add up)
"""
from __future__ import annotations

import numpy as np

from .state import EconState

RTOL = 1e-9   # A-EC2
ATOL = 1e-9


class InvariantError(AssertionError):
    pass


def _close(a, b, scale) -> bool:
    return bool(np.all(np.abs(a - b) <= ATOL + RTOL * np.maximum(scale, 1.0)))


def check_sam(s: EconState) -> None:
    sam = s["sam"]
    rows, cols = sam.sum(axis=2), sam.sum(axis=1)
    if not _close(rows, cols, np.abs(sam).sum(axis=(1, 2))[:, None]):
        raise InvariantError(f"SAM unbalanced: max |row-col| = {np.abs(rows - cols).max():.3g}")


def check_nfa_closed(s: EconState) -> None:
    tot = s["nfa"].sum(axis=1)
    if not _close(tot, 0.0, np.abs(s["nfa"]).sum(axis=1)):
        raise InvariantError(f"net financial assets do not sum to zero: {tot}")


def check_stocks(prev: EconState, new: EconState) -> None:
    exp = prev["nfa"] + new["saving"] - new["investment"] + new["valuation"]
    if not _close(new["nfa"], exp, np.abs(exp)):
        raise InvariantError(f"stock-flow: max |nfa - (prev + flow)| = {np.abs(new['nfa'] - exp).max():.3g}")
    check_nfa_closed(new)


def check_regions(s: EconState) -> None:
    if not _close(s["gva"].sum(axis=1), s["gva_nat"], np.abs(s["gva_nat"])):
        raise InvariantError("regional GVA does not sum to the national total")


def check_all(s: EconState, prev: EconState | None = None) -> None:
    check_sam(s)
    check_regions(s)
    check_nfa_closed(s)
    if prev is not None:
        check_stocks(prev, s)


def net_lending(s: EconState) -> np.ndarray:
    """Saving minus investment by institution (D, I); sums to zero over I when the economy closes."""
    return s["saving"] - s["investment"]
