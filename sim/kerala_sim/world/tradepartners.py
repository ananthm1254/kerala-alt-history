"""D17 W3: trade partners by exact hat algebra (design D17 4.4 (b)). Pure solver plus the assembly of the 1956 base matrix.

The system is the one in Costinot and Rodriguez-Clare, "Trade Theory with Numbers" (Handbook of International Economics vol. 4, 2014; NBER WP 18896), read from
the chapter: Section 2.2 (equations 10 and 11, the exact hat algebra of Dekle, Eaton and Kortum 2008, balanced trade) and Section 5.1 (trade imbalances taken as
exogenous). With `lam[i, j]` the share of country j's spending that goes to goods from i, `Y` income (sales), `D` the deficit (spending minus income), `e` the trade
elasticity (the chapter's epsilon; D17 and the Eaton-Kortum literature call it theta, 4 with a range 4 to 8, A-WD9), `A` the change in productivity and `tau` the
change in the bilateral trade cost, `w` the change in the wage (income) of each country, `c = w / A` the change in cost:

    lam_hat[i, j] = (tau_hat[i, j] c_hat[i])^(-e) / sum_k lam[k, j] (tau_hat[k, j] c_hat[k])^(-e)                    (chapter eq. 10)
    w_hat[i] Y[i]  = sum_j lam[i, j] lam_hat[i, j] (w_hat[j] Y[j] + D[j])                                          (eq. 11 with D from 5.1; D = 0 is eq. 11)

The unknowns are the `w_hat`; trade costs, productivities and preference shifters never appear except as changes. World income is the numeraire. The deficits D
are held fixed in dollars (D17's recommendation, the chapter's `Dj` exogenous); `deficit="prop_own"` makes them proportional to the country's income instead.
Pure: no file, no draw. `base_matrix` (below) is the only part that reads the world record.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

THETA = 4.0                     # A-WD9: range 4 to 8
GBP_USD_1949_67 = 2.80          # the pound's parity 1949-67 (used only where the world record has no rate for GBR; the record's own rate is preferred)


@dataclass
class Base:
    names: list
    X: np.ndarray               # X[i, j]: sales of i to j (current US$), the diagonal is domestic sales
    flags: dict = field(default_factory=dict)

    @property
    def Y(self) -> np.ndarray:  # income = total sales
        return self.X.sum(axis=1)

    @property
    def E(self) -> np.ndarray:  # spending = total purchases
        return self.X.sum(axis=0)

    @property
    def D(self) -> np.ndarray:  # deficit = spending - income
        return self.E - self.Y

    @property
    def lam(self) -> np.ndarray:
        return self.X / self.E[None, :]


@dataclass
class Solution:
    w_hat: np.ndarray
    lam_hat: np.ndarray
    lam_new: np.ndarray
    X_new: np.ndarray
    iterations: int
    residual: float
    p_hat: np.ndarray = None        # change in the price index of each country: (sum_k lam[k, j] (tau c)^-e)^(-1/e)
    real_hat: np.ndarray = None     # change in real spending: (spending_new / spending_old) / p_hat


def solve(base: Base, A_hat=None, tau_hat=None, theta: float = THETA, deficit: str = "fixed", tol: float = 1e-12, max_iter: int = 20000,
          damp: float = 0.2) -> Solution:
    """Solve the hat-algebra system by a damped fixed-point loop on the wage changes. `A_hat` (n,) productivity changes, `tau_hat` (n, n) trade cost changes,
    both default to 1 (no change in). Returns the changes, the new shares and the new bilateral flows."""
    sol = _solve(base, A_hat, tau_hat, theta, deficit, tol, max_iter, damp)
    for _ in range(4):                                            # a loop that does not settle is run again with a smaller step
        if sol.residual < 1e-9:
            break
        damp /= 2.0
        sol = _solve(base, A_hat, tau_hat, theta, deficit, tol, max_iter, damp)
    return sol


def _solve(base, A_hat, tau_hat, theta, deficit, tol, max_iter, damp) -> Solution:
    n = len(base.names)
    Y, D, lam = base.Y, base.D, base.lam
    A = np.ones(n) if A_hat is None else np.asarray(A_hat, float)
    T = np.ones((n, n)) if tau_hat is None else np.asarray(tau_hat, float)
    if (A <= 0).any() or (T <= 0).any():
        raise ValueError("changes must be positive")
    w = np.ones(n)
    world = Y.sum()

    def shares(wv):
        c = wv / A
        num = (T * c[:, None]) ** (-theta)                        # [i, j] (tau_hat_ij c_hat_i)^-e
        den = (lam * num).sum(axis=0)                             # over k, for each importer j
        return num / den[None, :]

    it, res = 0, np.inf
    for it in range(1, max_iter + 1):
        lh = shares(w)
        spend = w * Y + (D * (w if deficit == "prop_own" else 1.0))   # w_hat_j Y_j + D_j  (D_j scaled by w_hat_j when proportional to income)
        req = (lam * lh * spend[None, :]).sum(axis=1) / Y            # the w_hat_i that clears i's sales
        res = float(np.max(np.abs(req - w)))
        if res < tol:
            break
        w = (1 - damp) * w + damp * req
        w = w * (world / (w * Y).sum())                              # numeraire: world income
    lh = shares(w)
    lam_new = lam * lh
    spend = w * Y + (D * (w if deficit == "prop_own" else 1.0))
    X_new = lam_new * spend[None, :]
    c = w / A
    p_hat = ((lam * ((T * c[:, None]) ** (-theta))).sum(axis=0)) ** (-1.0 / theta)
    real = (spend / base.E) / p_hat
    return Solution(w, lh, lam_new, X_new, it, res, p_hat, real)


def adding_up(base: Base, sol: Solution, deficit: str = "fixed") -> dict:
    """Check V5: (a) world exports equal world imports (the sum of all sales, domestic included, equals the sum of all purchases); (b) each country's new
    sales equal its new income, w_hat Y; (c) each country's spending less income is its deficit (fixed, or in proportion); (d) every column of new shares sums to 1.
    Returns the largest violation of each."""
    X1 = sol.X_new
    Y1, E1 = X1.sum(axis=1), X1.sum(axis=0)
    D_expected = base.D * (sol.w_hat if deficit == "prop_own" else 1.0)
    return {"world_exports_minus_imports": float(abs(Y1.sum() - E1.sum()) / Y1.sum()),
            "sales_vs_income": float(np.max(np.abs(Y1 - sol.w_hat * base.Y) / base.Y)),
            "deficit": float(np.max(np.abs((E1 - Y1) - D_expected)) / Y1.sum()),
            "shares_sum_to_one": float(np.max(np.abs(sol.lam_new.sum(axis=0) - 1.0)))}


def split_country(base: Base, name: str, parts: tuple, y_share: float, export_share: float, import_share: float, interstate_ab: float, deficit_ratio: float) -> Base:
    """Split one country's row and column into two parts, `parts = (a, b)` (the twin and the remainder).
    Rules (assumptions A-WD-T3..T5 in sim/ENGINES.md):
      income of a = y_share x the country's income;
      a's sales to every other country j = export_share x the country's sales to j (the partner mix of the country as a whole, weak);
      a's purchases from every other country i = import_share x the country's purchases from i (likewise);
      a's sales to b = `interstate_ab` (dollars, from the twin's interstate exports); b's sales to a is whatever gives a the deficit `deficit_ratio` x its income
      (floored at zero); domestic sales of a and b are what is left of their incomes; the totals of the two parts equal the country's.
    The sums of the two new rows (and columns) over the split pair give back the original country's, which `check_split` verifies."""
    names = list(base.names)
    k = names.index(name)
    others = [i for i in range(len(names)) if i != k]
    a, b = parts
    new_names = [n for i, n in enumerate(names) if i != k] + [a, b]
    m = len(new_names)
    X = np.zeros((m, m))
    o = len(others)
    X[:o, :o] = base.X[np.ix_(others, others)]
    ia, ib = o, o + 1
    sales = base.X[k, others]                          # the country's sales to each other country
    buys = base.X[others, k]                           # each other country's sales to the country
    Yk = base.X[k].sum()
    Ya = y_share * Yk
    Yb = Yk - Ya
    X[ia, :o] = export_share * sales
    X[ib, :o] = (1 - export_share) * sales
    X[:o, ia] = import_share * buys
    X[:o, ib] = (1 - import_share) * buys
    X[ia, ib] = interstate_ab
    exp_a, imp_a = X[ia, :o].sum(), X[:o, ia].sum()
    # a's deficit = spending - income = (X_aa + imp_a + X_ba) - (X_aa + exp_a + X_ab)  ->  X_ba = deficit_ratio Ya + exp_a + X_ab - imp_a
    X[ib, ia] = max(0.0, deficit_ratio * Ya + exp_a + X[ia, ib] - imp_a)
    X[ia, ia] = Ya - exp_a - X[ia, ib]
    exp_b, imp_b = X[ib, :o].sum(), X[:o, ib].sum()
    X[ib, ib] = Yk - Ya - exp_b - X[ib, ia]
    flags = dict(base.flags)
    flags[f"split_{name}"] = {"x_aa": float(X[ia, ia]), "x_bb": float(X[ib, ib]), "x_ba": float(X[ib, ia]), "x_ab": float(X[ia, ib]), "Ya": float(Ya)}
    # the whole country's domestic sales: a's + b's + the two interstate flows must give the original X_kk; income is kept exactly, so the difference is the spending side
    flags[f"split_{name}"]["domestic_gap"] = float(base.X[k, k] - (X[ia, ia] + X[ib, ib] + X[ia, ib] + X[ib, ia]))
    return Base(new_names, X, flags)


def check_split(orig: Base, split: Base, name: str, parts: tuple) -> dict:
    """The split must give back the original: the pair's income and sales abroad, and its purchases from abroad, summed over the two parts."""
    names, k = orig.names, orig.names.index(name)
    others = [n for n in names if n != name]
    idx = [split.names.index(n) for n in others]
    ia, ib = split.names.index(parts[0]), split.names.index(parts[1])
    sales_o = orig.X[k, [names.index(n) for n in others]]
    sales_s = split.X[ia, idx] + split.X[ib, idx]
    buys_o = orig.X[[names.index(n) for n in others], k]
    buys_s = split.X[idx, ia] + split.X[idx, ib]
    return {"income": float(abs(split.Y[ia] + split.Y[ib] - orig.Y[k]) / orig.Y[k]),
            "sales_abroad": float(np.max(np.abs(sales_o - sales_s))), "purchases_abroad": float(np.max(np.abs(buys_o - buys_s))),
            "spending": float(abs(split.E[ia] + split.E[ib] - orig.E[k]) / orig.E[k])}
