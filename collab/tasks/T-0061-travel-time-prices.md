status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-25 by Claude
phase: B, wave 6 (D8 B-10; `sim/design/D11-build-phase-B.md`)
depends: T-0056 merged (prices); T-0058 for road capacity, if merged; research R-B-TT (the 1951 network) and
R-B-TT2 (1948 rail times and fares), both done

# T-0061: Travel time between taluks by mode; taluk price differences

**Refreshed 2026-10-27 by the batch-2 builder** against phaseB/T-0059 (see the report's Spec refresh): a town-level network (11 towns), not taluks.

## Goal
- Kerala has one price everywhere today (D10 M-1), and no notion of distance (G-5).
- This task builds:
  - a taluk-to-taluk travel-time matrix by mode (road, rail, waterway, coastal shipping), from the 1951 network,
    improved by road and rail capacity (T-0058 and development projects);
  - taluk price differences: rice in a highland taluk in a bad month costs more, by transport cost and local supply.
- Migration (T-0063) and relief logistics (T-0055) read the matrix later.

## Scope (exact; all under `sim/`)
- `kerala_sim/world/kits/network.py`, `kerala_sim/world/engines/transport.py` (new; annual, phase `public`), `params/transport.yaml`, `data/manual/network_1951.csv`
- `params/engines.yaml`, `params/world_modes.yaml`, `params/schema.yaml`, `tests/test_transport.py`, `ENGINES.md`; `econ/monthly.py` is not touched (the wedge is normalised to a state mean of 1)

## Data and logged assumptions (user, 2026-10-25: the gaps stay as assumptions)
Research is closed for this task: `research/gemini/R-B-TT-network-1951.md` and `research/R-B-TT2-travel-1950.md`.
- **Sourced** (use with tags):
  - rail times and speeds by segment, 1948 SIR Bradshaw (R-B-TT2 §2b): broad-gauge express 21–23 mph, passenger
    16–17 mph; metre gauge 16–18 mph, 16 on the Shencottah ghat. Labelled 1948 in the data; Quilon–Ernakulam was not
    open in 1951;
  - rail fares per mile, 1948 (§2b): 1st 2 annas, 2nd 1 anna, 3rd ordinary 3.5–3.7 pies;
  - Malabar roads by taluk and class, 1951 census (R-B-TT Table 1B, [S]);
  - canal reaches: TS canal 420 km and its reaches (R-B-TT Table 3A, [S]).
- **Proxies** (other years, labelled with their year): Travancore-Cochin roads by district from the 1961 handbooks
  (R-B-TT Table 1C; the 1951 total of 7,500 miles is unverified and 15% below them); Cochin port cargo 1920–36.
- **Not found, so logged assumptions.** Each is `weak` in `params/transport.yaml` with its reason and a low–high range.
  **Claude sets the central values and ranges at the refresh before dispatch, each with its reasoning; the runner never
  picks them.**
  - **A-TT-3:** road speeds around 1951 by mode: motor bus, lorry, bullock cart, head-load porter;
  - **A-TT-4:** waterway speeds: country boat (vallam, kettuvallam), motor or steam launch;
  - **A-TT-5:** passenger fares per mile for bus and boat;
  - **A-TT-6:** freight rates per ton-mile by mode (rail, lorry, bullock cart, country boat). These carry the transport
    cost term of A-TT-2;
  - **A-TT-7:** the 1951 motor vehicle stock by type in Travancore-Cochin and Malabar. The only anchors are 1,241 new
    registrations in ME 1124 (1948–49) and State Transport's express buses rising from 30 to 39 (R-B-TT2 §4).
- **Sensitivity.** The report shows the 1952 taluk rice price spread at the low and high ends of A-TT-3 to A-TT-6, one
  at a time, so the weight each assumption carries is visible.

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
- The taluk rice price spread in a bad month is reported with its sensitivity range (A-TT-3 to A-TT-6). R-B-TT and
  R-B-TT2 found no real 1950s district price data to compare it with; say so in the report.

## Refresh before dispatch
- Fix the network data.
- Set the central values and ranges of A-TT-3 to A-TT-7, with reasoning.
- Confirm the price-block interface from T-0056.

## Review
Reviewed and merged 2026-10-27, as a town network (11 towns). A-TT-3 to A-TT-7 central values approved by Claude as weak assumptions; the taluk matrix needs a taluk-to-town table.
