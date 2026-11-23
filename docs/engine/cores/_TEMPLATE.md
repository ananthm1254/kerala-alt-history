# <core name> (`sim/kerala_sim/core_v3/<file>.py`)

**Switch:** `<lever>.on` (default 1; 0 = the path before it, bit-identical) or "always on".
**V3 numbers:** V3-n, ... (see `collab/core-v3/ASSUMPTIONS.md`). **Design source:** <design note / Neon round>.

## Purpose
Two to four sentences: what part of Kerala's economy or society it models and why.

## State it keeps
| Item | Shape / unit | Meaning |

## Model
The named economic or statistical model(s) the core uses (for example Kaleckian investment function, Lewis dual-economy wage rule,
Armington/CES import demand, multinomial logit site choice, partial-adjustment / EMA, logistic gate, cohort-component demography,
stock-flow-consistent ledger, Poisson or Bernoulli event draws), one line each: what it models here, and its source (design note or literature)
if the code or notes name one. Say "ad hoc rule" where the code uses no standard model.

## How it works (each month; yearly steps marked)
Numbered steps with the key equations in plain notation, taken from the code (function names in brackets). Every equation that sets a
quantity, price, rate or stock is written out with its parameters named as levers, e.g. `I_t = I0 x (pi/pi0)^eps_pi x ...`.

## Inputs
| From | What (sim.m key, state field or lever) |

## Outputs
| To | What (sim.m key, ledger post, state field) |

## Levers
| Lever | Default | Unit | Tier | Note (short) |

## Calibration and data
What the 1961 cutover values come from; data files and Gemini/Hydrogen tables used; which values are GUESS or estimates.

## Tests
Test files and what they check.

## Known faults, held items and policy decisions
Bullets, each classed bug / engine fault / policy decision, with the source (ASSUMPTIONS V3-n, AUDIT-TRIAGE, GROWTH-LEVERS, NEW-CORES-R12).
