status: draft
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-25 by Claude
phase: B, wave 5 (D8 B-4; `sim/design/D11-build-phase-B.md`)
depends: T-0055 and T-0056 merged; research R-B-L (strikes, man-days lost, wage settlements 1948–60)

# T-0057: Labour v1: bargaining units, rounds, strikes as failed bargains, wages to prices

**Draft.** Claude refreshes it against the merged T-0055 and T-0056 before dispatch.

## Goal
- Strikes are a hazard draw today (A-HZ*): a probability scaled by inflation and food stress.
- This task makes them the outcome of wage bargaining:
  - bargaining units (coir, cashew, plantations, textiles, transport, ports, the public service) negotiate in rounds;
  - a strike is a bargain that fails;
  - a settlement sets wages, which push up unit labour costs and non-traded prices (L02).
- Agricultural wages follow harvest labour demand (A04).
- In 1949–51 the engine is shadow and conditioned: a militancy multiplier per year so that its strike count matches
  canon (D7 §3).
- From 1952 the hazards `strike` draw stops (`native_until: 1951-12`, as T-0054 did for epidemics).

## Scope (to be confirmed)
- `world/kits/bargain.py`, `world/engines/labour.py` (new)
- `params/labour.yaml`, `params/hazards.yaml` (`native_until` for strike)
- `params/impacts/econ_m.yaml` (wage push), `econ/monthly.py` (the L02 form only, if the registry lacks it)
- `data/manual/labour_1948_1960.csv` (from R-B-L)
- tests and matrix rows A04, L02 (and L01, L04 kept working)

## Items
1. **Units:** sector, members, union density, wage, last settlement, militancy. Starting values for 1952 come from the
   conditioned 1951 state and canon's unions (registry and wiki), with sources.
2. **Rounds:**
   - demands from inflation since the last settlement (adaptive, M-2's first use), profits and food prices;
   - an offer from the employer's capacity to pay (econ_m sector profits);
   - Nash bargaining with strike costs; a failure becomes a strike (bus `strike` with persons, days and sector).
   - Its length comes from the gap and the strike fund.
3. **Settlements:** bus `wage_settlement`. Wages enter econ_m's unit labour costs and the non-traded price block of
   T-0056 (L02, **A-LB-n**).
4. **Agricultural wages:** from `agriculture.labour_demand` against rural labour supply from demography (A04).
5. **Conditioning:** the 1949–51 militancy offset per year matches canon's strike count and size. Clashes are
   reported.
6. **Backtest:** the strike frequency and man-days of 1952–60 against R-B-L's Travancore-Cochin and Madras data,
   where found. Report it against an envelope; it is not a fit.
7. Tests:
   - L04 (strike → firing hazard) still works through the bus;
   - P′;
   - the 1952 diff. Strikes, wages and CPI will move: explain each.

## Done when
- A04 and L02 pass their tests, and so do P′ and the full suite.
- A native 1952 has strikes that come from bargains, with their causes in each event's payload.

## Refresh before dispatch
- Fix the bargaining model's parameters from R-B-L, or mark them weak.
- Confirm the price-block interface from T-0056.

## Review
<!-- Claude fills this in -->
