"""Cohort demography kit (A-5a): steps a population array (P, A, 2, C) monthly.

Dimensions:
- P: places (generic, e.g. taluks or taluk x urban)
- A: single-year ages 0..99, 100+ (A = 101)
- sex: 0 = female, 1 = male (size 2)
- C: communities (generic, e.g. 5 communities)

Assumptions:
- A-CO1: male share at birth is 1.05 / 2.05 (~0.512195).
- A-CO2: monthly stepping order is deaths -> births -> out-migration -> in-migration -> ageing.
- A-CO3: uniform ages within a year; monthly ageing moves 1/12 of ages 0..98 to next age,
         1/12 of 99 into 100+, 100+ retains its people.
- A-CO4: life table for mx_from_e0 uses Chiang/Greville linear separation with a0 = 0.3 for age 0,
         0.5 elsewhere (ages 1..99), and open interval 100+ at 1/mx.
- A-CO5: 1951 start population is taken from Census 1951 10% sample (TC + Malabar) scaled to total
         and split evenly into single years.
- A-CO6: ASFR schedules when unobserved are scaled from nearest observed ASFR by TFR.
- A-CO7: mx schedules when unobserved are scaled from nearest observed ASDR standard by period e0.
- A-CO8: rates before earliest observed year hold earliest observed values.
- A-CO9: net emigrant age profile from KMS stock is 70% 20-34, 30% 35-49, male share 0.85 (weak [W]).
- A-CO10: net emigration is zero before 1971.
"""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np

A = 101                      # ages 0..99, 100+
FERTILE = (15, 50)           # ASFR ages 15..49 in seven 5-year groups
MALE_SHARE_AT_BIRTH = 1.05 / 2.05    # A-CO1


@dataclass
class Rates:
    asfr: np.ndarray          # (P, 7, C) births per woman per year, 5-year groups 15-19 .. 45-49
    mx: np.ndarray            # (P, A, 2, C) central death rate per year (sex axis: 0 female, 1 male)
    male_share_birth: float = MALE_SHARE_AT_BIRTH


@dataclass
class MonthOut:
    births: np.ndarray        # (P, 2, C)
    deaths: np.ndarray        # (P, A, 2, C)
    out: np.ndarray           # (P, A, 2, C) persons leaving (emigration or moves out)
    inn: np.ndarray           # (P, A, 2, C) persons arriving


class Cohort:
    def __init__(self, N: np.ndarray):
        arr = np.array(N, dtype=np.float64, copy=True)
        if arr.ndim != 4:
            raise ValueError(f"Cohort N must be 4D array (P, A, 2, C), got ndim={arr.ndim}")
        if arr.shape[1] != A:
            raise ValueError(f"Cohort N age dimension must be {A}, got {arr.shape[1]}")
        if arr.shape[2] != 2:
            raise ValueError(f"Cohort N sex dimension must be 2, got {arr.shape[2]}")
        if arr.shape[0] < 1 or arr.shape[3] < 1:
            raise ValueError(f"Cohort N places and communities must be >= 1, got {arr.shape}")
        if (arr < 0.0).any():
            raise ValueError("Cohort N cannot contain negative values")
        self.N: np.ndarray = arr

    def step_month(
        self,
        rates: Rates,
        mort_mult: np.ndarray | float = 1.0,
        fert_mult: np.ndarray | float = 1.0,
        out_rate: np.ndarray | None = None,
        inn: np.ndarray | None = None,
    ) -> MonthOut:
        """One month, in this order (A-CO2):
        1. deaths = N * (1 - exp(-mx * mort_mult / 12));  N -= deaths
        2. births = sum over the seven 5-year groups of women in the group * asfr * fert_mult / 12, split by
           male_share_birth into age 0 by sex; N[:, 0] += births
        3. out = N * (1 - exp(-out_rate / 12)) if out_rate is given (annual rates, shape (P, A, 2, C) or
           broadcastable); N -= out
        4. N += inn if given (persons, shape (P, A, 2, C))
        5. ageing: a fraction 1/12 of each age 0..98 moves to the next age; of age 99, 1/12 moves into 100+;
           100+ keeps its people (A-CO3: uniform ages within a year)
        mort_mult and fert_mult broadcast against mx and asfr. Returns MonthOut. Raises ValueError if any N < -1e-9
        after a step (then clips tiny negatives to 0)."""
        P, age_len, S, C = self.N.shape

        # 1. Deaths
        eff_mx = rates.mx * mort_mult
        deaths = self.N * (1.0 - np.exp(-eff_mx / 12.0))
        self.N -= deaths

        # 2. Births
        eff_asfr = rates.asfr * fert_mult
        women = np.stack(
            [self.N[:, 15 + 5 * g : 20 + 5 * g, 0, :].sum(axis=1) for g in range(7)],
            axis=1,
        )  # (P, 7, C)
        group_births = women * eff_asfr / 12.0  # (P, 7, C)
        tot_births = group_births.sum(axis=1)    # (P, C)

        male_share = float(rates.male_share_birth)
        births = np.zeros((P, 2, C), dtype=np.float64)
        births[:, 0, :] = tot_births * (1.0 - male_share)  # female
        births[:, 1, :] = tot_births * male_share          # male
        self.N[:, 0, :, :] += births

        # 3. Out-migration
        if out_rate is not None:
            out = self.N * (1.0 - np.exp(-out_rate / 12.0))
            out = np.broadcast_to(out, self.N.shape).astype(np.float64, copy=True)
            self.N -= out
        else:
            out = np.zeros_like(self.N)

        # 4. In-migration
        if inn is not None:
            inn_arr = np.broadcast_to(inn, self.N.shape).astype(np.float64, copy=True)
            self.N += inn_arr
        else:
            inn_arr = np.zeros_like(self.N)

        # 5. Ageing
        shift = self.N[:, :100] / 12.0
        self.N[:, :100] -= shift
        self.N[:, 1:100] += shift[:, :99]
        self.N[:, 100] += shift[:, 99]

        if (self.N < -1e-9).any():
            raise ValueError(f"Cohort population has negative values below -1e-9: {self.N.min()}")
        self.N = np.clip(self.N, 0.0, None)

        return MonthOut(births=births, deaths=deaths, out=out, inn=inn_arr)

    def total(self) -> float:
        return float(self.N.sum())

    def by_group(self) -> np.ndarray:
        # (P, 21, 2, C), via 5-year groups (0-4 .. 95-99, 100+)
        P, _, S, C = self.N.shape
        out = np.zeros((P, 21, S, C), dtype=np.float64)
        for g in range(20):
            out[:, g, :, :] = self.N[:, 5 * g : 5 * g + 5, :, :].sum(axis=1)
        out[:, 20, :, :] = self.N[:, 100, :, :]
        return out

    def share_0_14(self) -> float:
        tot = self.total()
        if tot <= 0.0:
            return 0.0
        return float(self.N[:, :15, :, :].sum() / tot)

    def to_plain(self) -> dict:
        return {"N": self.N.tolist()}

    @classmethod
    def from_plain(cls, d: dict) -> Cohort:
        return cls(np.array(d["N"], dtype=np.float64))

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Cohort):
            return False
        return np.array_equal(self.N, other.N)


def asfr_from_tfr(tfr: float, shape: np.ndarray) -> np.ndarray:
    """Scale a 7-group schedule `shape` (any positive numbers) so that 5 * sum(asfr) == tfr."""
    arr = np.asarray(shape, dtype=np.float64)
    s = float(arr.sum())
    if s <= 0:
        raise ValueError(f"Sum of shape must be positive, got {s}")
    return arr * (float(tfr) / (5.0 * s))


def life_expectancy(mx: np.ndarray) -> float:
    """The life table used by mx_from_e0 (A-CO4).

    Life table with a0 = 0.3 for age 0, 0.5 elsewhere (ages 1..99), open interval 100+ at 1/mx.
    """
    arr = np.asarray(mx, dtype=np.float64)
    A_len = len(arr)
    q = np.zeros(A_len, dtype=np.float64)
    q[0] = arr[0] / (1.0 + 0.7 * arr[0])
    q[1 : A_len - 1] = arr[1 : A_len - 1] / (1.0 + 0.5 * arr[1 : A_len - 1])
    q = np.clip(q, 0.0, 1.0)
    q[A_len - 1] = 1.0

    l = np.zeros(A_len, dtype=np.float64)
    l[0] = 1.0
    for x in range(A_len - 1):
        l[x + 1] = l[x] * (1.0 - q[x])

    d = l * q
    L = np.zeros(A_len, dtype=np.float64)
    L[0] = l[1] + 0.3 * d[0]
    L[1 : A_len - 1] = l[2:A_len] + 0.5 * d[1 : A_len - 1]
    L[A_len - 1] = l[A_len - 1] / arr[A_len - 1] if arr[A_len - 1] > 0 else 0.0

    return float(np.sum(L))


def mx_from_e0(e0: float, sex: int, standard: np.ndarray) -> np.ndarray:
    """A-CO4: scale a standard mx schedule (A,) by one factor so the period life expectancy at birth equals e0
    (bisection on the factor; life table with a0 = 0.3 for age 0, 0.5 elsewhere, open interval 100+ at 1/mx)."""
    std = np.asarray(standard, dtype=np.float64)
    if e0 <= 0:
        raise ValueError(f"e0 must be positive, got {e0}")

    low = 1e-4
    high = 100.0
    while life_expectancy(std * low) < e0:
        low /= 2.0
        if low < 1e-12:
            break
    while life_expectancy(std * high) > e0:
        high *= 2.0
        if high > 1e12:
            break

    for _ in range(50):
        mid = 0.5 * (low + high)
        if life_expectancy(std * mid) > e0:
            low = mid
        else:
            high = mid

    factor = 0.5 * (low + high)
    return std * factor
