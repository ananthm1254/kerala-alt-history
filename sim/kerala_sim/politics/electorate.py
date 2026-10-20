"""Electorate cells: for every seat, adult voters by community x class x language.

Cells are (seat s, community c, class k, language l) with
``c`` in COMMUNITIES (the society engine's five strata), ``k`` in CLASSES (owner-cultivator, tenant, agricultural
labourer, industrial/plantation worker, urban middle class, trader/business) and ``l`` in (malayalam, other)
(Kannada/Tulu in Canara, Tamil in the south).

Community shares
    From the seat's census mix: former slave castes = the SC share; other Hindus split savarna/avarna by division
    (A-PO-E2); Christians; Muslims (other religions join avarna). Then raked so that each division's totals equal the
    simulated division strata (demography + society engines): the alternate history enters here.
Class shares
    worker  = the division's modern-sector employment (firms engine) spread over seats by their 2011 "other worker"
              and urban index; middle = A-PO-E5 x urban (+ rural teachers and clerks); business = A-PO-E6;
    the rest is agriculture: labourers (A-PO-E4 x the seat's 2011 labourer index), and cultivators split
    tenant/owner by the division's tenancy (A-PO-E3; land reform moves tenants to owners).
Joint community x class
    Iterative proportional fitting from the affinity seed A-PO-E7 to both margins.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .params import CLASSES, COMMUNITIES, DIVS

LANGS = ("malayalam", "other")


@dataclass
class Electorate:
    W: np.ndarray           # (S, C, K, L) adult voters
    lit: np.ndarray         # (S, C, K, L) literacy
    div: np.ndarray         # (S,) division index into DIVS
    seats: pd.DataFrame
    comm_share: np.ndarray  # (S, C)
    class_share: np.ndarray  # (S, K)

    @property
    def shape(self):
        return self.W.shape


def ipf(seed: np.ndarray, rows: np.ndarray, cols: np.ndarray, iters: int = 50) -> np.ndarray:
    x = seed.astype(float).copy()
    for _ in range(iters):
        x *= (rows / np.maximum(x.sum(1), 1e-12))[:, None]
        x *= (cols / np.maximum(x.sum(0), 1e-12))[None, :]
    return x


def community_shares(seats: pd.DataFrame, P: dict, div_strata: dict | None = None) -> np.ndarray:
    S = len(seats)
    out = np.zeros((S, len(COMMUNITIES)))
    for i, r in enumerate(seats.itertuples()):
        sc = min(r.sc, r.hindu)
        rest = r.hindu - sc + r.other_rel
        f = P["hindu_split"][r.division]
        out[i] = [rest * f, rest * (1 - f), sc, r.christian, r.muslim]
    out /= out.sum(1, keepdims=True)
    if div_strata:
        pops = seats.population.to_numpy()
        for _ in range(20):
            for d in DIVS:
                m = (seats.division == d).to_numpy()
                if not m.any() or d not in div_strata:
                    continue
                cur = (out[m] * pops[m, None]).sum(0) / pops[m].sum()
                tgt = np.array([div_strata[d].get(c, 0.0) for c in COMMUNITIES])
                tgt = tgt / tgt.sum()
                out[m] *= np.where(cur > 0, tgt / np.maximum(cur, 1e-9), 1.0)
                out[m] /= out[m].sum(1, keepdims=True)
    return out


def class_shares(seats: pd.DataFrame, P: dict, modern_workers: dict | None, adults: np.ndarray,
                 tenancy: dict | None = None) -> np.ndarray:
    S = len(seats)
    rel = seats[["hindu", "muslim", "christian"]].to_numpy()
    rel = rel / rel.sum(1, keepdims=True)
    ot = (rel * seats[["hindu_ot", "muslim_ot", "christian_ot"]].to_numpy()).sum(1)
    al = (rel * seats[["hindu_al", "muslim_al", "christian_al"]].to_numpy()).sum(1)
    urb = seats.urban.to_numpy()
    idx_w = 0.5 * ot / max(ot.mean(), 1e-9) + 0.5 * urb / max(urb.mean(), 1e-9)
    worker = np.zeros(S)
    for d in DIVS:
        m = (seats.division == d).to_numpy()
        if not m.any():
            continue
        tot = (modern_workers or {}).get(d)
        share = (tot / adults[m].sum()) if tot else 0.06
        worker[m] = share * idx_w[m] / max((idx_w[m] * adults[m]).sum() / adults[m].sum(), 1e-9)
    worker = np.clip(worker, 0.0, 0.6)
    middle = np.clip(P["middle_of_urban"] * urb + 0.03 * seats.literacy.to_numpy(), 0, 0.5)
    business = P["business_base"] + 0.06 * urb
    agri = np.clip(1 - worker - middle - business, 0.05, 1)
    lab = np.clip(P["agri_labour_share"] * al / max(al.mean(), 1e-9), 0.05, 0.7) * agri
    cult = agri - lab
    ten = np.array([(tenancy or P["tenancy"])[d] for d in seats.division])
    out = np.stack([cult * (1 - ten), cult * ten, lab, worker, middle, business], axis=1)
    return out / out.sum(1, keepdims=True)


def build(seats: pd.DataFrame, P: dict, div_strata: dict | None = None, lit: dict | None = None,
          modern_workers: dict | None = None, tenancy: dict | None = None, franchise: float = 1.0) -> Electorate:
    """``lit``: {division: {stratum: literacy}} (both sexes). ``franchise``: share of adults on the roll (1 = universal)."""
    S, C, K, L = len(seats), len(COMMUNITIES), len(CLASSES), len(LANGS)
    adults = seats.population.to_numpy() * P["adult_share"] * franchise
    cs = community_shares(seats, P, div_strata)
    ks = class_shares(seats, P, modern_workers, adults, tenancy)
    seed = np.array([P["class_affinity"][c] for c in COMMUNITIES])
    W = np.zeros((S, C, K, L))
    LIT = np.zeros((S, C, K, L))
    mal = seats.malayalam.to_numpy()
    cls_lit = np.array([0.05, -0.02, -0.15, 0.0, 0.15, 0.05])
    for s in range(S):
        j = ipf(seed, cs[s], ks[s])
        j = j / j.sum() * adults[s]
        W[s, :, :, 0] = j * mal[s]
        W[s, :, :, 1] = j * (1 - mal[s])
        d = seats.division.iloc[s]
        for ci, c in enumerate(COMMUNITIES):
            base = (lit or {}).get(d, {}).get(c, seats.literacy.iloc[s])
            LIT[s, ci, :, :] = np.clip(base + cls_lit, 0.01, 0.995)[:, None]
    div = np.array([DIVS.index(d) for d in seats.division])
    return Electorate(W=W, lit=LIT, div=div, seats=seats.reset_index(drop=True), comm_share=cs, class_share=ks)
