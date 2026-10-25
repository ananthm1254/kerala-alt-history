"""The disease kit (T-0054 item 1): pure functions on arrays (division x age band), monthly. No World in it.

  seir_step        SEIR for cholera and smallpox on a focus of people (A-HE-1); beta is seasonal (C04) and the smallpox susceptibles
                   fall with vaccination coverage.
  beta_for         the month's beta from R0, the season, the rain ratio, the sanitation index (U04) and a conditioning multiplier.
  malaria_*        the stock model (A-HE-2): prevalence moves towards an endemic level set by rain and spray coverage.
  other_mult       the other causes' multiplier, falling with health capacity (A-HE-3).
  epidemic_mult    the excess of an epidemic's deaths over the base mortality of a band.
  mort_mult        the factor on demography's base mortality: malaria x other causes x epidemic excess.

Rates are per month. Arrays are (D, B) = (divisions, age bands) unless said otherwise."""
from __future__ import annotations

import numpy as np


# ------------------------------------------------------------------------------------------------------------- transmission
def rain_mult(ratio: float, elasticity: float, lo: float = 0.5, hi: float = 2.0) -> float:
    """C04: transmission rises with the month's rain relative to its normal, as ratio ** elasticity, bounded."""
    return float(np.clip(max(float(ratio), 1e-6) ** elasticity, lo, hi))


def beta_for(r0: float, gamma: float, season: float = 1.0, rain: float = 1.0, sanitation: float = 0.0,
             sanitation_effect: float = 0.0, mult: float = 1.0) -> float:
    """Beta (per month, within a focus) = R0 x gamma x the multipliers. `sanitation` is the index minus its status quo (positive =
    better): R0 falls by sanitation_effect x sanitation (U04, first part), floored at 0.05 of R0."""
    san = max(1.0 - sanitation_effect * sanitation, 0.05)
    return float(r0 * gamma * season * rain * san * mult)


def seir_step(S: np.ndarray, E: np.ndarray, I: np.ndarray, R: np.ndarray, beta: np.ndarray, sigma: float, gamma: float,
              cfr: np.ndarray, imports: np.ndarray | None = None, dt: float = 1.0, substeps: int | None = None,
              max_rate_step: float = 0.1, pop0: np.ndarray | None = None):
    """One month of SEIR in D foci with B age bands each. S, E, I, R: (D, B) persons; beta: (D,) per month; cfr: (B,) case
    fatality by band. imports: (D, B) persons put into E at the start of the month.

    The month is cut into `substeps` sub-steps (default: enough that no rate times the step exceeds `max_rate_step`, since a step
    longer than the latent period makes the discrete epidemic grow when R0 is below 1). Within a sub-step of h = dt / substeps the force of infection is beta x (all I of the focus) / (all people of the focus);
    new exposures leave S, onsets (sigma E h) are the cases, recoveries gamma I h end them and cfr of them die (leave the
    population, they are the deaths). Returns (S, E, I, R, cases, deaths) with cases and deaths (D, B) summed over the month."""
    S, E, I, R = (np.array(x, float) for x in (S, E, I, R))
    if imports is not None:
        take = np.minimum(np.asarray(imports, float), S)
        S -= take
        E += take
    cases = np.zeros_like(S)
    deaths = np.zeros_like(S)
    if substeps is None:
        substeps = int(np.ceil(max(sigma, gamma, float(np.max(beta))) * dt / max_rate_step))
    h = dt / substeps
    beta = np.asarray(beta, float)[:, None]
    for _ in range(substeps):
        pop = np.maximum((S + E + I + R).sum(axis=1, keepdims=True) if pop0 is None else np.asarray(pop0, float)[:, None], 1e-9)
        lam = beta * I.sum(axis=1, keepdims=True) / pop
        new_e = np.minimum(S * (1.0 - np.exp(-lam * h)), S)
        onset = E * (1.0 - np.exp(-sigma * h))
        done = I * (1.0 - np.exp(-gamma * h))
        S -= new_e
        E += new_e - onset
        I += onset - done
        die = done * cfr[None, :]
        R += done - die
        cases += onset
        deaths += die
    return S, E, I, R, cases, deaths


def seed_focus(focus_pop: float, shares: np.ndarray, vaccinated: float = 0.0, efficacy: float = 0.0):
    """A fresh focus of `focus_pop` people split over the bands by `shares`: (S, R) with `vaccinated` x `efficacy` of them immune."""
    people = focus_pop * np.asarray(shares, float) / float(np.sum(shares))
    immune = people * vaccinated * efficacy
    return people - immune, immune


# ------------------------------------------------------------------------------------------------------------- malaria stock
def malaria_eq(rain: np.ndarray, eff_spray: float, coverage: np.ndarray) -> np.ndarray:
    """The level r moves towards: (rain multiplier) x (1 - eff_spray x coverage); 1 = unsprayed endemic level, normal rain."""
    return np.asarray(rain, float) * (1.0 - eff_spray * np.asarray(coverage, float))


def malaria_step(r: np.ndarray, r_eq: np.ndarray, tau_months: float) -> np.ndarray:
    """One month of relaxation towards r_eq."""
    k = 1.0 - np.exp(-1.0 / max(tau_months, 1e-9))
    return np.asarray(r, float) + k * (np.asarray(r_eq, float) - np.asarray(r, float))


def malaria_weights(band_share: np.ndarray, endemic_share: np.ndarray, r0: np.ndarray) -> np.ndarray:
    """omega (D, B): the share of the band's baseline deaths that malaria accounts for at the status-quo level r0:
    band_share[b] x endemic_share[d] x r0[d]."""
    return np.asarray(endemic_share, float)[:, None] * np.asarray(band_share, float)[None, :] * np.asarray(r0, float)[:, None]


def malaria_mult(omega: np.ndarray, r: np.ndarray, r0: np.ndarray) -> np.ndarray:
    """1 + omega x (r / r0 - 1): malaria deaths follow prevalence, the rest of the deaths are untouched (D, B)."""
    return 1.0 + omega * (np.asarray(r, float)[:, None] / np.maximum(np.asarray(r0, float)[:, None], 1e-9) - 1.0)


# ------------------------------------------------------------------------------------------------------------- other causes
def other_mult(cut_per_1000: float, cdr_ref_per_1000: float, capacity: np.ndarray, capacity_open: np.ndarray,
               elasticity: float) -> np.ndarray:
    """A-HE-3: (1 - cut / cdr_ref) x (capacity / capacity_open) ** (-elasticity), by division (D,). The cut is development's
    health projects' CDR cut (per 1,000); capacity is beds per 1,000."""
    cut = 1.0 - float(cut_per_1000) / max(float(cdr_ref_per_1000), 1e-9)
    cap = (np.maximum(np.asarray(capacity, float), 1e-9) / np.maximum(np.asarray(capacity_open, float), 1e-9)) ** (-elasticity)
    return cut * cap


def epidemic_mult(deaths: np.ndarray, pop: np.ndarray, mx_band: np.ndarray) -> np.ndarray:
    """1 + (epidemic deaths of the month, annualised, per person) / (the band's base death rate per year) (D, B)."""
    rate = np.asarray(deaths, float) * 12.0 / np.maximum(np.asarray(pop, float), 1.0)
    return 1.0 + rate / np.maximum(np.asarray(mx_band, float), 1e-9)


def mort_mult(malaria: np.ndarray, other: np.ndarray, epidemic: np.ndarray) -> np.ndarray:
    """The factor on demography's base mortality (D, B): malaria x other causes (D,) x epidemic excess."""
    return np.asarray(malaria, float) * np.asarray(other, float)[:, None] * np.asarray(epidemic, float)


def expand_bands(m: np.ndarray, band_ages: list, n_ages: int = 101) -> np.ndarray:
    """(D, B) -> (D, n_ages): each band's value on its single ages."""
    out = np.ones((m.shape[0], n_ages))
    for b, (lo, hi) in enumerate(band_ages):
        out[:, lo:min(hi, n_ages)] = m[:, b:b + 1]
    return out


# ------------------------------------------------------------------------------------------------------------- conditioning
def solve_beta_mult(run_deaths, target_deaths: float, bounds=(0.5, 3.0), iters: int = 60, tol: float = 1e-9):
    """The beta multiplier m in `bounds` for which run_deaths(m) equals `target_deaths` (D7 section 3), by bisection on a
    function that rises with m. Returns (m, reached): `reached` is False when the target lies outside run_deaths(lo)..run_deaths(hi)
    (then m is the nearer bound and the caller writes a clash record; it is used, never clipped silently)."""
    lo, hi = bounds
    f_lo, f_hi = run_deaths(lo), run_deaths(hi)
    if target_deaths <= f_lo:
        return lo, abs(target_deaths - f_lo) <= tol * max(target_deaths, 1.0)
    if target_deaths >= f_hi:
        return hi, abs(target_deaths - f_hi) <= tol * max(target_deaths, 1.0)
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        if run_deaths(mid) < target_deaths:
            lo = mid
        else:
            hi = mid
        if hi - lo < tol:
            break
    return 0.5 * (lo + hi), True
