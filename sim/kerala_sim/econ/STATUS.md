# Economic engine: status and next packet

**Read this file first, and usually only this file.** Then read only the files the packet lists.

## Where it stands (2026-10-21)
- Research done (`research/`, reference only). Data builders and processed data done (`sim/data/build_econ_*.py`).
- Design v2 (`DESIGN.md`, lean): the user said to go ahead with code writing in a Sonnet session (2026-10-21); the cuts stay reversible module by module. v1 is archived in `archive/`. All researched data (`research/`, `sim/data/processed/econ/`, manual CSVs) is kept and used through the E0-2 digest.
- E0 done (framework, digest, regions, legacy months, 1948 benchmark approved by the user). E1-1 to E1-7 done in one session at the user's request (2026-10-21): production, fiscal, external, labour, households, firms v2, migration, feeds, backtest. Real-mode backtest: 19 of 27 pass (`REPORT_econ.md`). Next: E1-8 (`sim-validator` review), then the data packet for 1949-59 prices (gap D-EC-2), then E2 (Gulf).

## How to continue cheaply
1. One packet per session. Do not start the next one in the same session unless it is tiny.
2. Do not read `research/`, `archive/` or the big data CSVs; grep them for one fact if needed.
3. No research sweeps. Fetch a missing series only for the packet in hand (one `researcher` agent at most).
4. Use the cheapest agent that fits (CLAUDE.md "Subagents"). Most packets need none: do them inline.
5. At the end: tick the packet below, write one line in the log, commit.

## Packets
Model = what the packet needs if delegated (or which model to run the session on).

### E0 framework
| Id | Packet | Reads | Done when | Model | ✓ |
|---|---|---|---|---|---|
| E0-1 | Package skeleton: `state.py`, `accounts.py` (invariants), `__main__.py` CLI stub, `tests/test_econ.py`; re-mark `simulation-points.csv` statuses to v2 scope | DESIGN §3–4, `kerala_sim/runlog.py`, `politics/__main__.py` | a zero state saves, loads, and passes invariants | Sonnet | x |
| E0-2 | Input digest: `sim/data/build_econ_inputs.py` → `processed/econ_inputs.csv` with only the series E1 uses (list them in the script) | BRIEF data table, heads of the processed CSVs | digest < 2 MB, every series has unit and source | Haiku (`scout`) given the series list, else Sonnet | x |
| E0-3 | `regions.py`: region axis and taluk/district downscaling from `politics/geography.at(year)` and 2011 shares | `politics/geography.py`, manual district GDVA | shares sum to 1; a change-log move moves the map | Sonnet | x |
| E0-4 | `legacy.py`: wrap `economy_m` for 1947–48 and test exact reproduction | `monthly/economy_m.py`, the s1948 run | test passes bit-for-bit | Sonnet | x |
| E0-5 | 1948 benchmark SAM balanced to the canon numbers in BRIEF; table for the user's approval | BRIEF, `periods/y1947_1948_canon.py` | invariants hold; benchmark table shown to the user | Opus (`architect`) | x (approved) |

### E1 (canon 1949–56)
| Id | Packet | Done when | Model | ✓ |
|---|---|---|---|---|
| E1-1 | `production.py` + `prices.py`: closure, catch-up TFP, IO fixed point, CPI, real exchange rate | a real-mode 1961–1990 run completes | Opus | x |
| E1-2 | `fiscal.py`: revenue heads, spending, debt, budget document | 1948 budget reproduced; a 1949 budget document produced | Sonnet | x |
| E1-3 | `external.py`: trade, BoP, reserves, Reserve Bank, crisis → proposal | BoP identity holds; reserves follow the balance | Sonnet | x |
| E1-4 | `labour.py` + `households.py` | unemployment, wages, poverty, Gini by region | Sonnet | x |
| E1-5 | `firms2.py` (wraps `firms.py`) + `migration.py` pre-Gulf | end-1947 firms state seeds 1948 | Sonnet | x |
| E1-6 | `feeds.py`: politics, demography, legislature, indicators (append columns only) | canon pipeline can call `econ` for 1949 | Sonnet | x |
| E1-7 | `backtest.py`: BT1–3, 6, 9 on 1960–90; REPORT_econ.md; register A-EC* in `ENGINES.md` | report written, failures included | Sonnet | x |
| E1-8 | `sim-validator` review and fixes | review addressed | Opus (validator) | |

E2 and E3 packets are written here when E1 is done (outline in DESIGN §4, §6).

## Log
- 2026-10-21: research and data builders finished; design v1 drafted, then rescoped to lean v2 to cut usage.
- 2026-10-21: E0-1 done: `state.py`, `accounts.py`, `__main__.py` stub, `tests/test_econ.py` (7 tests); `simulation-points.csv` re-marked to v2 (63 taluk/district rows -> derived at 5 regions, 3 deferred: NA16, EX05, OU04; notes say why). A-EC1, A-EC2 registered.
- 2026-10-21: E0-2 done: `sim/data/build_econ_inputs.py` -> `processed/econ_inputs.csv` (1.86 MB, 18k rows, 459 series, 9 groups, committed with `git add -f`); `econ/inputs.py` loader reads only the digest; A-EC3. Data gaps in the digest (nothing fetched): (1) RBI bank rate 1950- (HBIE table 40 was not extracted; WDI `FR.INR.LEND` from 1960 stands in; before that use A-MO1's 3%); (2) world prices before 1960 except oil (Energy Institute 1861-); (3) UN Comtrade India unit values only 1988-95 (preview API limit; heading 0801 net weight is not in tonnes, so cashew needs FAOSTAT prices 1991- or heading 0802); (4) pepper, cashew, copra and coir have no Pink Sheet price (FAOSTAT India producer price 1991- and Comtrade unit values stand in); (5) district GDVA only 2022-23, taluk shares come from 2011 Census (E0-3); (6) PLFS only 2017-; Kerala unemployment 1950-2016 not in the digest.
- 2026-10-21: E0-3 done: `regions.py` (1 or 5 regions, islands flag off by default; taluk and district downscaling from `politics/geography.at(year)`, 2011 persons and 2022-23 district GDVA intensity); 4 tests (shares sum to 1, regions add back, islands flag, a `taluk_transfer` moves the map). A-EC4, A-EC5, D-EC-1 registered. Decision for the user: the Islands unit (not approved) stays off; its 0.19% population share is a placeholder.
- 2026-10-21: E0-4 done: `legacy.py` replays `economy_m` for Aug 1947 - Dec 1948; tests show every climate/food/money float equals `month-1947-1948-s1948` (CPI 341.8 in Dec, peak 367.1 in Jul, 1948 rice imports 0.472 Mt, notes Rs 19.6 crore). `python -m kerala_sim.econ legacy` prints it. A-EC6 registered. `sim/tests`: 68 pass. Next: E0-5 (Opus).
- 2026-10-21: E0-5 done (Opus, in the main session): `benchmark.py` + `params/econ_benchmark_1948.yaml` build the 1948 state pinned to canon (GDP 464.2, ME 1124 budget, population, modern workers, rice imports); new detail from real Kerala 1950-51 state income, Census 1961 workers and 1961 crops at 1960 world prices (A-EC7 to A-EC13). Tables in `BENCHMARK_1948.md`, **awaiting the user's approval**; E1 starts from it. `sim/tests`: 70 pass. Next: E1-1 (Opus) after approval.
- 2026-10-21: the user approved the 1948 benchmark as it stands (`state/decisions.md`). Next: E1-1 (Opus).
- 2026-10-21: E1-1 done (Opus): `production.py` (capacity, catch-up TFP, factor movement, tradables at outside prices, non-tradables demand-set, fixed point on nominal income), `prices.py` (traded/non-traded, CPI by quintile, P_N/P_T), `drivers.py` (real India/world paths), `params/econ_production.yaml`; A-EC14 to A-EC22. Real mode calibrates on 1960-61 NSDP (Rs 432 crore) and runs 1961-90 in 0.2 s (200 draws fine); run `econ-1960-1990-real-s0`. `sim/tests`: 75 pass. First look, not the backtest (E1-7): real growth 3.8 / 1.7 / 3.6% a year by decade, CPI inflation 6.4 / 8.2 / 6.8% (India CPI 6.2 / 7.8 / 8.9%); 1965 real output 484 against DES 488. Known gaps for later packets: no remittances (Gulf from 1975), so services and construction stay too small (non-tradables 35% of GDP in 1990, real Kerala about half) and trade workers stay near 8%; investment uses India's rate; the input-output table is a margins stand-in; the DES real-estate series collapses after 1980 (check before E1-7). Next: E1-2 (Sonnet).
- 2026-10-21: E1-2 to E1-7 done (Sonnet, one session, at the user's request). `fiscal.py` (tax bases and buoyancy, tax-effort rule, spending heads, debt, central transfers in real mode only; the ME 1124 budget is reproduced to 1e-12 and `budget --year 1949` prints ME 1125); `external.py` (8 export commodities x 4 partners, imports as the absorption residual, BoP identity, reserves and notes under the peg, crisis as a proposal only); `labour.py` (educated queue tied to Census-1961 organised employment) and `households.py` (15 cells, lognormal, poverty against the NSS survey mean, Gini); `firms2.py` (end-1947 state seeded from the canon firms run, tail groups rebuilt; 469 groups, state share 53.5%) and `migration.py` (Ceylon, Malaya-Burma; Gulf hook returns 0); `pipeline.py` joins everything and posts the SAM-lite and stock-flow checks every year; `feeds.py` (politics, demography, budget document, annual indicators to `state/econ-indicators.csv`, wiki tables, `run_canon`); `backtest.py` + `REPORT_econ.md`. Params: `params/econ_{fiscal,external,labour_households,firms_migration,pipeline}.yaml`; A-EC23 to A-EC49; D-EC-2 to D-EC-4. `sim/tests`: 94 pass. Runs `econ-1960-1990-real-e1-s0`, `econ-1948-1952-sovereign-e1-s0`. **Results touching canon, for the user**: (1) the 1948 base year is the approved benchmark with the gross trade added (exports Rs 55 crore, imports the same; net unchanged), so GDP, consumption and the budget are unchanged; (2) the sovereign 1949 budget (ME 1125) is a model output, not approved canon; (3) the sovereign run is flat-priced 1949-59 until D-EC-2 is filled; (4) no crisis proposal arises in 1949-52. **Backtest**: BT1 3/3, BT3 3/3, BT6 own tax 4/4, BT2 7/9, BT6 debt 0/2, BT9 2/6; failures are the missing Gulf income and the 1960 debt assumption. Not done: E1-8 validator review; the demography engine does not yet receive migration flows; the islands region stays off; regions are 1 (national) in the state, divisions are a derived split (`feeds.division_gdp`).
