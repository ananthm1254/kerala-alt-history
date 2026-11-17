# Production layer (D20): status and next packet

**Read this first.** Design: `sim/design/D20-production-layer.md`. Branch: `claude/brave-rubin-22qp6n`.
Build mode: autonomous at the user's request (2026-11-15), shadow-only; nothing live without the user.

## Packets
| Id | Packet | Done when | ✓ |
|---|---|---|---|
| P0 | D20, goods list (125), research dispatched (IO table, Kerala industry 1958-61, tech catalogue) | files committed | ✓ |
| P1 | Kernel + 1958 calibration + World engine `prod` shadow 1959 + tests | 1958 sums equal approved econ.year; shadow run 1959 completes | ✓ |
| P2 | Traditional industries | coir/cashew/handloom/beedi/tiles/fishing techniques with union friction | ✓ |
| P3 | Tech catalogue + adoption + diffusion backtests | S-curves vs real diffusion | ✓ |
| P4 | Services and transport | 13-sector coverage complete | ✓ |
| P5 | Agriculture techniques | HYV, fertiliser, tractors; tonnes consistent with agriculture | ✓ (part) |
| P6 | Setups, clusters, linkages, projects, environment | named projects become works | ✓ (part) |
| P7 | Real-mode backtest 1960-90, validator review, live switch proposal | REPORT written | ✓ (review inline) |

## Log
- 2026-11-15: P0 started. Design D20 written; goods list `params/prod/goods.csv` (125 goods). Three research packets
  dispatched (IO coefficients, Kerala industry base, technology catalogue).
- 2026-11-15: P1 done (kernel, calibration exact to 1958, shadow 1959 World run completes, 9 tests). P2 done: division_good, co-op bins, mechanisation bans, entrant friction (A-PD-28..31). Full suite: no new failures against baseline (24 failed / 8 errors, all pre-existing data or platform issues).
- 2026-11-15: taluk tie (user request): prod/taluks.py + channel prod.taluk (A-PD-32), test. Speed checked: kernel ~0.03 s/year at ~630 establishments by 1990, taluk table 0.07 s; no vectorising needed yet (re-check if E passes ~5,000).
- 2026-11-15: P3 done. prod/backtest.py (econ real 1960-90 drives prod) + REPORT_backtest.md. Added A-PD-10b, 33, 34, 35 (productivity drift, land rent in choice, epidemic diffusion per chain). PC1 10/12; failures explained in the report (primary sectors lack yield growth vs econ's TFP; no world price per good). Next: P4 services check, P5 world prices per good + fish stock, P6 named works.
- 2026-11-15: P4 done. All 13 sectors covered: services are calibrated exactly with the rest, and PC1 passes for trade, finance and public services. it_business, which is zero in 1958, now enters when econ switches it on (A-PD-36, test). Econ real mode keeps it at zero to 1990.
- 2026-11-15: P5 (part): world prices per good in real mode (A-PD-37). Deferred, with reasons: Schaefer fish stock (needs the landings series 1950-90; the land cap stands in); tonnes check against agriculture.output (a World-only join; do it with the first multi-year shadow run).
- 2026-11-15: P6 (part): named works (A-PD-38, 15 real works carved at the base, placed in their taluk), labour intensity of capital-heavy goods set from the works' staff (A-PD-39), commission/close decisions as kernel inputs (tests). Mapping canon projects (params/projects.yaml) to commissions needs the user's say on capacities, so it is in the P7 proposal. CO2 and biomass accounts have been in prod.year since P1. Clusters: taluk_cluster (A-PD-32).
- 2026-11-16: 1958 split by good refined: A-PD-39 refitted to 1958 factory-return workers; A-PD-40 wage level by good so every good opens with a 5% margin. Open: the twelve goods in cal wfac_flag need good-level wage data (research); naphtha ammonia first use 1977 vs 1971.
- 2026-11-16 (after the 1956-66 non-canon review): A-PD-10c technique years by Asia arrival and origin; A-PD-37b price units fixed (coconut PC1 now passes; backtest 23 of 34); A-PD-41 world prices live in the World engine; A-PD-33b productivity factor capped; the engine logs years.json with profit and inputs. Open: (1) copra and tea exit too readily when their world prices fall (copra -67% 1959-66): smallholder and family labour should absorb price falls, a design change; (2) drum roasting reaches 39% of cashew by 1966: the 1960 year is assumed (A-PD-23) and needs research, or the mechanisation-ban decision; (3) construction falls 21% (econ's investment share in the World run, not yet traced); (4) 1960s growth 1.3% against 3.8% (primary sectors); (5) 35 techniques have no Asia year; Panniyur 1 is 1967 in AICRPS against 1966 in the catalogue; HYV now 1958 (Taichung Native 1, Taiwan 1956).
- 2026-11-16 user: keep the A-PD-10c rule as decided (HYV 1958 stands; the peg follows A-RB-2). Later: techniques the kingdom's own research stations could have developed first (Kerala-first R&D) — deferred.
- 2026-11-15: P7 done. REPORT_backtest.md is written, the review is inline (D20 section 9) and the live proposal is with the user (D20 section 9). Open items, in order:
  1. Check the rest of base_1958's split by good against prod_kerala_industry_1958_61.csv.
  2. Add a Schaefer fish stock, with the landings series 1950-90 (needs research).
  3. Check tonnes against agriculture.output in a multi-year shadow run.
  4. Join World prices in sovereign mode via worldmarkets.year and the RBK exchange rate.
  5. Map projects.yaml to commissions.
  6. Run one sim-validator spawn if the user wants an independent review.
- 2026-11-17: audit of links (user request): prod reads econ.year, labour, firms_agent, development.power only; nothing reads prod; no link to households, demography or migration; taluk weights are 2011 Census. Design of the links proposed in `sim/design/D23-production-links.md` (L1 incomes and jobs by place, L2 simulated taluk population, L3 skills from the education stock, L4 demand by class, L5 location of new capacity), with the user for review. Next: D24 education and research engine.
- 2026-11-17 (T-0143): D23 links built behind switches (all 9999): L2 taluk population, L1 incomes and jobs by division into households and labour, L1b migration pull, L4 household demand by class, L3 skills from the education stock, L5 location of growth; D24 E5 research factor (`prod_z`, only while econ_tfp is off) and adaptations (`prod_adapt`). Report `collab/reports/T-0143.md`. Open: the skill-tier map (L3, report item 2) and the district factory series for an L5 backtest.
