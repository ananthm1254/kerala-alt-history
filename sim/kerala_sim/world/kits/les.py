"""Linear Expenditure System kit for the household cells (T-0083, D13 section 4). Pure numpy functions, no World.

A cell has persons with income x lognormal (mean y per head, log-sd sigma). The subsistence cost is s per head.
  - persons above the floor spend s + beta (x - s); persons below it spend x plus a draw on deposits (at most the shortfall);
  - the deprived share is the lognormal CDF at s, the shortfall per head is s F(s) - E[x; x < s] (a put on x).
All moments are closed forms of the lognormal, so no individual agents are needed.
"""
from __future__ import annotations

import numpy as np
from scipy.special import ndtr, ndtri


def mu_of(y, sigma):
    """Log-mean of a lognormal with mean y and log-sd sigma."""
    return np.log(np.maximum(y, 1e-12)) - 0.5 * sigma ** 2


def cdf(z, y, sigma):
    """Share of persons with x < z."""
    return ndtr((np.log(np.maximum(z, 1e-12)) - mu_of(y, sigma)) / sigma)


def partial_mean_below(z, y, sigma):
    """E[x; x < z] per head (mean y, log-sd sigma)."""
    a = (np.log(np.maximum(z, 1e-12)) - mu_of(y, sigma)) / sigma
    return y * ndtr(a - sigma)


def floor_moments(s, y, sigma):
    """(deprived share F, E[x; x<s], E[(x-s)+], shortfall E[(s-x)+]) per head."""
    F = cdf(s, y, sigma)
    below = partial_mean_below(s, y, sigma)
    above = y - below - s * (1.0 - F)          # E[(x-s)+] = E[x] - E[x;x<s] - s P(x>=s)
    short = s * F - below
    return F, below, np.maximum(above, 0.0), np.maximum(short, 0.0)


def les_split(s, y, sigma, beta, deposits_per_head):
    """Consumption of a cell split into the floor-protected part and the discretionary part, and the unmet need, all per head.
    floor part = s P(x>=s) + E[x; x<s] + draw; discretionary = beta E[(x-s)+]. draw = min(shortfall, deposits per head)."""
    F, below, above, short = floor_moments(s, y, sigma)
    draw = np.minimum(short, np.maximum(deposits_per_head, 0.0))
    protected = s * (1.0 - F) + below + draw
    disc = beta * above
    return {"F": F, "protected": protected, "disc": disc, "draw": draw, "unmet": short - draw, "short": short}


def mixture_cdf(z, w, y, sigma):
    """Population CDF of a mixture of lognormals at the points z (weights w, means y, log-sds sigma)."""
    z = np.atleast_1d(np.asarray(z, float))
    return (w[None, :] * cdf(z[:, None], y[None, :], sigma[None, :])).sum(axis=1) / w.sum()


def mixture_quantiles(qs, w, y, sigma, iters=200):
    """Quantiles of the mixture by bisection on ln z (tolerance far below 1e-12 in the CDF)."""
    qs = np.asarray(qs, float)
    mu = mu_of(y, sigma)
    lo = np.full(len(qs), float((mu - 8 * sigma).min()))
    hi = np.full(len(qs), float((mu + 8 * sigma).max()))
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        c = mixture_cdf(np.exp(mid), w, y, sigma)
        up = c < qs
        lo = np.where(up, mid, lo)
        hi = np.where(up, hi, mid)
    return np.exp(0.5 * (lo + hi))


def income_share_in_band(a, b, y, sigma):
    """Share of a cell's income earned by persons with a <= x < b (a, b may be 0 / inf)."""
    def g(t):
        with np.errstate(divide="ignore"):
            lt = np.log(np.maximum(t, 0.0)) if np.isfinite(t) else np.inf
        return ndtr((lt - mu_of(y, sigma) - sigma ** 2) / sigma) if np.isfinite(lt) else np.ones_like(np.asarray(y, float))
    ga = np.zeros_like(np.asarray(y, float)) if a <= 0 else g(a)
    return g(b) - ga


def gini_mixture(w, y, sigma, n=600):
    """Gini of a mixture of lognormals, numerically on a log grid (trapezoid on the Lorenz curve)."""
    mu = mu_of(y, sigma)
    grid = np.linspace(float((mu - 6 * sigma).min()), float((mu + 6 * sigma).max()), n)
    P = (w[None, :] * ndtr((grid[:, None] - mu[None, :]) / sigma[None, :])).sum(axis=1) / w.sum()
    I = (w[None, :] * y[None, :] * ndtr((grid[:, None] - mu[None, :] - sigma[None, :] ** 2) / sigma[None, :])).sum(axis=1) / (w * y).sum()
    return float(1.0 - np.sum((P[1:] - P[:-1]) * (I[1:] + I[:-1])))


def lognormal_gini(sigma):
    return float(2.0 * ndtr(sigma / np.sqrt(2.0)) - 1.0)


def phi_inv(q):
    return ndtri(q)
