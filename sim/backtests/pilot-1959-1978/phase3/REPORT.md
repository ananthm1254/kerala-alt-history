# Phase 3-4 pilot, 1959-1978 (2026-11-19)
Runs: `tools/pilot_run.py <out> 1978 off|p3live` from the approved end-1958 World, autonomous. `off` has every phase 1-2 link at 9999
and every phase 3-4 engine in shadow. `p3live` sets the phase 1-2 proposed dates (as in the earlier pilot), plus all of these from 1960:
I1's `power`, `plan_heads`, `irrigation`, `import_cap` and `health_water`, with I1 approving its own proposals by rule; D1's `ration_qty`;
K2's `remittance`. T1, K4 and J1 run in shadow in both runs. Outputs: `off.json`, `p3live.json`, logs.

## Result
Both runs reach December 1978 with no errors and no numeric warnings. Critical forks: 4 (off) and 3 (p3live).
An earlier p3live run crashed in 1966, which led to two fixes:
- **A-LD-28b.** K1's saving growth was a ratio to last year's saving. A year of near-zero saving gave a growth of 147, which multiplied the
  land price index by 148, overflowed hh_finance's portfolio and turned deposits to NaN. It is now bounded.
- **Households after a load.** The wealth shape was not rebuilt, which surfaced once deposits were NaN. It is now rebuilt.

| December | GDP Rs crore off / live | real growth % | poverty % (econ) | food share % | approval % | food stress |
|---|---|---|---|---|---|---|
| 1960 | 740 / 739 | 4.3 / 4.2 | 45.3 / 45.4 | 54.2 / 54.5 | 32.4 / 32.4 | 0 / 0 |
| 1965 | 978 / 997 | 0.4 / -0.1 | 52.2 / 50.0 | 57.0 / 60.3 | 26.2 / 27.1 | 0 / 0 |
| 1970 | 1,245 / 1,206 | 0.0 / -0.3 | 48.2 / 49.8 | 55.5 / 63.0 | 18.0 / 17.1 | 0 / 0 |
| 1975 | 2,283 / 2,306 | -1.1 / -1.1 | 60.9 / 59.4 | 57.2 / 69.0 | 7.6 / 7.9 | 0.11 / 0 |
| 1978 | 2,754 / 2,431 | 0.4 / 0.3 | 59.6 / 57.4 | 56.4 / 70.4 | 4.7 / 6.5 | 0.59 / 0 |

## What the new engines show (shadow in both runs unless live)
- **I1 (live in p3live).**
  - Demand rises from 74 to 129 MW and firm supply from 99 to 185-211 MW. There is no shortfall in either run.
  - The port berth lifts the rice import cap from 60,000 t to 81,000 t (about 1970) and 102,000 t (1978). With the cap live, food stress
    stays 0 to 1978; in `off` it reaches 0.59 in 1978. This is D0's diagnosis confirmed: the cap is what binds.
- **D1.**
  - The ration offtake share stays about 0.49-0.65 of need.
  - The open-market-to-issue price gap swings from -28% to +97%; the +97% is in `off` in 1978, when the cap binds.
- **K2.**
  - The Gulf stock is 4,900 in 1960, 36,000 in 1970 and 130,000 in 1978.
  - Remittances are Rs 110 lakh a year at the opening, rising to about Rs 1,800-2,000 lakh a month-equivalent rate by 1978. The two runs are
    identical until prices diverge.
- **K4.**
  - Dalit exclusion falls slowly: 1.0, then 0.90 in p3live and 1.00 in off by 1978. In off, backlash offsets literacy.
  - Dalit caste hurt stays 0.35-0.38.
  - The dalit share of posts relative to population rises from 0.80 to 0.91-0.97 with no quota.
  - Tension stays exactly 1.0, because the community engine's organisation pressure does not move in these runs (finding K4-P1). The
    tension machinery is tested, but nothing drives it until the community engine's pressures move or the `k4` link from J1's riots is built.
- **J1.**
  - Recorded crime is 160-210 per lakh, and clearance falls from 0.68 to 0.58.
  - Court delay rises from 1.5 to 5.7 years, and prison occupancy from 1.0 to 2.5-2.7. Judges and prison capacity are fixed levers while
    population and filings grow. This is the intended signal for a session (`justice.courts.judges`, a jails programme). It is not a fault,
    but it should be a proposal in a live year.
  - Political killings are few: the Hawkes base is low, and nothing raises it until party organisation is read.

## Findings for the user or later work
1. **Food share in p3live** rises to 70% by 1978, against 56% in off, and GDP in 1978 is 12% lower.
   - The live set changes the ration quantity (D1's offtake share replaces the lever) and lifts the import cap.
   - The rise starts by 1965, before the berth opens, so `ration_qty` is the first suspect.
   - It needs a one-link-at-a-time pilot (PILOT_ONLY) before any of these links gets a live date.
2. Approval falls to 5-8% by 1978 in both runs. This is the known phase-2 finding and is unchanged.
3. K4-P1 (flat tension) and K4-B1 (households' dalit income above the mean at 1959) are calibration questions.
4. J1's backlog is a lever question for a session; proposing the `justice.courts.judges` path belongs to J1's `proposals` link (not built).
