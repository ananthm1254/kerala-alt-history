"""QUAIDS: the quadratic almost-ideal demand system (Banks, Blundell and Lewbel 1997), D31 (A-C1-1).

    w_i = alpha_i + sum_j gamma_ij ln p_j + beta_i ln(x / a(p)) + lambda_i / b(p) * ln(x / a(p))^2
    ln a(p) = a0 + sum alpha_i ln p_i + 1/2 sum_ij gamma_ij ln p_i ln p_j;   b(p) = prod p_i^beta_i

Restrictions: adding-up (sum alpha = 1, sum beta = sum lambda = 0, columns of gamma sum to 0), homogeneity (rows of gamma sum to 0),
symmetry (gamma = gamma'). `calibrate` builds parameters from base shares, expenditure elasticities and own-price elasticities at a
base point (prices 1, spending x0): at the base the shares are alpha, the expenditure elasticity of i is 1 + beta_i / w_i, and the
uncompensated own-price elasticity is -1 + gamma_ii / w_i - beta_i (lambda's terms vanish at ln(x/a) = 0).
"""
from __future__ import annotations

import numpy as np


def calibrate(w0, e, own, x0: float, lam=None) -> dict:
    """Parameters from base shares w0 (sum 1), expenditure elasticities e (rescaled so sum w0 e = 1, Engel aggregation), own-price
    elasticities own (uncompensated, at the base), base spending x0 and the quadratic terms lam (default 0; recentred to sum 0)."""
    w0 = np.asarray(w0, float)
    w0 = w0 / w0.sum()
    e = np.asarray(e, float)
    e = e / float((w0 * e).sum())
    beta = w0 * (e - 1.0)
    beta -= w0 * beta.sum()                         # exact adding-up after rounding
    own = np.asarray(own, float)
    # A-C1-7: cross-price effects are not estimated. The Slutsky matrix at the base, K = gamma - diag(w) + w w', is built as
    # -(diag(s) - s s'/sum s) with s > 0: symmetric, rows summing to 0 and negative semi-definite by construction. Its diagonal
    # -s_i (1 - s_i / sum s) is set to the target w_i (own_i + e_i w_i) (the compensated own-price term) by a fixed point on s.
    t = -w0 * (own + e * w0)
    if (t <= 0).any():
        raise ValueError("an own-price elasticity implies a positive compensated own-price effect")
    s = t.copy()
    for _ in range(500):
        s_new = t / np.maximum(1.0 - s / s.sum(), 1e-6)
        if np.allclose(s_new, s, rtol=1e-13, atol=0):
            break
        s = s_new
    K = -(np.diag(s) - np.outer(s, s) / s.sum())
    G = K + np.diag(w0) - np.outer(w0, w0)
    G = 0.5 * (G + G.T)
    lam = np.zeros_like(w0) if lam is None else np.asarray(lam, float) - np.asarray(lam, float).mean()
    return {"alpha": w0, "beta": beta, "gamma": G, "lam": lam, "a0": float(np.log(x0))}


def lna(par: dict, lnp: np.ndarray) -> np.ndarray:
    return par["a0"] + lnp @ par["alpha"] + 0.5 * np.einsum("...i,ij,...j->...", lnp, par["gamma"], lnp)


def shares(par: dict, lnp, x) -> np.ndarray:
    """Budget shares (..., n) for log prices lnp (..., n) or (n,) and spending x (...). Negative shares at extreme spending are cut to 0
    and the rest renormalised (the model's known failure far from the base; `raw_shares` gives the unclipped values)."""
    w = raw_shares(par, lnp, x)
    w = np.maximum(w, 0.0)
    return w / np.maximum(w.sum(axis=-1, keepdims=True), 1e-300)


def raw_shares(par: dict, lnp, x) -> np.ndarray:
    lnp = np.asarray(lnp, float)
    x = np.asarray(x, float)
    if lnp.ndim == 1:
        lnp = np.broadcast_to(lnp, x.shape + lnp.shape)
    r = np.log(np.maximum(x, 1e-300)) - lna(par, lnp)
    b = np.exp(lnp @ par["beta"])
    return par["alpha"] + lnp @ par["gamma"].T + par["beta"] * r[..., None] + par["lam"] * (r ** 2 / b)[..., None]


def elasticities(par: dict, lnp, x: float, h: float = 1e-5) -> tuple[np.ndarray, np.ndarray]:
    """(expenditure elasticities (n,), uncompensated price elasticities (n, n)) by finite differences of quantities."""
    lnp = np.asarray(lnp, float)
    q = lambda lp, xx: raw_shares(par, lp, np.asarray(xx)) * xx / np.exp(lp)   # noqa: E731
    q0 = q(lnp, x)
    ex = (np.log(q(lnp, x * np.exp(h))) - np.log(q0)) / h
    n = len(lnp)
    P = np.zeros((n, n))
    for j in range(n):
        lp = lnp.copy()
        lp[j] += h
        P[:, j] = (np.log(q(lp, x)) - np.log(q0)) / h
    return ex, P


def checks(par: dict, tol: float = 1e-9) -> dict:
    """The restrictions: adding-up, homogeneity, symmetry."""
    G = par["gamma"]
    return {"adding_up": abs(par["alpha"].sum() - 1) < tol and abs(par["beta"].sum()) < tol and abs(par["lam"].sum()) < tol
            and np.allclose(G.sum(axis=0), 0, atol=tol),
            "homogeneity": bool(np.allclose(G.sum(axis=1), 0, atol=tol)), "symmetry": bool(np.allclose(G, G.T, atol=tol))}


def slutsky_ok(par: dict, lnp, x: float) -> bool:
    """Negativity: the Slutsky matrix (compensated price responses, in share form) is negative semi-definite at (lnp, x). Exact for
    lambda = 0 (AIDS form); with lambda the quadratic terms enter through the finite-difference elasticities."""
    lnp = np.asarray(lnp, float)
    w = raw_shares(par, lnp, np.asarray(x))
    if (w <= 0).any():
        return False
    if not np.any(par["lam"]):
        r = np.log(x) - lna(par, lnp)
        S = par["gamma"] + np.outer(par["beta"], par["beta"]) * r - np.diag(w) + np.outer(w, w)
    else:
        ex, P = elasticities(par, lnp, x)
        S = w[:, None] * (P + np.outer(ex, w))
        S = 0.5 * (S + S.T)
    return bool(np.linalg.eigvalsh(S).max() < 1e-9)
