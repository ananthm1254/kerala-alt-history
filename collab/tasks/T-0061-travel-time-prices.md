status: draft
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-25 by Claude
phase: B, wave 6 (D8 B-10; `sim/design/D11-build-phase-B.md`)
depends: T-0056 merged (prices); T-0058 for road capacity, if merged; research R-B-TT (the 1951 network)

# T-0061: Travel time between taluks by mode; taluk price differences

**Draft.** Claude refreshes it against the merged T-0056 and T-0058 before dispatch.

## Goal
- Kerala has one price everywhere today (D10 M-1), and no notion of distance (G-5).
- This task builds:
  - a taluk-to-taluk travel-time matrix by mode (road, rail, waterway, coastal shipping), from the 1951 network,
    improved by road and rail capacity (T-0058 and development projects);
  - taluk price differences: rice in a highland taluk in a bad month costs more, by transport cost and local supply.
- Migration (T-0063) and relief logistics (T-0055) read the matrix later.

## Scope (to be confirmed)
- `world/kits/network.py` (new: a graph and shortest paths by mode)
- `world/engines/transport.py` (new; cadence annual, phase `public`)
- `data/manual/network_1951.csv` (from R-B-TT)
- `params/transport.yaml`
- `econ/monthly.py` (taluk price wedges in the price block of T-0056 only)
- tests

## Items
1. **Network:** nodes are taluk headquarters plus ports. Edges are road, rail and waterway segments with length and
   mode speed, from R-B-TT, with each source tagged. Missing segments are `weak` straight-line distances × a detour
   factor (**A-TT-1**).
2. **Matrix:** the shortest time by mode and over all modes, once a year and on project completion.
3. **Prices:**
   - the taluk price of a tradable is the port price plus transport cost × distance (**A-TT-2**);
   - for rice, plus the local stock gap (T-0053's taluk food balance).
   - The state CPI is the population-weighted mean, so the state figure is unchanged at zero spread. Test this.
4. Tests:
   - the matrix is symmetric where the modes are;
   - travel time falls when a road is built;
   - P′;
   - the 1952 diff.

## Done when
- The matrix and taluk prices run in 1952, with P′ and the full suite passing.
- The taluk rice price spread in a bad month is reported against any real 1950s district price data R-B-TT finds.

## Refresh before dispatch
- Fix the network data.
- Confirm the price-block interface from T-0056.

## Review
<!-- Claude fills this in -->
