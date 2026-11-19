# Production going live: pilot 1959-65 (2026-11-19, not canon)

D20 section 4's four switches, built (`kerala_sim/world/prod_live.py`; A-PD-L1..L4 in `sim/ENGINES.md`). Every switch is 9999 until
the user dates it. Runs: `tools/pilot_run.py <out> 1965 off|all` from the approved end-1958 World, autonomous; `a.json` =
`PILOT_EXACT=prod.live.index_to_econ_m`, `ab.json` = that plus `prod.live.retire_trend_add`, `c.json` = `prod.live.labour_tiers` (to 1962).
Branch `claude/brave-rubin-22qp6n` (no 1959 steering).

## Checks
- **Off is unchanged:** every canon indicator of 1959-61 equals the earlier off run (`../pilot-1959-shadow/off.json`).
- **(c) moves nothing:** no canon indicator differs from off in 1959-62; labour's month gains `employed_by_tier_k`.
- **No error** in any run.
- Production's 1959 index is exactly 1.0 in every sector, so (a) does nothing in 1960 by construction (r = idx 1959 / idx 1958), and
  acts from 1961.

## A fault found and fixed before these numbers
The first (a) run raised modern manufacturing's value added 85% in 1960 with r = 1. Two causes: (1) the month value the override is
built from already holds the firms' extra output, which `sector_month` adds again after any override; (2) cashew already has an
override (agriculture's crop index) and the link replaced it. Now the index scales the plan's own output and any existing override.

## Value added by sector (December econ.year) and growth
| Sector | run | 1959 | 1960 | 1961 | 1962 | 1963 | 1964 | 1965 |
|---|---|---|---|---|---|---|---|---|
| cashew | off | 3.325 | 3.180 | 2.877 | 2.683 | 2.450 | 2.327 | 2.233 |
| | (a) | 3.325 | 3.180 | 2.879 | 2.693 | 2.490 | 2.394 | 2.350 |
| | (a)+(b) | 3.325 | 3.199 | 2.917 | 2.747 | 2.557 | 2.476 | 2.450 |
| other traditional | off | 5.920 | 5.916 | 5.750 | 5.441 | 5.400 | 5.531 | 5.497 |
| | (a) | 5.920 | 5.916 | 5.757 | 5.456 | 5.427 | 5.569 | 5.548 |
| | (a)+(b) | 5.920 | 5.910 | 5.744 | 5.472 | 5.541 | 5.756 | 5.787 |
| modern manufacturing | off | 1.819 | 2.234 | 2.795 | 2.972 | 3.091 | 3.018 | 2.809 |
| | (a) | 1.819 | 2.234 | 2.796 | 2.980 | 3.108 | 3.045 | 2.846 |
| | (a)+(b) | 1.819 | 2.241 | 2.810 | 3.002 | 3.136 | 3.081 | 2.892 |

GDP 1965: off 978.2 crore, (a) 981.2, (a)+(b) 985.4. Real growth 1965: 0.42%, 0.54%, 0.61%. CPI identical in all three.

**Readings.**
1. (a) adds what the techniques explain: cashew +0.1 rising to +2.2 points a year by 1965 (mechanisation and the named works), the other
   two +0.1 to +0.4. Inside D20's tracking band (0.3-1.2 points a year) except cashew in 1965.
2. (b) adds 0.5-1.3 points a year more in cashew and other traditional, and 0.3-0.4 in modern manufacturing, from 1960, before
   the index acts: the A-EC-G4 addition it retires is **negative** (-0.0065, a correction for the smoothed India frontier, not
   technique growth). **Recommendation: date (a) and (c), keep (b) off** (or re-specify it as removing only the positive part of econ's
   TFP growth that techniques explain).
3. The off run's own manufacturing paths (cashew falling 4-10% a year, modern manufacturing +23% then -7%) are econ's, not production's;
   they are the subject of the 1959 growth review on `adv/1959-spending`.

## Not built
(d) `prod.live.investment_posts`: the investment register already counts manufacturing investment from firms_agent; production's
expansions would be a second owner. Needs the projects mapping and a one-owner rule (D20 9.5, D27 section 8).

## For the user (existing behaviour, not changed)
The same override fault exists in approved code for **rice**: since the colony plots' food (T-0122, A-NL-7, from 1957) goes in as
`extra_value` to rice_food, and rice has agriculture's crop override built from the month value that already holds it, the colony food
is counted twice in rice output from 1957 (read from the code in `econ_m.step` and `_output_overrides`; the size is not yet measured).
Fixing it changes approved years' figures, so it waits for the user.
